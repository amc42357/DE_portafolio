"""Optional: validate compose file when Docker CLI is available (matches CI validate-compose)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not shutil.which("docker"), reason="Docker CLI not on PATH")
def test_docker_compose_config_succeeds() -> None:
    r = subprocess.run(
        ["docker", "compose", "-f", "docker-compose.yml", "config"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr
