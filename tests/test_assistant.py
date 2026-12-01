import os

from fakes import FakeClient, text_response, tool_response

from payquery.assistant import ask
from payquery.config import load_env
from payquery.db import schema_sql
from payquery.llm import SqlGenerator

MERCHANT_SQL = "SELECT category, COUNT(*) AS merchants FROM merchants GROUP BY category ORDER BY category"


def test_question_becomes_sql_result_and_answer(conn):
    client = FakeClient(tool_response(MERCHANT_SQL), text_response("There are 3 merchants in each category."))
    answer = ask("How many merchants per category?", conn, SqlGenerator(schema_sql(), client=client))

    assert answer.result.columns == ["category", "merchants"]
    assert answer.result.rows[0] == ("Beauty", 3)
    assert answer.answer.startswith("There are 3")


def test_the_prompt_includes_the_schema_and_forces_the_tool(conn):
    client = FakeClient(tool_response(MERCHANT_SQL), text_response("ok"))
    ask("How many merchants per category?", conn, SqlGenerator(schema_sql(), client=client, model="test-model"))

    first_request = client.requests[0]
    assert "CREATE TABLE installments" in first_request["system"]
    assert first_request["tool_choice"] == {"type": "tool", "name": "submit_sql"}
    assert first_request["model"] == "test-model"
    assert "Beauty" in client.requests[1]["messages"][0]["content"]  # the result is sent to the answer step


def test_load_env_does_not_override_real_variables(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("PAYQUERY_MODEL=from-file\nPAYQUERY_DB=from-file.db\n# comment\n")
    monkeypatch.setenv("PAYQUERY_MODEL", "from-shell")
    monkeypatch.delenv("PAYQUERY_DB", raising=False)
    load_env(env_file)

    assert os.environ["PAYQUERY_MODEL"] == "from-shell"
    assert os.environ["PAYQUERY_DB"] == "from-file.db"
