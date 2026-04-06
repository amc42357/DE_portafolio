"""Shell helper for Connect REST must stay non-interactive (CI/local)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_register_script_posts_connector() -> None:
    script = (ROOT / "scripts" / "register_connector.sh").read_text(encoding="utf-8")
    assert "curl" in script
    assert "CONNECT_URL" in script
    assert "cdc-demo-connector" in script
    assert "-X POST" in script
    assert "connector.json" in script
