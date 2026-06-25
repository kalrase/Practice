"""题目管理 API

端点：
POST   /questions/import        从 Excel 导入题目（支持增量/覆盖模式）
GET    /questions/import/template  下载 Excel 导入模板
GET    /questions               题目列表（分页、筛选）
GET    /questions/{id}          单个题目详情
PUT    /questions/{id}          修改题目
DELETE /questions/{id}          删除题目
"""

import io
from typing import Literal, Optional

import openpyxl
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Question, User
from app.schemas import (
    MessageResponse,
    QuestionCreate,
    QuestionListResponse,
    QuestionResponse,
    QuestionUpdate,
)
from app.services.question_service import ImportMode, QuestionService
from app.utils.auth import get_current_user

router = APIRouter(prefix="/questions", tags=["题库管理"])

# 文件大小限制 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/import")
async def import_questions(
    file: UploadFile,
    mode: Literal["incremental", "overwrite"] = Query(
        "incremental",
        description="导入模式: incremental=增量导入(跳过重复), overwrite=覆盖导入(清空后导入)",
    ),
    sheet_name: Optional[str] = Query(
        None, description="工作表名称，默认读取第一个工作表"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    从 Excel 文件导入题目。

    **导入模式：**
    - `incremental`（默认）：跳过已存在的题目（按题目内容+类型去重）
    - `overwrite`：清空现有题库后重新导入

    **文件要求：**
    - 格式：.xlsx（Excel 2007+）
    - 大小限制：10MB
    - 第一行为表头，从第二行开始读取数据
    - 列顺序：题目类型 | 题目内容 | 选项A | 选项B | 选项C | 选项D | 正确答案 | 分值

    **返回：**
    - total_rows: 数据行总数
    - success_count: 成功导入数
    - fail_count: 失败数
    - skipped_count: 跳过数（增量模式下已存在的题目）
    - errors: 错误详情列表（含行号、字段、错误描述）
    - imported_ids: 成功导入的题目ID列表
    """
    # 校验文件扩展名
    if not file.filename or not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 .xlsx 文件",
        )

    # 读取文件
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="上传的文件为空")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制: {len(content) / 1024 / 1024:.1f}MB，最大允许 10MB",
        )

    # 执行导入
    try:
        result = QuestionService.import_from_excel(
            db, content,
            mode=ImportMode(mode),
            sheet_name=sheet_name,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"导入过程中发生错误: {str(exc)}",
        )

    return result.to_dict()


@router.get("/import/template", summary="下载 Excel 导入模板")
async def download_template():
    """
    下载标准的 Excel 题目导入模板。

    模板包含：
    - 预设好的表头行
    - 3 条示例数据
    - 题目类型下拉选择
    - 分值数字验证
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "题库"

    # 表头
    headers = ["题目类型", "题目内容", "选项A", "选项B", "选项C", "选项D", "正确答案", "分值"]
    ws.append(headers)

    # 表头样式
    from openpyxl.styles import Font, PatternFill, Alignment

    fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    font = Font(bold=True, size=11, color="FFFFFF")
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = font
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center")

    # 示例数据
    ws.append(["单选", "以下哪个是中国的首都？", "北京", "上海", "广州", "深圳", "A", 1])
    ws.append(["单选", "HTML中用于定义超链接的标签是？", "<link>", "<a>", "<href>", "<url>", "B", 2])
    ws.append(["多选", "以下哪些是JavaScript的数据类型？", "String", "Number", "Array", "Boolean", "ABD", 3])

    # 列宽
    col_widths = [12, 40, 20, 20, 20, 20, 12, 10]
    for i, w in enumerate(col_widths):
        ws.column_dimensions[chr(65 + i)].width = w

    # 题目类型下拉验证
    from openpyxl.worksheet.datavalidation import DataValidation

    type_dv = DataValidation(
        type="list", formula1='"单选,多选"',
        allow_blank=False, showErrorMessage=True,
        errorTitle="输入错误", error="请选择 '单选' 或 '多选'",
    )
    ws.add_data_validation(type_dv)
    type_dv.add("A2:A1000")

    # 分值数字验证
    score_dv = DataValidation(
        type="whole", operator="greaterThan", formula1="0",
        allow_blank=True, showErrorMessage=True,
        errorTitle="分值错误", error="分值必须是大于 0 的整数",
    )
    ws.add_data_validation(score_dv)
    score_dv.add("H2:H1000")

    # 输出
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=question_template.xlsx"},
    )


@router.get("", response_model=QuestionListResponse)
async def list_questions(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    type: Optional[str] = Query(None, pattern="^(single|multiple)$", description="题目类型"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取题目列表。"""
    total, items = QuestionService.list_questions(db, page, page_size, type, keyword)
    return QuestionListResponse(total=total, items=items)


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取单个题目。"""
    question = QuestionService.get_question_by_id(db, question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    return question


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: int,
    req: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新题目。"""
    try:
        question = QuestionService.update_question(
            db, question_id, **req.model_dump(exclude_unset=True)
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return question


@router.delete("/{question_id}", response_model=MessageResponse)
async def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除题目。"""
    try:
        QuestionService.delete_question(db, question_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return MessageResponse(message="删除成功")
