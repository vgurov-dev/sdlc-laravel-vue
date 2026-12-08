"""Tests for validate-traceability.py."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "validate-traceability.py"


def run_self_test() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--self-test"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def test_validate_traceability_self_test_passes() -> None:
    result = run_self_test()
    assert result.returncode == 0, result.stderr or result.stdout
