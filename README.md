# Advent of Code

Hand-written solutions, organized by language and year. Repository tooling
handles setup, execution, and editor configuration. Puzzle logic stays yours.

## Start here

```sh
cd ~/Projects/aoc
./aoc setup
./aoc list
./aoc run 2024 7 --lang python --part 2
```

Setup creates an isolated `.venv` in each Python year and installs that year's
dependencies. It uses Python 3.13 for 2015–2024 and 3.14 for 2025. If the requested
interpreter is missing, setup bootstraps `uv` into ignored `.tools/` and downloads
the interpreter. It does not alter the original repositories or their environments.
The first setup records installed dependency versions in `requirements.lock`;
later setups use that lock. Original `requirements.txt` files are unchanged.
Go and C require the local `go` and `cc` commands; setup checks for them.

Every command also works using the absolute path to `aoc` from another directory.
Run `./aoc COMMAND --help` for available options.

## Layout

| Directory | Contents |
| --- | --- |
| `python/2015` through `python/2019` | Original Python projects |
| `python/2023` through `python/2025` | Original Python projects |
| `go/2017/day18` | Standalone Go program originally in the 2017 Python repo |
| `go/2023` | Original Go day 23 project, module and vendor tree |
| `c/2017/day23` | Standalone C program originally in the 2017 Python repo |
| `templates` | Blank scaffolds for Python, Go, Rust, and C |
| `tools`, `tests` | Infrastructure only |
| `workspaces` | Per-year and combined VS Code workspaces |
| `docs/migration` | Source inventory, commit mappings, preservation and validation records |

Existing Python `days/`, `data/`, factories, launchers, and dependencies remain
year-local. Existing native programs retain their embedded input and entry points.
The tar bundle, Rust linked-list exercise, and empty Rust starter are excluded.

## Run a day or a batch

```sh
./aoc run 2024 7 --lang python --part 1
./aoc run 2024 9 --lang python --part 2 --input data/day09a
./aoc run 2024 7 --lang python --part 1 --input /absolute/path/to/input
./aoc run 2017 18 --lang go
./aoc run 2023 23 --lang go --timeout 60
./aoc run 2017 23 --lang c --timeout 60
./aoc all --year 2024
./aoc all --lang python --year 2017 --part 1
./aoc all --timeout 0
```

The default input is the selected year's `data/dayNN`. Custom relative input
paths are relative to that year, regardless of your terminal's current directory.
Omitting `--part` runs both cataloged parts for Python. Original Go/C programs
have one `native` entry each; they reject `--part` and `--input`, because their
original entry points do not expose those controls. Go 2023 runs its original
`main.go`, which invokes `day23.Part2()`.

Each entry runs in a fresh process from its own year directory. C binaries go
into ignored `.build/`; Go and Rust use their normal build caches. There is no
repository-wide Python package, Go module, or Cargo workspace.

Batch runs continue after failures and default to 120 seconds per entry. Individual
runs have no default timeout. `--timeout 0` means unlimited; some existing programs
are very slow. C compilation has a separate 60-second limit. Ctrl+C terminates
the active process group and saves results completed so far.

Logs and a JSON report go into ignored `reports/<timestamp>/`. `ok` means the
process exited successfully, not that its answer is correct. Failed or timed-out
entries make the command exit nonzero. Placeholder parts are listed as skipped.
`solutions.json` is the explicit run catalog; tooling never imports solution
modules to discover entries. The 2019 project contains only original placeholders.

## VS Code

Open one year, including all its languages:

```sh
code ~/Projects/aoc/workspaces/2017.code-workspace
code ~/Projects/aoc/workspaces/2024.code-workspace
```

Or open a language/year directory or the combined workspace:

```sh
code ~/Projects/aoc/python/2024
code ~/Projects/aoc/workspaces/all.code-workspace
```

Year folders recommend the appropriate language extensions and expose
**AoC: setup year**, **AoC: run day**, and native build tasks. Python folders also
provide **AoC: debug day** in Run and Debug, using their local `.venv` and original
`main.py`. Prompts ask for day, part, and input; change the input prompt to match
the selected day. The default prompt value is `data/day01`.

Run setup before debugging. If VS Code already selected another interpreter,
use **Python: Select Interpreter** and choose the year's `.venv/bin/python`.
Formatting and automatic fixes on save are disabled for these folders.

## Add a year and write solutions by hand

```sh
./aoc new-year 2026 --lang python
./aoc new-day 2026 1 --lang python
./aoc setup --lang python --year 2026
# Write the solution and add your input yourself.
./aoc enable 2026 1 --lang python --part 1
./aoc run 2026 1 --lang python --part 1
```

The same commands support `--lang go`, `rust`, or `c`. Python keeps the existing
`days/dayNN.py` pattern; new Go and C years use `dayNN/main.*`; Rust uses a yearly
crate with `src/bin/dayNN.rs`. New years receive editor settings and update their
year workspace and the combined workspace.

Templates contain only input/argument plumbing and explicit unimplemented
placeholders. New parts remain skipped until you enable them. Neither scaffold
command overwrites existing files. Imported Python years already have day files;
edit those by hand and enable a skipped part when you want it in batch runs.

`AGENTS.md` restricts agent work to infrastructure. No puzzle hints, solution
generation, algorithm fixes, or optimizations are part of this tooling.

## Preservation and checks

```sh
./aoc verify
python3 -B -m unittest discover -s tests -v
```

The migration preserved 215 source commits across nine repositories, with paths
rewritten to this layout. Original-to-imported commit maps and source tips are
under `docs/migration/`; tags named `migration/<old-repo>` retain each imported
tip. All 587 imported files match their recorded original SHA-256 hashes. The
35 excluded tracked files are JetBrains project metadata, listed in the inventory.

`verify` compares against the migration baseline. Later intentional hand edits
will appear as differences; that is expected. Original repositories and verified
Git bundles remain outside this repo. See `docs/migration/README.md` for locations
and validation results. Nothing was pushed to GitHub and no original was removed.

Known original limitations include unfinished parts, expensive programs, and
Go 2023 tests that fail to compile due to pointer/value argument mismatches.
Those tests and solutions are preserved. Their failures are not silently repaired.
