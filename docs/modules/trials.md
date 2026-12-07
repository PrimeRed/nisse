---
module: trials
state: designed
kind: test
depends: [doc-model, toolkit, helper, keeper, analyst, start]
done_check: python3 -m unittest discover tests
slices:
  - {id: 1, title: "the eight spikes", size: S, state: todo}
  - {id: 2, title: "fixtures and the Phase 2 trial", size: M, state: todo}
  - {id: 3, title: "the start trials and the real trial", size: M, state: todo}
  - {id: 4, title: "removal tests", size: S, state: todo}
---

# trials: how the nisse is proved

## 1. Purpose

Show, with figures, that each part of the nisse works and pays for
itself, before it is trusted with a real project and again each time
a model changes.

Not its purpose: testing the projects the nisse builds. Those have
their own checks.

## 2. Behaviour

### The spikes (Phase 0)

Each is a small, real try on a throwaway repository. Each ends in a
yes or a no. A no changes the design before anything is built on it.

| # | Question | The design leans on it for |
|---|---|---|
| S1 | Does a helper started by `create_session` load the repository's `.claude` skill, reviewer and hooks? | the kit |
| S2 | Do the REST calls work through the cloud proxy: open a pull request, read check runs, merge with a commit guard, rerun failed jobs, update a branch, create and comment on an issue? | `nisse finish`, `land`, `log` |
| S3 | Does a CI result reach an idle keeper as an event, and how fast? | the wake |
| S4 | What does waking an idle helper cost inside the hour, and after it? | sending a red check back |
| S5 | Does a Stop hook block a helper in a cloud session, and does the session-start hook's output reach it? | the hooks |
| S6 | Do a helper's session figures include its reviewer subagent, and how many steps it took? | the measures |
| S7 | Can a helper push and call the API with no permission prompt? | unattended running |
| S8 | What does a helper cut off by a usage limit look like, and does "continue" resume it? | waiting out a limit |

### The fixtures

Small sample projects in the nisse repository:

- **idea:** three sentences describing a small tool.
- **rough plan:** one long document mixing goals, design and to-dos.
- **structured:** a tiny project already in the nisse's format, with
  five modules, used for the keeper and helper trials.
- **messy:** working code with no tests, stale docs and unclear
  commands.

### The trials

| Phase | Trial | Passes when |
|---|---|---|
| 1 | unit tests of the toolkit, on the structured fixture and recorded API responses | all green in CI, with no model involved |
| 2 | a run on the structured fixture | three slices land unattended; one forced red is sent back and fixed; a second conversation takes over as keeper; figures are in the run issue |
| 3 | start, on the idea and rough-plan fixtures; then a first real small project | the rubric passes; the fresh-conversation test passes |
| 4 | a slice forced to overrun | the analyst is called and names the cause with figures; its note reaches the next helper |
| 5 | convert on the messy fixture; check-up on a copy of antikron | a verified map and pin tests exist before any change; antikron's issues are listed and nothing is changed |
| 6 | a real trial against the old nisse's figures | lower usage per landed slice, with first-pass green at least as high |

### How a change is judged

Every change to the nisse is a guess until measured (R17):

- one change at a time;
- the same fixture, model and effort on both sides;
- scored on more than success: cost per landed slice counting every
  conversation and subagent, first-pass green, review findings, and
  whether the acceptance lines were met;
- when a change does worse, the record is read before it is reverted.

### Removal tests

After roll-out, and after each new model, one part is switched off on
the structured fixture: the Stop hook, the reviewer, a rule in the
helper's skill, the watchdog. If the figures hold without it, the
owner is asked whether to remove it. Every part encodes a guess about
what the model cannot do, and those guesses age (B15).

## 3. Interface

`fixtures/`, `tests/` and `trials/` in the nisse repository, and a
short write-up per trial in this doc's Built section.

## 4. Acceptance

1. Each spike SHALL have a recorded yes or no in `PLATFORM.md`.
2. Each trial in the table SHALL have its figures recorded here.
3. No phase SHALL begin before the trial of the phase before it has
   passed.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| Spikes before anything else | Several facts the design rests on were read from documentation, not tried. Two things the first draft assumed turned out to be blocked | Finding out during Phase 2 |
| A thin slice end to end in Phase 2 | The first draft would have built every part before its first real use | Building in layers |
| Fixtures in the repository | Trials can be repeated after every change and every new model | Trying only on real projects |
| Removal tests on a schedule | Without them a harness only grows (principle 9) | Removing parts when someone notices |

## 6. Map

- The facts under test: `PLATFORM.md`.
- Anthropic's method for testing a harness change: `RESEARCH.md` R17.

## 7. Open questions

None.

## 8. Built

Nothing yet.
