from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


# ---------------------------------------------------------------------------
# 1. User
# ---------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    username = Column(String(64), unique=True, nullable=False, comment="用户名")
    password_hash = Column(String(256), nullable=False, comment="密码哈希")
    phone = Column(String(20), unique=True, nullable=True, comment="手机号")
    email = Column(String(128), unique=True, nullable=True, comment="邮箱")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")

    # relationships
    answers = relationship("UserAnswer", back_populates="user", lazy="select")

    # indexes
    __table_args__ = (
        Index("ix_users_username", "username"),
        Index("ix_users_phone", "phone"),
        Index("ix_users_email", "email"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username!r})>"


# ---------------------------------------------------------------------------
# 2. Exam
# ---------------------------------------------------------------------------
class Exam(Base):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    title = Column(String(200), nullable=False, comment="试卷标题")
    description = Column(Text, nullable=True, comment="试卷描述")
    duration = Column(Integer, nullable=False, comment="考试时长（分钟）")
    question_count = Column(Integer, default=0, nullable=False, comment="题目数量")
    need_login = Column(Boolean, default=False, nullable=False, comment="是否需要登录")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")

    # relationships
    questions = relationship(
        "Question",
        secondary="exam_questions",
        back_populates="exams",
        lazy="select",
    )
    exam_questions = relationship("ExamQuestion", back_populates="exam", lazy="select")
    user_answers = relationship("UserAnswer", back_populates="exam", lazy="select")

    # indexes
    __table_args__ = (
        Index("ix_exams_title", "title"),
        Index("ix_exams_is_active", "is_active"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<Exam(id={self.id}, title={self.title!r})>"


# ---------------------------------------------------------------------------
# 3. Question
# ---------------------------------------------------------------------------
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    type = Column(String(10), nullable=False, comment="题目类型：single / multiple")
    content = Column(Text, nullable=False, comment="题目内容")
    option_a = Column(Text, nullable=True, comment="选项A")
    option_b = Column(Text, nullable=True, comment="选项B")
    option_c = Column(Text, nullable=True, comment="选项C")
    option_d = Column(Text, nullable=True, comment="选项D")
    answer = Column(String(32), nullable=False, comment="正确答案，如 A / ABD")
    score = Column(Float, default=0, nullable=False, comment="分值")
    created_at = Column(DateTime, default=datetime.now, nullable=False, comment="创建时间")

    # relationships
    exams = relationship(
        "Exam",
        secondary="exam_questions",
        back_populates="questions",
        lazy="select",
    )
    exam_questions = relationship("ExamQuestion", back_populates="question", lazy="select")
    answer_details = relationship("UserAnswerDetail", back_populates="question", lazy="select")

    # indexes & constraints
    __table_args__ = (
        Index("ix_questions_type", "type"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<Question(id={self.id}, type={self.type!r})>"


# ---------------------------------------------------------------------------
# 4. ExamQuestion (many-to-many association)
# ---------------------------------------------------------------------------
class ExamQuestion(Base):
    __tablename__ = "exam_questions"

    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), primary_key=True, comment="试卷ID")
    question_id = Column(Integer, ForeignKey("questions.id", ondelete="CASCADE"), primary_key=True, comment="题目ID")

    # relationships
    exam = relationship("Exam", back_populates="exam_questions")
    question = relationship("Question", back_populates="exam_questions")

    # indexes & constraints
    __table_args__ = (
        UniqueConstraint("exam_id", "question_id", name="uq_exam_question"),
        Index("ix_eq_exam_id", "exam_id"),
        Index("ix_eq_question_id", "question_id"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<ExamQuestion(exam_id={self.exam_id}, question_id={self.question_id})>"


# ---------------------------------------------------------------------------
# 5. UserAnswer
# ---------------------------------------------------------------------------
class UserAnswer(Base):
    __tablename__ = "user_answers"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, comment="用户ID")
    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, comment="试卷ID")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    score = Column(Float, default=0, nullable=False, comment="得分")
    total_score = Column(Float, default=0, nullable=False, comment="总分")
    is_completed = Column(Boolean, default=False, nullable=False, comment="是否完成")

    # relationships
    user = relationship("User", back_populates="answers")
    exam = relationship("Exam", back_populates="user_answers")
    details = relationship("UserAnswerDetail", back_populates="user_answer", lazy="select")

    # indexes
    __table_args__ = (
        Index("ix_ua_user_id", "user_id"),
        Index("ix_ua_exam_id", "exam_id"),
        Index("ix_ua_is_completed", "is_completed"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<UserAnswer(id={self.id}, user_id={self.user_id}, exam_id={self.exam_id})>"


# ---------------------------------------------------------------------------
# 6. UserAnswerDetail
# ---------------------------------------------------------------------------
class UserAnswerDetail(Base):
    __tablename__ = "user_answer_details"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    user_answer_id = Column(
        Integer,
        ForeignKey("user_answers.id", ondelete="CASCADE"),
        nullable=False,
        comment="答题记录ID",
    )
    question_id = Column(
        Integer,
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        comment="题目ID",
    )
    user_answer = Column(String(32), nullable=True, comment="用户答案，如 A / ABD")
    is_correct = Column(Boolean, default=False, nullable=False, comment="是否正确")

    # relationships
    user_answer_rel = relationship("UserAnswer", back_populates="details")
    question = relationship("Question", back_populates="answer_details")

    # indexes & constraints
    __table_args__ = (
        Index("ix_uad_user_answer_id", "user_answer_id"),
        Index("ix_uad_question_id", "question_id"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    def __repr__(self) -> str:
        return f"<UserAnswerDetail(id={self.id}, is_correct={self.is_correct})>"
