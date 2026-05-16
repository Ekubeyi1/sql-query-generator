"""Terminal display helpers using Rich."""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich import box

console = Console()


def show_sql(sql: str) -> None:
    """Render the generated SQL with syntax highlighting."""
    syntax = Syntax(sql, "sql", theme="monokai", word_wrap=True)
    console.print(Panel(syntax, title="[bold cyan]Generated SQL[/bold cyan]", border_style="cyan"))


def show_results(columns: list[str], rows: list[tuple]) -> None:
    """Render query results as a formatted Rich table."""
    if not rows:
        console.print("[yellow]Query executed successfully — no rows returned.[/yellow]")
        return

    table = Table(
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta",
        border_style="bright_blue",
        row_styles=["", "dim"],
    )

    for col in columns:
        table.add_column(col, overflow="fold")

    for row in rows:
        table.add_row(*[str(value) if value is not None else "NULL" for value in row])

    row_word = "row" if len(rows) == 1 else "rows"
    console.print(table)
    console.print(f"[bold green]{len(rows)} {row_word} returned.[/bold green]")


def show_error(message: str) -> None:
    """Render an error message."""
    console.print(Panel(f"[bold red]{message}[/bold red]", title="Error", border_style="red"))


def show_banner() -> None:
    """Print the application banner."""
    console.print(
        Panel(
            "[bold cyan]SQL Query Generator[/bold cyan]\n"
            "[dim]Powered by Claude · Connected to Sakila[/dim]\n\n"
            "Type a question in plain English and get a SQL query back.\n"
            "Type [bold]exit[/bold] or [bold]quit[/bold] to leave.",
            border_style="bright_blue",
        )
    )
