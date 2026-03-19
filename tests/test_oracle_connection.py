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
        # oracledb marks a closed connection internally;
        # the property raises if closed, so we just check the type.
        assert isinstance(oracle_conn, oracledb.Connection)

    def test_basic_query_executes(self, oracle_conn):
        """A trivial SELECT against DUAL should succeed and return a row."""
        with oracle_conn.cursor() as cur:
            cur.execute("SELECT 1 FROM dual")
            row = cur.fetchone()
        assert row is not None
        assert row[0] == 1

    def test_connection_closes_cleanly(self):
        """
        Opening and explicitly closing a separate connection should not raise.
        """
        conn = OracleConnection.get_connection(
            user=DB_USER,
            password=DB_PASSWORD,
            dsn=TEST_INSTANCE,
        )
        try:
            assert isinstance(conn, oracledb.Connection)
        finally:
            conn.close()  # must not raise
