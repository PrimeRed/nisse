---
module: keeper
state: designed
kind: skill
depends: [toolkit, helper]
done_check: the Phase 2 trial in trials.md
slices:
  - {id: 1, title: "assigning a run, and the wake", size: M, state: todo}
  - {id: 2, title: "usage limits, the watchdog and stopping", size: S, state: todo}
  - {id: 3, title: "the return report and its tap questions", size: S, state: todo}
---

# keeper: the skill that runs a run

## 1. Purpose

The keeper is the conversation the owner assigns a run in. It starts
helpers, lands their pull requests and reports back. It is thin: on
every wake it runs `nisse next` and does what that prints.

Not its purpose: building, reviewing, or holding the project in its
conversation. It keeps almost nothing in mind. The run issue, the
repository and GitHub hold the state, so any conversation can take
over as keeper (principle 2).

## 2. Behaviour

### Assigning a run

When the owner says "assign a nisse":

1. **Find the project** and clone it. No kit, or `nisse check` fails:
   say so in one line and offer `nisse-start` as a tap question.
2. **Check it can be worked on:** CI on `main` is green and GitHub is
   starting runs. Otherwise say in one line what the owner can do.
3. **Settings, as last time** (D6). One tap question shows the last
   run's settings: "Go", "Change some" or "Change all".
4. **Open the run issue** (`nisse run open`) with the settings and
   this conversation's id. Rename this conversation `<Name>-keeper`.
5. **Tell the owner in three lines** what it will do, what it will
   not, and that the return report will be here. Then take the first
   wake.

### The settings

Each is a tap question, recommended answer first.

- **Modules this run** (D11): 1 · 2 (recommended) · 3 · a number.
  Each answer is shown with the modules it would cover.
- **Stop at the end of the phase:** yes (recommended) · no.
- **May do** (several): design · build · fix · release.
- **Choices about what the user sees:** park them for me
  (recommended) · take the recommended answer when it can be undone,
  and list it for review.
- **Designs before building** (D8): build as designed (recommended) ·
  review the next modules' designs with me first · redesign just in
  time.
- **Model for helpers:** the owner's choice, fixed for the run.
- **Effort:** high (recommended) · extra high · medium.
- **Leave alone** (several): the next modules, each with its one
  line.

High effort is the recommendation because, on current models, most of
the gain arrives by then and the level above costs much more for a
little (R23). The analyst reports cost per slice by effort so the
owner can change it on figures.

### Each wake

A wake is a helper's message, a GitHub event, or a scheduled
check-in. Each one is the same:

1. `git fetch`, then `nisse next`.
2. Do what it prints:

| It prints | The keeper |
|---|---|
| `start` | checks usage (below); starts a helper with `nisse brief` as its first message, the run's model and effort, and the title `<Name>-helper <n>`; schedules a check-in |
| `land` | runs `nisse land`; records the helper's figures in the run issue; wakes again |
| `send_back` | sends the failing lines to the helper if it was active within 50 minutes; otherwise starts a fresh helper with a fix slice |
| `rerun` | reruns the failed jobs once |
| `wait` | subscribes to the pull request's events if it has not; ends its turn |
| `ask_owner` or `stop` | stops (below) |

CI results reach the keeper as events on the pull request (F8). The
check-in is the fallback, set at about twice the median time of a
slice.

The keeper reads GitHub, never a helper's account of itself. A
helper's one-line message only wakes it.

### Usage (D3)

- Before a `start`, the keeper reads the account's usage state.
  A limit reached: it schedules a wake at the reset and waits.
- A helper cut off by a limit is sent "continue" at the reset. Its
  work and its branch are intact; it pays once to reload what it
  held.
- The model is never changed. Besides the owner's rule, a switch
  breaks the cache for the whole conversation (R17).

### The watchdog

At each check-in the keeper compares the helper in flight with the
project's medians, which it keeps in the run issue and
`docs/NISSE.md`:

- more than twice the median time or usage for its size;
- no activity for 20 minutes;
- `nisse blocked` or a third failure.

Any of these calls the analyst (see [`analyst`](analyst.md)).
The helper is never shown these numbers (R22).

### What it records

For each slice, from the helper's session: cost, tokens by kind
(fresh, cached, written), steps, minutes, CI attempts, review
findings. One entry in the run issue per slice.

### Stopping, and the return report

1. Nothing lands unchecked. Work in hand stays on its branch, pushed.
2. `nisse run close` writes the reason. Check-ins are deleted.
3. A garden slice updates `docs/NISSE.md` with the run's medians,
   through a normal pull request.
4. The return report is the keeper's last message, and the first
   thing it says when the owner returns:

```
Stopped: the 2 modules for this run are built.
Landed: alarm (2 slices), world (1 slice). All green.
Cost: $31, about $10 a slice. One slice ran over; the analyst's note is in the run issue.
Decided for you: 2 choices, both can be undone.
Waiting on you: 1 question holds the timer module.
To try: <link>, 4 things.
```

Then it asks the waiting questions and the choices taken for review
as tap questions, four to a call (I28). The answers go back into the
module docs in one small pull request.

### Never

- Change the helpers' model.
- Merge without a green run on the exact commit.
- Skip, weaken or rerun-until-green a check.
- Raise a limit, or restart a stopped run, without the owner.
- Take an action that cannot be undone: spend money, use an outside
  account, send data out, write a secret, rewrite history, delete
  what the owner made.
- Run two helpers at once, or start one from a helper.

### Names (D10)

Each project has one folklore name that fits its work, recorded in
`docs/NISSE.md`. Its conversations are `<Name>-keeper`,
`<Name>-helper <n>` and `<Name>-start`. No two projects share a name.

## 3. Interface

- The skill `nisse` on the owner's account: `SKILL.md` under 200
  lines, with the settings questions, the return report format and
  the analyst's brief as separate files beside it.
- It is triggered by "assign a nisse", "how is the nisse", "stop the
  nisse", and by any wake in a keeper conversation.

## 4. Acceptance

1. On the fixture, a run of three slices SHALL land all three with no
   owner input after "Go".
2. WHEN a pull request goes red, the keeper SHALL send it back, and
   SHALL merge only after a green run on the new commit.
3. WHEN a second conversation is told to take over a run, it SHALL
   continue from the run issue with nothing lost.
4. WHEN a usage limit is reached, the keeper SHALL wait for the reset
   and continue with the same model.
5. A wake that ends in `wait` SHALL cost under 5 k tokens of new
   context.
6. The return report SHALL ask every parked question as a tap
   question.

Proved by the Phase 2 trial and its forced-failure cases.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| The keeper runs a script and obeys it | Deterministic, cheap wakes; nothing to forget (principle 1) | An ordered list the keeper reasons through |
| A lasting conversation, not a scheduled task per wake | The owner returns to one place; helpers have one address. A scheduled task starts a whole new session each time (F5) | A fresh keeper session per GitHub event |
| Events first, a check-in as fallback | Background commands are lost when a session's worker restarts, which happened twice while this plan was written (F8) | A background loop polling GitHub |
| One helper at a time | Parallel agents cost several times more and collide (R6, R21). Time is not a goal (I3) | Starting the next slice while CI runs |
| The budget is a count of modules | The owner's choice (D11). Usage is shown, not asked | A share of weekly usage |
| Medians, not predictions | A model's own cost estimates barely track reality; measured history does (R22) | The keeper estimating each slice |

## 6. Map

- The session tools the keeper uses, and their limits:
  `PLATFORM.md` F4, F5, F8.
- The old skill's "Each time you wake" and "Stopping", which this
  replaces: the `nisse` skill on the owner's account.

## 7. Open questions

None.

## 8. Built

Nothing yet.
