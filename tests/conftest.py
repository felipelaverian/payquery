import pytest

from payquery.db import connect, create_database


@pytest.fixture(scope="session")
def db_path(tmp_path_factory):
    return create_database(tmp_path_factory.mktemp("data") / "test.db", seed=42)


@pytest.fixture()
def conn(db_path):
    connection = connect(db_path)
    yield connection
    connection.close()
