from datetime import datetime

from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Exam(Base):
    """考试/练习表。"""

    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="考试标题")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="考试说明")
    time_limit: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="限时(分钟)")
    total_score: Mapped[int] = mapped_column(Integer, default=100, comment="试卷总分")
    pass_score: Mapped[int] = mapped_column(Integer, default=60, comment="及格分数")
    max_attempts: Mapped[int] = mapped_column(Integer, default=1, comment="最大答题次数")
    status: Mapped[str] = mapped_column(String(20), default="draft", comment="状态: draft/published/closed")
    is_open: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否开放模式(无需登录)")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    start_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="考试开始时间")
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="考试结束时间")
    created_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="创建者用户ID"
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class ExamQuestion(Base):
    """考试-题目关联表。"""

    __tablename__ = "exam_questions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    exam_id: Mapped[int] = mapped_column(
        ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    sort_order: Mapped[int] = mapped_column(Integer, default=0, comment="题目排序")
