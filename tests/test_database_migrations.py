"""
Tests for database migration utilities and SQL schema correctness.
"""

import pytest
from pathlib import Path
from databases.sql.migrations import get_connection_string, MigrationRunner

REPO_ROOT = Path(__file__).parent.parent
SQL_DIR = REPO_ROOT / "databases" / "sql"


class TestGetConnectionString:

    def test_unknown_provider_raises_value_error(self):
        with pytest.raises(ValueError, match="Unknown cloud provider"):
            get_connection_string("oracle")

    def test_aws_provider_reads_correct_env_var(self, monkeypatch):
        monkeypatch.setenv("AWS_RDS_CONNECTION_STRING", "postgresql://user:pass@host/db")
        result = get_connection_string("aws")
        assert result == "postgresql://user:pass@host/db"

    def test_azure_provider_reads_correct_env_var(self, monkeypatch):
        monkeypatch.setenv("AZURE_POSTGRES_CONNECTION_STRING", "postgresql://user:pass@azure/db")
        result = get_connection_string("azure")
        assert result == "postgresql://user:pass@azure/db"

    def test_gcp_provider_reads_correct_env_var(self, monkeypatch):
        monkeypatch.setenv("GCP_CLOUD_SQL_CONNECTION_STRING", "postgresql://user:pass@gcp/db")
        result = get_connection_string("gcp")
        assert result == "postgresql://user:pass@gcp/db"

    def test_missing_env_var_raises_environment_error(self, monkeypatch):
        monkeypatch.delenv("AWS_RDS_CONNECTION_STRING", raising=False)
        with pytest.raises(EnvironmentError):
            get_connection_string("aws")


class TestSQLSchema:

    def test_schema_file_exists(self):
        assert (SQL_DIR / "schema.sql").exists()

    def test_schema_creates_contacts_table(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "CREATE TABLE IF NOT EXISTS contacts" in content

    def test_schema_creates_campaigns_table(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "CREATE TABLE IF NOT EXISTS campaigns" in content

    def test_schema_creates_interactions_table(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "CREATE TABLE IF NOT EXISTS interactions" in content

    def test_schema_has_indexes(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "CREATE INDEX" in content

    def test_schema_uses_uuid_primary_keys(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "uuid_generate_v4()" in content

    def test_schema_has_status_constraint(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "CHECK (status IN" in content

    def test_schema_has_updated_at_trigger(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "update_updated_at" in content

    def test_schema_supports_jsonb(self):
        """Schema uses JSONB for metadata — PostgreSQL-specific, cloud-compatible."""
        content = (SQL_DIR / "schema.sql").read_text()
        assert "JSONB" in content

    def test_schema_has_campaign_contacts_junction(self):
        content = (SQL_DIR / "schema.sql").read_text()
        assert "campaign_contacts" in content


class TestMigrationRunnerInit:

    def test_migration_runner_requires_connection_string(self):
        runner = MigrationRunner("postgresql://fake/db")
        assert runner.connection_string == "postgresql://fake/db"

    def test_migration_runner_sets_migrations_dir(self):
        runner = MigrationRunner("postgresql://fake/db")
        assert runner.migrations_dir.name == "migrations"
