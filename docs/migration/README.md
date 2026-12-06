# Migration record

The source repositories are still at their original paths in `/Users/ryder/Projects`.
All original tracked files and source branch tips are checked again during final
validation. No source repository is deleted or archived, and no remote is changed.

Verified backup bundles, pre-migration inventory, temporary history-rewrite clones,
and implementation logs are in:

`/Users/ryder/Projects/.aoc-migration/20261018T214226Z/`

The backups contain every original ref, including the original editor metadata.
Only temporary clones underwent history rewriting. No original commit or worktree
was rewritten. Nothing was pushed to GitHub.

## Records

- `sources.json`: original paths, remotes, tips, imported tips, commit counts, bundles.
- `commit-maps/`: each original commit ID mapped to its imported ID.
- `files.json`: source/destination mapping and SHA-256 for 587 unchanged files;
  also lists 35 omitted JetBrains metadata files.
- `history-validation.json`: author/committer identity, dates, and messages checked
  across all 215 commits; file modes and Git blob identities checked for all imports.
- `execution-comparison.json`: original-versus-imported execution comparisons.
- `validation.json`: final validation results and links to local execution logs.

History import retained all 215 source commits, including empty commits after
metadata filtering. The 2017 repository was transformed once, mapping its Go
and C files into their own language folders and everything else into Python.
Tags `migration/<source-name>` retain each rewritten source tip.

The original `aoc16start.tar`, unrelated `rust_linked_list`, and empty `day23_rs`
starter were not imported, changed, or removed.

## Validation interpretation

Hash verification proves that migrated file contents match their originals.
Execution validation compares original and imported runs with matching Python
environments and inputs. Reports distinguish process success, original errors,
timeouts, and unimplemented placeholders. No result certifies a puzzle answer.

The full catalog is exercised with a short per-entry validation budget to avoid
blocking on very expensive programs. Timed-out entries remain runnable with a
larger timeout or `./aoc all --timeout 0`; they are not described as completed.
Infrastructure tests cover real blank-template compilation and execution for
Python, Go, Rust, and C in temporary directories, without solving puzzles.

## Results on 2026-10-18

- All 587 imported files match SHA-256, Git blobs, and file modes.
- All 622 original tracked files, nine original HEADs, refs, and clean Git statuses
  remain unchanged. All 215 source commit identities, dates, and messages are retained
  under rewritten paths; the original commit IDs map to the imported IDs.
- All 14 infrastructure tests pass, including real blank templates in all four languages.
- All 41 editor JSON files parse; all nine workspaces resolve to existing folders.
  Interactive VS Code debugging was not manually exercised.
- Initial full catalog sweep: **252 ok, 30 timed out, 121 skipped**, at three seconds
  per runnable entry. No runnable entry returned an error.
- Two threshold cases matched at a 15-second follow-up limit. After follow-ups,
  **253 entries completed and 29 remain time-limited**. These slow entries are listed
  in `validation.json`; they have not been claimed as fully executed.
- Original-versus-imported comparisons: **252 exact matches**, **one original with
  varying diagnostic output**, **29 time-limited**, **zero unexplained differences**.
  The varying original is Python 2023 day 25 part 1; its final output line matched
  across the observed original and imported runs. No algorithm or randomness changed.
  Comparisons normalize only original/imported year-directory prefixes in output.
- The original and imported Go 2023 tests produce the same two pointer/value compile
  errors. Those test files are unchanged.

Runtime output and reports are local under the ignored `reports/` directory. The
committed JSON records retain their paths. An unrestricted full run is available
with `./aoc all --timeout 0`, but may take substantial time. No old repositories
were removed, no unrelated code or tar bundle was imported, and nothing was pushed.

## Longer follow-up on 2026-10-18

All 29 previously time-limited entries were rerun with **600 seconds per side**, using the same interpreters, dependencies, inputs, and compiler flags. Both sides ran separately. Source and migrated code were unchanged.

Results: `{"matching-output": 14, "matching-output-unordered-set-display": 1, "original-nondeterministic-output": 1, "time-limited": 13}`.

| Entry | Original seconds | Imported seconds | Comparison |
| --- | ---: | ---: | --- |
| `c/2017/23/native` | 600.009 | 600.138 | time-limited |
| `go/2023/23/native` | 600.01 | 600.013 | time-limited |
| `python/2015/20/1` | 7.551 | 7.6 | matching-output |
| `python/2016/05/2` | 10.752 | 11.134 | matching-output |
| `python/2016/11/1` | 3.46 | 3.594 | original-nondeterministic-output |
| `python/2016/11/2` | 600.309 | 600.265 | time-limited |
| `python/2016/12/2` | 8.465 | 8.837 | matching-output |
| `python/2016/14/2` | 30.793 | 32.221 | matching-output |
| `python/2016/23/2` | 600.013 | 600.015 | time-limited |
| `python/2017/15/1` | 15.707 | 15.63 | matching-output |
| `python/2017/15/2` | 12.184 | 12.625 | matching-output |
| `python/2017/18/2` | 600.011 | 600.008 | time-limited |
| `python/2017/23/2` | 600.007 | 600.012 | time-limited |
| `python/2018/06/1` | 12.533 | 12.751 | matching-output |
| `python/2023/17/1` | 600.03 | 600.012 | time-limited |
| `python/2023/17/2` | 600.031 | 600.017 | time-limited |
| `python/2023/21/2` | 50.464 | 49.914 | matching-output |
| `python/2023/22/1` | 245.008 | 267.154 | matching-output-unordered-set-display |
| `python/2023/22/2` | 600.01 | 600.008 | time-limited |
| `python/2023/23/1` | 63.57 | 68.418 | matching-output |
| `python/2023/23/2` | 600.013 | 600.016 | time-limited |
| `python/2024/06/2` | 51.662 | 52.498 | matching-output |
| `python/2024/09/1` | 23.657 | 23.476 | matching-output |
| `python/2024/14/2` | 600.014 | 600.018 | time-limited |
| `python/2024/18/2` | 11.842 | 11.881 | matching-output |
| `python/2024/23/1` | 14.789 | 15.137 | matching-output |
| `python/2024/23/2` | 162.964 | 161.871 | matching-output |
| `python/2025/09/2` | 600.803 | 600.669 | time-limited |
| `python/2025/10/2` | 600.016 | 600.021 | time-limited |

For Python 2016 day 11 part 1, original runs showed varying diagnostic output, while their final output lines matched. A controlled repeat with `PYTHONHASHSEED=0` produced identical stdout and stderr between original and imported code. No code or input was changed.

Python 2023 day 22 part 1 had two diagnostic lines differing only in unordered set display order. Parsing and comparing those typed dictionary/set values preserved dictionary order and proved identical data; all other lines, stderr, and the final output line matched. A timeout is not a completed output comparison. Full logs remain at `reports/slow-validation-20261018T224050Z`; the committed `slow-validation.json` records each command, status, duration, normalized output hashes, and log path. Interrupted scheduling attempts are retained separately and are not counted as completed checks.

Post-run preservation checks verify all 587 imported files, all 622 original tracked files, and all nine original HEADs, refs, and clean worktrees. No original repositories were removed. This follow-up was local; no push was performed.
