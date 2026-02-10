import typer
from rich.console import Console
from rich.table import Table

from task_breakdown_agent.llm.schemas import GeneratedQuestion
from task_breakdown_agent.models import SubTask

console = Console()


def present_questions_and_collect_answers(
    questions: list[GeneratedQuestion],
) -> list[dict]:
    answers = []
    for i, q in enumerate(questions, 1):
        console.print(f"\n[bold yellow]質問 {i}:[/bold yellow] {q.question}")

        for j, choice in enumerate(q.choices, 1):
            console.print(f"  [cyan]{j}.[/cyan] {choice}")
        free_text_idx = len(q.choices) + 1
        console.print(f"  [cyan]{free_text_idx}.[/cyan] その他（自由入力）")

        while True:
            raw = typer.prompt(f"選択 (1-{free_text_idx})")
            try:
                selection = int(raw)
                if 1 <= selection <= free_text_idx:
                    break
            except ValueError:
                pass
            console.print(f"[red]1〜{free_text_idx}の数字を入力してください[/red]")

        if selection <= len(q.choices):
            answer = q.choices[selection - 1]
        else:
            answer = typer.prompt("回答を入力してください")

        answers.append({"question": q.question, "answer": answer})
        console.print(f"  [green]→ {answer}[/green]")

    return answers


def display_subtasks(subtasks: list[SubTask]) -> None:
    table = Table(title="タスク細分化結果", show_lines=True)
    table.add_column("#", style="bold", width=4)
    table.add_column("タイトル", style="bold cyan")
    table.add_column("説明")
    table.add_column("見積時間", justify="right")
    table.add_column("依存", justify="center")

    for st in subtasks:
        deps = (
            ", ".join(f"#{d}" for d in st.dependencies) if st.dependencies else "-"
        )
        time_str = f"{st.estimated_minutes}分" if st.estimated_minutes else "?"
        table.add_row(str(st.order), st.title, st.description, time_str, deps)

    console.print(table)

    total_minutes = sum(st.estimated_minutes or 0 for st in subtasks)
    hours, mins = divmod(total_minutes, 60)
    console.print(
        f"\n[bold]合計見積時間:[/bold] {hours}時間{mins}分 ({len(subtasks)}サブタスク)"
    )
