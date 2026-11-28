"""Hand-written SQL that answers common business questions."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from importlib.resources import files

from payquery.db import QueryResult, run_query

QUERY_NAMES = [
    "monthly_order_volume",
    "late_payment_rate_by_month",
    "top_merchants_by_gmv",
    "overdue_exposure_by_country",
    "repeat_customers",
]


@dataclass
class Report:
    name: str
    title: str
    result: QueryResult


def load_query(name: str) -> str:
    if name not in QUERY_NAMES:
        raise KeyError(f"Unknown query '{name}'. Options: {', '.join(QUERY_NAMES)}")
    return files("payquery").joinpath("queries", f"{name}.sql").read_text(encoding="utf-8")


def query_title(sql: str) -> str:
    """The first comment line of each .sql file is its title."""
    first_line = sql.strip().splitlines()[0]
    return first_line.removeprefix("--").strip()


def run_report(conn: sqlite3.Connection, names: list[str] | None = None) -> list[Report]:
    reports = []
    for name in names or QUERY_NAMES:
        sql = load_query(name)
        reports.append(Report(name=name, title=query_title(sql), result=run_query(conn, sql)))
    return reports
