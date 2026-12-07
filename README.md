# The nisse

Unattended AI coding for projects of any kind. Like the elves who
finish the shoes by morning, except that it runs at any time.

The parts:

- **`nisse-start`** (a skill on the owner's account) sets a project
  up, with the owner present. It turns an idea, a rough plan or an
  existing repository into one owned doc per module, with checks that
  run.
- **`nisse`** (a skill on the owner's account) is the keeper. It runs
  a run: on every wake it runs a script and does what the script
  says.
- **The kit** (files in each project's repository) is what a helper
  runs on: a short skill, a reviewer, two hooks, and the `nisse`
  command that checks the docs, chooses the next slice, and gates
  every merge.
- **The analyst** diagnoses a slice that runs long, and reports once
  a day while a run is open.

Status: designed, not built. Start with:

- [`docs/PLAN.md`](docs/PLAN.md): the map of the plan.
- [`docs/modules/`](docs/modules/): the design of each part.
- [`docs/IDEAS.md`](docs/IDEAS.md): the owner's ideas, and where each
  one landed.
- [`docs/RESEARCH.md`](docs/RESEARCH.md): what others do, and what is
  borrowed.
- [`docs/PLATFORM.md`](docs/PLATFORM.md): what cloud sessions can and
  cannot do.
