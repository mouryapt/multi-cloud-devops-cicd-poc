"""
Database migration runner for multi-cloud CRM.
Runs SQL migrations against PostgreSQL (AWS RDS / Azure DB / GCP Cloud SQL).
"""

import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class MigrationRunner:
    """Runs SQL migration files in order against a PostgreSQL database."""

    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.migrations_dir = Path(__file__).parent / "migrations"

    def get_connection(self):
        """Return a psycopg2 connection. Lazy import to allow testing without DB."""
        import psycopg2
        return psycopg2.connect(self.connection_string)

    def ensure_migrations_table(self, conn):
        """Create the migrations tracking table if it doesn't exist."""
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version VARCHAR(255) PRIMARY KEY,
                    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """)
        conn.commit()

    def get_applied_migrations(self, conn) -> set:
        """Return the set of already-applied migration versions."""
        with conn.cursor() as cur:
            cur.execute("SELECT version FROM schema_migrations ORDER BY version")
            return {row[0] for row in cur.fetchall()}

    def run(self, dry_run: bool = False) -> list:
        """
        Run all pending migrations.
        Returns list of applied migration filenames.
        """
        conn = self.get_connection()
        applied = []
        try:
            self.ensure_migrations_table(conn)
            already_applied = self.get_applied_migrations(conn)

            migration_files = sorted(self.migrations_dir.glob("*.sql")) if self.migrations_dir.exists() else []

            for migration_file in migration_files:
                version = migration_file.stem
                if version in already_applied:
                    logger.info(f"Skipping already-applied migration: {version}")
                    continue

                logger.info(f"Applying migration: {version}")
                sql = migration_file.read_text()

                if not dry_run:
                    with conn.cursor() as cur:
                        cur.execute(sql)
                        cur.execute(
                            "INSERT INTO schema_migrations (version) VALUES (%s)",
                            (version,)
                        )
                    conn.commit()

                applied.append(version)
                logger.info(f"Applied migration: {version}")

        finally:
            conn.close()

        return applied


def get_connection_string(cloud_provider: str) -> str:
    """
    Build connection string from environment variables.
    Supports aws, azure, gcp as cloud_provider values.
    """
    provider_env_map = {
        "aws": "AWS_RDS_CONNECTION_STRING",
        "azure": "AZURE_POSTGRES_CONNECTION_STRING",
        "gcp": "GCP_CLOUD_SQL_CONNECTION_STRING",
    }
    env_var = provider_env_map.get(cloud_provider)
    if not env_var:
        raise ValueError(f"Unknown cloud provider: {cloud_provider}. Must be aws, azure, or gcp.")
    conn_str = os.environ.get(env_var)
    if not conn_str:
        raise EnvironmentError(f"Environment variable {env_var} is not set.")
    return conn_str
