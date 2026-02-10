import typer

from task_breakdown_agent.cli.task_commands import (
    add,
    breakdown,
    delete,
    list_tasks,
    report,
    show,
)

app = typer.Typer(
    name="task-breakdown",
    help="AI-powered task breakdown agent - 複雑なタスクを実行可能な単位に細分化",
    no_args_is_help=True,
)

app.command(name="add")(add)
app.command(name="list")(list_tasks)
app.command(name="show")(show)
app.command(name="breakdown")(breakdown)
app.command(name="report")(report)
app.command(name="delete")(delete)
