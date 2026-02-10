from datetime import datetime

from task_breakdown_agent.models import (
    Task,
    TaskBreakdown,
    TaskStatus,
)
from task_breakdown_agent.models.clarification import ClarificationSession
from task_breakdown_agent.storage.json_store import JsonStore


class TaskService:
    def __init__(self, store: JsonStore | None = None):
        self.store = store or JsonStore()

    def create_task(
        self,
        title: str,
        description: str,
        deadline: str | None = None,
        goal: str | None = None,
    ) -> Task:
        task = Task(
            title=title,
            description=description,
            deadline=deadline,
            goal=goal,
        )
        self._save_bundle(task)
        return task

    def get_task_bundle(self, task_id: str) -> dict | None:
        return self.store.load_task(task_id)

    def get_task(self, task_id: str) -> Task | None:
        bundle = self.store.load_task(task_id)
        if bundle is None:
            return None
        return Task.model_validate(bundle["task"])

    def list_tasks(self) -> list[Task]:
        bundles = self.store.list_tasks()
        return [Task.model_validate(b["task"]) for b in bundles]

    def update_task_status(self, task_id: str, status: TaskStatus) -> Task | None:
        bundle = self.store.load_task(task_id)
        if bundle is None:
            return None
        bundle["task"]["status"] = status.value
        bundle["task"]["updated_at"] = datetime.now().isoformat()
        self.store.save_task(task_id, bundle)
        return Task.model_validate(bundle["task"])

    def save_clarification(
        self, task_id: str, session: ClarificationSession
    ) -> None:
        bundle = self.store.load_task(task_id)
        if bundle is None:
            return
        bundle["clarification"] = session.model_dump(mode="json")
        self.store.save_task(task_id, bundle)

    def save_breakdown(self, task_id: str, breakdown: TaskBreakdown) -> None:
        bundle = self.store.load_task(task_id)
        if bundle is None:
            return
        bundle["breakdown"] = breakdown.model_dump(mode="json")
        self.store.save_task(task_id, bundle)

    def delete_task(self, task_id: str) -> bool:
        return self.store.delete_task(task_id)

    def resolve_task_id(self, id_or_prefix: str) -> str:
        exact = self.store.load_task(id_or_prefix)
        if exact is not None:
            return id_or_prefix

        matches = self.store.find_by_prefix(id_or_prefix)
        if len(matches) == 0:
            raise ValueError(f"タスクが見つかりません: {id_or_prefix}")
        if len(matches) > 1:
            ids = [m["task"]["id"] for m in matches]
            raise ValueError(
                f"複数のタスクが該当します: {', '.join(ids)}\nより長いプレフィクスを指定してください"
            )
        return matches[0]["task"]["id"]

    def _save_bundle(self, task: Task) -> None:
        bundle = {
            "task": task.model_dump(mode="json"),
            "clarification": None,
            "breakdown": None,
        }
        self.store.save_task(task.id, bundle)
