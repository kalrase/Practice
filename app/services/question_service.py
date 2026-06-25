"""QuestionService - 题目管理服务

提供题目 CRUD、Excel 批量导入（含增量/覆盖模式）、结构化错误报告等功能。

功能清单：
1. 读取 .xlsx 文件并校验列结构是否符合模板
2. 解析题目数据并逐字段验证
3. 支持 incremental（增量）和 overwrite（覆盖）两种导入模式
4. 返回带行号、字段名、错误描述的结构化错误报告
5. 批量写入数据库
"""

import io
import re
from enum import Enum
from typing import BinaryIO, Dict, List, Optional, Tuple

import openpyxl
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Question

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

# Excel 模板表头（按列顺序）
EXPECTED_HEADERS = [
    "题目类型",
    "题目内容",
    "选项A",
    "选项B",
    "选项C",
    "选项D",
    "正确答案",
    "分值",
]

# 列索引 (0-based)
COL_QUESTION_TYPE = 0
COL_CONTENT = 1
COL_OPTION_A = 2
COL_OPTION_B = 3
COL_OPTION_C = 4
COL_OPTION_D = 5
COL_ANSWER = 6
COL_SCORE = 7

# 题目类型映射
_TYPE_MAP = {
    "单选": "single",
    "多选": "multiple",
    "single": "single",
    "multiple": "multiple",
}

# 答案合法字母 (A-D)
_VALID_ANSWER_LETTERS = set("ABCD")

# 答案格式正则
ANSWER_PATTERN = re.compile(r"^[A-Da-d]{1,4}$")


# ---------------------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------------------


class ImportMode(str, Enum):
    """导入模式。"""
    INCREMENTAL = "incremental"  # 增量导入：跳过已存在的题目
    OVERWRITE = "overwrite"      # 覆盖导入：清空后重新导入


class RowError:
    """行级错误信息。"""

    def __init__(self, row_number: int, field: str, message: str, value: str = ""):
        self.row_number = row_number
        self.field = field
        self.message = message
        self.value = value

    def to_dict(self) -> dict:
        return {
            "row_number": self.row_number,
            "field": self.field,
            "message": self.message,
            "value": self.value,
        }


class ImportResult:
    """导入结果。"""

    def __init__(self):
        self.total_rows: int = 0
        self.success_count: int = 0
        self.fail_count: int = 0
        self.skipped_count: int = 0
        self.errors: List[RowError] = []
        self.imported_ids: List[int] = []

    def to_dict(self) -> dict:
        return {
            "total_rows": self.total_rows,
            "success_count": self.success_count,
            "fail_count": self.fail_count,
            "skipped_count": self.skipped_count,
            "errors": [e.to_dict() for e in self.errors],
            "imported_ids": self.imported_ids,
        }


# ---------------------------------------------------------------------------
# 核心服务
# ---------------------------------------------------------------------------


class QuestionService:
    """题目管理服务"""

    # ==================================================================
    # Excel 导入 - 公开入口
    # ==================================================================

    @staticmethod
    def import_from_excel(
        db: Session,
        file_content: bytes,
        *,
        mode: ImportMode = ImportMode.INCREMENTAL,
        sheet_name: Optional[str] = None,
    ) -> ImportResult:
        """
        从 Excel 文件导入题目（完整流程：校验表头 -> 逐行解析 -> 写入数据库）。

        Args:
            db: 数据库会话
            file_content: Excel 文件的二进制内容
            mode: 导入模式 - incremental(增量) / overwrite(覆盖)
            sheet_name: 工作表名称，默认读取第一个

        Returns:
            ImportResult 包含成功/失败数量和详细错误信息
        """
        result = ImportResult()

        # 1. 打开工作簿
        try:
            wb = openpyxl.load_workbook(io.BytesIO(file_content), read_only=True, data_only=True)
        except Exception as e:
            result.errors.append(RowError(0, "file", f"文件解析失败: {e}"))
            result.fail_count = 1
            return result

        ws = wb[sheet_name] if sheet_name else wb.active
        if ws is None:
            result.errors.append(RowError(0, "file", "Excel 文件中没有找到工作表"))
            result.fail_count = 1
            wb.close()
            return result

        # 2. 校验表头
        header_errors = QuestionService._validate_headers(ws)
        if header_errors:
            result.errors = header_errors
            result.fail_count = len(header_errors)
            wb.close()
            return result

        # 3. 覆盖模式：清空现有数据
        if mode == ImportMode.OVERWRITE:
            QuestionService._clear_all_questions(db)

        # 4. 逐行解析并导入
        result = QuestionService._process_rows(db, ws, mode)
        wb.close()
        return result

    # ==================================================================
    # 表头校验
    # ==================================================================

    @staticmethod
    def _validate_headers(ws) -> List[RowError]:
        """校验第一行表头是否符合模板格式。"""
        errors: List[RowError] = []
        header_row = list(ws.iter_rows(min_row=1, max_row=1, values_only=True))

        if not header_row:
            return [RowError(1, "header", "Excel 文件为空")]

        headers = [
            str(cell).strip() if cell is not None else ""
            for cell in header_row[0]
        ]

        # 检查列数
        if len(headers) < len(EXPECTED_HEADERS):
            errors.append(
                RowError(
                    1, "header",
                    f"列数不足: 需要至少 {len(EXPECTED_HEADERS)} 列，实际 {len(headers)} 列",
                )
            )
            return errors

        # 逐列比对
        for idx, expected in enumerate(EXPECTED_HEADERS):
            actual = headers[idx] if idx < len(headers) else ""
            if actual != expected:
                errors.append(
                    RowError(
                        1, f"column_{idx + 1}",
                        f"表头不匹配: 期望 '{expected}'，实际 '{actual}'",
                        value=actual,
                    )
                )

        return errors

    # ==================================================================
    # 逐行处理
    # ==================================================================

    @staticmethod
    def _process_rows(db: Session, ws, mode: ImportMode) -> ImportResult:
        """逐行读取、验证并导入数据。"""
        result = ImportResult()

        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            # 跳过完全空行
            if not row or all(cell is None or str(cell).strip() == "" for cell in row):
                continue

            result.total_rows += 1

            # 解析单行
            row_errors, question_data = QuestionService._parse_row(row_idx, row)
            if row_errors:
                result.errors.extend(row_errors)
                result.fail_count += 1
                continue

            # 增量模式：检查是否已存在
            if mode == ImportMode.INCREMENTAL:
                existing = QuestionService._find_existing(
                    db, question_data["content"], question_data["type"]
                )
                if existing:
                    result.skipped_count += 1
                    continue

            # 写入数据库
            try:
                question = Question(**question_data)
                db.add(question)
                db.flush()
                result.imported_ids.append(question.id)
                result.success_count += 1
            except Exception as exc:
                result.errors.append(
                    RowError(row_idx, "database", f"数据库写入失败: {exc}")
                )
                result.fail_count += 1

        # 批量提交
        if result.imported_ids:
            db.commit()

        return result

    # ==================================================================
    # 单行解析与验证
    # ==================================================================

    @staticmethod
    def _parse_row(row_number: int, row: tuple) -> Tuple[List[RowError], Optional[dict]]:
        """
        解析并验证单行数据。

        Returns:
            (errors, data) - errors 为空时表示成功
        """
        errors: List[RowError] = []
        cells = list(row)

        # 补齐不足的列
        while len(cells) < len(EXPECTED_HEADERS):
            cells.append(None)

        # 1. 题目类型
        question_type, err = QuestionService._validate_question_type(row_number, cells[COL_QUESTION_TYPE])
        if err:
            errors.append(err)

        # 2. 题目内容
        content, err = QuestionService._validate_content(row_number, cells[COL_CONTENT])
        if err:
            errors.append(err)

        # 3. 选项
        option_a, err = QuestionService._validate_option(row_number, "选项A", cells[COL_OPTION_A], required=True)
        if err:
            errors.append(err)
        option_b, err = QuestionService._validate_option(row_number, "选项B", cells[COL_OPTION_B], required=True)
        if err:
            errors.append(err)
        option_c, err = QuestionService._validate_option(row_number, "选项C", cells[COL_OPTION_C], required=False)
        if err:
            errors.append(err)
        option_d, err = QuestionService._validate_option(row_number, "选项D", cells[COL_OPTION_D], required=False)
        if err:
            errors.append(err)

        # 4. 答案
        answer, err = QuestionService._validate_answer(row_number, cells[COL_ANSWER], question_type)
        if err:
            errors.append(err)

        # 5. 分值
        score, err = QuestionService._validate_score(row_number, cells[COL_SCORE])
        if err:
            errors.append(err)

        if errors:
            return errors, None

        return [], {
            "type": question_type,
            "content": content,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "answer": answer,
            "score": score,
        }

    # ==================================================================
    # 字段级验证器
    # ==================================================================

    @staticmethod
    def _validate_question_type(row: int, raw) -> Tuple[Optional[str], Optional[RowError]]:
        """验证题目类型。"""
        if raw is None or str(raw).strip() == "":
            return None, RowError(
                row, "题目类型",
                "题目类型不能为空，必须填写 '单选' 或 '多选'",
                value=str(raw) if raw else "",
            )
        key = str(raw).strip()
        q_type = _TYPE_MAP.get(key)
        if q_type is None:
            return None, RowError(
                row, "题目类型",
                f"题目类型无效: '{key}'，只能填写 '单选' 或 '多选'",
                value=key,
            )
        return q_type, None

    @staticmethod
    def _validate_content(row: int, raw) -> Tuple[Optional[str], Optional[RowError]]:
        """验证题目内容。"""
        if raw is None or str(raw).strip() == "":
            return None, RowError(
                row, "题目内容", "题目内容不能为空",
                value=str(raw) if raw else "",
            )
        return str(raw).strip(), None

    @staticmethod
    def _validate_option(
        row: int, field_name: str, raw, *, required: bool
    ) -> Tuple[Optional[str], Optional[RowError]]:
        """验证选项字段。"""
        if raw is None or str(raw).strip() == "":
            if required:
                return None, RowError(row, field_name, f"{field_name} 不能为空", value="")
            return None, None
        return str(raw).strip(), None

    @staticmethod
    def _validate_answer(
        row: int, raw, question_type: Optional[str]
    ) -> Tuple[Optional[str], Optional[RowError]]:
        """
        验证答案格式。

        规则：
        - 不能为空
        - 只能包含 A-D 的字母
        - 不能有重复字母
        - 单选题：恰好 1 个字母
        - 多选题：至少 2 个字母
        - 自动转大写并排序
        """
        if raw is None or str(raw).strip() == "":
            return None, RowError(row, "正确答案", "正确答案不能为空", value="")

        answer = str(raw).strip().upper()

        # 基础格式校验
        if not ANSWER_PATTERN.match(answer):
            return None, RowError(
                row, "正确答案",
                f"答案格式错误: '{answer}'，只能包含字母 A-D",
                value=answer,
            )

        # 去重并排序
        unique_chars = sorted(set(answer))
        normalized = "".join(unique_chars)

        # 检查重复字母
        if len(answer) != len(normalized):
            return None, RowError(
                row, "正确答案",
                f"答案中有重复字母: '{answer}'",
                value=answer,
            )

        # 单选题校验
        if question_type == "single" and len(normalized) != 1:
            return None, RowError(
                row, "正确答案",
                f"单选题答案只能有一个字母，当前为: '{answer}'",
                value=answer,
            )

        # 多选题校验
        if question_type == "multiple" and len(normalized) < 2:
            return None, RowError(
                row, "正确答案",
                f"多选题答案至少需要两个字母，当前为: '{answer}'",
                value=answer,
            )

        return normalized, None

    @staticmethod
    def _validate_score(row: int, raw) -> Tuple[float, Optional[RowError]]:
        """
        验证分值。

        规则：
        - 空值默认 1 分
        - 必须是数字
        - 必须大于 0
        """
        if raw is None or str(raw).strip() == "":
            return 1.0, None

        try:
            score = float(str(raw).strip())
        except (ValueError, TypeError):
            return 0, RowError(
                row, "分值",
                f"分值必须是数字，当前为: '{raw}'",
                value=str(raw),
            )

        if score <= 0:
            return 0, RowError(
                row, "分值",
                f"分值必须大于 0，当前为: {score}",
                value=str(raw),
            )

        return score, None

    # ==================================================================
    # 数据库辅助
    # ==================================================================

    @staticmethod
    def _find_existing(db: Session, content: str, q_type: str) -> Optional[Question]:
        """按题目内容 + 类型查找已存在的题目（增量导入去重）。"""
        return (
            db.query(Question)
            .filter(Question.content == content, Question.type == q_type)
            .first()
        )

    @staticmethod
    def _clear_all_questions(db: Session) -> None:
        """覆盖模式：删除所有题目记录。"""
        db.query(Question).delete()
        db.flush()

    # ==================================================================
    # 兼容旧接口 - 保留原有方法签名
    # ==================================================================

    @staticmethod
    def validate_question(
        q_type: str, content: str, answer: str,
        option_a: Optional[str], option_b: Optional[str],
    ) -> List[str]:
        """验证单道题目的格式是否合法（兼容旧接口）。"""
        errors: List[str] = []

        if q_type not in ("single", "multiple"):
            errors.append(f"无效的题目类型: {q_type}，仅支持 single / multiple")

        if not content or not content.strip():
            errors.append("题目内容不能为空")

        if not option_a or not option_a.strip():
            errors.append("选项A不能为空")
        if not option_b or not option_b.strip():
            errors.append("选项B不能为空")

        if not answer or not answer.strip():
            errors.append("正确答案不能为空")
        else:
            answer_upper = answer.strip().upper()
            if not all(c in _VALID_ANSWER_LETTERS for c in answer_upper):
                errors.append(f"答案包含非法字符: {answer}，仅支持 A-D")
            if q_type == "single" and len(answer_upper) != 1:
                errors.append(f"单选题答案只能有一个字母，当前: {answer}")
            if q_type == "multiple" and len(answer_upper) < 2:
                errors.append(f"多选题答案至少需要两个字母，当前: {answer}")
            if list(answer_upper) != sorted(answer_upper):
                errors.append(f"答案字母应按升序排列，当前: {answer}")

        return errors

    @staticmethod
    def parse_excel(file_content: bytes) -> Tuple[List[dict], List[str]]:
        """解析 Excel 文件，提取题目数据（兼容旧接口）。"""
        questions_data: List[dict] = []
        errors: List[str] = []

        try:
            wb = openpyxl.load_workbook(io.BytesIO(file_content), read_only=True)
            ws = wb.active
        except Exception as e:
            errors.append(f"文件解析失败: {e}")
            return questions_data, errors

        rows = list(ws.iter_rows(min_row=2, values_only=True))
        if not rows:
            errors.append("文件内容为空")
            return questions_data, errors

        for row_idx, row in enumerate(rows, start=2):
            if not row or all(cell is None or str(cell).strip() == "" for cell in row):
                continue

            raw_type = str(row[0]).strip() if row[0] else ""
            content = str(row[1]).strip() if row[1] else ""
            option_a = str(row[2]).strip() if row[2] else None
            option_b = str(row[3]).strip() if row[3] else None
            option_c = str(row[4]).strip() if len(row) > 4 and row[4] else None
            option_d = str(row[5]).strip() if len(row) > 5 and row[5] else None
            raw_answer = str(row[6]).strip().upper() if row[6] else ""
            raw_score = row[7] if len(row) > 7 else None

            q_type = _TYPE_MAP.get(raw_type.lower(), raw_type.lower())
            if q_type not in ("single", "multiple"):
                errors.append(f"第{row_idx}行: 无效的题目类型 '{raw_type}'，仅支持 单选/多选")
                continue

            try:
                score = float(raw_score) if raw_score is not None else 1.0
                if score < 0:
                    errors.append(f"第{row_idx}行: 分值不能为负数")
                    continue
            except (ValueError, TypeError):
                score = 1.0

            validation_errors = QuestionService.validate_question(q_type, content, raw_answer, option_a, option_b)
            if validation_errors:
                for err in validation_errors:
                    errors.append(f"第{row_idx}行: {err}")
                continue

            questions_data.append({
                "type": q_type,
                "content": content,
                "option_a": option_a,
                "option_b": option_b,
                "option_c": option_c,
                "option_d": option_d,
                "answer": raw_answer,
                "score": score,
            })

        wb.close()
        return questions_data, errors

    @staticmethod
    def batch_import(db: Session, questions_data: List[dict]) -> int:
        """将解析后的题目数据批量写入数据库（兼容旧接口）。"""
        imported = 0
        for q_data in questions_data:
            question = Question(
                type=q_data["type"],
                content=q_data["content"],
                option_a=q_data.get("option_a"),
                option_b=q_data.get("option_b"),
                option_c=q_data.get("option_c"),
                option_d=q_data.get("option_d"),
                answer=q_data["answer"],
                score=q_data.get("score", 1.0),
            )
            db.add(question)
            imported += 1
        db.commit()
        return imported

    # ==================================================================
    # CRUD 操作
    # ==================================================================

    @staticmethod
    def create_question(
        db: Session, q_type: str, content: str, answer: str, score: float = 0,
        option_a: Optional[str] = None, option_b: Optional[str] = None,
        option_c: Optional[str] = None, option_d: Optional[str] = None,
    ) -> Question:
        """创建单道题目。"""
        validation_errors = QuestionService.validate_question(q_type, content, answer, option_a, option_b)
        if validation_errors:
            raise ValueError("; ".join(validation_errors))

        question = Question(
            type=q_type,
            content=content,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            answer=answer.strip().upper(),
            score=score,
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        return question

    @staticmethod
    def get_question_by_id(db: Session, question_id: int) -> Optional[Question]:
        """通过 ID 获取题目。"""
        return db.query(Question).filter(Question.id == question_id).first()

    @staticmethod
    def list_questions(
        db: Session, page: int = 1, page_size: int = 20,
        q_type: Optional[str] = None, keyword: Optional[str] = None,
    ) -> Tuple[int, List[Question]]:
        """分页查询题目列表。"""
        query = db.query(Question)
        if q_type:
            query = query.filter(Question.type == q_type)
        if keyword:
            query = query.filter(Question.content.contains(keyword))

        total = query.count()
        items = (
            query.order_by(Question.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return total, items

    @staticmethod
    def update_question(db: Session, question_id: int, **kwargs) -> Question:
        """更新题目字段。"""
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            raise ValueError("题目不存在")

        for field, value in kwargs.items():
            if value is not None and hasattr(question, field):
                if field == "answer" and value:
                    value = value.strip().upper()
                setattr(question, field, value)

        validation_errors = QuestionService.validate_question(
            question.type, question.content, question.answer,
            question.option_a, question.option_b,
        )
        if validation_errors:
            db.rollback()
            raise ValueError("; ".join(validation_errors))

        db.commit()
        db.refresh(question)
        return question

    @staticmethod
    def delete_question(db: Session, question_id: int) -> bool:
        """删除题目。"""
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            raise ValueError("题目不存在")
        db.delete(question)
        db.commit()
        return True

    @staticmethod
    def get_questions_by_ids(db: Session, question_ids: List[int]) -> List[Question]:
        """批量获取题目。"""
        return db.query(Question).filter(Question.id.in_(question_ids)).all()
