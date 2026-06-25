"""
题目导入 API 端点

POST /api/questions/import  -- 上传 Excel 文件导入题目
POST /api/questions/import-data -- 导入解析后的题目数据
GET  /api/questions/template -- 下载 Excel 模板
"""

from __future__ import annotations

import io
from typing import Literal, List, Optional

import openpyxl
from fastapi import APIRouter, Depends, File, UploadFile, Query, HTTPException, Body
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.question import Question, QuestionType
from src.schemas.question import ImportResult

router = APIRouter(prefix="/api/questions", tags=["questions"])

# 允许的 MIME 类型
ALLOWED_CONTENT_TYPES = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
    "application/octet-stream",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class QuestionItem(BaseModel):
    type: str  # single 或 multiple
    content: str
    option_a: str
    option_b: str
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: str
    score: int = 1


class ImportDataRequest(BaseModel):
    questions: List[QuestionItem]


def validate_answer(answer: str, question_type: str) -> str:
    """验证答案格式。"""
    answer = answer.strip().upper()
    import re
    if not re.match(r'^[A-D]{1,4}$', answer):
        raise ValueError('答案只能包含 A-D 的字母组合')
    if len(answer) != len(set(answer)):
        raise ValueError('答案中不能有重复字母')
    return answer


@router.post("/import-data", response_model=ImportResult, summary="导入解析后的题目数据")
def import_questions_data(
    request: ImportDataRequest,
    db: Session = Depends(get_db),
):
    """
    导入解析后的题目数据（JSON格式）。
    """
    success_count = 0
    fail_count = 0
    errors = []
    imported_ids = []

    for i, item in enumerate(request.questions, 1):
        try:
            # 验证题目类型
            if item.type not in ['single', 'multiple']:
                errors.append({"row_number": i, "field": "type", "message": "题目类型必须是 single 或 multiple", "value": item.type})
                fail_count += 1
                continue

            # 验证答案
            try:
                validated_answer = validate_answer(item.answer, item.type)
            except ValueError as e:
                errors.append({"row_number": i, "field": "answer", "message": str(e), "value": item.answer})
                fail_count += 1
                continue

            # 创建题目
            question = Question(
                question_type=QuestionType(item.type),
                content=item.content,
                option_a=item.option_a,
                option_b=item.option_b,
                option_c=item.option_c,
                option_d=item.option_d,
                answer=validated_answer,
                score=item.score or 1
            )
            db.add(question)
            db.flush()
            imported_ids.append(question.id)
            success_count += 1

        except Exception as e:
            errors.append({"row_number": i, "field": "general", "message": str(e), "value": ""})
            fail_count += 1

    db.commit()

    return ImportResult(
        total_rows=len(request.questions),
        success_count=success_count,
        fail_count=fail_count,
        errors=errors,
        imported_ids=imported_ids
    )


@router.post("/import", response_model=ImportResult, summary="从 Excel 导入题目")
async def import_questions(
    file: UploadFile = File(..., description="Excel 文件 (.xlsx)"),
    mode: Literal["incremental", "overwrite"] = Query(
        "incremental",
        description="导入模式: incremental=增量导入, overwrite=覆盖导入",
    ),
    db: Session = Depends(get_db),
):
    """
    上传 .xlsx 文件，解析并批量导入题目到数据库。
    """
    # 1. 校验文件类型
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file.content_type}，请上传 .xlsx 文件",
        )

    # 2. 校验文件名
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=400,
            detail="文件名必须以 .xlsx 结尾",
        )

    # 3. 读取文件内容
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="上传的文件为空")

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制: {len(content) / 1024 / 1024:.1f}MB，最大允许 10MB",
        )

    # 4. 解析 Excel 文件
    try:
        wb = openpyxl.load_workbook(io.BytesIO(content))
        ws = wb.active

        questions = []
        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
            if not row or not row[0]:
                continue

            questions.append(QuestionItem(
                type=str(row[0]).strip(),
                content=str(row[1]).strip() if row[1] else '',
                option_a=str(row[2]).strip() if row[2] else '',
                option_b=str(row[3]).strip() if row[3] else '',
                option_c=str(row[4]).strip() if row[4] else None,
                option_d=str(row[5]).strip() if row[5] else None,
                answer=str(row[6]).strip() if row[6] else '',
                score=int(row[7]) if row[7] else 1
            ))

        # 调用导入函数
        request = ImportDataRequest(questions=questions)
        return import_questions_data(request, db)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"导入过程中发生错误: {str(exc)}",
        )


@router.get("/template", summary="下载 Excel 导入模板")
async def download_template():
    """
    下载标准的 Excel 题目导入模板。
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "题库"

    # 表头
    headers = ["题目类型", "题目内容", "选项A", "选项B", "选项C", "选项D", "正确答案", "分值"]
    ws.append(headers)

    # 表头样式
    from openpyxl.styles import Font, PatternFill, Alignment

    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font_white = Font(bold=True, size=11, color="FFFFFF")
    for col_idx, _ in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font_white
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # 示例数据
    ws.append(["单选", "以下哪个是中国的首都？", "北京", "上海", "广州", "深圳", "A", 1])
    ws.append(["单选", "HTML中用于定义超链接的标签是？", "<link>", "<a>", "<href>", "<url>", "B", 2])
    ws.append(["多选", "以下哪些是JavaScript的数据类型？", "String", "Number", "Array", "Boolean", "ABD", 3])

    # 列宽
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 20
    ws.column_dimensions["F"].width = 20
    ws.column_dimensions["G"].width = 12
    ws.column_dimensions["H"].width = 10

    # 输出到内存
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=question_template.xlsx"
        },
    )
