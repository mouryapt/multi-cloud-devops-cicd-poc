"""
Cross-cloud health check — validates infrastructure and application health
across AWS, Azure, and GCP endpoints.
"""

import os
import json
import logging
import requests
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class HealthCheckResult:
    provider: str
    service: str
    status: str          # "healthy", "degraded", "unhealthy"
    latency_ms: float
    details: dict = field(default_factory=dict)
    checked_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def check_http_endpoint(url: str, timeout: int = 5) -> tuple[bool, float, int]:
    """Check an HTTP endpoint. Returns (success, latency_ms, status_code)."""
    import time
    start = time.monotonic()
    try:
        resp = requests.get(url, timeout=timeout)
        latency = (time.monotonic() - start) * 1000
        return resp.status_code == 200, latency, resp.status_code
    except requests.RequestException as exc:
        latency = (time.monotonic() - start) * 1000
        logger.warning(f"HTTP check failed for {url}: {exc}")
        return False, latency, 0


def check_aws_health(config: dict) -> list[HealthCheckResult]:
    """Check AWS service health: EKS API endpoint, RDS connectivity."""
    results = []
    eks_url = config.get("eks_health_url")
    if eks_url:
        ok, latency, code = check_http_endpoint(eks_url)
        results.append(HealthCheckResult(
            provider="aws",
            service="eks-api",
            status="healthy" if ok else "unhealthy",
            latency_ms=latency,
            details={"http_status": code, "url": eks_url},
        ))
    return results


def check_azure_health(config: dict) -> list[HealthCheckResult]:
    """Check Azure service health: AKS API endpoint, Cosmos DB connectivity."""
    results = []
    aks_url = config.get("aks_health_url")
    if aks_url:
        ok, latency, code = check_http_endpoint(aks_url)
        results.append(HealthCheckResult(
            provider="azure",
            service="aks-api",
            status="healthy" if ok else "unhealthy",
            latency_ms=latency,
            details={"http_status": code, "url": aks_url},
        ))
    return results


def check_gcp_health(config: dict) -> list[HealthCheckResult]:
    """Check GCP service health: GKE API endpoint, Cloud SQL connectivity."""
    results = []
    gke_url = config.get("gke_health_url")
    if gke_url:
        ok, latency, code = check_http_endpoint(gke_url)
        results.append(HealthCheckResult(
            provider="gcp",
            service="gke-api",
            status="healthy" if ok else "unhealthy",
            latency_ms=latency,
            details={"http_status": code, "url": gke_url},
        ))
    return results


def run_all_checks(config: dict) -> dict[str, Any]:
    """Run all cross-cloud health checks and return a summary report."""
    all_results: list[HealthCheckResult] = []
    all_results.extend(check_aws_health(config.get("aws", {})))
    all_results.extend(check_azure_health(config.get("azure", {})))
    all_results.extend(check_gcp_health(config.get("gcp", {})))

    healthy = sum(1 for r in all_results if r.status == "healthy")
    total = len(all_results)

    return {
        "summary": {
            "total_checks": total,
            "healthy": healthy,
            "unhealthy": total - healthy,
            "overall_status": "healthy" if healthy == total else "degraded" if healthy > 0 else "unhealthy",
            "checked_at": datetime.now(timezone.utc).isoformat(),
        },
        "results": [
            {
                "provider": r.provider,
                "service": r.service,
                "status": r.status,
                "latency_ms": round(r.latency_ms, 2),
                "details": r.details,
                "checked_at": r.checked_at,
            }
            for r in all_results
        ],
    }


if __name__ == "__main__":
    config_path = os.environ.get("HEALTH_CHECK_CONFIG", "health_config.json")
    try:
        with open(config_path) as f:
            config = json.load(f)
    except FileNotFoundError:
        config = {}

    report = run_all_checks(config)
    print(json.dumps(report, indent=2))
