"""答题相关API。"""

import uuid
from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from src.database import get_db
from src.models.exam import Exam, ExamQuestion
from src.models.question import Question
from src.models.answer import UserAnswer, UserAnswerDetail
from src.models.user import User
from src.api.auth import get_current_user

router = APIRouter(prefix="/api/answers", tags=["答题"])


# Pydantic模型
class StartExamRequest(BaseModel):
    username: Optional[str] = None  # 开放模式下的用户名


class SubmitAnswerRequest(BaseModel):
    answers: dict  # {question_id: user_answer}


class AnswerResponse(BaseModel):
    id: int
    exam_id: int
    exam_title: str
    score: int
    total_score: int
    correct_count: int
    question_count: int
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    duration: Optional[int]
    is_completed: bool


class AnswerDetailResponse(BaseModel):
    question_id: int
    question_content: str
    question_type: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str
    user_answer: Optional[str]
    is_correct: bool
    score: int


# API端点
@router.get("/my-records", response_model=dict)
def get_my_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取当前用户的答题记录。"""
    query = (
        db.query(UserAnswer, Exam)
        .join(Exam, UserAnswer.exam_id == Exam.id)
        .filter(
            UserAnswer.user_id == current_user.id,
            UserAnswer.submitted_at.isnot(None)
        )
        .order_by(UserAnswer.created_at.desc())
    )

    total = query.count()
    records = query.offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for answer, exam in records:
        items.append({
            "id": answer.id,
            "exam_id": answer.exam_id,
            "exam_title": exam.title,
            "score": answer.score,
            "total_score": answer.total_score,
            "correct_count": answer.correct_count,
            "question_count": answer.question_count,
            "duration": answer.duration,
            "is_passed": answer.is_passed,
            "created_at": answer.created_at.strftime("%Y-%m-%dT%H:%M:%S") if answer.created_at else None
        })

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.post("/exams/{exam_id}/start", response_model=dict)
def start_exam(
    exam_id: int,
    request: StartExamRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """开始答题。"""
    # 获取试卷
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="试卷不存在")

    if not exam.is_active:
        raise HTTPException(status_code=400, detail="试卷已关闭")

    # 检查是否需要登录
    if not exam.is_open and not current_user:
        raise HTTPException(status_code=401, detail="该试卷需要登录才能答题")

    # 生成会话ID
    session_id = str(uuid.uuid4())

    # 获取试卷题目数量（从关联表计算）
    total_questions = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count()
    if total_questions == 0:
        raise HTTPException(status_code=400, detail="试卷没有题目")

    # 获取试卷题目
    exam_questions = (
        db.query(Question)
        .join(ExamQuestion, ExamQuestion.question_id == Question.id)
        .filter(ExamQuestion.exam_id == exam_id)
        .order_by(func.random())
        .all()
    )

    if not exam_questions:
        raise HTTPException(status_code=400, detail="试卷没有题目")

    # 计算总分
    total_score = sum(q.score for q in exam_questions)

    # 创建答题记录
    user_answer = UserAnswer(
        user_id=current_user.id if current_user else None,
        exam_id=exam_id,
        session_id=session_id,
        username=request.username or (current_user.username if current_user else "匿名用户"),
        participant_name=request.username or (current_user.username if current_user else "匿名用户"),
        total_score=total_score,
        correct_count=0,
        wrong_count=len(exam_questions),
        started_at=datetime.utcnow()
    )
    db.add(user_answer)
    db.commit()
    db.refresh(user_answer)

    # 返回题目（不包含答案）
    questions = [
        {
            "id": q.id,
            "type": q.type,
            "content": q.content,
            "option_a": q.option_a,
            "option_b": q.option_b,
            "option_c": q.option_c,
            "option_d": q.option_d,
            "score": q.score
        }
        for q in exam_questions
    ]

    return {
        "answer_id": user_answer.id,
        "session_id": session_id,
        "exam_id": exam_id,
        "exam_title": exam.title,
        "duration": exam.time_limit,
        "total_score": total_score,
        "questions": questions
    }


@router.post("/{answer_id}/submit", response_model=AnswerResponse)
def submit_answer(
    answer_id: int,
    request: SubmitAnswerRequest,
    db: Session = Depends(get_db)
):
    """提交答卷。"""
    # 获取答题记录
    user_answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not user_answer:
        raise HTTPException(status_code=404, detail="答题记录不存在")

    if user_answer.submitted_at:
        raise HTTPException(status_code=400, detail="该答卷已提交")

    # 获取试卷题目
    exam_questions = (
        db.query(Question)
        .join(ExamQuestion, ExamQuestion.question_id == Question.id)
        .filter(ExamQuestion.exam_id == user_answer.exam_id)
        .all()
    )
    question_map = {q.id: q for q in exam_questions}

    # 计算分数
    score = 0
    correct_count = 0

    for question_id_str, user_ans in request.answers.items():
        question_id = int(question_id_str)
        question = question_map.get(question_id)
        if not question:
            continue

        # 将答案转换为字符串格式
        if isinstance(user_ans, list):
            user_ans_str = ''.join(sorted([a.upper() for a in user_ans]))
        else:
            user_ans_str = user_ans.upper()

        # 判断是否正确
        is_correct = False
        if question.type == "single":
            is_correct = user_ans_str == question.answer.upper()
        else:
            # 多选题：排序后比较
            is_correct = user_ans_str == ''.join(sorted(question.answer.upper()))

        if is_correct:
            score += question.score
            correct_count += 1
        else:
            # 答错了，添加到错题本（如果用户已登录）
            if user_answer.user_id:
                from src.models.wrong_question import WrongQuestion
                existing = db.query(WrongQuestion).filter(
                    WrongQuestion.user_id == user_answer.user_id,
                    WrongQuestion.question_id == question_id
                ).first()
                if not existing:
                    wrong = WrongQuestion(
                        user_id=user_answer.user_id,
                        question_id=question_id,
                        exam_id=user_answer.exam_id,
                        user_answer=user_ans_str
                    )
                    db.add(wrong)

        # 保存答题详情
        detail = UserAnswerDetail(
            user_answer_id=answer_id,
            question_id=question_id,
            user_answer=user_ans_str,
            is_correct=is_correct,
            score_earned=question.score if is_correct else 0
        )
        db.add(detail)

    # 更新答题记录
    submitted_at = datetime.utcnow()
    duration = int((submitted_at - user_answer.started_at).total_seconds()) if user_answer.started_at else 0

    user_answer.score = score
    user_answer.correct_count = correct_count
    user_answer.wrong_count = len(exam_questions) - correct_count
    user_answer.accuracy = round(correct_count / len(exam_questions) * 100, 2) if exam_questions else 0
    user_answer.is_passed = score >= user_answer.total_score * 0.6
    user_answer.duration = duration
    user_answer.submitted_at = submitted_at

    db.commit()
    db.refresh(user_answer)

    # 获取试卷信息
    exam = db.query(Exam).filter(Exam.id == user_answer.exam_id).first()

    return AnswerResponse(
        id=user_answer.id,
        exam_id=user_answer.exam_id,
        exam_title=exam.title if exam else "",
        score=user_answer.score,
        total_score=user_answer.total_score,
        correct_count=user_answer.correct_count,
        question_count=user_answer.question_count,
        start_time=user_answer.started_at,
        end_time=user_answer.submitted_at,
        duration=user_answer.duration,
        is_completed=True
    )


@router.get("/{answer_id}", response_model=dict)
def get_answer_result(answer_id: int, db: Session = Depends(get_db)):
    """获取答题结果。"""
    user_answer = db.query(UserAnswer).filter(UserAnswer.id == answer_id).first()
    if not user_answer:
        raise HTTPException(status_code=404, detail="答题记录不存在")

    if not user_answer.submitted_at:
        raise HTTPException(status_code=400, detail="答题尚未完成")

    # 获取试卷信息
    exam = db.query(Exam).filter(Exam.id == user_answer.exam_id).first()

    # 获取答题详情
    details = (
        db.query(UserAnswerDetail, Question)
        .join(Question, UserAnswerDetail.question_id == Question.id)
        .filter(UserAnswerDetail.user_answer_id == answer_id)
        .all()
    )

    answer_details = []
    for detail, question in details:
        answer_details.append(AnswerDetailResponse(
            question_id=question.id,
            question_content=question.content,
            question_type=question.type,
            option_a=question.option_a,
            option_b=question.option_b,
            option_c=question.option_c,
            option_d=question.option_d,
            correct_answer=question.answer,
            user_answer=detail.user_answer,
            is_correct=detail.is_correct,
            score=detail.score_earned
        ))

    # 计算排名
    better_count = (
        db.query(UserAnswer)
        .filter(
            UserAnswer.exam_id == user_answer.exam_id,
            UserAnswer.submitted_at.isnot(None),
            UserAnswer.score > user_answer.score
        )
        .count()
    )
    rank = better_count + 1

    return {
        "id": user_answer.id,
        "exam_id": user_answer.exam_id,
        "exam_title": exam.title if exam else "",
        "username": user_answer.username or user_answer.participant_name,
        "score": user_answer.score,
        "total_score": user_answer.total_score,
        "correct_count": user_answer.correct_count,
        "question_count": user_answer.question_count,
        "start_time": user_answer.started_at,
        "end_time": user_answer.submitted_at,
        "duration": user_answer.duration,
        "rank": rank,
        "details": [d.dict() for d in answer_details]
    }
