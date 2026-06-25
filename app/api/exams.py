from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Exam, ExamQuestion, Question, User
from app.schemas import (
    ExamCreate,
    ExamDetailResponse,
    ExamListResponse,
    ExamQuestionAdd,
    ExamResponse,
    ExamUpdate,
    MessageResponse,
)
from app.utils.auth import get_current_user

router = APIRouter(prefix="/exams", tags=["试卷管理"])


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
async def create_exam(
    req: ExamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建试卷"""
    exam = Exam(
        title=req.title,
        description=req.description,
        duration=req.duration,
        need_login=req.need_login,
        is_active=req.is_active,
    )
    db.add(exam)
    db.commit()
    db.refresh(exam)
    return exam


@router.get("", response_model=ExamListResponse)
async def list_exams(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    db: Session = Depends(get_db),
):
    """获取试卷列表（无需登录）"""
    query = db.query(Exam)
    if keyword:
        query = query.filter(Exam.title.contains(keyword))
    if is_active is not None:
        query = query.filter(Exam.is_active == is_active)

    total = query.count()
    items = query.order_by(Exam.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ExamListResponse(total=total, items=items)


@router.get("/{exam_id}", response_model=ExamDetailResponse)
async def get_exam(
    exam_id: int,
    db: Session = Depends(get_db),
):
    """获取试卷详情（含题目）"""
    exam = db.query(Exam).options(joinedload(Exam.questions)).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在")
    return exam


@router.put("/{exam_id}", response_model=ExamResponse)
async def update_exam(
    exam_id: int,
    req: ExamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新试卷"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在")

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(exam, field, value)

    db.commit()
    db.refresh(exam)
    return exam


@router.delete("/{exam_id}", response_model=MessageResponse)
async def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除试卷"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在")

    db.delete(exam)
    db.commit()
    return MessageResponse(message="删除成功")


@router.post("/{exam_id}/questions", response_model=MessageResponse)
async def add_questions_to_exam(
    exam_id: int,
    req: ExamQuestionAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """添加题目到试卷"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在")

    added = 0
    for qid in req.question_ids:
        question = db.query(Question).filter(Question.id == qid).first()
        if not question:
            continue
        exists = db.query(ExamQuestion).filter(
            ExamQuestion.exam_id == exam_id, ExamQuestion.question_id == qid
        ).first()
        if exists:
            continue
        db.add(ExamQuestion(exam_id=exam_id, question_id=qid))
        added += 1

    exam.question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count() + added
    db.commit()
    return MessageResponse(message=f"成功添加 {added} 道题目")


@router.delete("/{exam_id}/questions/{question_id}", response_model=MessageResponse)
async def remove_question_from_exam(
    exam_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """从试卷移除题目"""
    eq = db.query(ExamQuestion).filter(
        ExamQuestion.exam_id == exam_id, ExamQuestion.question_id == question_id
    ).first()
    if not eq:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="该题目不在试卷中")

    db.delete(eq)
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if exam:
        exam.question_count = max(0, exam.question_count - 1)
    db.commit()
    return MessageResponse(message="移除成功")
