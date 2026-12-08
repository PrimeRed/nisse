# Architecture

## Components

| Part | Does | Talks to |
|---|---|---|
| `tally/store.py` | reads and writes the tally file | the disk |
| `tally/commands.py` | turns what a person types into a change and a printed line | `store` |
| `tally/history.py` | remembers when each change happened (phase 2) | not designed yet |

`python3 -m tally` runs `tally/__main__.py`, which only calls
`commands`. Nothing else prints or reads the environment.

## The contract every module meets

- Its code is one file under `tally/`, and its tests are
  `tests/test_<module>.py`. A walkthrough is one test file under
  `walkthroughs/` and has no code of its own.
- Its done-check is its own test file, run alone.
- For bad input it raises an error of its own, by name. It never
  prints.
- Python's standard library only (D1 in [`PLAN.md`](PLAN.md)).

## What the build refuses

- A failing unit test or walkthrough: the full check runs them all.
- A doc out of format: `tools/nisse/nisse check`.
