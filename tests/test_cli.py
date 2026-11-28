from payquery.cli import main


def test_init_report_and_sql(tmp_path, capsys):
    db = str(tmp_path / "cli.db")
    assert main(["--db", db, "init-db"]) == 0
    assert main(["--db", db, "report", "top_merchants_by_gmv"]) == 0
    assert "Top 5 merchants" in capsys.readouterr().out
    assert main(["--db", db, "sql", "SELECT COUNT(*) AS n FROM merchants"]) == 0
    assert "15" in capsys.readouterr().out


def test_missing_database(tmp_path, capsys):
    assert main(["--db", str(tmp_path / "nope.db"), "report"]) == 1
    assert "init-db" in capsys.readouterr().err
