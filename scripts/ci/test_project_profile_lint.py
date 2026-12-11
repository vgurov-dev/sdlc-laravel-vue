#!/usr/bin/env python3
"""Unit tests for project-profile-lint.py (stdlib only)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "project_profile_lint",
    Path(__file__).with_name("project-profile-lint.py"),
)
assert _SPEC and _SPEC.loader
ppl = importlib.util.module_from_spec(_SPEC)
sys.modules["project_profile_lint"] = ppl
_SPEC.loader.exec_module(ppl)


class ProjectProfileLintTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_compose(self, services: list[str]) -> None:
        svc_block = "\n".join(f"  {s}:\n    image: alpine" for s in services)
        (self.root / "docker-compose.yml").write_text(
            f"services:\n{svc_block}\n",
            encoding="utf-8",
        )

    def _write_ci(self, jobs: list[str]) -> None:
        (self.root / ".github/workflows").mkdir(parents=True)
        job_block = "\n".join(f"  {j}:\n    runs-on: ubuntu-latest\n    steps: []" for j in jobs)
        (self.root / ".github/workflows/ci.yml").write_text(
            f"jobs:\n{job_block}\n",
            encoding="utf-8",
        )

    def _minimal_profile(self) -> str:
        return """
project: demo-app
description: Demo

stack:
  backend: laravel
  frontend: vue-inertia
  app_dir: src
  php_version: "8.4"
  node_version: "22"

compose:
  file: docker-compose.yml
  overrides:
    test: docker-compose.test.yml
  app_service: app
  app_container: app
  node_service: node
  node_container: node
  http_service: nginx
  db_service: db
  required_up: [app, nginx]

ci:
  workflows_dir: .github/workflows
  primary_workflow: ci.yml
  blocking_jobs: [php-quality]

qa:
  testops: none
  smoke_dir: tests/smoke
  health_endpoint: /up
  thresholds:
    axe: {fail_on_impact: [serious, critical], max_violations: 0}
    lighthouse: {performance: 0.8, accessibility: 0.9, lcp_ms: 2500, cls: 0.1, tbt_ms: 300}
"""

    def test_valid_profile_passes(self) -> None:
        self._write_compose(["app", "nginx", "db", "node"])
        (self.root / "docker-compose.test.yml").write_text("services: {}\n", encoding="utf-8")
        self._write_ci(["php-quality"])
        (self.root / "project-profile.yaml").write_text(self._minimal_profile(), encoding="utf-8")
        profile = ppl.load_yaml(self.root / "project-profile.yaml")
        errors = ppl.validate_profile(profile, self.root)
        self.assertEqual(errors, [])

    def test_missing_required_up_service_fails(self) -> None:
        self._write_compose(["app"])
        (self.root / "docker-compose.test.yml").write_text("services: {}\n", encoding="utf-8")
        self._write_ci(["php-quality"])
        (self.root / "project-profile.yaml").write_text(self._minimal_profile(), encoding="utf-8")
        profile = ppl.load_yaml(self.root / "project-profile.yaml")
        errors = ppl.validate_profile(profile, self.root)
        self.assertTrue(any("nginx" in e and "required_up" in e for e in errors))

    def test_blocking_job_missing_in_workflow_fails(self) -> None:
        self._write_compose(["app", "nginx"])
        (self.root / "docker-compose.test.yml").write_text("services: {}\n", encoding="utf-8")
        self._write_ci(["actionlint"])
        (self.root / "project-profile.yaml").write_text(self._minimal_profile(), encoding="utf-8")
        profile = ppl.load_yaml(self.root / "project-profile.yaml")
        errors = ppl.validate_profile(profile, self.root)
        self.assertTrue(any("php-quality" in e and "blocking_jobs" in e for e in errors))

    def test_invalid_project_slug_fails(self) -> None:
        profile = ppl.load_yaml.__wrapped__ if hasattr(ppl.load_yaml, "__wrapped__") else None
        data = {
            "project": "Bad_Slug",
            "description": "x",
            "stack": {
                "backend": "laravel",
                "frontend": "vue-inertia",
                "app_dir": "src",
                "php_version": "8.4",
                "node_version": "22",
            },
            "compose": {
                "file": "docker-compose.yml",
                "app_service": "app",
                "app_container": "app",
                "node_service": "node",
                "node_container": "node",
                "http_service": "nginx",
                "db_service": "db",
                "required_up": ["app"],
            },
            "ci": {
                "workflows_dir": ".github/workflows",
                "blocking_jobs": ["php-quality"],
            },
            "qa": {"testops": "none", "smoke_dir": "tests/smoke", "health_endpoint": "/up"},
        }
        errors = ppl.validate_profile(data, self.root)
        self.assertTrue(any("kebab-case" in e for e in errors))

    def test_health_endpoint_must_start_with_slash(self) -> None:
        data = {
            "project": "demo",
            "description": "x",
            "stack": {
                "backend": "laravel",
                "frontend": "none",
                "app_dir": "src",
                "php_version": "8.4",
                "node_version": "22",
            },
            "compose": {
                "file": "docker-compose.yml",
                "app_service": "app",
                "app_container": "app",
                "node_service": "node",
                "node_container": "node",
                "http_service": "nginx",
                "db_service": "db",
                "required_up": ["app"],
            },
            "ci": {"workflows_dir": ".github/workflows", "blocking_jobs": ["x"]},
            "qa": {"testops": "none", "smoke_dir": "tests/smoke", "health_endpoint": "up"},
        }
        errors = ppl.validate_profile(data, self.root)
        self.assertTrue(any("health_endpoint" in e for e in errors))

    def test_thresholds_required_with_frontend(self) -> None:
        errors: list[str] = []
        ppl.validate_qa_thresholds({}, "vue-inertia", errors)
        self.assertTrue(any("qa.thresholds" in e for e in errors))
        errors = []
        ppl.validate_qa_thresholds({}, "none", errors)
        self.assertEqual(errors, [])

    def test_thresholds_values_checked(self) -> None:
        errors: list[str] = []
        ppl.validate_qa_thresholds({"thresholds": {
            "axe": {"fail_on_impact": ["fatal"], "max_violations": -1},
            "lighthouse": {"performance": 80, "cls": -1}}}, "vue-inertia", errors)
        joined = "\n".join(errors)
        for key in ("fail_on_impact", "max_violations", "performance", "accessibility", "cls"):
            self.assertIn(key, joined)
        errors = []
        ppl.validate_qa_thresholds({"thresholds": {
            "axe": {"fail_on_impact": ["serious", "critical"], "max_violations": 0},
            "lighthouse": {"accessibility": 0.9}}}, "vue-inertia", errors)
        self.assertEqual(errors, [])

    def test_live_project_profile(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        profile_path = repo / "project-profile.yaml"
        if not profile_path.is_file():
            self.skipTest("project-profile.yaml not present")
        profile = ppl.load_yaml(profile_path)
        errors = ppl.validate_profile(profile, repo)
        self.assertEqual(errors, [], msg="\n".join(errors))


if __name__ == "__main__":
    unittest.main()
