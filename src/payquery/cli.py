"""Command line: payquery init-db | report | sql | ask."""

from __future__ import annotations

import argparse
import os
import sys

from payquery.config import db_path, has_api_key, load_env
from payquery.db import connect, create_database, run_query, schema_sql
from payquery.formatting import format_table
from payquery.reports import QUERY_NAMES, run_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="payquery", description="Analytics for a BNPL payments database")
    parser.add_argument("--db", default=db_path(), help="database path (default: %(default)s)")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init-db", help="create the database with fictitious data")
    init.add_argument("--seed", type=int, default=42)

    report = sub.add_parser("report", help="run the hand-written business queries")
    report.add_argument("names", nargs="*", metavar="NAME", help=f"default: all. Options: {', '.join(QUERY_NAMES)}")

    sql = sub.add_parser("sql", help="run your own SQL query")
    sql.add_argument("query")

    ask = sub.add_parser("ask", help="ask a question in plain English; Claude writes the SQL")
    ask.add_argument("question")
    return parser


def _ask(conn, question: str) -> int:
    if not has_api_key():
        print("Set ANTHROPIC_API_KEY in your .env file first (see .env.example).", file=sys.stderr)
        return 1
    from payquery.assistant import ask
    from payquery.llm import SqlGenerator

    answer = ask(question, conn, SqlGenerator(schema=schema_sql()))
    print(f"\nQuestion: {answer.question}\n")
    print(f"SQL:\n{answer.sql}\n")
    print(f"Why: {answer.reasoning}\n")
    print(format_table(answer.result))
    print(f"\nAnswer: {answer.answer}")
    return 0


def main(argv: list[str] | None = None) -> int:
    load_env()
    args = build_parser().parse_args(argv)

    if args.command == "init-db":
        path = create_database(args.db, seed=args.seed)
        print(f"Database created at {path}")
        return 0

    if not os.path.exists(args.db):
        print(f"No database at {args.db}. Run: payquery init-db", file=sys.stderr)
        return 1

    conn = connect(args.db)
    try:
        if args.command == "report":
            try:
                reports = run_report(conn, args.names or None)
            except KeyError as error:
                print(error.args[0], file=sys.stderr)
                return 2
            for report in reports:
                print(f"\n## {report.title}\n")
                print(format_table(report.result))
        elif args.command == "sql":
            print(format_table(run_query(conn, args.query)))
        elif args.command == "ask":
            return _ask(conn, args.question)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
