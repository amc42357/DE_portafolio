"""Sanity checks on bundled SQL (no database required)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_schema_sql_defines_expected_tables() -> None:
    sql = (ROOT / "postgres" / "init" / "01-schema.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE customers" in sql
    assert "CREATE TABLE orders" in sql
    assert "REFERENCES customers" in sql
    assert "INSERT INTO customers" in sql
