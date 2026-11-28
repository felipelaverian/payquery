"""Create the SQLite database and run queries against it."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

from payquery.seed import generate


@dataclass
class QueryResult:
    columns: list[str]
    rows: list[tuple]


def schema_sql() -> str:
    return files("payquery").joinpath("schema.sql").read_text(encoding="utf-8")


def connect(path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_database(path: str | Path, seed: int = 42) -> Path:
    """Build a fresh database with the schema and fictitious data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)

    data = generate(seed=seed)
    with connect(path) as conn:
        conn.executescript(schema_sql())
        conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", data.customers)
        conn.executemany("INSERT INTO merchants VALUES (?, ?, ?)", data.merchants)
        conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", data.orders)
        conn.executemany("INSERT INTO installments VALUES (?, ?, ?, ?, ?, ?, ?)", data.installments)
    conn.close()
    return path


def run_query(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> QueryResult:
    cursor = conn.execute(sql, params)
    columns = [col[0] for col in cursor.description or []]
    return QueryResult(columns=columns, rows=cursor.fetchall())
