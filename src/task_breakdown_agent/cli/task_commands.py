import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from task_breakdown_agent.services.task_service import TaskService

console = Console()


def _get_service() -> TaskService:
    return TaskService()


def add() -> None:
    """タスクを登録し、対話型の細分化セッションを開始する。"""
    console.print(Panel("[bold]新しいタスクを作成[/bold]", style="blue"))

    title = typer.prompt("タスク名")
    description = typer.prompt("説明 (何をする必要があるか)")
    deadline = typer.prompt("期日 (任意)", default="")
    goal = typer.prompt("ゴール (何が達成されれば完了か)", default="")

    service = _get_service()
    task = service.create_task(
        title=title,
        description=description,
        deadline=deadline or None,
        goal=goal or None,
    )

    console.print(f"\n[green]タスクを作成しました: {task.id}[/green]")

    from task_breakdown_agent.services.breakdown_service import BreakdownService

    breakdown_service = BreakdownService(service)
    breakdown_service.run_full_breakdown(task)


def list_tasks() -> None:
    """全タスクの一覧を表示する。"""
    service = _get_service()
    tasks = service.list_tasks()

    if not tasks:
        console.print("[yellow]タスクがありません。[/yellow]")
        return

    table = Table(title="タスク一覧")
    table.add_column("ID", style="cyan", max_width=10)
    table.add_column("タイトル", style="bold")
    table.add_column("ステータス")
    table.add_column("期日")
    table.add_column("作成日")

    status_styles = {
        "pending": "[yellow]未着手[/yellow]",
        "clarifying": "[blue]確認中[/blue]",
        "broken_down": "[green]細分化済[/green]",
    }

    for task in tasks:
        table.add_row(
            task.id[:8] + "...",
            task.title,
            status_styles.get(task.status, task.status),
            task.deadline or "-",
            task.created_at.strftime("%Y-%m-%d %H:%M"),
        )

    console.print(table)


def show(
    task_id: str = typer.Argument(help="タスクID またはプレフィクス"),
) -> None:
    """タスクの詳細と細分化結果を表示する。"""
    service = _get_service()

    try:
        resolved_id = service.resolve_task_id(task_id)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    bundle = service.get_task_bundle(resolved_id)
    if bundle is None:
        console.print(f"[red]タスクが見つかりません: {task_id}[/red]")
        raise typer.Exit(1)

    from task_breakdown_agent.models import Task, TaskBreakdown

    task = Task.model_validate(bundle["task"])

    console.print(Panel(f"[bold]{task.title}[/bold]", style="blue"))
    console.print(f"[bold]ID:[/bold] {task.id}")
    console.print(f"[bold]説明:[/bold] {task.description}")
    console.print(f"[bold]期日:[/bold] {task.deadline or '-'}")
    console.print(f"[bold]ゴール:[/bold] {task.goal or '-'}")
    console.print(f"[bold]ステータス:[/bold] {task.status}")
    console.print(f"[bold]作成日:[/bold] {task.created_at.strftime('%Y-%m-%d %H:%M')}")

    if bundle.get("breakdown"):
        breakdown = TaskBreakdown.model_validate(bundle["breakdown"])
        if breakdown.subtasks:
            console.print()
            table = Table(title="サブタスク")
            table.add_column("#", style="bold", width=4)
            table.add_column("タイトル", style="cyan")
            table.add_column("説明")
            table.add_column("見積", justify="right")
            table.add_column("依存", justify="center")

            for st in breakdown.subtasks:
                deps = (
                    ", ".join(f"#{d}" for d in st.dependencies)
                    if st.dependencies
                    else "-"
                )
                time_str = f"{st.estimated_minutes}分" if st.estimated_minutes else "?"
                table.add_row(
                    str(st.order), st.title, st.description, time_str, deps
                )

            console.print(table)


def breakdown(
    task_id: str = typer.Argument(help="タスクID またはプレフィクス"),
) -> None:
    """タスクのAI細分化を実行（または再実行）する。"""
    service = _get_service()

    try:
        resolved_id = service.resolve_task_id(task_id)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    task = service.get_task(resolved_id)
    if task is None:
        console.print(f"[red]タスクが見つかりません: {task_id}[/red]")
        raise typer.Exit(1)

    from task_breakdown_agent.services.breakdown_service import BreakdownService

    breakdown_service = BreakdownService(service)
    breakdown_service.run_full_breakdown(task)


def report(
    task_id: str = typer.Argument(help="タスクID またはプレフィクス"),
) -> None:
    """タスクのMarkdownレポートを表示する。"""
    service = _get_service()

    try:
        resolved_id = service.resolve_task_id(task_id)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    from task_breakdown_agent.services.report_service import ReportService

    report_service = ReportService(service)
    report_service.show_report(resolved_id)


def delete(
    task_id: str = typer.Argument(help="タスクID またはプレフィクス"),
) -> None:
    """タスクを削除する。"""
    service = _get_service()

    try:
        resolved_id = service.resolve_task_id(task_id)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    task = service.get_task(resolved_id)
    if task is None:
        console.print(f"[red]タスクが見つかりません: {task_id}[/red]")
        raise typer.Exit(1)

    if not typer.confirm(f"タスク '{task.title}' を削除しますか？"):
        console.print("[dim]キャンセルしました[/dim]")
        raise typer.Exit()

    service.delete_task(resolved_id)
    console.print(f"[green]タスクを削除しました: {task.title}[/green]")
