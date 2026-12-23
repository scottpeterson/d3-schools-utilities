#!/usr/bin/env python3
"""Check the player name functions against the rosters and box scores of d3-bball-npi.

Each name that is on its roster once must match itself. Each box score line must
match the same player as join_to_roster in d3-bball-npi. Exits 1 on a difference.

Usage:
    uv run --with beautifulsoup4 python scripts/check_players.py /path/to/d3-bball-npi
"""

import csv
import os
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
from typing import Dict, List, Tuple

from d3_schools.players import match_player, player_key

LAST_DATE = "20261222"
MIN_LINES = 5000
WORKERS = 4


def read_rosters(path: Path) -> Dict[str, List[str]]:
    """The names on each team's roster, in file order."""
    rosters: Dict[str, List[str]] = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            rosters[row["Team"]].append(row["Name"])
    return dict(rosters)


def check_rosters(root: Path) -> int:
    """Match each roster name with its own roster. Returns the number of failures."""
    files = sorted((root / "myapp/data").rglob("rosters.csv"))
    rows = repeated = failures = 0
    for path in files:
        for team, names in read_rosters(path).items():
            by_key = defaultdict(list)
            for name in names:
                by_key[player_key(name)].append(name)
            times = Counter(names)
            for name in names:
                rows += 1
                result = match_player(name, by_key[player_key(name)])
                if times[name] > 1:
                    repeated += 1
                    expected = None
                else:
                    expected = (name, 0)
                if result != expected:
                    failures += 1
                    print(f"roster: {path.parent}: {team}: {name!r} gives {result}")
    print(f"rosters: {len(files)} files, {rows} rows, {repeated} repeated rows, {failures} failures")
    return failures if rows else 1


def start_worker(root: str) -> None:
    sys.path.insert(0, root)


def check_box(job: Tuple[str, Dict[str, List[str]]]) -> Tuple[int, int, List[str]]:
    """One box score: the worker's process ID, its lines, and each difference."""
    from myapp.box_score_players import join_to_roster, name_key, parse_player_box

    path, rosters = job
    keys = {team: {name_key(n) for n in names} for team, names in rosters.items()}
    lines = 0
    differences = []
    for box in parse_player_box(Path(path).read_text(encoding="utf-8", errors="replace")):
        box_keys = [name_key(p.name) for p in box.players]
        shared = {team: sum(k in names for k in box_keys) for team, names in keys.items()}
        team = max(shared, key=lambda t: shared[t])
        if shared[team] < 4:
            continue
        roster = rosters[team]
        on_roster = set(roster)
        for player in box.players:
            lines += 1
            joined, _ = join_to_roster({name_key(player.name): player}, roster)
            name = next(iter(joined))
            expected = name if name in on_roster else None
            result = match_player(player.name, roster, weakest_rule=4)
            actual = result[0] if result else None
            if actual != expected:
                differences.append(
                    f"box score: {Path(path).name}: {team}: {player.name!r} "
                    f"gives {actual!r}, and join_to_roster gives {expected!r}"
                )
    return os.getpid(), lines, differences


def check_box_scores(root: Path) -> int:
    """Compare each player line with join_to_roster. Returns the number of failures."""
    season = root / "myapp/data/mbb/2027"
    rosters = read_rosters(season / "rosters.csv")
    files = sorted((season / "boxscores").glob("*.html"), key=lambda p: p.name)[::6]
    files = [p for p in files if p.name.split("_")[1] <= LAST_DATE]
    jobs = [(str(p), rosters) for p in files]
    with Pool(WORKERS, initializer=start_worker, initargs=(str(root),)) as pool:
        results = pool.map(check_box, jobs, chunksize=8)
        pool.close()
        pool.join()
    lines = sum(r[1] for r in results)
    differences = [d for r in results for d in r[2]]
    for difference in differences:
        print(difference)
    print(f"box scores: {len(files)} files, {lines} lines, {len(differences)} differences")
    print("worker process IDs:", *sorted({r[0] for r in results}))
    if lines < MIN_LINES:
        print(f"read fewer than {MIN_LINES} lines")
        return len(differences) + 1
    return len(differences)


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    root = Path(sys.argv[1]).expanduser().resolve()
    failures = check_rosters(root) + check_box_scores(root)
    print("FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
