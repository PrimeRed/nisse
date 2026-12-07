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
- a change to what the plan says is asked of the owner first;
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
- `docs/RESEARCH.md`, `docs/IDEAS.md`: reference, opened when a doc
  points there.

## How the docs are written

- One home per fact. A decision lives in one table; other docs point
  to it by its tag (D, I, R, B, F, S).
- What and why, not how. No build steps in a module doc.
- No logs. When something changes, its line is edited in place, and
  a replaced decision is marked superseded.
- Plain declarative prose, lines wrapped at about 72 characters, no
  em-dashes, "the owner" in the third person.
- A module doc keeps the format in `docs/modules/doc-model.md`.

## Boundaries

- Antikron (the owner's other project) is never changed from here.
  Changes to it are listed with reasons and asked of the owner first.
- A cloud session cannot change repository settings or create
  repositories. Give the owner the steps for a browser instead.
- Commit and push finished work to `main`. Open a pull request only
  when asked.

## Checks

None exist yet. Phase 1 adds `tools/nisse/nisse check` and the unit
tests, and this section will then name the exact commands.
