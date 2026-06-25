"""收藏题目API。"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.user import User
from src.models.question import Question
from src.models.favorite_question import FavoriteQuestion
from src.api.auth import get_current_user

router = APIRouter(prefix="/api/favorite-questions", tags=["收藏题目"])


@router.get("/check/{question_id}")
def check_favorite(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """检查题目是否已收藏。"""
    fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id
    ).first()
    return {"is_favorite": fav is not None}


@router.get("", response_model=dict)
def list_favorite_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取收藏题目列表。"""
    query = (
        db.query(FavoriteQuestion, Question)
        .join(Question, FavoriteQuestion.question_id == Question.id)
        .filter(FavoriteQuestion.user_id == current_user.id)
        .order_by(FavoriteQuestion.created_at.desc())
    )

    total = query.count()
    records = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for fav, question in records:
        items.append({
            "id": fav.id,
            "question_id": question.id,
            "question_type": question.type,
            "content": question.content,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d,
            "answer": question.answer,
            "score": question.score,
            "created_at": fav.created_at.strftime("%Y-%m-%dT%H:%M:%S") if fav.created_at else None
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/{question_id}")
def add_favorite(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """收藏题目。"""
    # 检查是否已收藏
    existing = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id
    ).first()

    if existing:
        return {"message": "已收藏"}

    fav = FavoriteQuestion(
        user_id=current_user.id,
        question_id=question_id
    )
    db.add(fav)
    db.commit()
    return {"message": "收藏成功"}


@router.delete("/{question_id}")
def remove_favorite(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """取消收藏。"""
    fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_id == question_id
    ).first()

    if not fav:
        raise HTTPException(status_code=404, detail="未收藏该题目")

    db.delete(fav)
    db.commit()
    return {"message": "取消收藏成功"}
