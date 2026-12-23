<!-- ste-allow: NPI, CSV -->

# 001: Shared player names and complete school aliases

Status: Done
Repository: d3-schools-utilities (`~/projects/d3-schools`)
Depends on: nothing
Checked against commit: 78416b1

## For your approval

- **Outcome:** `d3_schools` resolves every Division III spelling in the 12 alias tables below and in the master school
  list. It also matches a player's name from any source to the name on the roster.
- **Decisions:** see Decisions. The owner settled 1 and 2. Decisions 3 to 6 follow from the trial.
- **Actions:** one commit to `main` of `d3-schools-utilities`, one push, and one tag, `v0.4.0`. No upload to PyPI.
- **Out of scope:** changes to the repositories that use the package. `miaa-hoops` installs commit 31e1275, so this
  release does not change it. Each repository gets its own spec: `d3-bball-npi`, `tonight-d3wbb`, `miaa-hoops`, and
  `alma-mater-saturday`. Home, road, and neutral, and logos and colors, are separate specs.

## Validation

`NPI` is the path `~/projects/d3-bball-npi`. Run each command in `~/projects/d3-schools`. Each script ends in about one
minute or less, and exits 1 when a result differs from the expected result.

### The change does what we intended

| Outcome | Check | Result before the change | Expected result after | Wrong implementation this catches |
|---|---|---|---|---|
| The 12 alias tables resolve | `uv run python scripts/check_aliases.py NPI` | 153 of 513 spellings do not resolve | The only spellings that do not resolve are the 13 in the list below. 0 conflicts | An alias that is missing, or on the wrong school |
| The master school list resolves | The same script | 5 names do not resolve | Only `Hobart & Smith` does not resolve without a source, because two schools use it | A `Former Display` cell with two names |
| A site's own abbreviation does not change a lookup with no source | `uv run pytest tests/test_registry.py` | `find("Trinity")` and `find("Illinois")` give `None` | Both still give `None`. `find("trinity", source="uscho")` gives Trinity (CT) | A source alias in the global index |
| Each roster name gets its own roster row | `uv run --with beautifulsoup4 python scripts/check_players.py NPI` | The module does not exist | Every name that is on its roster once returns itself with rule 0. Every name that is on its roster two or more times with identical text gives `None`. Any other result is a failure, including `None` for a name that is on its roster once | A key that merges two players |
| Each box score line matches as it does today | The same script | The module does not exist | Every line agrees with `join_to_roster`. The script prints the file and line counts and does not compare them with a fixed number (326 files and 7,612 lines on 2026-12-23). It exits 1 if a line differs, or if it read fewer than 5,000 lines | A matcher with no rule 1, 2, or 3 |
| Suffixes, accents, and ties follow the contract | `uv run pytest tests/test_players.py` | The module does not exist | Every case in Test cases passes | A deleted letter, or a guess between two players |

A conflict is a spelling whose school differs from the school of its value in the table. `check_aliases.py` tries each
spelling with no source first, and then with the `variant_type` of its table. It finds the school of a value the same way.
If a spelling resolves and its value does not, the script prints the entry and does not count it as a conflict. After the
change there are exactly three: `muw`, `St. Joseph (CT)`, and `Bridgewater (VA)`.

These 13 spellings do not resolve, because the package has no such school: `cheyney university`, `cmsv`,
`daniel webster`, `florida international university`, `frostburg st.`, `louisiana college`, `penn`, `penn state york`,
`rocky mountain college`, `saint michael's college`, `southern vermont`, `trinity christian college`, `u of rio grande`.

### Test cases

| Call | Result |
|---|---|
| `player_key("Erik Sjøstedt")` | `"erik sjostedt"` |
| `player_key("Santiago DedÃ³s")` | `"santiago dedos"` |
| `player_key("Maria Peña")` | `"maria pena"` |
| `player_key` of "D'Angelo Smith" with a straight or a curly apostrophe | `"dangelo smith"` |
| `player_key("Jr. Dean Yellen")` | `"dean yellen"` |
| `player_key("Ann-Marie Li")`, and with an en dash (U+2013) | `"ann marie li"` |
| `clean_name("01 Black,Bruce")` | `"Bruce Black"` |
| `clean_name("11 - Jackson Black - F")` | `"Jackson Black"` |
| `clean_name("JOHN SMITH III")` | `"John Smith III"` |
| `split_suffix("Robert Jones, Jr.")` | `("Robert Jones", "jr")` |
| Roster R is `["Robert Jones", "Robert Jones Jr."]`. `match_player` of `"Robert Jones Jr"`, `"Jr. Robert Jones"`, and `"ROBERT JONES JR."` | `("Robert Jones Jr.", 0)` |
| `match_player("Robert Jones", R)` | `("Robert Jones", 0)` |
| `match_player("Robert Jones III", R)` | `None` |
| `match_player("Robert Jones", ["Robert Jones Jr.", "Robert Jones III"])` | `None` |
| `match_player("Jones", ["Al Jones"])` | `("Al Jones", 2)` |
| `match_player("J. Smith", ["John Smith", "James Smith"])` | `None` |
| `match_player("Chris Smith", ["Cam Smith", "Cal Smith", "Chris Smythe"])` | `None` |
| `match_player("Mark Jones", ["Dave Jones"])` | `None` |
| `match_player("Mark Jones", ["Dave Jones"], weakest_rule=4)` | `("Dave Jones", 4)` |
| `match_player("", R)` | `None` |
| `player_key("Mesut Ã–zil")` | `"mesut ozil"` |
| `match_player("JOSÃ‰ LEE", ["José Lee"])` | `("José Lee", 0)` |
| `match_player("Ã–mer Li", ["Omer Li", "Amer Li"])` | `("Omer Li", 0)` |
| `match_player("Robert Jones III", ["Robert Jones", "Robert Jones Jr.", "Rob Jones"])` | `None` |
| `match_player("Robert Jones", ["Robert Jones", "Robert Jones"])` | `None` |
| `match_player("Robert Jones III", ["Robert Jones Jr."])` | `("Robert Jones Jr.", 0)` |
| `ascii_fold("Łđæœß Øystein Æ")` | `"Ldaeoess Oystein AE"` |
| `player_key("Ann/Marie Li")` | `"ann marie li"` |
| `suffix_last("V AJ Moniz")` | `"V AJ Moniz"` |
| `suffix_last("Jr. Holland")` | `"Jr. Holland"` |
| `match_player("Zed Li", [""])` | `None` |
| `match_player("Cam Morel", ["Cameron Morel"])` | `("Cameron Morel", 1)` |
| `match_player("Jon Smyth", ["Jon Smith"])` | `("Jon Smith", 3)` |

### Registry tests

With the `real_registry` fixture:

| Call | Result (NCAA ID) |
|---|---|
| `find("Trinity")`, `find("Illinois")`, `find("Hobart & Smith")` | `None` |
| `find("trinity", source="uscho")` | 713 |
| `find("illinois", source="directors_cup")` | 297 |
| `find("capital (oh)")`, and with `source="directors_cup"` | 117 |
| `find_all("Hobart & Smith")` | 282 and 30073 |

With the `sample_data_dir` fixture, a `source_aliases.csv` row with `ncaa_id` 99999 makes `SchoolRegistry(data_dir=...)`
raise `KeyError`.

### Nothing else changed

| Existing behavior at risk | Check | Expected result |
|---|---|---|
| Current lookups and the alias generator | `uv run pytest tests/` | The 103 existing tests pass, with no edit to an existing test |

### Checks to keep

`tests/test_players.py` and the new tests in `tests/test_registry.py` stay in the package. The two scripts stay in
`scripts/`. Run them again when an alias table or a roster file changes.

## Files

| Path | Create, change, or delete | What changes |
|---|---|---|
| `d3_schools/players.py` | Create | `repair`, `ascii_fold`, `clean_name`, `suffix_last`, `split_suffix`, `player_key`, `match_player` |
| `d3_schools/data/source_aliases.csv` | Create | A copy of `specs/implemented/001-data/new_aliases.csv` (151 rows) |
| `d3_schools/registry.py` | Change | `_load_source_aliases`, called after `_load_aliases` |
| `d3_schools/__init__.py` | Change | Exports the seven player functions |
| `scripts/check_aliases.py`, `scripts/check_players.py` | Create | The checks above |
| `tests/test_players.py` | Create | The cases in Test cases, and the first row of Failures and reruns that names this file. Import all seven functions with `from d3_schools import ...`, so that a missing export fails |
| `tests/test_registry.py` | Change | The new tests in Registry tests |
| `README.md` | Change | A section for player names, and one for source aliases |
| `pyproject.toml`, `uv.lock` | Change | Version 0.4.0. `uv lock` writes `uv.lock` |

The commit also adds the `specs/` folder. No other file changes. `aliases.csv` and `scripts/generate_aliases_csv.py` do not change.

## Verified facts

| Fact | Source | How much was checked |
|---|---|---|
| The 12 tables have 673 entries and 513 spellings. 153 do not resolve today, and none conflicts | Trial, 2026-12-23, and an independent review | 12 of 12 tables |
| With `new_aliases.csv`, 13 spellings do not resolve and none conflicts. The 103 existing tests pass | Trial, 2026-12-23 | 12 of 12 tables |
| The rules below give 0 wrong matches on the rosters | Trial, 2026-12-23 | 192,075 rows, 22 files, 11 sports |
| 34 of those rows are names that are on one roster twice with identical text | Trial | The same rows |
| The current key of `d3-bball-npi` deletes the letter "ø" | Trial | 4 rows, 2 players. No other key differs |
| Every match equals the match of `join_to_roster` | Trial | 326 box scores, 7,612 lines |
| The package needs only the standard library. `check_players.py` also needs `beautifulsoup4`, because it calls the box score reader of `d3-bball-npi` | `pyproject.toml`, `myapp/box_score_players.py` line 14 | The files |

## Contracts

### School aliases

`source_aliases.csv` has the columns `alias_value`, `variant_type`, `ncaa_id`, `scope`, and `display`. `display` is for
people who read the file. The code does not use it.

- `scope` is `global`: the alias resolves with no source, and with its `variant_type` as the source.
- `scope` is `source`: the alias resolves only with its `variant_type` as the source. The 45 rows are codes, such as
  `su`, and names that another college also uses, such as `illinois`.
- An `ncaa_id` that is not in `schools.csv` raises `KeyError` when `SchoolRegistry()` is created.
- If `source_aliases.csv` does not exist, the registry loads without it, as with `aliases.csv`.

`find`, `find_all`, and `resolve` keep their arguments. A name that fits two schools gives `None` from `find` and
`resolve`, as today.

| Alias table in `d3-bball-npi` | `variant_type` |
|---|---|
| `myapp/d3hoops_games_scraper.py`, `TEAM_NAME_ALIASES` | `d3hoops` |
| `d3hoops_schedule_scraper.py`, `aliases` (a local variable) | `d3hoops` |
| `build_sport_records.py`, `D3HOOPS_SPELLINGS` | `d3hoops` |
| `update_d3hoops_poll_sheet.py`, `ALIASES` | `d3hoops` |
| `validate_historical_completeness.py`, `NCAA_TO_PROJECT_ALIASES` | `stats_ncaa` |
| `scrape_directors_cup.py`, `NACDA_ALIASES` | `directors_cup` |
| `myapp/score_scrapers/team_name_resolver.py`, `MANUAL_ALIASES` | `score_feeds` |
| `myapp/polls.py`, `ALIASES` | `polls` |
| `create_preseason_poll_report.py`, `POLL_ALIASES` | `polls` |
| `build_sport_transfers.py`, `SHORT` | `transfers` |
| `myapp/soccer/teams.py`, `SOURCE_ALIASES` | `massey_soccer` |
| `myapp/ice_hockey.py`, `CODES` | `uscho` |

`check_aliases.py` imports none of these modules, because their dependencies are not installed here. For all 12 tables it
finds the dict assignment with `ast` and calls `ast.literal_eval` on the whole dict. The last value of a repeated key
counts. A spelling is the key in lowercase.

The five names from the master school list have the `variant_type` `former_display`. The script reads the columns
`Display`, `Massey`, `d3hoops`, `stats.NCAA.org`, `NCAA Championship Manual`, and `Former Display` of
`myapp/data/D3 Schools Name Mapping.csv`. It splits each cell on `|`, and skips an empty cell and `-`.

### Player names

The suffixes are `jr`, `sr`, `ii`, `iii`, `iv`, and `v`, in any case, with or without a period.

| Function | Result |
|---|---|
| `repair(text)` | The same as `repair` in `myapp/text_repair.py` of `d3-bball-npi`. Copy it |
| `ascii_fold(text)` | `repair`, then ø, ł, đ, æ, œ, and ß become o, l, d, ae, oe, and ss (uppercase stays uppercase). Then remove accents, and drop each character that has no ASCII form |
| `suffix_last(name)` | If the first of three or more words is a suffix other than `v`, it moves to the end |
| `clean_name(text)` | The same as `clean_box_name` in `myapp/box_score_players.py`, with two changes. It calls `repair` on the text first. In a name that is all capitals, II, III, IV, and V stay capitals |
| `split_suffix(name)` | `suffix_last`, then the pair (name with no suffix, suffix in lowercase with no period). The suffix is empty when there is none. A name of one word has no suffix |
| `player_key(name)` | `repair`, then the name from `split_suffix`, with each hyphen, en dash, and slash as a space. Then `ascii_fold`, lowercase, and only letters and single spaces |
| `match_player(name: str, roster: Iterable[str], weakest_rule: int = 3) -> Optional[Tuple[str, int]]` | The roster name and the number of the rule that matched it, or `None` |

`match_player` calls `clean_name` on `name`, and compares the `player_key` of each name. A roster name with an empty
key never matches. An empty key for `name` gives `None`.

| Rule | A roster name fits when |
|---|---|
| 0 | The keys are equal. If two or more roster names fit, only the names with the same suffix as `name` count. No suffix counts as a suffix. If exactly one name is left, it is the result. Otherwise the result is `None`, and no later rule runs |
| 1 | Every word after the first is equal, there is at least one such word, and the first letters are equal |
| 2 | Every word of one key is in the other key |
| 3 | `difflib.SequenceMatcher(None, name_key, roster_key).ratio()` is 0.85 or more |
| 4 | Every word after the first is equal, and there is at least one such word |

Each roster name has only the first rule that it fits. `match_player` uses the lowest rule that any roster name has, up
to `weakest_rule`. If exactly one name has that rule, it is the result. If two or more have it, the result is `None`, and
no later rule runs. `join_to_roster` in `d3-bball-npi` tries the next rule after a tie, so the two differ there. The trial
found no such line.

`match_player` compares one name. Two spellings in one game are two players. The caller makes that check, because it has
the games.

### `check_players.py`

Import the functions with `from d3_schools.players import ...`.

- **Rosters:** read each `rosters.csv` in `NPI/myapp/data/` with the `Team` and `Name` columns, one season folder at a
  time. For each name, call `match_player` with the names on that roster that have the same key. Print the row count. Do
  not compare it with a fixed number. Exit 1 if a name that is on its roster once returns `None` or a different name, or if
  a name with identical text on that roster returns a match.
- **Box scores:** sort `NPI/myapp/data/mbb/2027/boxscores/*.html` by name, and take every sixth file, starting with the
  first. Then, from those files, drop each one whose date in the file name (`game_YYYYMMDD_...`) is after
  2026-12-22. Read the files in four processes. Read each file with
  `parse_player_box` of `myapp/box_score_players.py`. The rosters are in `NPI/myapp/data/mbb/2027/rosters.csv`. For each
  table, the team is the roster with the most player lines whose `name_key` (same module) equals the `name_key` of a
  roster name. Skip a table with fewer than four such lines. For each player line, call
  `join_to_roster({name_key(line.name): line}, roster)` of the same module. Its match is the one key of the returned dict
  if that key is on the roster, and `None` if it is not. Compare that with the name from
  `match_player(line.name, roster, weakest_rule=4)`. Do not compare rule numbers.

## Decisions

1. The shared code goes in this package. The other option was a new package.
2. "Jr." does not count when names are compared, unless the roster has both players.
3. A spelling that is right for only one source resolves only with that source. If `Illinois` were global, a Division I
   opponent would become Illinois College.
4. The new spellings go in their own file. A test requires `aliases.csv` to equal the output of its generator, and that
   file has no `scope` column.
5. When two roster names fit equally well, the result is `None`. A blank is better than the wrong player.
6. Two rows with identical text on one roster give `None`, because some of them are two people.

## Preparation

None. The `specs/` folder is not in git yet, so work in the main checkout.

## Steps

- [ ] 1. Add `scripts/check_aliases.py` and `scripts/check_players.py`. Check: the first prints 153 spellings, and the
  second stops with `ModuleNotFoundError`.
- [ ] 2. Add `d3_schools/players.py`, its exports, and `tests/test_players.py`. Check: `uv run pytest tests/test_players.py`.
- [ ] 3. Add `source_aliases.csv`, `_load_source_aliases`, and the registry tests. Check: `uv run python scripts/check_aliases.py NPI`.
- [ ] 4. Set version 0.4.0, run `uv lock`, and change `README.md`.
- [ ] 5. Run every check in Validation.
- [ ] 6. Commit with the subject "Add shared player names and source aliases", push, add the tag `v0.4.0`, and push the tag.

## Failures and reruns

| Condition | What the software does | How it is tested |
|---|---|---|
| A school name fits two schools | `find` and `resolve` give `None`. `find_all` gives both | `tests/test_registry.py` |
| A name is empty, or has only punctuation | `player_key` gives an empty string, and `match_player` gives `None` | `tests/test_players.py` |
| A check script runs twice | It writes no file, so the result is the same | Run it twice |

## Cleanup

| What the work starts or creates | How to stop or delete it | How to confirm it is gone |
|---|---|---|
| The four processes of `check_players.py` | They end with the script, also after an error | The script prints the process IDs of its workers. `ps -p` with those IDs lists no process |

## Rollback

Run `git revert --no-commit <commit>`, then `git restore --source=HEAD --staged --worktree specs`, then commit and push.
This keeps the `specs/` folder. A repository that installed `v0.4.0` returns to the earlier version when its install line
names commit 78416b1.

## Open questions

None.

## Blocked on

## Results

2026-12-23:

| Check | Before | After |
|---|---|---|
| `uv run pytest tests/` | 103 passed | 153 passed, with no edit to an existing test |
| `scripts/check_aliases.py` | 153 spellings, 15 values, and 4 master list names do not resolve. Exit 1 | 13 spellings, 3 values, and 1 master list name do not resolve, as listed in Validation. 0 conflicts. Exit 0 |
| `scripts/check_players.py` | `ModuleNotFoundError` | 192,075 roster rows with 0 failures. 326 box scores and 7,612 lines with 0 differences. Exit 0, in 14 seconds |
| Workers of `check_players.py` | None | `ps -p` lists none of the four process IDs |

## Lessons

The Validation table says that 5 master list names do not resolve before the change. The script counts 4 names, because
`Hobart & Smith` is in two rows. The spec did not say whether a count is of rows or of names. In the next spec, name the
unit of each count.

The spec approved a push and did not say how the repository connects to GitHub. The saved address uses HTTPS, which needs
the keychain. The push used the SSH address of the same repository. In the next spec, check the push connection in the trial.
