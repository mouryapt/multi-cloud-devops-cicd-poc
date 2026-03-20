"""
Tests validating Terraform module structure across AWS, Azure, and GCP.
These tests verify IaC completeness without requiring live cloud credentials.
"""

import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
TF_ROOT = REPO_ROOT / "terraform"


class TestAWSTerraformStructure:

    def test_aws_main_tf_exists(self):
        assert (TF_ROOT / "aws" / "main.tf").exists()

    def test_aws_variables_tf_exists(self):
        assert (TF_ROOT / "aws" / "variables.tf").exists()

    def test_aws_main_contains_vpc_resource(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert "aws_vpc" in content

    def test_aws_main_contains_rds_resource(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert "aws_db_instance" in content

    def test_aws_main_contains_dynamodb_resource(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert "aws_dynamodb_table" in content

    def test_aws_main_contains_eks_resource(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert "aws_eks_cluster" in content

    def test_aws_variables_has_environment(self):
        content = (TF_ROOT / "aws" / "variables.tf").read_text()
        assert 'variable "environment"' in content

    def test_aws_variables_has_region(self):
        content = (TF_ROOT / "aws" / "variables.tf").read_text()
        assert 'variable "region"' in content

    def test_aws_variables_has_db_name(self):
        content = (TF_ROOT / "aws" / "variables.tf").read_text()
        assert 'variable "db_name"' in content

    def test_aws_variables_has_cluster_size(self):
        content = (TF_ROOT / "aws" / "variables.tf").read_text()
        assert 'variable "cluster_size"' in content

    def test_aws_main_has_s3_backend(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert 'backend "s3"' in content

    def test_aws_main_has_outputs(self):
        content = (TF_ROOT / "aws" / "main.tf").read_text()
        assert "output" in content


class TestAzureTerraformStructure:

    def test_azure_main_tf_exists(self):
        assert (TF_ROOT / "azure" / "main.tf").exists()

    def test_azure_variables_tf_exists(self):
        assert (TF_ROOT / "azure" / "variables.tf").exists()

    def test_azure_main_contains_resource_group(self):
        content = (TF_ROOT / "azure" / "main.tf").read_text()
        assert "azurerm_resource_group" in content

    def test_azure_main_contains_aks_resource(self):
        content = (TF_ROOT / "azure" / "main.tf").read_text()
        assert "azurerm_kubernetes_cluster" in content

    def test_azure_main_contains_postgres_resource(self):
        content = (TF_ROOT / "azure" / "main.tf").read_text()
        assert "azurerm_postgresql_flexible_server" in content

    def test_azure_main_contains_cosmosdb_resource(self):
        content = (TF_ROOT / "azure" / "main.tf").read_text()
        assert "azurerm_cosmosdb_account" in content

    def test_azure_variables_has_environment(self):
        content = (TF_ROOT / "azure" / "variables.tf").read_text()
        assert 'variable "environment"' in content

    def test_azure_main_has_azurerm_backend(self):
        content = (TF_ROOT / "azure" / "main.tf").read_text()
        assert 'backend "azurerm"' in content


class TestGCPTerraformStructure:

    def test_gcp_main_tf_exists(self):
        assert (TF_ROOT / "gcp" / "main.tf").exists()

    def test_gcp_variables_tf_exists(self):
        assert (TF_ROOT / "gcp" / "variables.tf").exists()

    def test_gcp_main_contains_vpc_resource(self):
        content = (TF_ROOT / "gcp" / "main.tf").read_text()
        assert "google_compute_network" in content

    def test_gcp_main_contains_gke_resource(self):
        content = (TF_ROOT / "gcp" / "main.tf").read_text()
        assert "google_container_cluster" in content

    def test_gcp_main_contains_cloud_sql(self):
        content = (TF_ROOT / "gcp" / "main.tf").read_text()
        assert "google_sql_database_instance" in content

    def test_gcp_main_contains_firestore(self):
        content = (TF_ROOT / "gcp" / "main.tf").read_text()
        assert "google_firestore_database" in content

    def test_gcp_variables_has_environment(self):
        content = (TF_ROOT / "gcp" / "variables.tf").read_text()
        assert 'variable "environment"' in content

    def test_gcp_main_has_gcs_backend(self):
        content = (TF_ROOT / "gcp" / "main.tf").read_text()
        assert 'backend "gcs"' in content


class TestCrossCloudConsistency:

    def test_all_three_providers_have_environment_variable(self):
        """All three Terraform modules must define the same 'environment' variable."""
        for provider in ["aws", "azure", "gcp"]:
            content = (TF_ROOT / provider / "variables.tf").read_text()
            assert 'variable "environment"' in content, f"Missing environment variable in {provider}"

    def test_all_three_providers_have_cluster_size_or_count(self):
        """All three providers should parameterise cluster node count."""
        for provider in ["aws", "azure", "gcp"]:
            content = (TF_ROOT / provider / "variables.tf").read_text()
            assert "cluster_size" in content, f"Missing cluster_size variable in {provider}"

    def test_all_three_providers_have_environment_validation(self):
        """All three providers should validate environment values."""
        for provider in ["aws", "azure", "gcp"]:
            content = (TF_ROOT / provider / "variables.tf").read_text()
            assert "validation" in content, f"Missing validation block in {provider}"
