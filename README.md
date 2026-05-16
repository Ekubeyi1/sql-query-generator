# SQL Query Generator

A terminal application that translates plain-English questions into SQL queries using the Claude API, then executes them against a local MySQL Sakila database and displays the results in a formatted table.

## What It Does

Type a question like _"Which actors appeared in more than 30 films?"_ and the app will:

1. Send your question to Claude with the full Sakila schema as context
2. Receive a valid MySQL SELECT query back
3. Execute that query against your local Sakila database
4. Display the results as a rich, formatted table in the terminal

## How It Works

```
┌─────────────────────────────────────────────────────┐
│  User types a plain-English question in the terminal │
└────────────────────────┬────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│  query_generator.py                                  │
│  • Builds a system prompt containing the full        │
│    Sakila schema (16 tables)                         │
│  • Sends the question + schema to Claude             │
│    (claude-opus-4-7) via the Anthropic Python SDK    │
│  • Uses prompt caching on the schema block so        │
│    repeat calls cost ~10% of the normal token price  │
└────────────────────────┬────────────────────────────┘
                         │  raw SQL string
                         ▼
┌─────────────────────────────────────────────────────┐
│  database.py                                         │
│  • Validates the query is a SELECT statement         │
│  • Connects to the local MySQL Sakila database       │
│  • Executes the query and returns column names +     │
│    result rows                                       │
└────────────────────────┬────────────────────────────┘
                         │  (columns, rows)
                         ▼
┌─────────────────────────────────────────────────────┐
│  display.py                                          │
│  • Renders the SQL with syntax highlighting          │
│  • Renders results as a formatted Rich table         │
└─────────────────────────────────────────────────────┘
```

### Prompt Caching

The Sakila schema is ~2,000 tokens of stable content sent with every request. By marking it with `cache_control: {"type": "ephemeral"}`, the first request writes the schema to Anthropic's prompt cache and all subsequent requests in the same session read from it at roughly 10% of the normal input-token cost — a significant saving for interactive use.

### Safety

Claude is instructed in the system prompt to only generate SELECT queries. `database.py` adds a second check that rejects any non-SELECT SQL before it reaches the database. If Claude determines a question cannot be answered with the Sakila schema, it returns a message prefixed with `ERROR:` and the app displays it cleanly without attempting execution.

## Project Structure

```
sql-query-generator/
├── main.py              # Entry point — REPL loop
├── query_generator.py   # Claude API integration
├── database.py          # MySQL connection and query execution
├── display.py           # Rich-based terminal output
├── config.py            # Your credentials (excluded from git)
├── config.example.py    # Credential template (safe to commit)
├── requirements.txt     # Python dependencies
└── .gitignore
```

## Prerequisites

- Python 3.10+
- MySQL 8.x with the [Sakila sample database](https://dev.mysql.com/doc/sakila/en/) installed
- An [Anthropic API key](https://console.anthropic.com)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Install the Sakila database

Download the Sakila schema and data from the [MySQL documentation site](https://dev.mysql.com/doc/index-other.html) and import it:

```bash
mysql -u root -p < sakila-schema.sql
mysql -u root -p < sakila-data.sql
```

### 3. Configure credentials

Copy the example config and fill in your values:

```bash
cp config.example.py config.py
```

Then edit `config.py`:

```python
ANTHROPIC_API_KEY = "sk-ant-..."   # from console.anthropic.com
DB_HOST     = "localhost"
DB_PORT     = 3306
DB_NAME     = "sakila"
DB_USER     = "root"
DB_PASSWORD = "your-mysql-password"
```

`config.py` is listed in `.gitignore` and will never be committed.

### 4. Run the app

```bash
python main.py
```

## Example Session

```
╭──────────────────────────────────────────────────────╮
│  SQL Query Generator                                  │
│  Powered by Claude · Connected to Sakila              │
│                                                       │
│  Type a question in plain English and get a SQL       │
│  query back. Type exit or quit to leave.              │
╰──────────────────────────────────────────────────────╯

Your question: Which customers have spent the most money?

╭─ Generated SQL ───────────────────────────────────────╮
│  SELECT c.customer_id,                                │
│         c.first_name,                                 │
│         c.last_name,                                  │
│         SUM(p.amount) AS total_spent                  │
│  FROM customer c                                      │
│  JOIN payment p ON c.customer_id = p.customer_id      │
│  GROUP BY c.customer_id, c.first_name, c.last_name    │
│  ORDER BY total_spent DESC                            │
│  LIMIT 10                                             │
╰───────────────────────────────────────────────────────╯

╭────────────────────────────────────────────────────────╮
│ customer_id │ first_name │ last_name  │ total_spent    │
├─────────────┼────────────┼────────────┼────────────────┤
│ 526         │ KARL       │ SEAL       │ 221.55         │
│ 148         │ ELEANOR    │ HUNT       │ 216.54         │
│ ...                                                    │
╰────────────────────────────────────────────────────────╯
10 rows returned.
```

## Dependencies

| Package                  | Purpose                                     |
|--------------------------|---------------------------------------------|
| `anthropic`              | Official Anthropic Python SDK for Claude    |
| `mysql-connector-python` | MySQL database driver                       |
| `rich`                   | Terminal formatting, tables, syntax highlighting |
