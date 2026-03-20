"""
Tests validating CI/CD pipeline configurations for GitHub Actions, Azure Pipelines, and GCP Cloud Build.
Verifies pipeline structure, required stages, and deployment targets without running live pipelines.
"""

import pytest
import yaml
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
CICD_ROOT = REPO_ROOT / "cicd"


class TestGitHubActionsAWS:

    @pytest.fixture(autouse=True)
    def load_pipeline(self):
        pipeline_path = CICD_ROOT / "github-actions" / "deploy-aws.yml"
        with open(pipeline_path) as f:
            self.pipeline = yaml.safe_load(f)

    def test_pipeline_file_exists(self):
        assert (CICD_ROOT / "github-actions" / "deploy-aws.yml").exists()

    def test_pipeline_has_jobs(self):
        assert "jobs" in self.pipeline

    def test_pipeline_has_lint_job(self):
        assert "lint" in self.pipeline["jobs"]

    def test_pipeline_has_build_job(self):
        assert "build" in self.pipeline["jobs"]

    def test_pipeline_has_deploy_job(self):
        assert "deploy" in self.pipeline["jobs"]

    def test_lint_job_runs_pytest(self):
        steps = self.pipeline["jobs"]["lint"]["steps"]
        step_texts = [str(s) for s in steps]
        assert any("pytest" in t for t in step_texts)

    def test_build_job_depends_on_lint(self):
        needs = self.pipeline["jobs"]["build"].get("needs")
        assert needs == "lint" or (isinstance(needs, list) and "lint" in needs)

    def test_deploy_job_depends_on_build(self):
        needs = self.pipeline["jobs"]["deploy"].get("needs")
        assert needs == "build" or (isinstance(needs, list) and "build" in needs)

    def test_pipeline_triggers_on_main_push(self):
        # PyYAML parses bare `on:` as Python True (boolean alias for 'on')
        trigger_block = self.pipeline.get("on") or self.pipeline.get(True, {})
        assert "push" in trigger_block
        branches = trigger_block["push"].get("branches", [])
        assert "main" in branches


class TestAzurePipelines:

    @pytest.fixture(autouse=True)
    def load_pipeline(self):
        pipeline_path = CICD_ROOT / "azure-pipelines" / "azure-pipelines.yml"
        with open(pipeline_path) as f:
            self.pipeline = yaml.safe_load(f)

    def test_pipeline_file_exists(self):
        assert (CICD_ROOT / "azure-pipelines" / "azure-pipelines.yml").exists()

    def test_pipeline_has_stages(self):
        assert "stages" in self.pipeline

    def test_pipeline_has_test_stage(self):
        stage_names = [s["stage"] for s in self.pipeline["stages"]]
        assert "Test" in stage_names

    def test_pipeline_has_build_stage(self):
        stage_names = [s["stage"] for s in self.pipeline["stages"]]
        assert "Build" in stage_names

    def test_pipeline_has_deploy_stage(self):
        stage_names = [s["stage"] for s in self.pipeline["stages"]]
        assert "Deploy" in stage_names

    def test_pipeline_triggers_on_main(self):
        trigger = self.pipeline.get("trigger", {})
        branches = trigger.get("branches", {}).get("include", [])
        assert "main" in branches


class TestGCPCloudBuild:

    @pytest.fixture(autouse=True)
    def load_pipeline(self):
        pipeline_path = CICD_ROOT / "cloud-build" / "cloudbuild.yaml"
        with open(pipeline_path) as f:
            self.pipeline = yaml.safe_load(f)

    def test_pipeline_file_exists(self):
        assert (CICD_ROOT / "cloud-build" / "cloudbuild.yaml").exists()

    def test_pipeline_has_steps(self):
        assert "steps" in self.pipeline
        assert len(self.pipeline["steps"]) > 0

    def test_pipeline_has_test_step(self):
        step_ids = [s.get("id", "") for s in self.pipeline["steps"]]
        assert "test" in step_ids

    def test_pipeline_has_build_step(self):
        step_ids = [s.get("id", "") for s in self.pipeline["steps"]]
        assert "build" in step_ids

    def test_pipeline_has_push_step(self):
        step_ids = [s.get("id", "") for s in self.pipeline["steps"]]
        assert "push" in step_ids

    def test_pipeline_has_deploy_step(self):
        step_ids = [s.get("id", "") for s in self.pipeline["steps"]]
        assert "deploy" in step_ids

    def test_pipeline_has_substitutions(self):
        assert "substitutions" in self.pipeline

    def test_pipeline_has_region_substitution(self):
        subs = self.pipeline.get("substitutions", {})
        assert "_REGION" in subs
