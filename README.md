# The nisse

Unattended AI coding for projects of any kind. Like the elves who
finish the shoes by morning, except that it runs at any time.

A family of Claude skills:

- **`nisse-start`** sets a project up, with the owner present. It turns
  an idea, a rough plan or a messy repository into one owned doc per
  module, sized for building, with checks that run.
- **`nisse`** is the keeper. It runs a run: it starts helpers one at a
  time, waits on GitHub, merges green work, and writes the return
  report.
- **`nisse-helper`** builds one piece: it reads once, writes the tests
  first, finishes in one command, and writes its module doc once.
- **`nisse-analyst`** writes a daily report, and diagnoses any piece
  that overruns its estimate.

Status: being planned. Start with:

- [`docs/PLAN.md`](docs/PLAN.md): the plan to build it.
- [`docs/IDEAS.md`](docs/IDEAS.md): the owner's ideas, and where each
  one landed.
- [`docs/RESEARCH.md`](docs/RESEARCH.md): what others do, and what is
  borrowed.
