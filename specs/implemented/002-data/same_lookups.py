"""Check that a change adds only the three new spellings of spec 002.

Usage: same_lookups.py save FILE, then after the change: same_lookups.py compare FILE
"""

import csv
import json
import sys
from pathlib import Path

import d3_schools
from d3_schools import SchoolRegistry

NEW = {"union (n.y.)", "mt. st. mary (n.y.)", "st._joseph-s_(maine)"}
DATA = Path(d3_schools.__file__).parent / "data"


def lookups(names):
    registry = SchoolRegistry()
    sources = {"", *registry.variant_types}
    with open(DATA / "source_aliases.csv", encoding="utf-8", newline="") as f:
        sources |= {row["variant_type"] for row in csv.DictReader(f)}
    return {
        f"{source}|{name}": [s.ncaa_id for s in [registry.find(name, source=source)] if s]
        for source in sorted(sources)
        for name in names
    }


def all_names():
    names = set(NEW)
    for file in ("schools.csv", "aliases.csv", "source_aliases.csv"):
        with open(DATA / file, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                names.update(v for k, v in row.items() if v and k not in ("ncaa_id", "region"))
    return sorted(names)


command, path = sys.argv[1], Path(sys.argv[2])
if command == "save":
    path.write_text(json.dumps(lookups(all_names())), encoding="utf-8")
else:
    old = json.loads(path.read_text(encoding="utf-8"))
    new = lookups(sorted({k.split("|", 1)[1] for k in old}))
    added = set(all_names()) - {k.split("|", 1)[1] for k in old}
    different = {k.split("|", 1)[1] for k in old if old[k] != new.get(k)}
    ok = different == NEW and not added and len(old) > 10_000
    print(f"{len(old)} lookups. Different: {sorted(different)}. Other new names: {sorted(added)}")
    print("ok" if ok else "FAILED")
    sys.exit(0 if ok else 1)
