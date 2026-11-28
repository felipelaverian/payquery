"""Command line: payquery init-db | report | sql."""

from __future__ import annotations

import argparse
import os
import sys

from payquery.db import connect, create_database, run_query
from payquery.formatting import format_table
from payquery.reports import QUERY_NAMES, run_report

DEFAULT_DB = os.environ.get("PAYQUERY_DB", "data/payquery.db")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="payquery", description="Analytics for a BNPL payments database")
    parser.add_argument("--db", default=DEFAULT_DB, help=f"database path (default: {DEFAULT_DB})")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init-db", help="create the database with fictitious data")
    init.add_argument("--seed", type=int, default=42)

    report = sub.add_parser("report", help="run the hand-written business queries")
    report.add_argument("names", nargs="*", metavar="NAME", help=f"default: all. Options: {', '.join(QUERY_NAMES)}")

    sql = sub.add_parser("sql", help="run your own SQL query")
    sql.add_argument("query")
    return parser


def main(argv: list[str] | None = None) -> int:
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
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
