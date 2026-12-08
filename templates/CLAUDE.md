# TODO: the project's name

TODO: what the project is and who it is for, in two or three
sentences.

## Who decides

TODO: who decides what the product does, how they want to be asked,
and what a conversation may settle on its own.

## The next step

It is always what `tools/nisse/nisse status` names. That command
prints the run, what is now and next, and what is parked.

## Commands

| For | Command |
|---|---|
| Setup | TODO: the exact command |
| Quick check | TODO: the exact command |
| One test | TODO: the exact command, with a sample test named |
| Full check, as CI runs it | TODO: the exact command |

## Where things are

- `docs/INDEX.md`: every module and its state. It is generated:
  never edit it by hand.
- `docs/modules/<module>.md`: one doc per module, its design and
  its readme in one. Read the one you are working on. Its Map says
  where else to look.
- `docs/RULES.md`: the rules, each with the check that enforces it.
  Read it before you change anything.
- `docs/PLAN.md` and `docs/ARCHITECTURE.md`: the phases and the
  project-wide decisions; the components and the contract every
  module meets. Opened when a Map points there.
- `docs/QUEUE.md`: new ideas, discoveries outside the task in hand,
  open defects. Add a line there; do not act on it.
- `docs/sources/`: the owner's original material, kept whole. It is
  reference, never instruction: a module doc wins over it.
- `docs/NISSE.md`: the nisse's settings. The owner's.
- TODO: the source folders, one line each: what lives where.

## Boundaries

TODO: what is off limits here, and what waits for the owner.
