import pytest

from payquery.db import run_query
from payquery.reports import QUERY_NAMES, load_query, query_title, run_report


def test_every_query_runs_and_returns_rows(conn):
    for report in run_report(conn):
        assert report.result.rows, report.name
        assert report.title


def test_unknown_query_name():
    with pytest.raises(KeyError):
        load_query("drop_everything")


def test_monthly_volume_matches_a_simple_total(conn):
    total_orders = run_query(conn, "SELECT COUNT(*) FROM orders").rows[0][0]
    monthly = run_report(conn, ["monthly_order_volume"])[0].result
    assert sum(row[1] for row in monthly.rows) == total_orders
    assert len(monthly.rows) == 10  # January to October 2026


def test_late_rate_is_a_percentage(conn):
    rows = run_report(conn, ["late_payment_rate_by_month"])[0].result.rows
    assert all(0 <= late_rate <= 100 for *_, late_rate in rows)


def test_top_merchants_are_sorted(conn):
    rows = run_report(conn, ["top_merchants_by_gmv"])[0].result.rows
    gmv = [row[3] for row in rows]
    assert len(rows) == 5
    assert gmv == sorted(gmv, reverse=True)


def test_overdue_exposure_matches_installments(conn):
    expected = run_query(conn, "SELECT SUM(amount_cents) FROM installments WHERE status = 'overdue'").rows[0][0]
    rows = run_report(conn, ["overdue_exposure_by_country"])[0].result.rows
    assert round(sum(row[3] for row in rows), 2) == round(expected / 100, 2)


def test_titles_come_from_the_first_comment():
    assert query_title("-- Hello world\nSELECT 1;") == "Hello world"
    assert all(load_query(name).startswith("--") for name in QUERY_NAMES)
