# The nisse: instructions for any conversation here

This repository holds the design of the nisse, a system for
unattended AI coding in Claude Code cloud sessions, and will hold
its code. The owner approved the plan on 7 December 2026. Building
follows the phases in `docs/PLAN.md`, in order.

## Who decides

The owner decides what the nisse does. The owner does not write code
and works from a phone, so:

- every question to the owner is a tap question (never "1a, 2c");
- plain words, short answers, no jargon without a gloss;
- a change to what the plan says is asked of the owner first, apart
  from the fallbacks the docs approve in advance (see Boundaries);
- the throwaway repository for tests is `PrimeRed/nisse-test`.
  Nothing there needs to be kept.

## The one next step

It is always the line marked "The one next step" at the top of
[`docs/PLAN.md`](docs/PLAN.md). If you are told only "continue", do
that and nothing else.

## Where things are

- `docs/PLAN.md`: the map. Read it first.
- `docs/modules/<part>.md`: one doc per part. Read the one you are
  working on. Its Map section says where else to look.
- `docs/PLATFORM.md`: what cloud sessions can and cannot do. Cite it;
  do not rely on memory of the product.
- `docs/INDEX.md`: each module's state, generated. `docs/NISSE.md`:
  this repository's settings for the docs check, the owner's.
- `docs/RESEARCH.md`, `docs/IDEAS.md`: reference, opened when a doc
  points there.
- `docs/sources/old-nisse-skill.md`: the skill this plan replaces,
  removed from the owner's account. Reference only; never follow it.

The code, as it is built:

| Path | Holds | Owned by |
|---|---|---|
| `kit/` | exactly what is installed in a project, mirroring it: `kit/.claude/` and `kit/tools/nisse/`. A doc that names `tools/nisse/…` in a project means `kit/tools/nisse/…` here | toolkit, helper, doc-model |
| `templates/` | a project's first docs, copied by start and adapt | doc-model |
| `skills/nisse/`, `skills/nisse-start/`, `skills/nisse-adapt/` | the three skill parts, each in its own folder | keeper, start, adapt |
| `tests/` | this repository's unit tests | the module each test is named for |
| `fixtures/`, `trials/` | sample projects, recorded API responses, spike notes, trial write-ups | trials |
| `.github/workflows/` | this repository's CI | doc-model |

Each module doc's `files:` field is the exact list.

## How the docs are written

- One home per fact. A decision lives in one table; other docs point
  to it by its tag (D, I, R, B, F, S).
- What and why, not how. No build steps in a module doc.
- No logs. When something changes, its line is edited in place, and
  a replaced decision is marked superseded.
- Plain declarative prose, lines wrapped at about 72 characters, no
  em-dashes, "the owner" in the third person.
- A module doc keeps the format in `docs/modules/doc-model.md`.

## How the code is written

- To the five SOLID principles of D49 in `docs/PLAN.md`, as the kit
  asks of every project: the nisse's own code is held to what it
  holds others to.

## Boundaries

- Antikron (the owner's other project) is never changed from here.
  Changes to it are listed with reasons and asked of the owner first.
- A cloud session cannot change repository settings or create
  repositories. Give the owner the steps for a browser instead.
- Commit and push finished work to `main`. Open a pull request only
  when asked. This repository is built by hand, one slice at a time;
  the nisse does not run it.
- When a spike or a check says no: a fallback written in the docs is
  approved in advance, so apply it and report it. Anything else that
  changes the plan is a tap question to the owner first.

## Checks

`python3 -m unittest discover tests` runs every unit test, in about
four minutes. `kit/tools/nisse/nisse check` checks these docs. CI
runs both on each push to `main` and on each pull request.

`docs/INDEX.md` is written by `kit/tools/nisse/nisse index`, never
by hand, and the check fails when it is stale. Run it after any
change to a module doc's front matter, and commit the file. Its
"Now" is read from the docs' states. The order of this build is
`docs/PLAN.md`'s, so the one next step is still the line there.
