"""
Tests for cross-cloud health check module.
"""

import pytest
from monitoring.health_checks.multi_cloud_health import (
    HealthCheckResult, run_all_checks, check_aws_health, check_azure_health, check_gcp_health
)


class TestHealthCheckResult:

    def test_result_stores_provider(self):
        r = HealthCheckResult(provider="aws", service="eks", status="healthy", latency_ms=42.5)
        assert r.provider == "aws"

    def test_result_stores_service(self):
        r = HealthCheckResult(provider="azure", service="aks", status="healthy", latency_ms=10.0)
        assert r.service == "aks"

    def test_result_stores_status(self):
        r = HealthCheckResult(provider="gcp", service="gke", status="unhealthy", latency_ms=0.0)
        assert r.status == "unhealthy"

    def test_result_has_checked_at(self):
        r = HealthCheckResult(provider="aws", service="rds", status="healthy", latency_ms=5.0)
        assert r.checked_at is not None


class TestRunAllChecks:

    def test_empty_config_returns_summary(self):
        report = run_all_checks({})
        assert "summary" in report
        assert "results" in report

    def test_empty_config_zero_checks(self):
        report = run_all_checks({})
        assert report["summary"]["total_checks"] == 0

    def test_empty_config_healthy_overall(self):
        report = run_all_checks({})
        assert report["summary"]["overall_status"] == "healthy"

    def test_summary_has_required_keys(self):
        report = run_all_checks({})
        summary = report["summary"]
        assert "total_checks" in summary
        assert "healthy" in summary
        assert "unhealthy" in summary
        assert "overall_status" in summary
        assert "checked_at" in summary

    def test_check_aws_health_empty_config(self):
        results = check_aws_health({})
        assert isinstance(results, list)
        assert len(results) == 0

    def test_check_azure_health_empty_config(self):
        results = check_azure_health({})
        assert isinstance(results, list)

    def test_check_gcp_health_empty_config(self):
        results = check_gcp_health({})
        assert isinstance(results, list)
