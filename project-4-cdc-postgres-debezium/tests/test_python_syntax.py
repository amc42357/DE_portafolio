"""Compile Python modules without importing third-party deps at import time."""

from __future__ import annotations

import compileall
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_seed_mutations_compiles() -> None:
    path = ROOT / "scripts" / "seed_mutations.py"
    compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_print_consumer_compiles() -> None:
    path = ROOT / "consumer" / "print_consumer.py"
    compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_script_directories_bytecode_compile() -> None:
    """Catches stray .py under scripts/ or consumer/ if added later."""
    assert compileall.compile_dir(ROOT / "scripts", quiet=1)
    assert compileall.compile_dir(ROOT / "consumer", quiet=1)
