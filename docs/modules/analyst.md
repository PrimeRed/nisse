---
module: analyst
state: designed
kind: skill-part
depends: [keeper]
done_check: the Phase 4 trial in trials.md
slices:
  - {id: 1, title: "the analyst's brief and the diagnosis", size: S, state: todo}
  - {id: 2, title: "the daily report and the learning loop", size: S, state: todo}
---

# analyst: diagnosis, the daily report, and how the process learns

## 1. Purpose

Find out why a slice went wrong or ran long, tell the owner each day
how a run is going, and turn what was learned into small, measured
changes (I20, I21, I22).

Not its purpose: tuning helpers hour by hour. The first version of
this idea read every helper's transcript on a timer; that costs
nearly what it saves and makes every helper behave differently (I19).

## 2. Behaviour

The analyst is a subagent the keeper starts, with a fresh context and
a brief kept beside the keeper's skill. It is not a conversation of
its own. It returns under 1 k tokens to the keeper and writes its
findings to the run issue.

### Two triggers

**A problem** (the watchdog in [`keeper`](keeper.md)): a slice at
twice the median, a silent helper, a third failure, a `nisse blocked`
report. The analyst reads that helper's record and answers three
things, with figures:

1. Where the usage went: reading, building, checks, retries, waiting.
2. The cause.
3. One fix, sorted into a class below.

**Once a day** while a run is open. The daily report goes to the run
issue, with one line to the owner's phone:

- slices landed, each against the median for its size;
- usage spent on slices that did not land;
- first-pass green, review findings and what the reviews cost;
- steps that did one thing where several could have gone together;
- usage left this week and when it resets;
- anything unusual, with its figure;
- at most three proposals, each with its evidence.

### What a fix may change

| Class | Examples | When |
|---|---|---|
| Unstick | interrupt a helper looping on a check and hand it the diagnosis; end one that is past help and start fresh | now |
| Note | a fact the next helper needs and the docs lack: "the single-test command for the simulator is X"; "module doc's Map points at a file that moved" | added to the run issue; `nisse brief` gives it to the next helper (D2) |
| Shape | split a slice that is too big; reuse or not reuse a warm helper | the keeper applies it to the next slice, logged with its figure |
| Process | anything in `CLAUDE.md`, `docs/RULES.md`, the kit or the nisse's skills; the effort; what is reviewed | a proposal for the owner, as a tap question |
| Never | the model; skipping or weakening a check; reading less than the must-read | never |

A note lasts for the run. At the close of the run the owner is asked
which notes to keep. A kept note moves to where it belongs: the
module's Map, `docs/RULES.md` with a check, or `CLAUDE.md`. The rest
are dropped. Notes that pile up unreviewed turn stale and start to
mislead (R23).

### How the process learns

- **One change at a time.** Each accepted proposal is measured on the
  next slices against the ones before it: cost per landed slice,
  first-pass green, review findings. It is kept or reverted on those
  figures (R17).
- **Additions need a measured problem.** A new rule in the helper's
  skill, a new hook, a new check: each cites the figures that call for
  it (principle 9).
- **Rules are retired too.** Every proposal to add a line names a
  line that could go. On a fixture, a rule is tested by removing it.
- **Findings that repeat become checks.** When the reviewer raises the
  same kind of problem three times, the analyst proposes a linter or a
  docs-check rule whose message says how to fix it (R16).
- **Across projects.** A pattern seen in two projects becomes an issue
  on the nisse repository.

### Medians

The keeper keeps the median cost, time and steps for each slice size
(S, M, L) in `docs/NISSE.md`. Until a project has five slices of a
size, the nisse's defaults stand in. The medians are the yardstick
for the watchdog and for the start skill when it sizes slices. They
are never shown to helpers (R22).

## 3. Interface

- `analyst-brief.md` and `daily-report.md` beside the keeper's
  `SKILL.md`.
- Its inputs: the run issue, the session figures of each helper
  (cost, tokens by kind, steps, time), and a helper's event record
  when diagnosing.

## 4. Acceptance

1. WHEN a slice on the fixture is forced to twice the median, the
   analyst SHALL be called and SHALL report the cause with figures.
2. WHEN its fix is a note, the next helper's brief SHALL contain it.
3. WHEN its fix is a process change, nothing SHALL change until the
   owner answers.
4. The daily report SHALL appear in the run issue once a day while a
   run is open, and not otherwise.
5. A diagnosis SHALL add under 1 k tokens to the keeper's context.

Proved by the Phase 4 trial.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| A subagent of the keeper, not a third conversation | One part fewer. It reads much and returns little, which is what subagents are for (R2c) | A scheduled conversation of its own |
| Triggered by overruns and once a day | The owner's choice (D2, I22) | Hourly, as first tried |
| The trigger is twice the median | The same task can vary by a third between identical runs, so a tighter margin would fire constantly (R22, unverified) | 1.5 times an estimate |
| Notes travel in the run issue, not in commits | The keeper never commits during a run; a note is visible, dated and easy to drop | Editing `CLAUDE.md` during a run |
| Process changes only through the owner | Live changes to the process are what "trying to save tokens burns more" warns about | Letting the analyst rewrite the helper's skill |

## 6. Map

- What can be measured per session: `PLATFORM.md` F4.
- How to test a change to a harness: `RESEARCH.md` R17.
- The compounding loop and its need for pruning: `RESEARCH.md` R8,
  R23.

## 7. Open questions

None.

## 8. Built

Nothing yet.
