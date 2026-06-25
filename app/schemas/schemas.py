from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


# =============================================================================
# Auth
# =============================================================================
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=64, description="用户名")
    password: str = Field(..., min_length=6, max_length=128, description="密码")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    email: Optional[EmailStr] = Field(None, description="邮箱")


class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    username: str
    phone: Optional[str] = None
    email: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# =============================================================================
# Question
# =============================================================================
class QuestionCreate(BaseModel):
    type: str = Field(..., pattern="^(single|multiple)$", description="题目类型")
    content: str = Field(..., min_length=1, description="题目内容")
    option_a: Optional[str] = Field(None, description="选项A")
    option_b: Optional[str] = Field(None, description="选项B")
    option_c: Optional[str] = Field(None, description="选项C")
    option_d: Optional[str] = Field(None, description="选项D")
    answer: str = Field(..., min_length=1, max_length=32, description="正确答案")
    score: float = Field(0, ge=0, description="分值")


class QuestionUpdate(BaseModel):
    type: Optional[str] = Field(None, pattern="^(single|multiple)$")
    content: Optional[str] = Field(None, min_length=1)
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: Optional[str] = Field(None, min_length=1, max_length=32)
    score: Optional[float] = Field(None, ge=0)


class QuestionResponse(BaseModel):
    id: int
    type: str
    content: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    answer: str
    score: float
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionListResponse(BaseModel):
    total: int
    items: List[QuestionResponse]


# =============================================================================
# Exam
# =============================================================================
class ExamCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="试卷标题")
    description: Optional[str] = Field(None, description="试卷描述")
    duration: int = Field(..., gt=0, description="考试时长（分钟）")
    need_login: bool = Field(False, description="是否需要登录")
    is_active: bool = Field(True, description="是否启用")


class ExamUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    duration: Optional[int] = Field(None, gt=0)
    need_login: Optional[bool] = None
    is_active: Optional[bool] = None


class ExamQuestionAdd(BaseModel):
    question_ids: List[int] = Field(..., min_length=1, description="题目ID列表")


class ExamResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    duration: int
    question_count: int
    need_login: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ExamDetailResponse(ExamResponse):
    questions: List[QuestionResponse] = []


class ExamListResponse(BaseModel):
    total: int
    items: List[ExamResponse]


# =============================================================================
# Answer / Quiz
# =============================================================================
class AnswerSubmit(BaseModel):
    answers: dict = Field(..., description="答案，格式: {question_id: 'A'}")


class AnswerDetailResponse(BaseModel):
    question_id: int
    user_answer: Optional[str] = None
    is_correct: bool

    class Config:
        from_attributes = True


class AnswerResultResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    exam_id: int
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    score: float
    total_score: float
    is_completed: bool
    details: List[AnswerDetailResponse] = []

    class Config:
        from_attributes = True


class RankingItem(BaseModel):
    rank: int
    user_id: Optional[int] = None
    username: Optional[str] = None
    score: float
    total_score: float
    submit_time: Optional[datetime] = None


class RankingResponse(BaseModel):
    exam_id: int
    rankings: List[RankingItem]


# =============================================================================
# Stats
# =============================================================================
class UserStatsResponse(BaseModel):
    total_users: int
    active_users: int
    new_users_today: int


class ExamStatsResponse(BaseModel):
    total_exams: int
    active_exams: int
    total_answers: int


class UserDetailStatsResponse(BaseModel):
    user_id: int
    username: str
    exams_taken: int
    total_score: float
    average_score: float
    best_score: float


# =============================================================================
# Common
# =============================================================================
class MessageResponse(BaseModel):
    message: str
