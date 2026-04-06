"""Contract checks for Debezium connector JSON (no running cluster)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_CONFIG_KEYS = frozenset(
    {
        "connector.class",
        "database.hostname",
        "database.port",
        "database.user",
        "database.password",
        "database.dbname",
        "topic.prefix",
        "table.include.list",
        "plugin.name",
        "slot.name",
    }
)


def test_connector_json_loads_and_matches_debezium_contract() -> None:
    path = ROOT / "scripts" / "connector.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data.get("name") == "cdc-demo-connector"
    cfg = data.get("config")
    assert isinstance(cfg, dict)
    missing = REQUIRED_CONFIG_KEYS - cfg.keys()
    assert not missing, f"Missing connector config keys: {missing}"
    assert cfg["connector.class"] == "io.debezium.connector.postgresql.PostgresConnector"
    assert cfg["plugin.name"] == "pgoutput"
    assert "public.customers" in cfg["table.include.list"]
    assert "public.orders" in cfg["table.include.list"]
