from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Project root (parent of tests/)
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture
def raw_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    import scripts.bootstrap_data as bd

    d = tmp_path / "raw"
    monkeypatch.setattr(bd, "RAW", d)
    return d


def test_write_initial_creates_parquet(raw_dir: Path) -> None:
    import scripts.bootstrap_data as bd

    bd.write_initial()
    files = list(raw_dir.glob("*.parquet"))
    assert len(files) == 1
    assert files[0].name == "batch_001.parquet"


def test_write_append_second_batch(raw_dir: Path) -> None:
    import scripts.bootstrap_data as bd

    bd.write_initial()
    bd.write_append()
    assert len(list(raw_dir.glob("*.parquet"))) == 2
