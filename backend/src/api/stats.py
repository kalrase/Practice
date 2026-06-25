"""统计分析API。"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, not_
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.user import User
from src.models.question import Question
from src.models.exam import Exam
from src.models.answer import UserAnswer
from src.api.auth import get_current_user

router = APIRouter(prefix="/api/stats", tags=["统计分析"])


@router.get("/overview")
def get_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取统计概览。"""
    if not current_user.is_admin:
        return {"error": "需要管理员权限"}

    # 统计数据
    user_count = db.query(User).count()
    question_count = db.query(Question).count()
    exam_count = db.query(Exam).count()
    answer_count = db.query(UserAnswer).filter(UserAnswer.submitted_at.isnot(None)).count()

    # 最近答题记录
    recent_answers = (
        db.query(UserAnswer, User, Exam)
        .join(User, UserAnswer.user_id == User.id, isouter=True)
        .join(Exam, UserAnswer.exam_id == Exam.id)
        .filter(UserAnswer.submitted_at.isnot(None))
        .order_by(UserAnswer.created_at.desc())
        .limit(10)
        .all()
    )

    recent_list = [
        {
            "username": answer.username or (user.username if user else "匿名"),
            "exam_title": exam.title,
            "score": answer.score,
            "created_at": answer.created_at.strftime("%Y-%m-%d %H:%M")
        }
        for answer, user, exam in recent_answers
    ]

    # 热门试卷
    hot_exams = (
        db.query(
            Exam.id,
            Exam.title,
            func.count(UserAnswer.id).label("answer_count"),
            func.avg(UserAnswer.score).label("avg_score")
        )
        .join(UserAnswer, UserAnswer.exam_id == Exam.id)
        .filter(UserAnswer.submitted_at.isnot(None))
        .group_by(Exam.id)
        .order_by(func.count(UserAnswer.id).desc())
        .limit(10)
        .all()
    )

    hot_list = [
        {
            "title": exam.title,
            "answer_count": exam.answer_count,
            "avg_score": round(float(exam.avg_score or 0), 1)
        }
        for exam in hot_exams
    ]

    return {
        "stats": {
            "userCount": user_count,
            "questionCount": question_count,
            "examCount": exam_count,
            "answerCount": answer_count
        },
        "recentAnswers": recent_list,
        "hotExams": hot_list
    }


@router.get("/exams")
def get_exam_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取试卷统计。"""
    if not current_user.is_admin:
        return {"error": "需要管理员权限"}

    exams = (
        db.query(
            Exam.id,
            Exam.title,
            func.count(UserAnswer.id).label("answer_count"),
            func.avg(UserAnswer.score).label("avg_score"),
            func.max(UserAnswer.score).label("max_score"),
            func.min(UserAnswer.score).label("min_score")
        )
        .join(UserAnswer, UserAnswer.exam_id == Exam.id, isouter=True)
        .filter(UserAnswer.submitted_at.isnot(None))
        .group_by(Exam.id)
        .order_by(Exam.created_at.desc())
        .all()
    )

    items = []
    for exam in exams:
        # 计算及格率（假设60%为及格）
        total = exam.answer_count or 0
        if total > 0:
            pass_count = (
                db.query(UserAnswer)
                .filter(
                    UserAnswer.exam_id == exam.id,
                    UserAnswer.submitted_at.isnot(None),
                    UserAnswer.score >= UserAnswer.total_score * 0.6
                )
                .count()
            )
            pass_rate = round(pass_count / total * 100, 1)
        else:
            pass_rate = 0

        items.append({
            "title": exam.title,
            "answer_count": total,
            "avg_score": round(float(exam.avg_score or 0), 1),
            "max_score": exam.max_score or 0,
            "min_score": exam.min_score or 0,
            "pass_rate": pass_rate
        })

    return {"items": items}


@router.get("/users")
def get_user_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户统计。"""
    if not current_user.is_admin:
        return {"error": "需要管理员权限"}

    users = (
        db.query(
            User.id,
            User.username,
            func.count(UserAnswer.id).label("exam_count"),
            func.sum(UserAnswer.score).label("total_score"),
            func.avg(UserAnswer.score).label("avg_score"),
            func.max(UserAnswer.score).label("highest_score"),
            func.max(UserAnswer.created_at).label("last_exam_time")
        )
        .join(UserAnswer, UserAnswer.user_id == User.id, isouter=True)
        .filter(UserAnswer.submitted_at.isnot(None))
        .group_by(User.id)
        .order_by(func.count(UserAnswer.id).desc())
        .all()
    )

    items = [
        {
            "username": user.username,
            "exam_count": user.exam_count or 0,
            "total_score": user.total_score or 0,
            "avg_score": round(float(user.avg_score or 0), 1),
            "highest_score": user.highest_score or 0,
            "last_exam_time": user.last_exam_time.strftime("%Y-%m-%d %H:%M") if user.last_exam_time else "-"
        }
        for user in users
    ]

    return {"items": items}


@router.get("/user/{user_id}")
def get_user_detail_stats(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户详细统计。"""
    if not current_user.is_admin and current_user.id != user_id:
        return {"error": "没有权限"}

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"error": "用户不存在"}

    answers = (
        db.query(UserAnswer, Exam)
        .join(Exam, UserAnswer.exam_id == Exam.id)
        .filter(UserAnswer.user_id == user_id, UserAnswer.submitted_at.isnot(None))
        .order_by(UserAnswer.created_at.desc())
        .all()
    )

    answer_list = [
        {
            "exam_title": exam.title,
            "score": answer.score,
            "total_score": answer.total_score,
            "duration": f"{answer.duration // 60}分{answer.duration % 60}秒" if answer.duration else "-",
            "completed_at": answer.created_at.strftime("%Y-%m-%d %H:%M")
        }
        for answer, exam in answers
    ]

    return {
        "username": user.username,
        "exam_count": len(answer_list),
        "answers": answer_list
    }
