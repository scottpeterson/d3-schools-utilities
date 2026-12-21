"""The alias generator must reproduce the committed aliases.csv exactly."""

import csv
import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "generate_aliases_csv.py"


def _load_generator():
    spec = importlib.util.spec_from_file_location("generate_aliases_csv", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generator_output_matches_committed_aliases():
    gen = _load_generator()
    rows, _ = gen.build_aliases(gen.DATA_DIR / "schools.csv")
    with open(gen.DATA_DIR / "aliases.csv", encoding="utf-8", newline="") as f:
        committed = list(csv.DictReader(f))
    generated = [{k: row[k] for k in gen.FIELDNAMES} for row in rows]
    missing = [r for r in committed if r not in generated]
    extra = [r for r in generated if r not in committed]
    assert (missing, extra) == ([], [])
    assert generated == committed
