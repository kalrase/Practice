from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class UserAnswer(Base):
    """用户答题记录表。"""

    __tablename__ = "user_answers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="用户ID"
    )
    exam_id: Mapped[int] = mapped_column(
        ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, comment="考试ID"
    )
    session_id: Mapped[str | None] = mapped_column(String(64), nullable=True, comment="答题会话ID")
    username: Mapped[str | None] = mapped_column(String(50), nullable=True, comment="用户名(开放模式)")
    participant_name: Mapped[str | None] = mapped_column(String(100), nullable=True, comment="参与者姓名(开放模式)")
    score: Mapped[int] = mapped_column(Integer, default=0, comment="得分")
    total_score: Mapped[int] = mapped_column(Integer, default=0, comment="试卷总分")
    correct_count: Mapped[int] = mapped_column(Integer, default=0, comment="答对题数")
    wrong_count: Mapped[int] = mapped_column(Integer, default=0, comment="答错题数")
    accuracy: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0.00, comment="正确率(百分比)")
    is_passed: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否通过")
    duration: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="答题用时(秒)")
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="开始答题时间")
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="提交时间")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    @property
    def question_count(self) -> int:
        """题目总数（正确+错误）。"""
        return self.correct_count + self.wrong_count

    @property
    def is_completed(self) -> bool:
        """是否完成。"""
        return self.submitted_at is not None

    @property
    def start_time(self) -> datetime | None:
        """兼容旧字段名。"""
        return self.started_at

    @property
    def end_time(self) -> datetime | None:
        """兼容旧字段名。"""
        return self.submitted_at


class UserAnswerDetail(Base):
    """用户答题详情表。"""

    __tablename__ = "user_answer_details"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_answer_id: Mapped[int] = mapped_column(
        ForeignKey("user_answers.id", ondelete="CASCADE"), nullable=False, comment="答题记录ID"
    )
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, comment="题目ID"
    )
    user_answer: Mapped[str | None] = mapped_column(String(20), nullable=True, comment="用户答案")
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否正确")
    score_earned: Mapped[int] = mapped_column(Integer, default=0, comment="获得分数")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    @property
    def score(self) -> int:
        """兼容旧字段名。"""
        return self.score_earned
