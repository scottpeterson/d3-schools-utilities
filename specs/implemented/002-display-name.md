<!-- ste-allow: NPI, CSV, README -->

# 002: Display name in one call

Status: Done
Repository: d3-schools-utilities (`~/projects/d3-schools`, public)
Depends on: 001
Checked against commit: 5478194

## Summary

- **Outcome:** `display_name(name, source)` gives the Display name of a school in one call. It tries the spellings of the source first, and then every spelling in the package. Spec 021 of `d3-bball-npi` calls it in four files.
- **Three new spellings:** "Union (N.Y.)", "Mt. St. Mary (N.Y.)", and "St._Joseph-s_(Maine)" from D3hoops.com pages.
- **Judgment calls that Claude made:** the release adds a function, so its version is 0.5.0. If no school or more than one school fits, the function gives `None`.
- **Actions:** one commit to `main` of `d3-schools-utilities`, one push, one tag, `v0.5.0`, and one push of the tag. A second commit and push add this finished spec. No upload to PyPI.
- **Out of scope:** changes to the repositories that use the package.

## Current code

| Change | File and lines that Claude read | What the code does now, and how Claude proved it | Commits since the evidence |
|---|---|---|---|
| One call for a Display name | `d3_schools/registry.py`, `d3_schools/__init__.py` | `find("Hope College", source="d3hoops")` gives `None`. It searches one source only. A caller needs two calls and a `None` check. The package has no `display_name` | none |
| The three spellings | `d3_schools/data/source_aliases.csv` | `find` gives `None` for each one, with and without a source | none |
| The alias check | `scripts/check_aliases.py:18` | It reads 12 tables of `d3-bball-npi`. Spec 021 there deletes 5 of them | none |

## Validation

`NPI` is `~/projects/d3-bball-npi`. `SPEC` is the absolute path of the folder that contains this file. `OUT` is a new file in the scratchpad, outside the worktree. Run each command in the worktree from step 1.

| Outcome | Check | Result before the change | Expected result after | Wrong implementation this catches |
|---|---|---|---|---|
| The code is exactly the patch | `git diff --cached --no-ext-diff --default-prefix \| git patch-id --verbatim` | No output | The first value is `315d8e037a9d233416a1242b25f68c619665233d` | Any other change |
| The function follows its contract | `uv run pytest -q` | 153 passed | 160 passed | A function that skips the source, or that searches only the source. Each fault failed a test in the trial |
| The seven remaining alias tables and the master list resolve | `uv run python scripts/check_aliases.py NPI` | The old script reads 12 tables and prints `PASS` | The first count line starts with `7 tables, 303 entries, 298 spellings`. The last line is `PASS` | A new alias that makes a spelling ambiguous |
| No other lookup changes | `uv run python SPEC/002-data/same_lookups.py save OUT` before step 2, then `uv run python SPEC/002-data/same_lookups.py compare OUT` | | `ok`, exit 0. Only the three new spellings differ, for 13 sources and with no source | An alias on a name that another school uses. Also any alias other than the three |

### Checks to keep

`TestDisplayName` in `tests/test_registry.py`, with seven cases.

## Files

| Path | Create, change, or delete | What changes |
|---|---|---|
| `d3_schools/registry.py`, `d3_schools/__init__.py` | Change | `display_name` and its export |
| `d3_schools/data/source_aliases.csv` | Change | Three rows |
| `scripts/check_aliases.py` | Change | Five tables fewer. The expected results of those tables go away |
| `tests/test_registry.py` | Change | `TestDisplayName` |
| `README.md`, `pyproject.toml`, `uv.lock` | Change | The function, the count of 154 spellings, and version 0.5.0 |

No other file changes. The second commit adds `specs/implemented/002-display-name.md` and `specs/implemented/002-data/same_lookups.py`.

## Contracts

`SPEC/002-data/display_name.patch` has the exact code.

| Call | Result |
|---|---|
| `display_name("trinity", "uscho")` | `"Trinity (CT)"`, the source's own spelling |
| `display_name("Hope College", "d3hoops")` | `"Hope"`, a spelling of another source |
| `display_name("30037", "d3hoops")` | `"Trine"`. `find` also reads NCAA IDs |
| `display_name("trinity")` | `None`. Two schools use the name |
| `display_name("Nowhere", "d3hoops")` | `None` |

The first call builds one `SchoolRegistry` from the package's own data. Later calls use the same one.

### Compatibility

The change adds one function and three rows. Repositories that use a fixed tag or commit do not change.

## Preparation

None.

## Steps

- [x] 1. Run `git fetch origin`. Check that `git rev-parse origin/main` gives `5478194`, or that no later commit changes a file in the Files table. Otherwise set the status to `Blocked`. Run `git worktree add SCRATCH/pkg-002 -b spec/002-display-name origin/main`, where `SCRATCH` is the scratchpad. Run the `save` command.
- [x] 2. Run `git apply --index SPEC/002-data/display_name.patch`, then `uv sync --locked`. Run each check in Validation.
- [x] 3. Commit with the subject "Add display_name and three D3hoops.com spellings". Run `git push origin spec/002-display-name:main`. In `~/projects/d3-schools`, run `git merge --ff-only spec/002-display-name`.
- [x] 4. Run `git tag v0.5.0` on that commit, and `git push origin v0.5.0`. The tag starts no workflow. Check: `git ls-remote --tags origin v0.5.0` prints the hash of the commit.
- [x] 5. Write the results here and set the status to `Done`. In the worktree, copy this file to `specs/implemented/`, and copy `SPEC/002-data/same_lookups.py` to `specs/implemented/002-data/`. Stage both with `git add`, and commit with the subject "Record the results of spec 002". Run `git push origin spec/002-display-name:main`. In `~/projects/d3-schools`, run `git merge --ff-only spec/002-display-name`. Then delete `002-display-name.md` and `002-data` in `specs/unimplemented/` of that folder, and do the Cleanup.

If a check fails, set the status to `Blocked`, and do not push.

## Failures and reruns

| Condition | What to do | How it is tested |
|---|---|---|
| The push is rejected | Run `git fetch origin` and `git rebase origin/main`, run `uv run pytest -q` and `check_aliases.py` again, and push one more time. The other checks compared the code before the commit, so do not run them again. If the rebase has a conflict, run `git rebase --abort`. After a conflict, a new commit that changes a file in the Files table, or a second rejected push, the status is `Blocked` | No test |
| A step ran in an earlier attempt | If `origin/main` has the commit of the step, or the tag exists on that commit, go to the next step | `git log origin/main` and `git ls-remote` |

## Cleanup

| What the work creates | How to delete it | How to confirm it is gone |
|---|---|---|
| The `pkg-002` worktree and its branch | `git worktree remove`, then `git branch -d spec/002-display-name` | `git worktree list` and `git branch` |
| The `OUT` file | Delete it | `ls` |

## Rollback

Run `git revert` on the commit and push it. Keep the tag. If you delete it, a repository that installed it cannot install it again. `d3-bball-npi` can stay on `v0.4.0`.

## Results

- Commit `795ee4e`, pushed to `main` on 2026-12-24, with the tag `v0.5.0`
- The patch ID is `315d8e037a9d233416a1242b25f68c619665233d`
- `uv run pytest -q`: 153 passed before the change, 160 after it
- `check_aliases.py`: `7 tables, 303 entries, 298 spellings`, then `PASS`
- `same_lookups.py`: 22,400 lookups. Only the three new spellings differ

## Lessons

None. No step needed a correction.
