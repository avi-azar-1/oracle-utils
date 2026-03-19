import os
import pytest
import oracledb
from dotenv import load_dotenv
from oracle_connection import OracleConnection

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
TEST_INSTANCE = os.getenv("TEST_INSTANCE")


@pytest.fixture(scope="module")
def oracle_conn():
    """
    Module-scoped fixture that opens a connection before all tests
    in this module and closes it afterwards.
    """
    conn = OracleConnection.get_connection(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=TEST_INSTANCE,
    )
    yield conn
    conn.close()


class TestOracleConnection:

    def test_connection_is_open(self, oracle_conn):
        """Connection object should be valid and not closed."""
        assert oracle_conn is not None
        assert isinstance(oracle_conn, oracledb.Connection)

    def test_connection_closes_cleanly(self):
        """Opening and explicitly closing a separate connection should not raise."""
        conn = OracleConnection.get_connection(
            user=DB_USER,
            password=DB_PASSWORD,
            dsn=TEST_INSTANCE,
        )
        try:
            assert isinstance(conn, oracledb.Connection)
        finally:
            conn.close()  # must not raise


class TestExecuteQuery:

    def test_no_params(self, oracle_conn):
        """SELECT with no bind params should return the expected row."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT 1 FROM dual",
        )
        assert rows == [(1,)]

    def test_named_bind_param(self, oracle_conn):
        """Named bind style (:name) should return the bound value unchanged."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT :val FROM dual",
            {"val": 42},
        )
        assert rows == [(42,)]

    def test_positional_bind_param(self, oracle_conn):
        """Positional bind style (:1) should return the bound value unchanged."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT :1 FROM dual",
            [99],
        )
        assert rows == [(99,)]

    def test_multiple_named_params(self, oracle_conn):
        """Multiple named bind params should all resolve correctly."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT :a + :b FROM dual",
            {"a": 3, "b": 7},
        )
        assert rows == [(10,)]

    def test_string_param(self, oracle_conn):
        """String bind params should be returned as-is without modification."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT :val FROM dual",
            {"val": "hello"},
        )
        assert rows == [("hello",)]

    def test_no_rows_returned(self, oracle_conn):
        """A WHERE clause that matches nothing should return an empty list."""
        rows = OracleConnection.execute_query(
            oracle_conn,
            "SELECT 1 FROM dual WHERE 1 = :flag",
            {"flag": 0},
        )
        assert rows == []

    def test_invalid_params_type_raises(self, oracle_conn):
        """Passing an unsupported params type should raise TypeError."""
        with pytest.raises(TypeError):
            OracleConnection.execute_query(
                oracle_conn,
                "SELECT 1 FROM dual",
                params="not-a-valid-type",  # type: ignore[arg-type]
            )
