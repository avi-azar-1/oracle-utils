import os
from typing import Union
import oracledb
from dotenv import load_dotenv

load_dotenv()

INSTANT_CLIENT_PATH = os.getenv("INSTANT_CLIENT_PATH")
TNS_CONFIG_PATH = os.getenv("TNS_CONFIG_PATH")


class OracleConnection:
    """Utility class for connecting to Oracle DB using oracledb in thick mode."""

    _thick_mode_initialized = False

    @classmethod
    def _init_thick_mode(cls):
        """Initialize thick mode once with the Instant Client libraries."""
        if not cls._thick_mode_initialized:
            if not INSTANT_CLIENT_PATH:
                raise ValueError("INSTANT_CLIENT_PATH is not set in .env")
            oracledb.init_oracle_client(
                lib_dir=INSTANT_CLIENT_PATH,
                config_dir=TNS_CONFIG_PATH,
            )
            cls._thick_mode_initialized = True

    @classmethod
    def get_connection(cls, user: str, password: str, dsn: str) -> oracledb.Connection:
        """
        Create and return an Oracle DB connection in thick mode.

        Args:
            user:     Database username.
            password: Database password.
            dsn:      TNS alias or connection string (e.g. 'MYDB' from tnsnames.ora).

        Returns:
            An oracledb.Connection instance.
        """
        cls._init_thick_mode()
        return oracledb.connect(user=user, password=password, dsn=dsn)

    @classmethod
    def get_connection_pool(
        cls,
        user: str,
        password: str,
        dsn: str,
        min: int = 2,
        max: int = 10,
        increment: int = 1,
    ) -> oracledb.ConnectionPool:
        """
        Create and return an Oracle DB connection pool in thick mode.

        Args:
            user:      Database username.
            password:  Database password.
            dsn:       TNS alias or connection string.
            min:       Minimum number of connections in the pool.
            max:       Maximum number of connections in the pool.
            increment: Number of connections to add when the pool needs to grow.

        Returns:
            An oracledb.ConnectionPool instance.
        """
        cls._init_thick_mode()
        return oracledb.create_pool(
            user=user,
            password=password,
            dsn=dsn,
            min=min,
            max=max,
            increment=increment,
        )

    @staticmethod
    def execute_query(
        conn: oracledb.Connection,
        sql: str,
        params: Union[dict, list, tuple, None] = None,
    ) -> list[tuple]:
        """
        Execute a SQL query on an existing connection and return all rows.

        Injection safety
        ----------------
        Values are NEVER interpolated into the SQL string directly.
        Instead, oracledb bind parameters are used:
          - Named style  → sql="SELECT * FROM t WHERE id = :id",
                           params={"id": 42}
          - Positional   → sql="SELECT * FROM t WHERE id = :1",
                           params=[42]

        The driver sends the SQL template and the parameter values to Oracle
        in separate protocol fields, so Oracle never sees a combined string —
        making injection structurally impossible.

        Args:
            conn:   An active oracledb.Connection.
            sql:    SQL statement with bind placeholders (:name or :1).
                    Never build this string with user-supplied values.
            params: Bind values — dict for named style, list/tuple for
                    positional style. Pass None (default) for queries with
                    no parameters.

        Returns:
            A list of row tuples. Empty list if the query returns no rows.

        Raises:
            oracledb.DatabaseError: On any Oracle or network error.
            TypeError:              If params is an unsupported type.

        Example:
            rows = OracleConnection.execute_query(
                conn,
                "SELECT name FROM employees WHERE dept_id = :dept_id",
                {"dept_id": 10},
            )
        """
        if params is not None and not isinstance(params, (dict, list, tuple)):
            raise TypeError(
                f"params must be a dict, list, or tuple, got {type(params).__name__}"
            )

        with conn.cursor() as cur:
            cur.execute(sql, params or [])
            return cur.fetchall()

