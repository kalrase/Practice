import enum

from sqlalchemy import String, Text, Integer, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class QuestionType(str, enum.Enum):
    """题目类型枚举。"""

    SINGLE = "single"
    MULTIPLE = "multiple"


class QuestionTypeType(TypeDecorator):
    """自定义类型，处理数据库中的小写值与枚举的映射。"""

    impl = String(10)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if isinstance(value, QuestionType):
            return value.value
        return value

    def process_result_value(self, value, dialect):
        if value is not None:
            return QuestionType(value.lower())
        return value


class Question(Base):
    """题目表 - 存储所有题库中的题目。"""

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    question_type: Mapped[QuestionType] = mapped_column(
        QuestionTypeType(),
        nullable=False,
        comment="题目类型: single/multiple",
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, comment="题目内容"
    )
    option_a: Mapped[str] = mapped_column(
        String(500), nullable=False, comment="选项A"
    )
    option_b: Mapped[str] = mapped_column(
        String(500), nullable=False, comment="选项B"
    )
    option_c: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="选项C"
    )
    option_d: Mapped[str | None] = mapped_column(
        String(500), nullable=True, comment="选项D"
    )
    answer: Mapped[str] = mapped_column(
        String(10), nullable=False, comment="正确答案，如 A / ABD"
    )
    score: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False, comment="分值"
    )
    explanation: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="答案解析"
    )

    @property
    def type(self) -> str:
        """返回题目类型字符串。"""
        return self.question_type.value if self.question_type else "single"

    def __repr__(self) -> str:
        return (
            f"<Question(id={self.id}, type={self.question_type}, "
            f"content={self.content[:20]}...)>"
        )
