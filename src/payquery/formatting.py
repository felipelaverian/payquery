"""Print query results as a plain text table."""

from __future__ import annotations

from payquery.db import QueryResult


def _cell(value: object) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return str(value)


def format_table(result: QueryResult, max_rows: int = 20) -> str:
    if not result.columns:
        return "(no columns)"
    rows = [[_cell(v) for v in row] for row in result.rows[:max_rows]]
    widths = [max(len(col), *(len(r[i]) for r in rows)) if rows else len(col) for i, col in enumerate(result.columns)]
    lines = [
        "  ".join(col.ljust(w) for col, w in zip(result.columns, widths, strict=True)),
        "  ".join("-" * w for w in widths),
    ]
    lines += ["  ".join(cell.ljust(w) for cell, w in zip(r, widths, strict=True)) for r in rows]
    hidden = len(result.rows) - max_rows
    if hidden > 0:
        lines.append(f"... {hidden} more rows")
    if not result.rows:
        lines.append("(no rows)")
    return "\n".join(line.rstrip() for line in lines)
