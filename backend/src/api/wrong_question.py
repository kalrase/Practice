"""错题本API。"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.user import User
from src.models.question import Question
from src.models.wrong_question import WrongQuestion
from src.api.auth import get_current_user

router = APIRouter(prefix="/api/wrong-questions", tags=["错题本"])


@router.get("", response_model=dict)
def list_wrong_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取错题列表。"""
    query = (
        db.query(WrongQuestion, Question)
        .join(Question, WrongQuestion.question_id == Question.id)
        .filter(WrongQuestion.user_id == current_user.id)
        .order_by(WrongQuestion.created_at.desc())
    )

    total = query.count()
    records = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for wrong, question in records:
        items.append({
            "id": wrong.id,
            "question_id": question.id,
            "question_type": question.type,
            "content": question.content,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d,
            "answer": question.answer,
            "user_answer": wrong.user_answer,
            "score": question.score,
            "created_at": wrong.created_at.strftime("%Y-%m-%dT%H:%M:%S") if wrong.created_at else None
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/{question_id}")
def add_wrong_question(
    question_id: int,
    exam_id: int = Query(...),
    user_answer: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """添加错题。"""
    # 检查是否已存在
    existing = db.query(WrongQuestion).filter(
        WrongQuestion.user_id == current_user.id,
        WrongQuestion.question_id == question_id
    ).first()

    if existing:
        return {"message": "已在错题本中"}

    wrong = WrongQuestion(
        user_id=current_user.id,
        question_id=question_id,
        exam_id=exam_id,
        user_answer=user_answer
    )
    db.add(wrong)
    db.commit()
    return {"message": "添加成功"}


@router.delete("/{question_id}")
def remove_wrong_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """移除错题。"""
    wrong = db.query(WrongQuestion).filter(
        WrongQuestion.user_id == current_user.id,
        WrongQuestion.question_id == question_id
    ).first()

    if not wrong:
        raise HTTPException(status_code=404, detail="错题不存在")

    db.delete(wrong)
    db.commit()
    return {"message": "移除成功"}
