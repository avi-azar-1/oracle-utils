import os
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
