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
  - {id: 2, kind: build, title: "usage limits, recovery and closing", size: S, state: landed}
  - {id: 3, kind: build, title: "publishing, and the return report with its tap questions", size: S, state: landed}
  - {id: 4, kind: build, title: "undo a run; screenshots and the coder's summary in the report", size: S, state: todo, phase: 5}
  - {id: 5, kind: build, title: "the Phase 2 trial's asks: a 15-minute first check-in, ceilings for the analyst, the queue", size: S, state: landed, phase: 3}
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
   not, and that the return report will be here. What it will do
   names the modules it builds and the designs it then writes one
   phase ahead (D15), as the settings showed them. Then take the
   first wake.

One keeper conversation runs one run, for the reason under
Decisions. For the next run the owner starts a new conversation.

### Taking over a run

When a keeper has gone, or stopped answering, the owner tells
another conversation to take over the run, and is asked once to
confirm, with the old keeper's state. `nisse run take` writes the
new keeper into the run issue. From then on the old keeper's `next`
and `land` are refused, and an old keeper that wakes lets go of its
check-in and its pull request and closes nothing. The new keeper
finds the helper in flight in the run's log, and watches the pull
request in flight. A pull request's events go to one session at a
time (F13), so the new keeper asks for them again at each wake until
the old keeper has let go, and the check-in carries the run
meanwhile.

### The settings

Each is a tap question, recommended answer first.

- **Modules this run** (D11): 1 · 2 (recommended) · 3 · a number.
  Each answer is shown with the modules it would cover.
- **Stop at the end of the phase:** yes (recommended) · no.
- **May do** (several): design · build · fix · pin · release ·
  garden.
- **From the queue this run** (several): the open defect lines in
  `docs/QUEUE.md`, each with its module, offered beside "Go"
  whenever there are some: the queue changes from run to run.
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
After a run that could only design, as [`start`](start.md)'s, "may
do" and "leave alone" go back to their recommended answers.

### Each wake

A wake is a GitHub event or a check-in. Each one is the same:

1. Read the helper's session state and the account's usage state,
   and run `nisse next` with both. It brings `origin/main` up to
   date itself. A helper waiting on a prompt that nobody will answer
   is passed in as `stuck`, and one a usage limit cut off as
   `limit`.
2. Do what it prints:

| It prints | The keeper |
|---|---|
| `start` | runs `nisse open`, subscribes to the pull request it opened, schedules a check-in, then starts a helper with the first message `next` wrote, the run's model and effort, one repository, and the title `<Name>-helper <n>`; logs `started` with the helper's session id |
| `land` | runs `nisse land`; logs the helper's cost from its session, as `landed`, or as `priced` for a parking; stops watching the pull request; wakes again |
| `send_back` | sends the reason and the failing lines to the same helper, which acts on them because its first message gave leave in advance (F18); logs `sent_back` |
| `rerun` | reruns the failed jobs once; logs `rerun` |
| `wait` | makes sure a wake is scheduled for the time given; ends its turn |
| `recover` | interrupts the old helper if it is stuck, then starts a fresh helper on the pushed branch and logs `recovered`, with the old helper's cost. An interrupted helper is never sent more work: it reads the interrupt as the owner stopping it (S11) |
| `defer` | interrupts the helper if it is stuck; logs `deferred`, with the helper's cost; leaves the pull request open; wakes again. Unless `finish` gave up, which the helper explained, the analyst first reads the dead helper's figures and the tail of its record, and its diagnosis goes into the `deferred` entry |
| `review` | calls the analyst's pass (below); logs its answer as `reviewed`; wakes again |
| `close` | closes the run (below) |

CI results reach the keeper as events on the pull request (F8).
Because the keeper opened and subscribed to the pull request before
the helper started, the helper's finished push is what wakes it.
The green run on the empty first commit arrives too; `next` answers
it with `wait`. A rerun was not seen to send an event, so after
`rerun` the wake is the check-in.

**The check-in** is the net under everything else. It is scheduled
15 minutes ahead when a helper starts, or a fresh one replaces it
(D41): a slice takes minutes. It is set again at a wake that ends in
`wait`, for the time `next` gives, unless one still to come already
falls in the five minutes before then. Under a helper at work `next`
gives 15 minutes after it began, and 50 after that, so a wake on the
empty first commit keeps the first check-in. One is pending at a
time: setting it replaces the one before, and a keeper touches no
check-in but its own. That catches a helper that died, an event that
never came, and a keeper that was restarted. It also falls inside
the hour for which the keeper's context stays cached (F7). During a
usage wait there is one wake, just after the reset, and no
check-ins.

The keeper reads GitHub and the session's state, never a helper's
account of itself. A helper sends it nothing (D34).

### Usage (D3)

- A limit reached: `next` answers `wait`, with a wake five minutes
  after the reset. The keeper schedules that one wake. Whether a
  wake that falls inside a limit arrives is not known, so this is
  S8's fallback, applied before S8 is run.
- A helper cut off by a limit is replaced at the reset by a fresh
  helper on its pushed branch: `next` waits out the limit, then
  answers `recover`. A "continue" from the keeper would arrive as
  data, not as the owner's word (F18), so this too is S8's
  fallback. What the helper had not pushed is lost.
- The keeper tells such a helper by its session's own usage state:
  refused by a limit, and not at work (F4). What a helper at a limit
  reads from outside has not been seen.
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
- **when a slice is deferred** and its helper did not explain
  itself, as a helper does when `finish` gives up. Only then does it
  read the tail of a helper's record.

It is shown each ceiling beside the run's median (D42), and weighs
the ceilings first. One that most of the run's helpers passed, each
for a reason of its own, is the ceiling's fault: no reason to close
the run, and a proposal to set it nearer the median.

It returns at most three proposals, each with its figure, and under
1 k tokens to the keeper. A proposal that is a missing fact becomes
a line in `docs/QUEUE.md` in the close pull request. A proposal that
changes the process (`CLAUDE.md`, `docs/RULES.md`, the kit, the
effort, what is reviewed) becomes a tap question for the owner. A
review's proposals wait in the run's log, and the look at the close
reads them with the whole run and gives the run's own.

The keeper itself judges nothing. It does not compare a helper with
a median, and nothing is whispered to the next helper: a fix reaches
it through the repository or not at all.

### Closing a run

`next` prints `close` with its reason. Then:

1. Nothing lands unchecked. Work in hand stays on its branch,
   pushed. The helper of a slice the run closes on is priced, as
   `priced`.
2. **The analyst's look at the close**, then **publish**, if the
   project's `docs/NISSE.md` on main lists publish steps, something
   but a design landed, and main holds nothing but the run's
   landings (D38). The keeper runs the steps through a subagent,
   so their output stays out of its own context, and keeps one line:
   the link, or where it stopped.
3. `nisse run close` writes the reason, the run's medians, the
   analyst's proposals and the publish line into the run issue, once.
   If a slice was deferred or the analyst left queue lines, it opens
   one pull request with them, and the keeper lands it through the
   same gate, with `--setup` since the run is closed, once its
   checks are green. Scheduled wakes are deleted.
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
Cost: $31, about $15 a module.
Flagged: 1 slice. Its note: pull request 43.
The analyst: 1 proposal for you, below.
Decided for you: 2 choices, each can be undone, below.
Waiting: 1 question, below; it holds the timer module.
Worth showing a coder: 1 change (it adds a dependency). A summary to send is below.
New dependencies: 1.
Published: <link>.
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

`nisse answer` writes each answer into its module doc: under its
question, or into the row of a choice. A choice to change leaves a
defect line in the queue, and a yes to a proposal a line there for
adapt. The keeper lands those in one small pull request.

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
  lines, with the settings questions, the close with the return
  report format, and the analyst's and the publisher's briefs as
  separate files beside it.
- It is triggered by "assign a nisse", "how is the nisse", "take
  over the nisse", "stop the nisse", "undo the last run", and by any
  wake in a keeper conversation. Account skills load in helpers too
  (F1), so its description says it is for the owner's conversations
  and a keeper's wakes, and never for a conversation on a `nisse/…`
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
| Events first, a check-in under them: 15 minutes after a helper begins, then every 50 | Background commands are lost when a session's worker restarts, which happened several times while this plan was written (F8). The check-in also keeps the cache warm. A slice takes minutes, and a dead helper was waited on for 50 (D41) | A background loop polling GitHub; a check-in at twice the median slice time; 50 minutes from the start |
| A lighter model for tidy-up, and for the keeper where the owner opens it so | The keeper makes no decisions: a script does. Paying for the strongest model on every wake buys nothing. But the keeper must be the owner's own conversation, so its model is the one the owner opened it with (D25, S14). The work that needs judgment keeps the owner's model | One model for everything; a lighter keeper started as a session of its own |
| One helper at a time | The limit that binds is usage, not time (I3). Parallel helpers add collisions and nothing else (R6, R21) | Starting the next slice while CI runs |
| The budget is a count of modules | The owner's choice (D11). Usage is shown, not asked | A share of weekly usage |
| The keeper publishes, not the helper | Publishing cannot be undone, so it stays with the one conversation the owner assigned and can watch. A helper has the connectors too (F21), and is told not to use them | A publish step inside a release slice |
| One notification, at the close | An owner on a phone should not have to look in to learn that a run has ended or is waiting on them. More than one a run would be noise (D29) | No notification; one at every landing |
| The analyst thinks over tables, at the close and on repeated flags | The owner wanted something that thinks about what went wrong and suggests fixes. Thinking over small tables does that for a few thousand tokens. Reading whole records on a timer cost nearly what it saved, and one slow slice is noise where two in a row are a pattern (D14) | A standing analyst conversation; an analyst called at twice the median; no thinking pass at all |

## 6. Map

- The session tools the keeper uses, and their limits:
  [`../PLATFORM.md`](../PLATFORM.md) F4, F5, F8, F12, F13, F22.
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

- **Slice 1, 9 December 2026.** The front page and the run's settings,
  in `skills/nisse/`. Settled: a helper's state is its session's
  `status_bucket`, and usage its `rate_limit_info` (F4), a limit only
  while its reset is ahead. The check-in is a message into the
  keeper's own conversation, and no turn of an open run ends without
  one. An event is a wake and no more; a pull request found open
  already sends the keeper to its helpers before it starts another.
  "May do" is two questions. A helper has the keeper's permission
  mode. Sized M: about 265 lines of prose, 360 of tests.
- **Slice 2, 9 December 2026.** Usage limits, taking over, the
  analyst's diagnosis, and the close, in `close.md`. Settled: a
  helper is `limit` when its `rate_limit_info.status` does not begin
  `allowed` and it is not at work, a reading of F4 that the first
  real limit tries (S8); a `wait` at a limit wakes five minutes
  after it lifts, and a limit spends a try. A helper is read by its
  state whatever its age. A keeper finds its own check-in by
  `persistent_session_id` (F13). Not tried: reading another
  session's events; whether a check-in inside a limit arrives (S8).
  Sized S: about 150 lines of prose, 250 of tests.
- **Slice 3, 10 December 2026.** The analyst's proposals,
  publishing, and the return report. Settled: a review's proposals
  are logged on `reviewed`, and the look at the close reads them
  with `nisse report`. The look and publishing come before `run
  close`, which keeps both once; a `publishing` entry is logged
  first, so nothing is published twice, and from a working tree of
  main. A missing fact goes under Defects, naming its module. A
  choice taken for review is found by `Taken, for review` in a row
  of Decisions; answer 1 keeps it, answer 2 is its Considered cell.
  Left for slice 4: the screenshots, the coder's look and the new
  dependencies in the report. Not tried: how long a tap question
  waits for an owner who is away. Sized S: about 560 lines of code,
  520 of tests, 210 of prose.
- **Slice 5, 10 December 2026.** The Phase 2 trial's asks. Settled:
  `recover` sets its check-in before the helper starts, as `start`
  does; a helper sent back keeps 50 minutes. The 15 that `next`
  gives is in the toolkit's files, made with this slice; a wake in
  the five minutes before it stands in for it. The queue question
  recommends the last run's lines still open. Not tried: these words
  in a run. The account's copy of the skill predates toolkit 8 and
  this slice. Sized S: about 30 lines of code, 120 of tests, 130 of
  prose.
