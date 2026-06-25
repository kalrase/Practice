"""
Excel 导入服务单元测试

测试覆盖：
1. 表头验证
2. 题目类型验证
3. 选项非空验证
4. 答案格式验证（单选/多选）
5. 分值验证
6. 增量导入和覆盖导入
7. 完整 Excel 文件解析
8. 答案归一化（去重 + 排序）
"""

import io
import sys
import os

import pytest
import openpyxl

# 确保可以导入 app 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.question_service import (
    QuestionService,
    ImportMode,
    ImportResult,
    RowError,
    EXPECTED_HEADERS,
)


# ---------------------------------------------------------------------------
# 辅助工具
# ---------------------------------------------------------------------------


def _make_workbook(
    rows: list,
    headers: list | None = None,
) -> bytes:
    """构造一个内存中的 .xlsx 文件，返回 bytes。"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "题库"

    if headers is None:
        headers = EXPECTED_HEADERS
    ws.append(headers)

    for row in rows:
        ws.append(row)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


class FakeQuery:
    """模拟 SQLAlchemy Query 链式调用。"""

    def __init__(self, results=None):
        self._results = results or []

    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return self._results[0] if self._results else None

    def delete(self):
        return len(self._results)

    def count(self):
        return len(self._results)

    def order_by(self, *args, **kwargs):
        return self

    def offset(self, *args):
        return self

    def limit(self, *args):
        return self

    def all(self):
        return self._results


class FakeDB:
    """最小化模拟 SQLAlchemy Session。"""

    def __init__(self, existing_questions=None):
        self._existing = existing_questions or []
        self.added: list = []
        self.committed = False
        self._deleted = False

    def query(self, model):
        if self._deleted:
            return FakeQuery([])
        return FakeQuery(self._existing)

    def add(self, obj):
        obj.id = len(self.added) + 1
        self.added.append(obj)

    def flush(self):
        pass

    def commit(self):
        self.committed = True

    def rollback(self):
        pass

    def refresh(self, obj):
        pass


# ===========================================================================
# 1. 表头验证
# ===========================================================================


class TestHeaderValidation:
    """测试 Excel 表头校验。"""

    def test_valid_headers_passes(self):
        """正确表头应通过校验。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.total_rows == 1
        assert len(result.errors) == 0

    def test_wrong_headers_fails(self):
        """错误表头应返回校验错误。"""
        wrong = ["类型", "内容", "A选项", "B选项", "C选项", "D选项", "答案", "分数"]
        content = _make_workbook(
            [["单选", "题目", "A", "B", "", "", "A", 1]], headers=wrong
        )
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count > 0
        assert any("表头不匹配" in e.message for e in result.errors)

    def test_too_few_columns_fails(self):
        """列数不足应返回错误。"""
        content = _make_workbook(
            [["单选", "题目", "A"]], headers=["题目类型", "题目内容", "选项A"]
        )
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count > 0
        assert any("列数不足" in e.message for e in result.errors)

    def test_empty_file_returns_error(self):
        """空工作簿应返回错误。"""
        wb = openpyxl.Workbook()
        buf = io.BytesIO()
        wb.save(buf)
        result = QuestionService.import_from_excel(FakeDB(), buf.getvalue())
        assert result.fail_count > 0


# ===========================================================================
# 2. 题目类型验证
# ===========================================================================


class TestQuestionTypeValidation:
    """测试题目类型字段验证。"""

    def test_chinese_single(self):
        """'单选' 应映射为 single。"""
        content = _make_workbook([["单选", "题目内容", "A", "B", "", "", "A", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].type == "single"

    def test_chinese_multiple(self):
        """'多选' 应映射为 multiple。"""
        content = _make_workbook([["多选", "题目内容", "A", "B", "C", "", "AB", 2]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].type == "multiple"

    def test_english_single(self):
        """'single' 应被接受。"""
        content = _make_workbook([["single", "content", "A", "B", "", "", "A", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1

    def test_empty_type_fails(self):
        """空类型应报错。"""
        content = _make_workbook([["", "题目内容", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("题目类型" in e.field for e in result.errors)

    def test_invalid_type_fails(self):
        """无效类型（如'判断'）应报错。"""
        content = _make_workbook([["判断", "题目内容", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("题目类型" in e.field for e in result.errors)


# ===========================================================================
# 3. 选项验证
# ===========================================================================


class TestOptionValidation:
    """测试选项字段验证。"""

    def test_two_options_passes(self):
        """只有 A/B 两个选项应通过。"""
        content = _make_workbook([["单选", "题目", "选项A", "选项B", "", "", "A", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].option_c is None
        assert db.added[0].option_d is None

    def test_missing_option_a_fails(self):
        """选项A 为空应报错。"""
        content = _make_workbook([["单选", "题目", "", "B", "", "", "B", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("选项A" in e.field for e in result.errors)

    def test_missing_option_b_fails(self):
        """选项B 为空应报错。"""
        content = _make_workbook([["单选", "题目", "A", "", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("选项B" in e.field for e in result.errors)

    def test_all_four_options_passes(self):
        """四个选项全填应通过。"""
        content = _make_workbook(
            [["多选", "题目", "选A", "选B", "选C", "选D", "ABCD", 4]]
        )
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1

    def test_option_c_d_optional(self):
        """选项 C、D 留空不报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", None, None, "A", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1


# ===========================================================================
# 4. 答案验证
# ===========================================================================


class TestAnswerValidation:
    """测试答案格式验证。"""

    def test_single_choice_valid_letters(self):
        """单选题 A-D 各字母均应通过。"""
        for letter in ["A", "B", "C", "D"]:
            content = _make_workbook([["单选", "题目", "X", "Y", "Z", "W", letter, 1]])
            db = FakeDB()
            result = QuestionService.import_from_excel(db, content, mode=ImportMode.OVERWRITE)
            assert result.success_count == 1, f"Failed for letter {letter}"

    def test_single_choice_multiple_letters_fails(self):
        """单选题答案含多个字母应报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "AB", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("单选题" in e.message for e in result.errors)

    def test_multiple_choice_valid_combos(self):
        """多选题各合法组合均应通过。"""
        combos = ["AB", "AC", "AD", "BC", "BD", "CD", "ABC", "ABD", "ACD", "BCD", "ABCD"]
        for combo in combos:
            content = _make_workbook(
                [["多选", "题目", "A", "B", "C", "D", combo, 1]]
            )
            db = FakeDB()
            result = QuestionService.import_from_excel(db, content, mode=ImportMode.OVERWRITE)
            assert result.success_count == 1, f"Failed for combo {combo}"

    def test_multiple_choice_single_letter_fails(self):
        """多选题只有 1 个字母应报错。"""
        content = _make_workbook([["多选", "题目", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("多选题" in e.message for e in result.errors)

    def test_duplicate_letters_fails(self):
        """答案含重复字母应报错。"""
        content = _make_workbook([["多选", "题目", "A", "B", "", "", "AAB", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1

    def test_invalid_letter_e_fails(self):
        """答案含 E 应报错（超出 A-D 范围）。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "E", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("答案" in e.field for e in result.errors)

    def test_lowercase_auto_uppercase(self):
        """小写字母应被自动转为大写。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "a", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].answer == "A"

    def test_empty_answer_fails(self):
        """空答案应报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("正确答案" in e.field for e in result.errors)

    def test_answer_normalized_sorted(self):
        """答案应被去重后按字母排序。"""
        content = _make_workbook([["多选", "题目", "A", "B", "C", "", "CBA", 1]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].answer == "ABC"


# ===========================================================================
# 5. 分值验证
# ===========================================================================


class TestScoreValidation:
    """测试分值字段验证。"""

    def test_empty_score_defaults_to_one(self):
        """空分值应默认为 1。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", None]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].score == 1.0

    def test_custom_score(self):
        """自定义分值应被正确读取。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", 5]])
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.success_count == 1
        assert db.added[0].score == 5.0

    def test_zero_score_fails(self):
        """分值为 0 应报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", 0]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert any("分值" in e.field for e in result.errors)

    def test_negative_score_fails(self):
        """负分值应报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", -1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1

    def test_non_numeric_score_fails(self):
        """非数字分值应报错。"""
        content = _make_workbook([["单选", "题目", "A", "B", "", "", "A", "abc"]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1


# ===========================================================================
# 6. 导入模式
# ===========================================================================


class TestImportMode:
    """测试增量导入和覆盖导入。"""

    def test_incremental_skips_duplicates(self):
        """增量模式应跳过已存在的题目。"""
        rows = [
            ["单选", "相同题目", "A", "B", "", "", "A", 1],
            ["单选", "相同题目", "A", "B", "", "", "A", 1],
            ["单选", "不同题目", "A", "B", "", "", "B", 1],
        ]
        content = _make_workbook(rows)
        db = FakeDB(existing_questions=["mock"])  # 模拟已有数据
        result = QuestionService.import_from_excel(db, content, mode=ImportMode.INCREMENTAL)
        assert result.skipped_count == 2
        assert result.success_count == 1

    def test_overwrite_clears_all(self):
        """覆盖模式应清空后重新导入。"""
        rows = [
            ["单选", "新题目1", "A", "B", "", "", "A", 1],
            ["单选", "新题目2", "A", "B", "", "", "B", 1],
        ]
        content = _make_workbook(rows)
        db = FakeDB(existing_questions=["old1", "old2"])
        result = QuestionService.import_from_excel(db, content, mode=ImportMode.OVERWRITE)
        assert result.success_count == 2
        assert result.skipped_count == 0


# ===========================================================================
# 7. 批量导入（混合正确/错误行）
# ===========================================================================


class TestBatchImport:
    """测试多行批量导入场景。"""

    def test_mixed_valid_and_invalid_rows(self):
        """混合正确和错误行应分别计数。"""
        rows = [
            ["单选", "正确的题目", "A", "B", "", "", "A", 1],        # OK
            ["", "缺类型", "A", "B", "", "", "A", 1],                # FAIL: 空类型
            ["多选", "正确的多选", "A", "B", "C", "", "ABC", 3],     # OK
            ["单选", "错误答案", "A", "B", "", "", "AB", 1],         # FAIL: 单选多答案
        ]
        content = _make_workbook(rows)
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.total_rows == 4
        assert result.success_count == 2
        assert result.fail_count == 2

    def test_blank_rows_skipped(self):
        """完全空行不计入 total_rows。"""
        rows = [
            ["单选", "题目1", "A", "B", "", "", "A", 1],
            [None, None, None, None, None, None, None, None],  # 空行
            ["单选", "题目2", "A", "B", "", "", "B", 1],
        ]
        content = _make_workbook(rows)
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert result.total_rows == 2
        assert result.success_count == 2

    def test_multiple_errors_per_row(self):
        """一行多个错误应全部报告。"""
        rows = [
            ["", "", "", "", "", "", "", "abc"],  # 类型空、内容空、选项空、答案空、分值非数字
        ]
        content = _make_workbook(rows)
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert result.fail_count == 1
        assert len(result.errors) >= 3  # 至少 3 个字段错误

    def test_imported_ids_returned(self):
        """成功导入的题目应返回 ID 列表。"""
        rows = [
            ["单选", "题目1", "A", "B", "", "", "A", 1],
            ["单选", "题目2", "A", "B", "", "", "B", 2],
        ]
        content = _make_workbook(rows)
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        assert len(result.imported_ids) == 2
        assert result.imported_ids == [1, 2]


# ===========================================================================
# 8. 错误报告结构
# ===========================================================================


class TestErrorStructure:
    """测试错误报告的数据结构。"""

    def test_error_contains_row_number(self):
        """错误信息应包含行号。"""
        content = _make_workbook([["", "题目", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert all(e.row_number > 0 for e in result.errors)

    def test_error_contains_field_name(self):
        """错误信息应包含字段名。"""
        content = _make_workbook([["", "题目", "A", "B", "", "", "A", 1]])
        result = QuestionService.import_from_excel(FakeDB(), content)
        assert all(e.field != "" for e in result.errors)

    def test_error_to_dict(self):
        """RowError.to_dict() 应返回正确结构。"""
        err = RowError(row_number=5, field="答案", message="格式错误", value="XY")
        d = err.to_dict()
        assert d["row_number"] == 5
        assert d["field"] == "答案"
        assert d["message"] == "格式错误"
        assert d["value"] == "XY"

    def test_import_result_to_dict(self):
        """ImportResult.to_dict() 应返回完整结构。"""
        rows = [
            ["单选", "题目", "A", "B", "", "", "A", 1],
        ]
        content = _make_workbook(rows)
        db = FakeDB()
        result = QuestionService.import_from_excel(db, content)
        d = result.to_dict()
        assert "total_rows" in d
        assert "success_count" in d
        assert "fail_count" in d
        assert "skipped_count" in d
        assert "errors" in d
        assert "imported_ids" in d
