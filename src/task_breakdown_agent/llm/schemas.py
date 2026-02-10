from pydantic import BaseModel, Field


class GeneratedQuestion(BaseModel):
    question: str
    choices: list[str] = Field(min_length=2, max_length=5)


class ClarificationResponse(BaseModel):
    needs_more_info: bool
    questions: list[GeneratedQuestion] = Field(default_factory=list)
    reasoning: str


class GeneratedSubTask(BaseModel):
    title: str
    description: str
    estimated_minutes: int
    dependencies: list[int] = Field(default_factory=list)
    order: int


class BreakdownResponse(BaseModel):
    summary: str
    subtasks: list[GeneratedSubTask]
    notes: str | None = None
