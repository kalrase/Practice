"""试卷管理API。"""

from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.exam import Exam, ExamQuestion
from src.models.question import Question
from src.models.user import User
from src.api.auth import get_current_user

router = APIRouter(prefix="/api/exams", tags=["试卷管理"])


# Pydantic模型
class ExamCreate(BaseModel):
    title: str
    description: Optional[str] = None
    duration: int = 60
    question_count: int = 10
    need_login: bool = False
    is_active: bool = True


class ExamUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    duration: Optional[int] = None
    question_count: Optional[int] = None
    need_login: Optional[bool] = None
    is_active: Optional[bool] = None


class ExamResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    duration: Optional[int]
    question_count: int
    need_login: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ExamDetailResponse(ExamResponse):
    questions: List[dict] = []


class QuestionAddRequest(BaseModel):
    question_ids: List[int]


def exam_to_response(exam: Exam, db: Session = None) -> dict:
    """将Exam模型转换为响应格式。"""
    # 获取题目数量
    question_count = 0
    if db:
        question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam.id).count()
    else:
        question_count = exam.total_score // 10 if exam.total_score else 0

    return {
        "id": exam.id,
        "title": exam.title,
        "description": exam.description,
        "duration": exam.time_limit,
        "question_count": question_count,
        "need_login": not exam.is_open,
        "is_active": exam.is_active,
        "created_at": exam.created_at
    }


# API端点
@router.get("", response_model=dict)
def list_exams(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = Query(None, description="筛选类型: open=开放考试, login=登录考试"),
    db: Session = Depends(get_db)
):
    """获取试卷列表。"""
    query = db.query(Exam)

    # 按类型筛选
    if type == "open":
        query = query.filter(Exam.is_open == True)
    elif type == "login":
        query = query.filter(Exam.is_open == False)

    total = query.count()
    exams = query.order_by(Exam.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items": [exam_to_response(exam, db) for exam in exams],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("", response_model=dict)
def create_exam(
    exam_data: ExamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建试卷。"""
    exam = Exam(
        title=exam_data.title,
        description=exam_data.description,
        time_limit=exam_data.duration,
        total_score=exam_data.question_count * 10,
        pass_score=exam_data.question_count * 6,
        is_open=not exam_data.need_login,
        is_active=exam_data.is_active,
        created_by=current_user.id
    )
    db.add(exam)
    db.commit()
    db.refresh(exam)
    return exam_to_response(exam, db)


@router.get("/{exam_id}", response_model=dict)
def get_exam(exam_id: int, db: Session = Depends(get_db)):
    """获取试卷详情。"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="试卷不存在")

    # 获取试卷关联的题目
    questions = (
        db.query(Question)
        .join(ExamQuestion, ExamQuestion.question_id == Question.id)
        .filter(ExamQuestion.exam_id == exam_id)
        .all()
    )

    question_list = [
        {
            "id": q.id,
            "type": q.type,
            "content": q.content,
            "option_a": q.option_a,
            "option_b": q.option_b,
            "option_c": q.option_c,
            "option_d": q.option_d,
            "answer": q.answer,
            "score": q.score
        }
        for q in questions
    ]

    result = exam_to_response(exam, db)
    result["questions"] = question_list
    return result


@router.put("/{exam_id}", response_model=dict)
def update_exam(
    exam_id: int,
    exam_data: ExamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新试卷。"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="试卷不存在")

    if exam_data.title is not None:
        exam.title = exam_data.title
    if exam_data.description is not None:
        exam.description = exam_data.description
    if exam_data.duration is not None:
        exam.time_limit = exam_data.duration
    if exam_data.need_login is not None:
        exam.is_open = not exam_data.need_login
    if exam_data.is_active is not None:
        exam.is_active = exam_data.is_active

    db.commit()
    db.refresh(exam)
    return exam_to_response(exam, db)


@router.delete("/{exam_id}")
def delete_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除试卷。"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="试卷不存在")

    db.delete(exam)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{exam_id}/questions")
def add_questions_to_exam(
    exam_id: int,
    request: QuestionAddRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """添加题目到试卷。"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="试卷不存在")

    # 获取当前最大排序号
    max_order = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count()

    added = 0
    for i, question_id in enumerate(request.question_ids):
        # 检查题目是否存在
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            continue

        # 检查是否已添加
        existing = db.query(ExamQuestion).filter(
            ExamQuestion.exam_id == exam_id,
            ExamQuestion.question_id == question_id
        ).first()
        if existing:
            continue

        exam_question = ExamQuestion(
            exam_id=exam_id,
            question_id=question_id,
            sort_order=max_order + i + 1
        )
        db.add(exam_question)
        added += 1

    db.commit()
    return {"message": f"添加成功，共添加{added}道题目"}


@router.delete("/{exam_id}/questions/{question_id}")
def remove_question_from_exam(
    exam_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """从试卷移除题目。"""
    exam_question = db.query(ExamQuestion).filter(
        ExamQuestion.exam_id == exam_id,
        ExamQuestion.question_id == question_id
    ).first()
    if not exam_question:
        raise HTTPException(status_code=404, detail="题目不在该试卷中")

    db.delete(exam_question)
    db.commit()
    return {"message": "移除成功"}


@router.get("/{exam_id}/ranking")
def get_exam_ranking(
    exam_id: int,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """获取试卷排名。"""
    from src.models.answer import UserAnswer

    answers = (
        db.query(UserAnswer)
        .filter(UserAnswer.exam_id == exam_id, UserAnswer.submitted_at.isnot(None))
        .order_by(UserAnswer.score.desc(), UserAnswer.duration.asc())
        .limit(limit)
        .all()
    )

    ranking = []
    for i, answer in enumerate(answers, 1):
        ranking.append({
            "rank": i,
            "username": answer.username or answer.participant_name or "匿名用户",
            "score": answer.score,
            "total_score": answer.total_score,
            "duration": f"{answer.duration // 60}分{answer.duration % 60}秒" if answer.duration else "-",
            "completed_at": answer.submitted_at.strftime("%Y-%m-%d %H:%M") if answer.submitted_at else "-"
        })

    return {"items": ranking}
