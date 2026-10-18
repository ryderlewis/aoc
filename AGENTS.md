# Advent of Code boundaries

Ryder writes every puzzle solution by hand. Agent assistance is limited to
migration, repository scaffolding, dependency setup, runners, editor setup,
and tests of that infrastructure.

- Never write, complete, optimize, refactor, or fix puzzle algorithms, even
  when validation exposes a failure. Do not supply puzzle hints or solutions.
- Preserve imported solution and input files byte-for-byte. Report existing
  failures separately from infrastructure failures.
- New-day templates may contain only argument/input handling and explicit
  unimplemented placeholders. Do not infer or generate puzzle-specific logic.
- Do not update answer snapshots to disguise a behavior change.
- Keep all original repositories in place. Do not delete, archive, push, or
  change remote repositories as part of local migration verification.
- Run infrastructure tests with `python3 -B -m unittest discover -s tests -v`.
- Run preservation verification with `./aoc verify`.
