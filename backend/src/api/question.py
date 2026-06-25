"""
题目管理 CRUD API

GET    /api/questions       -- 题目列表（分页）
GET    /api/questions/{id}  -- 单个题目详情
PUT    /api/questions/{id}  -- 修改题目
DELETE /api/questions/{id}  -- 删除题目
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.question import Question
from src.schemas.question import QuestionResponse, QuestionBase

router = APIRouter(prefix="/api/questions", tags=["questions"])


@router.get("", response_model=dict, summary="题目列表")
def list_questions(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    keyword: str | None = Query(None, description="关键词搜索(题目内容)"),
    db: Session = Depends(get_db),
):
    """分页获取题目列表，支持按关键词搜索。"""
    stmt = select(Question)
    count_stmt = select(func.count()).select_from(Question)

    if keyword:
        stmt = stmt.where(Question.content.ilike(f"%{keyword}%"))
        count_stmt = count_stmt.where(Question.content.ilike(f"%{keyword}%"))

    total = db.execute(count_stmt).scalar() or 0
    items = (
        db.execute(
            stmt.order_by(Question.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [QuestionResponse.model_validate(q) for q in items],
    }


@router.get("/{question_id}", response_model=QuestionResponse, summary="题目详情")
def get_question(question_id: int, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    return q


@router.put("/{question_id}", response_model=QuestionResponse, summary="修改题目")
def update_question(
    question_id: int,
    data: QuestionBase,
    db: Session = Depends(get_db),
):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")

    for field, value in data.model_dump().items():
        setattr(q, field, value)

    db.commit()
    db.refresh(q)
    return q


@router.delete("/{question_id}", summary="删除题目")
def delete_question(question_id: int, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")

    db.delete(q)
    db.commit()
    return {"message": f"题目 {question_id} 已删除"}
