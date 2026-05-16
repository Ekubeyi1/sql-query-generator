"""
SQL Query Generator — entry point.

Run with:
    python main.py
"""

import anthropic
import mysql.connector

import display
import query_generator
import database


def main() -> None:
    display.show_banner()

    while True:
        try:
            question = display.console.input("\n[bold yellow]Your question:[/bold yellow] ").strip()
        except (KeyboardInterrupt, EOFError):
            display.console.print("\n[dim]Goodbye![/dim]")
            break

        if not question:
            continue

        if question.lower() in {"exit", "quit"}:
            display.console.print("[dim]Goodbye![/dim]")
            break

        # 1. Generate SQL
        display.console.print("[dim]Generating SQL…[/dim]")
        try:
            sql = query_generator.generate_sql(question)
        except anthropic.APIError as exc:
            display.show_error(f"Claude API error: {exc}")
            continue

        # 2. Check for schema error from the model
        if sql.startswith("ERROR:"):
            display.show_error(sql)
            continue

        display.show_sql(sql)

        # 3. Run query
        try:
            columns, rows = database.run_query(sql)
        except ValueError as exc:
            display.show_error(str(exc))
            continue
        except mysql.connector.Error as exc:
            display.show_error(f"MySQL error: {exc}")
            continue

        # 4. Display results
        display.show_results(columns, rows)


if __name__ == "__main__":
    main()
