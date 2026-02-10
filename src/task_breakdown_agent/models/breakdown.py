from datetime import datetime

from pydantic import BaseModel, Field
from ulid import ULID

from task_breakdown_agent.models.clarification import ClarificationSession
from task_breakdown_agent.models.task import SubTask


class TaskBreakdown(BaseModel):
    id: str = Field(default_factory=lambda: str(ULID()))
    task_id: str
    clarification_session: ClarificationSession | None = None
    subtasks: list[SubTask] = Field(default_factory=list)
    markdown_report_path: str | None = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
