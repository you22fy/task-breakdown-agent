from pydantic import BaseModel, Field


class ClarifyingQuestion(BaseModel):
    question: str
    choices: list[str] = Field(min_length=2, max_length=5)
    allows_free_text: bool = True
    answer: str | None = None


class ClarificationSession(BaseModel):
    task_id: str
    rounds: list[list[ClarifyingQuestion]] = Field(default_factory=list)
    is_complete: bool = False
