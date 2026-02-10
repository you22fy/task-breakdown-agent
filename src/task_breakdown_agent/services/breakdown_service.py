from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from ulid import ULID

from task_breakdown_agent.cli.interactive import (
    display_subtasks,
    present_questions_and_collect_answers,
)
from task_breakdown_agent.llm.client import GeminiClient
from task_breakdown_agent.llm.prompts import (
    BREAKDOWN_SYSTEM_PROMPT,
    CLARIFICATION_SYSTEM_PROMPT,
    build_breakdown_prompt,
    build_clarification_prompt,
)
from task_breakdown_agent.llm.schemas import (
    BreakdownResponse,
    ClarificationResponse,
)
from task_breakdown_agent.models import (
    SubTask,
    Task,
    TaskBreakdown,
    TaskStatus,
)
from task_breakdown_agent.models.clarification import (
    ClarificationSession,
    ClarifyingQuestion,
)
from task_breakdown_agent.services.task_service import TaskService

console = Console()

MAX_CLARIFICATION_ROUNDS = 3


class BreakdownService:
    def __init__(self, task_service: TaskService):
        self.task_service = task_service
        self.llm = GeminiClient()

    def run_clarification(self, task: Task) -> tuple[ClarificationSession, list[dict]]:
        session = ClarificationSession(task_id=task.id)
        all_qa: list[dict] = []

        self.task_service.update_task_status(task.id, TaskStatus.CLARIFYING)

        for round_num in range(MAX_CLARIFICATION_ROUNDS):
            with Progress(
                SpinnerColumn(),
                TextColumn("[bold blue]タスクを分析中..."),
                transient=True,
            ) as progress:
                progress.add_task("analyzing", total=None)
                raw = self.llm.generate(
                    prompt=build_clarification_prompt(task, all_qa or None),
                    system_instruction=CLARIFICATION_SYSTEM_PROMPT,
                    response_schema=ClarificationResponse,
                )

            response = ClarificationResponse.model_validate_json(raw)

            if not response.needs_more_info or not response.questions:
                console.print(f"[dim]分析完了: {response.reasoning}[/dim]")
                session.is_complete = True
                break

            console.print(f"\n[bold]追加情報が必要です[/bold] ({response.reasoning})")

            answers = present_questions_and_collect_answers(response.questions)
            all_qa.extend(answers)

            round_questions = [
                ClarifyingQuestion(
                    question=a["question"],
                    choices=[
                        c
                        for q in response.questions
                        if q.question == a["question"]
                        for c in q.choices
                    ],
                    answer=a["answer"],
                )
                for a in answers
            ]
            session.rounds.append(round_questions)
            self.task_service.save_clarification(task.id, session)

        session.is_complete = True
        self.task_service.save_clarification(task.id, session)
        return session, all_qa

    def generate_breakdown(
        self, task: Task, qa_pairs: list[dict]
    ) -> list[SubTask]:
        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]タスクを細分化中..."),
            transient=True,
        ) as progress:
            progress.add_task("breakdown", total=None)
            raw = self.llm.generate(
                prompt=build_breakdown_prompt(task, qa_pairs),
                system_instruction=BREAKDOWN_SYSTEM_PROMPT,
                response_schema=BreakdownResponse,
            )

        response = BreakdownResponse.model_validate_json(raw)

        console.print(f"\n[bold green]概要:[/bold green] {response.summary}")
        if response.notes:
            console.print(f"[dim]注意: {response.notes}[/dim]")

        subtasks = []
        for gen_st in response.subtasks:
            dep_strs = [str(d) for d in gen_st.dependencies]
            subtask = SubTask(
                id=str(ULID()),
                parent_task_id=task.id,
                title=gen_st.title,
                description=gen_st.description,
                estimated_minutes=gen_st.estimated_minutes,
                dependencies=dep_strs,
                order=gen_st.order,
            )
            subtasks.append(subtask)

        return subtasks

    def run_full_breakdown(self, task: Task) -> TaskBreakdown:
        console.print(
            f"\n[bold]タスク '{task.title}' の細分化を開始します[/bold]\n"
        )

        session, qa_pairs = self.run_clarification(task)

        subtasks = self.generate_breakdown(task, qa_pairs)

        display_subtasks(subtasks)

        breakdown = TaskBreakdown(
            task_id=task.id,
            clarification_session=session,
            subtasks=subtasks,
        )
        self.task_service.save_breakdown(task.id, breakdown)
        self.task_service.update_task_status(task.id, TaskStatus.BROKEN_DOWN)

        # レポート自動生成
        from task_breakdown_agent.services.report_service import ReportService

        report_service = ReportService(self.task_service)
        report_path = report_service.generate_report(task.id)
        if report_path:
            breakdown.markdown_report_path = str(report_path)
            self.task_service.save_breakdown(task.id, breakdown)
            console.print(f"\n[green]レポートを保存しました: {report_path}[/green]")

        return breakdown
