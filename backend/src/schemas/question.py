from pydantic import BaseModel, Field, field_validator

from src.models.question import QuestionType


class QuestionBase(BaseModel):
    """题目基础 schema。"""

    question_type: QuestionType = Field(..., description="题目类型: single / multiple")
    content: str = Field(..., min_length=1, description="题目内容")
    option_a: str = Field(..., min_length=1, description="选项A")
    option_b: str = Field(..., min_length=1, description="选项B")
    option_c: str | None = Field(None, description="选项C")
    option_d: str | None = Field(None, description="选项D")
    answer: str = Field(..., min_length=1, description="正确答案")
    score: int = Field(1, ge=1, description="分值")
    explanation: str | None = Field(None, description="答案解析")

    @field_validator("answer")
    @classmethod
    def validate_answer(cls, v: str, info) -> str:
        """验证答案格式。"""
        v = v.strip().upper()
        import re

        if not re.match(r"^[A-D]{1,4}$", v):
            raise ValueError("答案只能包含 A-D 的字母组合")
        # 检查是否有重复字母
        if len(v) != len(set(v)):
            raise ValueError("答案中不能有重复字母")
        return v


class QuestionCreate(QuestionBase):
    """创建题目 schema。"""
    pass


class QuestionResponse(QuestionBase):
    """题目响应 schema。"""

    id: int
    model_config = {"from_attributes": True}


class ImportResult(BaseModel):
    """导入结果 schema。"""

    total_rows: int = Field(..., description="Excel 中的数据行总数")
    success_count: int = Field(..., description="成功导入的数量")
    fail_count: int = Field(..., description="失败的数量")
    skipped_count: int = Field(0, description="跳过的数量(增量导入时已存在)")
    errors: list["RowError"] = Field(default_factory=list, description="错误详情列表")
    imported_ids: list[int] = Field(default_factory=list, description="成功导入的题目 ID 列表")


class RowError(BaseModel):
    """行级错误信息。"""

    row_number: int = Field(..., description="Excel 行号(1-based)")
    field: str = Field(..., description="出错的字段")
    message: str = Field(..., description="错误描述")
    value: str | None = Field(None, description="原始值")
