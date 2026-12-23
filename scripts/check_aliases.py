#!/usr/bin/env python3
"""Check that the package resolves the school spellings that d3-bball-npi uses.

Reads the 12 alias tables and the master school list of a d3-bball-npi checkout.
Exits 1 when a result differs from the expected result below.

Usage:
    python scripts/check_aliases.py /path/to/d3-bball-npi
"""

import ast
import csv
import sys
from pathlib import Path
from typing import Dict, Optional

from d3_schools import School, SchoolRegistry

# (file, dict name, variant_type)
TABLES = [
    ("myapp/d3hoops_games_scraper.py", "TEAM_NAME_ALIASES", "d3hoops"),
    ("d3hoops_schedule_scraper.py", "aliases", "d3hoops"),
    ("build_sport_records.py", "D3HOOPS_SPELLINGS", "d3hoops"),
    ("update_d3hoops_poll_sheet.py", "ALIASES", "d3hoops"),
    ("validate_historical_completeness.py", "NCAA_TO_PROJECT_ALIASES", "stats_ncaa"),
    ("scrape_directors_cup.py", "NACDA_ALIASES", "directors_cup"),
    ("myapp/score_scrapers/team_name_resolver.py", "MANUAL_ALIASES", "score_feeds"),
    ("myapp/polls.py", "ALIASES", "polls"),
    ("create_preseason_poll_report.py", "POLL_ALIASES", "polls"),
    ("build_sport_transfers.py", "SHORT", "transfers"),
    ("myapp/soccer/teams.py", "SOURCE_ALIASES", "massey_soccer"),
    ("myapp/ice_hockey.py", "CODES", "uscho"),
]
MASTER_LIST = "myapp/data/D3 Schools Name Mapping.csv"
MASTER_COLUMNS = [
    "Display",
    "Massey",
    "d3hoops",
    "stats.NCAA.org",
    "NCAA Championship Manual",
    "Former Display",
]

# The package has no such school.
EXPECTED_UNRESOLVED = {
    "cheyney university",
    "cmsv",
    "daniel webster",
    "florida international university",
    "frostburg st.",
    "louisiana college",
    "penn",
    "penn state york",
    "rocky mountain college",
    "saint michael's college",
    "southern vermont",
    "trinity christian college",
    "u of rio grande",
}
# The spelling resolves and the table's value for it does not.
EXPECTED_VALUE_UNRESOLVED = {"muw", "St. Joseph (CT)", "Bridgewater (VA)"}
# Two schools use this name.
EXPECTED_MASTER_UNRESOLVED = {"Hobart & Smith"}


def read_table(path: Path, name: str) -> Dict[str, str]:
    """The dict assigned to `name` in a Python file, without importing the file."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
        else:
            continue
        named = any(isinstance(t, ast.Name) and t.id == name for t in targets)
        if named and isinstance(node.value, ast.Dict):
            return ast.literal_eval(node.value)
    raise SystemExit(f"{path}: no dict named {name}")


def school_of(registry: SchoolRegistry, name: str, source: str) -> Optional[School]:
    return registry.find(name) or registry.find(name, source=source)


def report(label: str, found: set, expected: set) -> bool:
    """Print a set of names. True when it equals the expected set."""
    print(f"{label}: {len(found)}")
    for name in sorted(found - expected):
        print(f"  not expected: {name}")
    for name in sorted(expected - found):
        print(f"  expected and not found: {name}")
    return found == expected


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    root = Path(sys.argv[1]).expanduser()
    registry = SchoolRegistry()

    entries = 0
    spellings = set()
    unresolved = set()
    value_unresolved = set()
    conflicts = []
    for file, name, source in TABLES:
        table = read_table(root / file, name)
        entries += len(table)
        for key, value in table.items():
            spelling = key.lower()
            spellings.add(spelling)
            school = school_of(registry, spelling, source)
            if school is None:
                unresolved.add(spelling)
                continue
            target = school_of(registry, value, source)
            if target is None:
                value_unresolved.add(key)
                print(f"value does not resolve: {file}: {key!r} = {value!r}")
            elif target.ncaa_id != school.ncaa_id:
                conflicts.append((file, key, value))
                print(f"conflict: {file}: {key!r} = {value!r}")

    master_unresolved = set()
    with open(root / MASTER_LIST, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for column in MASTER_COLUMNS:
                for cell in row[column].split("|"):
                    cell = cell.strip()
                    if cell and cell != "-" and registry.find(cell) is None:
                        master_unresolved.add(cell)

    print(f"{len(TABLES)} tables, {entries} entries, {len(spellings)} spellings")
    print(f"conflicts: {len(conflicts)}")
    results = [
        not conflicts,
        report("spellings that do not resolve", unresolved, EXPECTED_UNRESOLVED),
        report("values that do not resolve", value_unresolved, EXPECTED_VALUE_UNRESOLVED),
        report("master list names that do not resolve", master_unresolved, EXPECTED_MASTER_UNRESOLVED),
    ]
    print("PASS" if all(results) else "FAIL")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
