"""The full flow: question -> SQL (Claude) -> result (SQLite) -> answer (Claude)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from payquery.db import QueryResult, run_query
from payquery.formatting import format_table
from payquery.llm import SqlGenerator

ROWS_SENT_TO_MODEL = 30


@dataclass
class Answer:
    question: str
    sql: str
    reasoning: str
    result: QueryResult
    answer: str


def ask(question: str, conn: sqlite3.Connection, generator: SqlGenerator) -> Answer:
    generated = generator.generate(question)
    result = run_query(conn, generated.sql)
    table = format_table(result, max_rows=ROWS_SENT_TO_MODEL)
    answer = generator.explain(question, generated.sql, table, len(result.rows))
    return Answer(question, generated.sql, generated.reasoning, result, answer)
