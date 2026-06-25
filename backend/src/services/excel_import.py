"""
Excel 题目导入服务

功能：
1. 读取 .xlsx 文件并校验列结构
2. 解析并验证每行题目数据
3. 支持增量导入和覆盖导入
4. 返回详细的错误报告
"""

from __future__ import annotations

import io
import re
from enum import Enum
from typing import BinaryIO

import openpyxl
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.question import Question, QuestionType
from src.schemas.question import ImportResult, RowError


# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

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

# 列索引映射 (0-based)
COL_QUESTION_TYPE = 0
COL_CONTENT = 1
COL_OPTION_A = 2
COL_OPTION_B = 3
COL_OPTION_C = 4
COL_OPTION_D = 5
COL_ANSWER = 6
COL_SCORE = 7

VALID_ANSWER_PATTERN = re.compile(r"^[A-Da-d]{1,4}$")

TYPE_MAP = {
    "单选": QuestionType.SINGLE,
    "多选": QuestionType.MULTIPLE,
    "single": QuestionType.SINGLE,
    "multiple": QuestionType.MULTIPLE,
}


class ImportMode(str, Enum):
    """导入模式。"""

    INCREMENTAL = "incremental"  # 增量导入 -- 跳过已存在的题目
    OVERWRITE = "overwrite"  # 覆盖导入 -- 清空后重新导入


# ---------------------------------------------------------------------------
# 核心服务
# ---------------------------------------------------------------------------


class ExcelImportService:
    """Excel 题目导入服务。"""

    def __init__(self, db: Session):
        self.db = db

    # ---- public entry point ------------------------------------------------

    def import_from_file(
        self,
        file: BinaryIO,
        *,
        mode: ImportMode = ImportMode.INCREMENTAL,
        sheet_name: str | None = None,
    ) -> ImportResult:
        """
        从上传的文件对象中读取 Excel 并导入题目。

        Parameters
        ----------
        file : BinaryIO
            上传的文件对象 (支持 bytes / SpooledTemporaryFile 等)
        mode : ImportMode
            incremental = 增量导入，跳过已存在的题目
            overwrite   = 覆盖导入，先清空题库再导入
        sheet_name : str | None
            工作表名称，默认读取第一个工作表

        Returns
        -------
        ImportResult
            包含成功/失败数量和详细错误信息
        """
        wb = openpyxl.load_workbook(file, read_only=True, data_only=True)
        ws = wb[sheet_name] if sheet_name else wb.active

        if ws is None:
            return ImportResult(
                total_rows=0,
                success_count=0,
                fail_count=1,
                errors=[
                    RowError(
                        row_number=0,
                        field="file",
                        message="Excel 文件中没有找到工作表",
                    )
                ],
            )

        # 1. 校验表头
        header_errors = self._validate_headers(ws)
        if header_errors:
            return ImportResult(
                total_rows=0,
                success_count=0,
                fail_count=len(header_errors),
                errors=header_errors,
            )

        # 2. 覆盖模式 -- 清空现有数据
        if mode == ImportMode.OVERWRITE:
            self._clear_all_questions()

        # 3. 逐行解析并导入
        return self._process_rows(ws, mode)

    # ---- header validation -------------------------------------------------

    def _validate_headers(self, ws) -> list[RowError]:
        """校验第一行表头是否符合模板。"""
        errors: list[RowError] = []
        header_row = list(ws.iter_rows(min_row=1, max_row=1, values_only=True))

        if not header_row:
            return [
                RowError(row_number=1, field="header", message="Excel 文件为空")
            ]

        headers = [str(cell).strip() if cell is not None else "" for cell in header_row[0]]

        # 检查列数
        if len(headers) < len(EXPECTED_HEADERS):
            errors.append(
                RowError(
                    row_number=1,
                    field="header",
                    message=f"列数不足: 需要至少 {len(EXPECTED_HEADERS)} 列，"
                    f"实际 {len(headers)} 列",
                )
            )
            return errors

        # 逐列比对
        for idx, expected in enumerate(EXPECTED_HEADERS):
            actual = headers[idx] if idx < len(headers) else ""
            if actual != expected:
                errors.append(
                    RowError(
                        row_number=1,
                        field=f"column_{idx + 1}",
                        message=f"表头不匹配: 期望 '{expected}'，实际 '{actual}'",
                        value=actual,
                    )
                )

        return errors

    # ---- row processing ----------------------------------------------------

    def _process_rows(self, ws, mode: ImportMode) -> ImportResult:
        """逐行读取并处理数据。"""
        errors: list[RowError] = []
        imported_ids: list[int] = []
        skipped = 0
        total = 0

        for row_idx, row in enumerate(
            ws.iter_rows(min_row=2, values_only=True), start=2
        ):
            # 跳过完全空行
            if all(cell is None or str(cell).strip() == "" for cell in row):
                continue

            total += 1

            # 解析单行
            row_errors, question_data = self._parse_row(row_idx, row)
            if row_errors:
                errors.extend(row_errors)
                continue

            # 增量模式下检查是否已存在
            if mode == ImportMode.INCREMENTAL:
                existing = self._find_existing(
                    question_data["content"], question_data["question_type"]
                )
                if existing:
                    skipped += 1
                    continue

            # 写入数据库
            try:
                q = Question(**question_data)
                self.db.add(q)
                self.db.flush()
                imported_ids.append(q.id)
            except Exception as exc:
                errors.append(
                    RowError(
                        row_number=row_idx,
                        field="database",
                        message=f"数据库写入失败: {exc}",
                    )
                )

        # 批量提交
        if imported_ids:
            self.db.commit()

        return ImportResult(
            total_rows=total,
            success_count=len(imported_ids),
            fail_count=len(
                {e.row_number for e in errors}
            ),  # 按行号去重计数
            skipped_count=skipped,
            errors=errors,
            imported_ids=imported_ids,
        )

    # ---- single row parsing ------------------------------------------------

    def _parse_row(
        self, row_number: int, row: tuple
    ) -> tuple[list[RowError], dict | None]:
        """
        解析并验证单行数据。

        Returns
        -------
        (errors, data)
            errors 为空时表示解析成功，data 包含构造 Question 所需字段。
        """
        errors: list[RowError] = []
        cells = list(row)

        # 补齐不足的列
        while len(cells) < len(EXPECTED_HEADERS):
            cells.append(None)

        # ---- 1. 题目类型 ----
        raw_type = cells[COL_QUESTION_TYPE]
        question_type, err = self._validate_question_type(row_number, raw_type)
        if err:
            errors.append(err)
        # ---- 2. 题目内容 ----
        raw_content = cells[COL_CONTENT]
        content, err = self._validate_content(row_number, raw_content)
        if err:
            errors.append(err)

        # ---- 3. 选项 ----
        option_a, err = self._validate_option(
            row_number, "选项A", cells[COL_OPTION_A], required=True
        )
        if err:
            errors.append(err)
        option_b, err = self._validate_option(
            row_number, "选项B", cells[COL_OPTION_B], required=True
        )
        if err:
            errors.append(err)
        option_c, err = self._validate_option(
            row_number, "选项C", cells[COL_OPTION_C], required=False
        )
        if err:
            errors.append(err)
        option_d, err = self._validate_option(
            row_number, "选项D", cells[COL_OPTION_D], required=False
        )
        if err:
            errors.append(err)

        # ---- 4. 答案 ----
        answer, err = self._validate_answer(
            row_number, cells[COL_ANSWER], question_type
        )
        if err:
            errors.append(err)

        # ---- 5. 分值 ----
        score, err = self._validate_score(row_number, cells[COL_SCORE])
        if err:
            errors.append(err)

        if errors:
            return errors, None

        return [], {
            "question_type": question_type,
            "content": content,
            "option_a": option_a,
            "option_b": option_b,
            "option_c": option_c,
            "option_d": option_d,
            "answer": answer,
            "score": score,
        }

    # ---- field validators --------------------------------------------------

    @staticmethod
    def _validate_question_type(
        row: int, raw
    ) -> tuple[QuestionType | None, RowError | None]:
        if raw is None or str(raw).strip() == "":
            return None, RowError(
                row_number=row,
                field="题目类型",
                message="题目类型不能为空，必须填写 '单选' 或 '多选'",
                value=str(raw) if raw else "",
            )
        key = str(raw).strip()
        qt = TYPE_MAP.get(key)
        if qt is None:
            return None, RowError(
                row_number=row,
                field="题目类型",
                message=f"题目类型无效: '{key}'，只能填写 '单选' 或 '多选'",
                value=key,
            )
        return qt, None

    @staticmethod
    def _validate_content(row: int, raw) -> tuple[str | None, RowError | None]:
        if raw is None or str(raw).strip() == "":
            return None, RowError(
                row_number=row,
                field="题目内容",
                message="题目内容不能为空",
                value=str(raw) if raw else "",
            )
        return str(raw).strip(), None

    @staticmethod
    def _validate_option(
        row: int, field_name: str, raw, *, required: bool
    ) -> tuple[str | None, RowError | None]:
        if raw is None or str(raw).strip() == "":
            if required:
                return None, RowError(
                    row_number=row,
                    field=field_name,
                    message=f"{field_name} 不能为空",
                    value="",
                )
            return None, None
        return str(raw).strip(), None

    @staticmethod
    def _validate_answer(
        row: int, raw, question_type: QuestionType | None
    ) -> tuple[str | None, RowError | None]:
        if raw is None or str(raw).strip() == "":
            return None, RowError(
                row_number=row,
                field="正确答案",
                message="正确答案不能为空",
                value="",
            )

        answer = str(raw).strip().upper()

        # 基础格式校验: 只能包含 A-D
        if not VALID_ANSWER_PATTERN.match(answer):
            return None, RowError(
                row_number=row,
                field="正确答案",
                message=f"答案格式错误: '{answer}'，只能包含字母 A-D",
                value=answer,
            )

        # 去重并排序
        unique_chars = sorted(set(answer))
        normalized = "".join(unique_chars)

        # 检查是否有重复
        if len(answer) != len(normalized):
            return None, RowError(
                row_number=row,
                field="正确答案",
                message=f"答案中有重复字母: '{answer}'",
                value=answer,
            )

        # 根据题目类型进一步校验
        if question_type == QuestionType.SINGLE and len(normalized) != 1:
            return None, RowError(
                row_number=row,
                field="正确答案",
                message=f"单选题答案只能有一个字母，当前为: '{answer}'",
                value=answer,
            )

        if question_type == QuestionType.MULTIPLE and len(normalized) < 2:
            return None, RowError(
                row_number=row,
                field="正确答案",
                message=f"多选题答案至少需要两个字母，当前为: '{answer}'",
                value=answer,
            )

        return normalized, None

    @staticmethod
    def _validate_score(row: int, raw) -> tuple[int | None, RowError | None]:
        if raw is None or str(raw).strip() == "":
            return 1, None  # 默认 1 分

        try:
            score = int(float(str(raw).strip()))
        except (ValueError, TypeError):
            return None, RowError(
                row_number=row,
                field="分值",
                message=f"分值必须是数字，当前为: '{raw}'",
                value=str(raw),
            )

        if score < 1:
            return None, RowError(
                row_number=row,
                field="分值",
                message=f"分值必须大于 0，当前为: {score}",
                value=str(raw),
            )

        return score, None

    # ---- database helpers --------------------------------------------------

    def _find_existing(
        self, content: str, question_type: QuestionType
    ) -> Question | None:
        """按题目内容 + 类型查找已存在的题目(增量导入去重)。"""
        stmt = select(Question).where(
            Question.content == content,
            Question.question_type == question_type,
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def _clear_all_questions(self) -> None:
        """覆盖模式：删除所有题目记录。"""
        self.db.query(Question).delete()
        self.db.flush()
