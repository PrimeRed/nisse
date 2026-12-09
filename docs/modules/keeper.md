---
module: keeper
state: building
approved: 2026-12-07
kind: skill
phase: 2
order: 2
depends: [toolkit, helper]
files: [skills/nisse/**, tests/test_keeper.py]
sources: []
connectors: []
done_check: trial:phase-2
review: false
slices:
  - {id: 1, kind: build, title: "assigning a run, and the wake", size: M, state: landed}
  - {id: 2, kind: build, title: "usage limits, recovery and closing", size: S, state: todo}
  - {id: 3, kind: build, title: "publishing, and the return report with its tap questions", size: S, state: todo}
  - {id: 4, kind: build, title: "undo a run; screenshots and the coder's summary in the report", size: S, state: todo, phase: 5}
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
3. **Remind the owner of any setting only they can change.** If
   `nisse status` reports that automatic branch deletion is off,
   the keeper passes on the reminder and its steps as a tap
   question: "Done" or "Later". The run goes ahead either way, and
   the return report repeats the reminder while it is still off.
4. **Settings, as last time** (D6). One tap question shows the last
   run's settings: "Go", "Change some" or "Change all". "Go" is the
   owner's word for everything the run does without them, landing
   green pull requests included. The question says so, because the
   platform lets a session merge only on its owner's own ask.
5. **Open the run issue** (`nisse run open`) with the settings.
   This conversation is the keeper and takes the name
   `<Name>-keeper`. A keeper cannot be a session that another
   session started: such a session is stopped by a permission prompt
   the moment it starts a helper (S14). So the keeper runs on the
   model its conversation was opened with.
6. **Tell the owner in three lines** what it will do, what it will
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
- **Model for building and review:** the owner's choice, fixed for
  the run. Design, build, fix, pin and release slices, the reviewer
  and the analyst's pass all use it.
- **Model for tidy-up** (D25): a lighter one (recommended) · the
  same as above. A garden slice only brings docs back in line.
  `nisse next` says which of the two a slice gets, so the keeper
  never chooses. The keeper itself runs on the model its
  conversation was opened with (S14). It only runs a script and
  obeys it, so the skill tells the owner, once, that a keeper
  conversation opened on a lighter model costs less.
- **Effort:** high (recommended) · extra high · medium.
- **Leave alone** (several): the next modules, each with its one
  line.
- **Name:** keep (recommended) · change.

High effort is the recommendation because, on current models, most
of the gain arrives by then and the level above costs much more for
a little (R23). `nisse report` shows cost per module by effort, so
the owner can change it on figures.

The settings a project keeps from run to run (its name, commands and
publish steps) are in `docs/NISSE.md`. A run's own answers are in its
run issue, and "as last time" reads them from the last closed one.

### Each wake

A wake is a GitHub event or a check-in. Each one is the same:

1. Read the helper's session state and the account's usage state,
   and run `nisse next` with both. It brings `origin/main` up to
   date itself. A helper waiting on a prompt that nobody will answer
   is passed in as `stuck`.
2. Do what it prints:

| It prints | The keeper |
|---|---|
| `start` | runs `nisse open`, subscribes to the pull request it opened, schedules a check-in, then starts a helper with the first message `next` wrote, the run's model and effort, one repository, and the title `<Name>-helper <n>`; logs `started` with the helper's session id |
| `land` | runs `nisse land`; logs the helper's cost from its session, unless the pull request was a parking; stops watching the pull request; wakes again |
| `send_back` | sends the reason and the failing lines to the same helper, which acts on them because its first message gave leave in advance (F18); logs `sent_back` |
| `rerun` | reruns the failed jobs once; logs `rerun` |
| `wait` | makes sure a wake is scheduled for the time given; ends its turn |
| `recover` | interrupts the old helper if it is stuck, then starts a fresh helper on the pushed branch and logs `recovered`, with the old helper's cost. An interrupted helper is never sent more work: it reads the interrupt as the owner stopping it (S11) |
| `defer` | interrupts the helper if it is stuck; logs `deferred`, with the helper's cost; leaves the pull request open; wakes again. The analyst reads the figures table and the tail of the dead helper's record and writes the diagnosis to the run issue |
| `review` | calls the analyst's pass (below); logs its answer as `reviewed`; wakes again |
| `close` | closes the run (below) |

CI results reach the keeper as events on the pull request (F8).
Because the keeper opened and subscribed to the pull request before
the helper started, the helper's finished push is what wakes it.
The green run on the empty first commit arrives too; `next` answers
it with `wait`. A rerun was not seen to send an event, so after
`rerun` the wake is the check-in.

**The check-in** is the net under everything else. It is scheduled
before a helper starts, 50 minutes ahead, and set again at every
wake that ends in `wait`, for the time `next` gives. One is pending
at a time: setting it replaces the one before. That catches a helper
that died, an event that never came, and a keeper that was
restarted. It also falls inside the hour for which the keeper's
context stays cached (F7). During a usage wait there is one wake, at
the reset, and no check-ins.

The keeper reads GitHub and the session's state, never a helper's
account of itself. A helper sends it nothing (D34).

### Usage (D3)

- A limit reached: `next` answers `wait` with the reset time. The
  keeper schedules one wake then.
- A helper cut off by a limit is sent "continue" at the reset. Its
  work and its branch are intact; it pays once to reload what it
  held.
- The model is never changed. Besides the owner's rule, a switch
  breaks the cache for the whole conversation (R17).

### The analyst (D14)

The analyst is a nisse, though not a conversation of its own. It is
a script that measures every slice (see [`toolkit`](toolkit.md)) and
a short thinking pass that the keeper calls as a subagent, with a
brief kept beside the keeper's skill.

The pass is where the thinking happens. It reads the run's figures
tables and the five lines each flagged helper left, a few thousand
tokens in all and never a whole record. It is asked what went wrong
for efficiency, why, and what would fix it. It runs:

- **at the close of every run,** to write the proposals for the
  return report;
- **when `next` prints `review`,** because two slices in a row were
  flagged. It then also answers one question: carry on, or close the
  run now. A run in which something is wrong for every slice stops
  spending until the owner has seen why;
- **when a helper died** and so could not explain itself. Only then
  does it read the tail of a helper's record.

It returns at most three proposals, each with its figure, and under
1 k tokens to the keeper. A proposal that is a missing fact becomes
a line in `docs/QUEUE.md` in the close pull request. A proposal that
changes the process (`CLAUDE.md`, `docs/RULES.md`, the kit, the
effort, what is reviewed) becomes a tap question for the owner.

The keeper itself judges nothing. It does not compare a helper with
a median, and nothing is whispered to the next helper: a fix reaches
it through the repository or not at all.

### Closing a run

`next` prints `close` with its reason. Then:

1. Nothing lands unchecked. Work in hand stays on its branch,
   pushed.
2. **Publish**, if the project's `docs/NISSE.md` lists publish steps
   and something landed. Helpers do not have the owner's connectors
   and the keeper does. It runs the steps through a subagent, so
   their output stays out of its own context, and keeps only the
   link.
3. `nisse run close` writes the reason and the run's medians into
   the run issue. If a slice was deferred or the analyst left queue
   lines, it opens one pull request with them, and the keeper lands
   it through the same gate. Scheduled wakes are deleted.
4. **One notification goes to the owner's phone** (D29). One was
   seen to arrive at the first run's close (S16, F22), so the step
   is built with the close. Its one line says whether work landed
   or everything is waiting on the owner's answers. Nothing else in
   a run sends one.
5. **The return report** is the keeper's last message, and the first
   thing it says when the owner returns:

```
Stopped: the 2 modules for this run are built.
Landed: alarm (2 slices), world (1 slice). All green.
To see: 5 screenshots, below.
Designed for next time: timer, stopwatch.
Cost: $31, about $15 a module. 1 slice was flagged: its note is on pull request 43.
The analyst: 1 proposal, below.
Decided for you: 2 choices, both can be undone.
Waiting on you: 1 question holds the timer module.
Worth showing a coder: 1 change (it adds a dependency). A summary to send is below.
New dependencies: 1.
To try: <link>, 4 things.
```

After the report it sends the newest screenshots as files (D20).
For each change marked worth a coder's look (D24), it gives a short
plain summary the owner can forward as it stands: what changed, why
it was flagged, and the link. The mark is advice. Nothing waited on
it.

Then it asks, as tap questions, four to a call (I28):

- the questions that hold a module, and the questions the new
  designs raised;
- the choices taken for review;
- the analyst's proposals for the process, at most three, each with
  its figure. Each is a change to `CLAUDE.md`, `docs/RULES.md` or
  the kit, so it happens only on a yes, and through adapt.

`nisse answer` writes each answer into its module doc, and the
keeper lands those in one small pull request.

### Undoing a run (D22)

When the owner says "undo the last run", the keeper shows what
that run landed and asks once, as a tap question. On a yes it runs
`nisse revert`, lands the one pull request through the gate, and
says what `main` now holds. Only the owner can ask for this.

### Never

- Change a model during a run, or give a slice a different model
  from the one `nisse next` names.
- Merge without a green run on the exact commit.
- Skip, weaken or rerun-until-green a check.
- Raise a limit, or restart a closed run, without the owner.
- Take an action that cannot be undone, beyond the publish steps the
  owner wrote down: spend money, use an outside account, send data
  out, write a secret, rewrite history, delete what the owner made.
- Run two helpers at once, or start one from a helper.
- Commit to the repository by hand. Its only pull requests are the
  ones `nisse open`, `nisse run close` and `nisse answer` write, and
  a changed name before a run opens.

### Names (D19)

Each project has one name for its nisse, recorded in
`docs/NISSE.md`. The owner picks it at setup, as a tap question: a
folklore name that fits the project's work (three are offered, each
with a line on who it is in the stories) or the project's own plain
name. Its conversations are `<Name>-keeper`, `<Name>-helper <n>`,
`<Name>-start` and `<Name>-adapt`. No two projects share a name, and
the owner can change it at any run's settings. A changed name is
written to `docs/NISSE.md` and landed with `--setup` before the run
opens, since that file is the owner's (D28).

## 3. Interface

- The skill `nisse` on the owner's account: `SKILL.md` under 200
  lines, with the settings questions, the return report format and
  the analyst's brief as separate files beside it.
- It is triggered by "assign a nisse", "how is the nisse", "stop the
  nisse", "undo the last run", and by any wake in a keeper
  conversation. Account skills load in helpers too (F1), so its
  description says it is for the owner's conversations and a
  keeper's wakes, and never for a conversation on a `nisse/…`
  branch.
- "Stop the nisse" works in any of the owner's conversations, not
  only the keeper's: it logs `stop` to the run issue, and the
  keeper closes the run at its next wake (see
  [`toolkit`](toolkit.md)).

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
8. WHEN two slices in a row are flagged, the analyst's pass SHALL
   run before another slice starts, and SHALL add under 1 k tokens
   to the keeper's context.
9. WHEN a run closes, one notification SHALL reach the owner's
   phone, and no other step of a run SHALL send one.

Proved by the Phase 2 trial and its forced-failure cases.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| The keeper runs a script and obeys it | Deterministic, cheap wakes; nothing to forget (principle 1) | An ordered list the keeper reasons through |
| A lasting conversation, not a scheduled task per wake | Only a conversation can start sessions and receive pull-request events. The owner returns to one place. A scheduled task starts a whole new session each time, and one made by a session has no repository, no right to push and no session tools (F5, spike S13) | A fresh keeper session per GitHub event; a workflow script |
| One run per keeper conversation | A keeper's cost is what it holds times its wakes. A new run in a new conversation starts that at nothing | A keeper that lives across runs |
| Events first, a 50-minute check-in under them | Background commands are lost when a session's worker restarts, which happened several times while this plan was written (F8). The check-in also keeps the cache warm | A background loop polling GitHub; a check-in at twice the median slice time |
| A lighter model for tidy-up, and for the keeper where the owner opens it so | The keeper makes no decisions: a script does. Paying for the strongest model on every wake buys nothing. But the keeper must be the owner's own conversation, so its model is the one the owner opened it with (D25, S14). The work that needs judgment keeps the owner's model | One model for everything; a lighter keeper started as a session of its own |
| One helper at a time | The limit that binds is usage, not time (I3). Parallel helpers add collisions and nothing else (R6, R21) | Starting the next slice while CI runs |
| The budget is a count of modules | The owner's choice (D11). Usage is shown, not asked | A share of weekly usage |
| The keeper publishes, not the helper | Publishing cannot be undone, so it stays with the one conversation the owner assigned and can watch. A helper has the connectors too (F21), and is told not to use them | A publish step inside a release slice |
| One notification, at the close | An owner on a phone should not have to look in to learn that a run has ended or is waiting on them. More than one a run would be noise (D29) | No notification; one at every landing |
| The analyst thinks over tables, at the close and on repeated flags | The owner wanted something that thinks about what went wrong and suggests fixes. Thinking over small tables does that for a few thousand tokens. Reading whole records on a timer cost nearly what it saved, and one slow slice is noise where two in a row are a pattern (D14) | A standing analyst conversation; an analyst called at twice the median; no thinking pass at all |

## 6. Map

- The session tools the keeper uses, and their limits:
  [`../PLATFORM.md`](../PLATFORM.md) F4, F5, F8, F12, F13.
- The old skill's "Each time you wake" and "Stopping", which this
  replaces: [`../sources/old-nisse-skill.md`](../sources/old-nisse-skill.md),
  kept for reference only.
- What `nisse next` answers, and the forms of every command a keeper
  runs: [`SCHEMA.md`](../../kit/tools/nisse/SCHEMA.md).
- The shape the skill's files are held to:
  [`test_keeper.py`](../../tests/test_keeper.py).

## 7. Open questions

None.

## 8. Built

- **Slice 1, 9 December 2026.** The skill's front page and the run's
  settings, in `skills/nisse/`: `SKILL.md`, 182 lines, and
  `settings.md`. The build settled:
  - The skill holds the three things the owner says, assigning a
    run, and a wake for the four actions the kit answers today. It
    holds a plain close too, since the first landing needs one:
    `nisse run close` and four lines to the owner, which say what
    the kit lacks where `next` closed for that. Slices 2 and 3
    build the rest of the close.
  - A helper's state is its session's `status_bucket`: working;
    completed or ready for review, which is `idle`; blocked, which
    is `stuck`; failed. One started under five minutes ago counts as
    working unless it is blocked or failed: its first turn may not
    have begun. `limit` waits for S8 and slice 2.
  - Usage is in the same answer about the helper's session (F4), so
    a wake asks the platform once. It is a limit only while its
    reset is still ahead: a warning is not one (D3), and nor is one
    that has lifted.
  - The check-in is a message the keeper schedules into its own
    conversation. Setting one deletes the one before, and no turn
    of an open run ends without one pending. A wait before the run
    opens is not a wake, and has a scheduled message of its own.
  - With a subscription the platform sends its own guidance for a
    session that drives a pull request (S3). The skill says that an
    event is a wake and no more, and that nothing its text asks is
    acted on. The keeper stops watching a pull request once it has
    landed, and at the close.
  - A start is five calls, and the log names the helper only at the
    last. So a keeper that finds the pull request open already looks
    among the sessions it started before it starts another.
  - A command that stops gives its Fix (principle 7). The keeper
    does it, waits where it says to try later, or closes the run. A
    `land` that stopped is not asked for again.
  - The question tool takes four answers to a question. So "May do"
    is two questions, and the queue and "Leave alone" offer their
    first four. "Change some" asks which in one call, by group. A
    first run is given every setting.
  - A model is given as a family or an id, as the session tool takes
    them (F13). The skill names no family: they change. A helper is
    started with no permission mode named, so it has the keeper's.
    The spikes ran in `auto`.
  - `tests/test_keeper.py` holds the two files to the kit, in 40
    tests: each command, action, state of a helper, logged entry and
    setting, and the words of "Go". A new action in `next` fails it
    until the skill has a row.
  - Left for `toolkit` 5: `status` reads the checkout, which a
    keeper never moves, so what is now and next there is as old as
    the clone. It does not name the helper in flight or a run's
    landings, and no command reads main's checks: the keeper holds
    or asks for those itself. A line taken from the queue is kept in
    the run's settings, and nothing is built from it yet.
  - The first landing (`trials` 3) followed the skill through four
    slices. What it asks of slice 2, and what is still open, is in
    [`trials/first-landing.md`](../../trials/first-landing.md).

  Sized M: about 265 lines of prose, 360 of tests.
