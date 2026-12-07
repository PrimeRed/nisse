---
module: keeper
state: designed
kind: skill
phase: 2
order: 2
depends: [toolkit, helper]
files: [skills/nisse/**]
sources: []
done_check: trial:phase-2
review: false
slices:
  - {id: 1, kind: build, title: "assigning a run, and the wake", size: M, state: todo}
  - {id: 2, kind: build, title: "usage limits, recovery and closing", size: S, state: todo}
  - {id: 3, kind: build, title: "publishing, and the return report with its tap questions", size: S, state: todo}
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
   say so in one line and offer `nisse-start` or `nisse-adapt` as a
   tap question.
2. **Check it can be worked on:** CI on `main` is green and GitHub is
   starting runs. Otherwise say in one line what the owner can do.
3. **Settings, as last time** (D6). One tap question shows the last
   run's settings: "Go", "Change some" or "Change all".
4. **Open the run issue** (`nisse run open`) with the settings and
   this conversation's id. Rename this conversation `<Name>-keeper`.
5. **Tell the owner in three lines** what it will do, what it will
   not, and that the return report will be here. Then take the first
   wake.

One keeper conversation runs one run. Every wake re-reads what the
keeper already holds, so a keeper that carried on into a second run
would pay for the first one on every step. For the next run the
owner starts a new conversation.

### The settings

Each is a tap question, recommended answer first.

- **Modules this run** (D11): 1 · 2 (recommended) · 3 · a number.
  Each answer is shown with the modules it would cover.
- **Stop at the end of the phase:** yes (recommended) · no.
- **May do** (several): design · build · fix · pin · release ·
  garden.
- **From the queue this run** (several): the open defect lines in
  `docs/QUEUE.md`, each with its module.
- **Choices about what the user sees:** park them for me
  (recommended) · take the recommended answer when it can be undone,
  and list it for review.
- **Model for helpers:** the owner's choice, fixed for the run.
- **Effort:** high (recommended) · extra high · medium.
- **Leave alone** (several): the next modules, each with its one
  line.

High effort is the recommendation because, on current models, most
of the gain arrives by then and the level above costs much more for
a little (R23). `nisse report` shows cost per module by effort, so
the owner can change it on figures.

The settings a project keeps from run to run (its name, commands and
publish steps) are in `docs/NISSE.md`. A run's own answers are in its
run issue, and "as last time" reads them from the last closed one.

### Each wake

A wake is a helper's message, a GitHub event, or a check-in. Each
one is the same:

1. `git fetch`; read the helper's session state and the account's
   usage state; run `nisse next` with both.
2. Do what it prints:

| It prints | The keeper |
|---|---|
| `start` | schedules a check-in, then starts a helper with the three-line message, the run's model and effort, one repository, and the title `<Name>-helper <n>`; logs `started` with the helper's session id |
| `land` | runs `nisse land`; logs the helper's cost from its session; wakes again |
| `send_back` | sends the reason and the failing lines to the same helper |
| `rerun` | reruns the failed jobs once |
| `wait` | subscribes to the pull request's events if it has not; makes sure a wake is scheduled for the time given; ends its turn |
| `recover` | starts a fresh helper on the pushed branch. When `next` defers the slice after two tries, a subagent reads the figures table and the tail of the dead helper's record and writes the diagnosis to the run issue |
| `close` | closes the run (below) |

CI results reach the keeper as events on the pull request (F8).

**The check-in** is the net under everything else. It is scheduled
before a helper starts and again at every wake, 50 minutes ahead,
for as long as a helper is in flight. That catches a helper that
died, an event that never came, and a keeper that was restarted. It
also falls inside the hour for which the keeper's context stays
cached (F7). During a usage wait there is one wake, at the reset,
and no check-ins.

The keeper reads GitHub and the session's state, never a helper's
account of itself. A helper's one-line message only wakes it.

### Usage (D3)

- A limit reached: `next` answers `wait` with the reset time. The
  keeper schedules one wake then.
- A helper cut off by a limit is sent "continue" at the reset. Its
  work and its branch are intact; it pays once to reload what it
  held.
- The model is never changed. Besides the owner's rule, a switch
  breaks the cache for the whole conversation (R17).

### Watching cost (D14)

The keeper does not judge whether a helper is slow. `nisse finish`
flags a slice from its measured figures, the flagged helper explains
itself in its own pull request, and the keeper only carries the
count of flags into the return report. A model is called to diagnose
in one case alone: a helper that died and so could not explain
itself.

### Closing a run

`next` prints `close` with its reason. Then:

1. Nothing lands unchecked. Work in hand stays on its branch,
   pushed.
2. **Publish**, if the project's `docs/NISSE.md` lists publish steps
   and something landed. Helpers do not have the owner's connectors
   and the keeper does. It runs the steps through a subagent, so
   their output stays out of its own context, and keeps only the
   link.
3. `nisse run close` writes the reason, opens one pull request with
   the run's medians and any deferred states, and the keeper lands
   it through the same gate. Scheduled wakes are deleted.
4. **The return report** is the keeper's last message, and the first
   thing it says when the owner returns:

```
Stopped: the 2 modules for this run are built.
Landed: alarm (2 slices), world (1 slice). All green.
Designed for next time: timer, stopwatch.
Cost: $31, about $15 a module. 1 slice was flagged: its note is on pull request 43.
Decided for you: 2 choices, both can be undone.
Waiting on you: 1 question holds the timer module.
To try: <link>, 4 things.
```

Then it asks, as tap questions, four to a call (I28):

- the questions that hold a module, and the questions the new
  designs raised;
- the choices taken for review;
- at most three proposals for the process. One pass over the run's
  tables writes them, each with its figure. A proposal is a change
  to `CLAUDE.md`, `docs/RULES.md` or the kit, so it happens only on
  a yes, and through adapt.

`nisse answer` writes each answer into its module doc, and the
keeper lands those in one small pull request.

### Never

- Change the helpers' model.
- Merge without a green run on the exact commit.
- Skip, weaken or rerun-until-green a check.
- Raise a limit, or restart a closed run, without the owner.
- Take an action that cannot be undone, beyond the publish steps the
  owner wrote down: spend money, use an outside account, send data
  out, write a secret, rewrite history, delete what the owner made.
- Run two helpers at once, or start one from a helper.
- Commit to the repository by hand. Its only pull requests are the
  ones `nisse run close` and `nisse answer` write.

### Names (D10)

Each project has one folklore name that fits its work, recorded in
`docs/NISSE.md`. Its conversations are `<Name>-keeper`,
`<Name>-helper <n>`, `<Name>-start` and `<Name>-adapt`. No two
projects share a name.

## 3. Interface

- The skill `nisse` on the owner's account: `SKILL.md` under 200
  lines, with the settings questions and the return report format as
  separate files beside it.
- It is triggered by "assign a nisse", "how is the nisse", "stop the
  nisse", and by any wake in a keeper conversation. Account skills
  load in helpers too (F1), so its description says it is for the
  owner's conversations and a keeper's wakes, and never for a
  conversation on a `nisse/…` branch.

## 4. Acceptance

1. On the fixture, a run of three slices SHALL land all three with
   no owner input after "Go".
2. WHEN a pull request goes red, the keeper SHALL send it back, and
   SHALL merge only after a green run on the new commit.
3. WHEN a helper is ended from outside mid-slice, the next check-in
   SHALL lead to `recover`, and the slice SHALL land or be deferred
   with a diagnosis.
4. WHEN a second conversation is told to take over a run, it SHALL
   continue from the run issue with nothing lost, and the first
   SHALL be refused from then on.
5. WHEN a usage limit is reached, the keeper SHALL wait for the
   reset and continue with the same model.
6. A wake that ends in `wait` SHALL cost under 5 k tokens of new
   context.
7. The return report SHALL ask every waiting question as a tap
   question.

Proved by the Phase 2 trial and its forced-failure cases.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| The keeper runs a script and obeys it | Deterministic, cheap wakes; nothing to forget (principle 1) | An ordered list the keeper reasons through |
| A lasting conversation, not a scheduled task per wake | Only a conversation can start sessions and receive pull-request events. The owner returns to one place. A scheduled task starts a whole new session each time (F5) | A fresh keeper session per GitHub event; a workflow script |
| One run per keeper conversation | A keeper's cost is what it holds times its wakes. A new run in a new conversation starts that at nothing | A keeper that lives across runs |
| Events first, a 50-minute check-in under them | Background commands are lost when a session's worker restarts, which happened several times while this plan was written (F8). The check-in also keeps the cache warm | A background loop polling GitHub; a check-in at twice the median slice time |
| One helper at a time | The limit that binds is usage, not time (I3). Parallel helpers add collisions and nothing else (R6, R21) | Starting the next slice while CI runs |
| The budget is a count of modules | The owner's choice (D11). Usage is shown, not asked | A share of weekly usage |
| The keeper publishes, not the helper | A helper's session lacks the owner's connectors | A publish step inside a release slice |
| No watchdog judgment in the keeper | Flags come from measured figures in the script. A keeper comparing a helper against medians was a model doing arithmetic (D14) | The keeper calling an analyst at twice the median |

## 6. Map

- The session tools the keeper uses, and their limits:
  [`../PLATFORM.md`](../PLATFORM.md) F4, F5, F8, F12, F13.
- The old skill's "Each time you wake" and "Stopping", which this
  replaces: the `nisse` skill on the owner's account.

## 7. Open questions

None.

## 8. Built

Nothing yet.
