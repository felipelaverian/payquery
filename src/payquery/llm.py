"""Talk to Claude: turn a question into SQL, then turn the query result into a short answer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from payquery.config import model_name

SQL_TOOL = {
    "name": "submit_sql",
    "description": "Submit one SQLite query that answers the user's question.",
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "A single read-only SQLite SELECT query."},
            "reasoning": {
                "type": "string",
                "description": "One or two sentences on how the query answers the question.",
            },
        },
        "required": ["sql", "reasoning"],
    },
}

SYSTEM_PROMPT = """You are a careful data analyst at a buy-now-pay-later (BNPL) company.
Write ONE SQLite query that answers the user's question, using only this schema:

{schema}

Rules:
- Only read data: a single SELECT statement (CTEs with WITH are fine). Never modify the database.
- Money is stored in integer cents. Show money in USD, for example ROUND(SUM(amount_cents) / 100.0, 2).
- Dates are 'YYYY-MM-DD' text. Use strftime('%Y-%m', column) to group by month.
- "Late" means status IN ('paid_late', 'overdue'). Installments with status 'scheduled' are not due yet.
- Orders run from 2026-01-01 to 2026-10-31; the data is current as of 2026-11-15.
- Use clear snake_case column names and add ORDER BY when the order matters.
- If the schema cannot answer the question, return one column named cannot_answer with a short reason.

Submit the query with the submit_sql tool."""

ANSWER_PROMPT = """Question: {question}

SQL used:
{sql}

Result ({n_rows} rows in total):
{table}

Answer the question in 2 or 3 plain-English sentences for a business user.
Use only the numbers in the result; do not invent any."""


@dataclass
class GeneratedSQL:
    sql: str
    reasoning: str


class SqlGenerator:
    """Wraps the Anthropic client. Pass a fake client in tests so no API call is made."""

    def __init__(self, schema: str, client: Any = None, model: str | None = None) -> None:
        if client is None:
            import anthropic

            client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self.client = client
        self.model = model or model_name()
        self.system = SYSTEM_PROMPT.format(schema=schema)

    def generate(self, question: str) -> GeneratedSQL:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=self.system,
            tools=[SQL_TOOL],
            tool_choice={"type": "tool", "name": "submit_sql"},  # force structured output
            messages=[{"role": "user", "content": question}],
        )
        for block in response.content:
            if block.type == "tool_use":
                return GeneratedSQL(sql=block.input["sql"].strip(), reasoning=block.input.get("reasoning", ""))
        raise ValueError("The model did not return a SQL query")

    def explain(self, question: str, sql: str, table: str, n_rows: int) -> str:
        prompt = ANSWER_PROMPT.format(question=question, sql=sql, table=table, n_rows=n_rows)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if block.type == "text").strip()
