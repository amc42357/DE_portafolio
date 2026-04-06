from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_stream_job_compiles() -> None:
    path = ROOT / "streaming_job" / "stream_to_minio.py"
    src = path.read_text(encoding="utf-8")
    compile(src, str(path), "exec")
