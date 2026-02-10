from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn

from task_breakdown_agent.llm.client import GeminiClient
from task_breakdown_agent.models import Task, TaskBreakdown
from task_breakdown_agent.models.clarification import ClarificationSession
from task_breakdown_agent.services.task_service import TaskService

console = Console()

REPORT_SYSTEM_PROMPT = """\
あなたはテクニカルライターです。タスクとその細分化結果を元に、\
整理されたMarkdownレポートを生成してください。

レポートは以下の構成にすること:
1. タイトル (H1)
2. 概要セクション: タスクの目的、期日、ゴール
3. 確認事項まとめ: Q&Aの要約テーブル（Q&Aがある場合）
4. サブタスク一覧: 各サブタスクの詳細（番号、タイトル、説明、見積時間、依存関係）
5. タイムライン: サブタスク一覧のサマリーテーブル（#、タイトル、見積時間、依存）
6. 合計見積時間
7. 注意事項やアドバイス（あれば）

プロフェッショナルで実用的なプロジェクト計画ドキュメントとして作成すること。
markdownのみを出力し、余計な前置きは不要。
"""


def _build_report_prompt(
    task: Task,
    breakdown: TaskBreakdown,
    clarification: ClarificationSession | None,
) -> str:
    parts = [
        f"タスク名: {task.title}",
        f"説明: {task.description}",
        f"期日: {task.deadline or '未設定'}",
        f"ゴール: {task.goal or '未設定'}",
        f"作成日: {task.created_at.strftime('%Y-%m-%d %H:%M')}",
    ]

    if clarification and clarification.rounds:
        parts.append("\n--- Q&A ---")
        for round_questions in clarification.rounds:
            for q in round_questions:
                parts.append(f"Q: {q.question}")
                parts.append(f"A: {q.answer or '未回答'}")

    if breakdown.subtasks:
        parts.append("\n--- サブタスク ---")
        for st in breakdown.subtasks:
            deps = ", ".join(f"#{d}" for d in st.dependencies) if st.dependencies else "なし"
            parts.append(
                f"#{st.order} {st.title}: {st.description} "
                f"(見積: {st.estimated_minutes}分, 依存: {deps})"
            )

        total_minutes = sum(st.estimated_minutes or 0 for st in breakdown.subtasks)
        hours, mins = divmod(total_minutes, 60)
        parts.append(f"\n合計見積時間: {hours}時間{mins}分")

    parts.append("\nこの情報を元にMarkdownレポートを生成してください。")
    return "\n".join(parts)


class ReportService:
    def __init__(self, task_service: TaskService):
        self.task_service = task_service

    def generate_report(self, task_id: str) -> Path | None:
        bundle = self.task_service.get_task_bundle(task_id)
        if bundle is None:
            return None

        task = Task.model_validate(bundle["task"])
        breakdown_data = bundle.get("breakdown")
        if not breakdown_data:
            return None

        breakdown = TaskBreakdown.model_validate(breakdown_data)

        clarification = None
        if bundle.get("clarification"):
            clarification = ClarificationSession.model_validate(
                bundle["clarification"]
            )

        llm = GeminiClient()

        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]レポートを生成中..."),
            transient=True,
        ) as progress:
            progress.add_task("report", total=None)
            markdown = llm.generate(
                prompt=_build_report_prompt(task, breakdown, clarification),
                system_instruction=REPORT_SYSTEM_PROMPT,
            )

        report_path = self.task_service.store.save_report(task_id, markdown)
        return report_path

    def show_report(self, task_id: str) -> None:
        md = self.task_service.store.load_report(task_id)
        if md is None:
            console.print("[yellow]レポートがまだ生成されていません。[/yellow]")
            console.print(
                f"[dim]先にタスクを細分化してください: task-breakdown breakdown {task_id[:8]}[/dim]"
            )
            return
        console.print(Markdown(md))
        console.print(
            f"\n[dim]ファイル: {self.task_service.store.reports_dir / f'{task_id}.md'}[/dim]"
        )
