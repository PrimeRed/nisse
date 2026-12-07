# The nisse

Unattended AI coding for projects of any kind. Like the elves who
finish the shoes by morning, except that it runs at any time.

The parts (whether the first three are installed as one skill or
three is decided by a test at packaging):

- **`nisse-start`** (a skill on the owner's account) sets a new
  project up, with the owner present. It turns an idea or a rough
  plan into one owned doc per module, with checks that run.
- **`nisse-adapt`** (a skill on the owner's account) brings an
  existing project, plan or idea into line, as lightly as the owner
  wants. It also files fuller material on a shelf for reference.
- **`nisse`** (a skill on the owner's account) is the keeper. It runs
  a run: on every wake it runs a script and does what the script
  says.
- **The kit** (files in each project's repository) is what a helper
  runs on: a short skill, a reviewer, the hooks, and the `nisse`
  command that checks the docs, chooses the next slice, gates every
  merge and measures what each slice cost.
- **The analyst** is that measuring script plus one short thinking
  pass the keeper calls: at the close of a run, and sooner if two
  slices in a row run over. It says what went wrong and proposes
  fixes.

Status: plan approved on 7 December 2026, not built yet. Start with:

- [`docs/PLAN.md`](docs/PLAN.md): the map of the plan.
- [`docs/modules/`](docs/modules/): the design of each part.
- [`docs/IDEAS.md`](docs/IDEAS.md): the owner's ideas, and where each
  one landed.
- [`docs/RESEARCH.md`](docs/RESEARCH.md): what others do, and what is
  borrowed.
- [`docs/PLATFORM.md`](docs/PLATFORM.md): what cloud sessions can and
  cannot do.
