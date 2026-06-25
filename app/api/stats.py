from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Exam, User, UserAnswer
from app.schemas import ExamStatsResponse, UserDetailStatsResponse, UserStatsResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/stats", tags=["统计"])


@router.get("/users", response_model=UserStatsResponse)
async def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """用户统计"""
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar()
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    new_users_today = db.query(func.count(User.id)).filter(User.created_at >= today_start).scalar()
    return UserStatsResponse(total_users=total_users, active_users=active_users, new_users_today=new_users_today)


@router.get("/exams", response_model=ExamStatsResponse)
async def get_exam_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """试卷统计"""
    total_exams = db.query(func.count(Exam.id)).scalar()
    active_exams = db.query(func.count(Exam.id)).filter(Exam.is_active == True).scalar()
    total_answers = db.query(func.count(UserAnswer.id)).scalar()
    return ExamStatsResponse(total_exams=total_exams, active_exams=active_exams, total_answers=total_answers)


@router.get("/user/{user_id}", response_model=UserDetailStatsResponse)
async def get_user_detail_stats(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """用户详细统计"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    answers = db.query(UserAnswer).filter(UserAnswer.user_id == user_id, UserAnswer.is_completed == True).all()
    exams_taken = len(answers)
    total_score = sum(a.score for a in answers)
    average_score = total_score / exams_taken if exams_taken > 0 else 0.0
    best_score = max((a.score for a in answers), default=0.0)

    return UserDetailStatsResponse(
        user_id=user.id,
        username=user.username,
        exams_taken=exams_taken,
        total_score=total_score,
        average_score=round(average_score, 2),
        best_score=best_score,
    )
