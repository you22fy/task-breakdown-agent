import json
import os
from pathlib import Path

DEFAULT_DATA_DIR = Path.home() / ".task_breakdown"


class JsonStore:
    def __init__(self, data_dir: Path | None = None):
        self.data_dir = data_dir or Path(
            os.environ.get("TASK_DATA_DIR", str(DEFAULT_DATA_DIR))
        )
        self.tasks_dir = self.data_dir / "tasks"
        self.reports_dir = self.data_dir / "reports"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def save_task(self, task_id: str, data: dict) -> Path:
        path = self.tasks_dir / f"{task_id}.json"
        path.write_text(
            json.dumps(data, indent=2, default=str, ensure_ascii=False),
            encoding="utf-8",
        )
        return path

    def load_task(self, task_id: str) -> dict | None:
        path = self.tasks_dir / f"{task_id}.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    def list_tasks(self) -> list[dict]:
        tasks = []
        for path in sorted(self.tasks_dir.glob("*.json")):
            tasks.append(json.loads(path.read_text(encoding="utf-8")))
        return tasks

    def delete_task(self, task_id: str) -> bool:
        path = self.tasks_dir / f"{task_id}.json"
        if path.exists():
            path.unlink()
            report_path = self.reports_dir / f"{task_id}.md"
            if report_path.exists():
                report_path.unlink()
            return True
        return False

    def find_by_prefix(self, prefix: str) -> list[dict]:
        results = []
        prefix_upper = prefix.upper()
        for path in self.tasks_dir.glob("*.json"):
            if path.stem.upper().startswith(prefix_upper):
                results.append(json.loads(path.read_text(encoding="utf-8")))
        return results

    def save_report(self, task_id: str, markdown: str) -> Path:
        path = self.reports_dir / f"{task_id}.md"
        path.write_text(markdown, encoding="utf-8")
        return path

    def load_report(self, task_id: str) -> str | None:
        path = self.reports_dir / f"{task_id}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return None
