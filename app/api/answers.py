from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Exam, ExamQuestion, Question, User, UserAnswer, UserAnswerDetail
from app.schemas import AnswerResultResponse, AnswerSubmit, RankingItem, RankingResponse
from app.utils.auth import get_current_user, get_optional_user

router = APIRouter(tags=["答题"])


@router.post("/exams/{exam_id}/start", response_model=AnswerResultResponse, status_code=status.HTTP_201_CREATED)
async def start_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """开始答题"""
    exam = db.query(Exam).filter(Exam.id == exam_id, Exam.is_active == True).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在或未启用")

    questions = (
        db.query(Question)
        .join(ExamQuestion, ExamQuestion.question_id == Question.id)
        .filter(ExamQuestion.exam_id == exam_id)
        .all()
    )
    if not questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="试卷中没有题目")

    total_score = sum(q.score for q in questions)
    user_answer = UserAnswer(
        user_id=current_user.id,
        exam_id=exam_id,
        start_time=datetime.now(),
        total_score=total_score,
    )
    db.add(user_answer)
    db.commit()
    db.refresh(user_answer)
    return user_answer


@router.post("/answers/{answer_id}/submit", response_model=AnswerResultResponse)
async def submit_answer(
    answer_id: int,
    req: AnswerSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """提交答卷"""
    user_answer = db.query(UserAnswer).filter(
        UserAnswer.id == answer_id, UserAnswer.user_id == current_user.id
    ).first()
    if not user_answer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="答题记录不存在")
    if user_answer.is_completed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="答卷已提交")

    exam_questions = (
        db.query(Question)
        .join(ExamQuestion, ExamQuestion.question_id == Question.id)
        .filter(ExamQuestion.exam_id == user_answer.exam_id)
        .all()
    )

    score = 0.0
    for q in exam_questions:
        user_ans = req.answers.get(str(q.id), "").strip().upper()
        is_correct = user_ans == q.answer.strip().upper() if user_ans else False
        if is_correct:
            score += q.score

        detail = UserAnswerDetail(
            user_answer_id=user_answer.id,
            question_id=q.id,
            user_answer=user_ans or None,
            is_correct=is_correct,
        )
        db.add(detail)

    user_answer.score = score
    user_answer.end_time = datetime.now()
    user_answer.is_completed = True
    db.commit()
    db.refresh(user_answer)
    return user_answer


@router.get("/answers/{answer_id}", response_model=AnswerResultResponse)
async def get_answer_result(
    answer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取答题结果"""
    user_answer = (
        db.query(UserAnswer)
        .options(joinedload(UserAnswer.details))
        .filter(UserAnswer.id == answer_id, UserAnswer.user_id == current_user.id)
        .first()
    )
    if not user_answer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="答题记录不存在")
    return user_answer


@router.get("/exams/{exam_id}/ranking", response_model=RankingResponse)
async def get_exam_ranking(
    exam_id: int,
    db: Session = Depends(get_db),
):
    """获取试卷排名"""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="试卷不存在")

    answers = (
        db.query(UserAnswer)
        .filter(UserAnswer.exam_id == exam_id, UserAnswer.is_completed == True)
        .order_by(UserAnswer.score.desc(), UserAnswer.end_time.asc())
        .all()
    )

    rankings = []
    for idx, ans in enumerate(answers, 1):
        user = db.query(User).filter(User.id == ans.user_id).first() if ans.user_id else None
        rankings.append(
            RankingItem(
                rank=idx,
                user_id=ans.user_id,
                username=user.username if user else "匿名",
                score=ans.score,
                total_score=ans.total_score,
                submit_time=ans.end_time,
            )
        )

    return RankingResponse(exam_id=exam_id, rankings=rankings)
