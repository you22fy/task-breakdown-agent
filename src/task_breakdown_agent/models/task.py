from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field
from ulid import ULID


class TaskStatus(StrEnum):
    PENDING = "pending"
    CLARIFYING = "clarifying"
    BROKEN_DOWN = "broken_down"


class SubTaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class SubTask(BaseModel):
    id: str = Field(default_factory=lambda: str(ULID()))
    parent_task_id: str
    title: str
    description: str
    estimated_minutes: int | None = None
    dependencies: list[str] = Field(default_factory=list)
    order: int
    status: SubTaskStatus = SubTaskStatus.TODO
    created_at: datetime = Field(default_factory=datetime.now)


class Task(BaseModel):
    id: str = Field(default_factory=lambda: str(ULID()))
    title: str
    description: str
    deadline: str | None = None
    goal: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
