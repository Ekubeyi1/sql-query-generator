"""MySQL connection, query validation, and execution for the Sakila database."""

import mysql.connector
import config


def get_connection():
    """Return an open MySQL connection to the configured Sakila database."""
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
    )


def run_query(sql: str) -> tuple[list[str], list[tuple]]:
    """
    Execute *sql* and return (column_names, rows).

    Raises:
        mysql.connector.Error  – on any MySQL error.
        ValueError             – if the query is not a SELECT statement.
    """
    normalized = sql.strip().upper()
    if not normalized.startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed.")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        return columns, rows
    finally:
        conn.close()
