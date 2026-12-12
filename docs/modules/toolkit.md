---
module: toolkit
state: building
approved: 2026-12-07
kind: tool
phase: 1
order: 2
depends: [doc-model]
files: [kit/tools/nisse/**, tests/**]
sources: []
connectors: []
done_check: python3 -m unittest discover tests
review: false
slices:
  - {id: 1, kind: build, title: "check, index, status, and the kit's own checksums", size: M, state: landed}
  - {id: 2, kind: build, title: "the run issue: run open and close, log", size: S, state: landed}
  - {id: 3, kind: build, title: "next and begin, for the plain path: start, land, wait, close", size: M, state: landed}
  - {id: 4, kind: build, title: "finish, land and done-checks, on GitHub's REST API", size: M, state: landed}
  - {id: 5, kind: build, title: "park, blocked, answer, take, and the rest of next: send_back, rerun, recover", size: M, state: landed, phase: 2}
  - {id: 6, kind: build, title: "measure, the flag, review, report, the medians, and SCHEMA.md complete", size: M, state: landed, phase: 2}
  - {id: 7, kind: build, title: "revert, the screenshot step, and the dependency and coder's-look marks", size: M, state: todo, phase: 5}
  - {id: 8, kind: build, title: "the Phase 2 trial's asks: looks add slices, ceilings beside medians, parkings priced", size: S, state: landed, phase: 3}
  - {id: 9, kind: build, title: "the Phase 3 trial's asks: briefs after a parking and for a look, ceilings from the project", size: M, state: landed, phase: 4}
---

# toolkit: the `nisse` command

## 1. Purpose

One command, `nisse`, that does everything in a run that needs no
judgment: checking the docs, choosing the next action, briefing a
helper, finishing a slice, landing a pull request, keeping the run's
log and measuring what each slice cost (the analyst's figures). The
keeper and the helper run it and act on what it prints (principle
1).

Not its purpose: building, reviewing or deciding anything about the
product. It cannot see, start or message conversations: only a
conversation's own tools can. So the keeper tells it what the
sessions are doing, and acts on its word. It works with GitHub and
GitHub Actions only: a project hosted or checked anywhere else is
outside what the nisse does.

## 2. Behaviour

It is Python 3 with no dependencies, in `tools/nisse/` of each
project. It reads the module docs' front matter, git, and GitHub
through `gh api` (REST only: GraphQL is blocked in cloud sessions,
F9). Every subcommand can be run twice safely. Output is short: at
most about 40 lines, with detail written to a file whose path is
printed. Every failure says what went wrong and what to do next.
When it runs a project's checks it passes on failures and one
summary line only: a screen of "passed" would be paid for again on
every later step.

| Subcommand | Used by | Does |
|---|---|---|
| `nisse check` | helper, CI | the docs check (see [`doc-model`](doc-model.md)), the kit's checksums, then the project's quick checks. Writes nothing |
| `nisse done-checks` | CI | runs the done-check of every module whose files the diff touches |
| `nisse index` | `finish` | regenerates `docs/INDEX.md` from the module docs and the shelf |
| `nisse status` | everyone; the session-start hook | one screen: the run, what is now and next, what is parked, the last landing |
| `nisse run open` / `close` / `take` | keeper | opens the run issue; closes the run; hands the run to another keeper |
| `nisse next` | keeper | decides the keeper's next action and prints it as JSON |
| `nisse open <slice>` | keeper | makes the slice's branch with an empty first commit, pushes it and opens the slice's pull request, before the helper starts (D34) |
| `nisse begin <slice>` | helper | checks out the slice's branch, confirms the hooks are live, and prints the brief |
| `nisse finish` | helper | the checks, the doc updates, the measurement, the commit and the push to the slice's pull request |
| `nisse land <pr>` | keeper | proves the pull request is safe to merge and merges it |
| `nisse park "<question>" "<answer>: <why>" … undo=<yes\|no>` | helper | pushes main with the module `parked`, the question and the index to the slice's pull request. The work in hand stays in the branch's history, out of what lands |
| `nisse blocked "<what>"` | helper | keeps the work in hand on the branch and reports a broken task or environment to the run issue |
| `nisse answer <module> <question> <choice>` | keeper, start, adapt, between runs | writes the owner's answer under a question or into a choice taken for review, takes the module on when no blocking question is left, and waits on the branch `nisse/answers` in one pull request, landed with `--setup`. Alone, it lists what waits; with `--process`, it keeps the owner's yes to an analyst's proposal |
| `nisse log <event>` | keeper, helper; any of the owner's conversations, for `stop` | appends one entry to the run issue |
| `nisse measure` | `finish`, the Stop hook | the slice's figures, from the helper's own record |
| `nisse revert <run>` | keeper, on the owner's word | opens one pull request that reverses everything a run merged, newest first, and sets its slices back to `todo`. It lands through the same gate |
| `nisse report` | keeper, owner | the figures of a run or of the project, from the run issues. No model |
| `nisse manifest` | this repository's build; adapt's upgrade | writes `tools/nisse/MANIFEST` from the kit's files. Of no use to a helper: `land` refuses any change to the kit |

### The run issue

The run's log is an issue in the project's repository (D7). The open
issue labelled `nisse-run` is the current run; there is at most one.

- **Its body** holds the run's settings as one fenced JSON block,
  the session id of the one keeper, and the project's medians from
  its closed runs, which `nisse run open` works out and copies in.
- **Each entry** is a comment: one line a person can read, then one
  fenced line of JSON a script can read.
- **The events** are a fixed list: `opened`, `started`, `pr`,
  `flagged`, `reviewed`, `sent_back`, `rerun`, `landed`, `deferred`,
  `parked`, `blocked`, `recovered`, `priced`, `taken`, `stop`,
  `closed`.
- `nisse next --me <session>` refuses any session but the keeper the
  issue names. `nisse run take` writes a new keeper in, so a second
  conversation can take over and two can never act at once.
- **Who may write it** (D28). The issue and its entries count only
  when their author can write to the repository. A comment from
  anyone else is ignored, so a stranger on a public project cannot
  write into the log.
- **Switching a run off.** The owner closes the run issue by hand,
  which GitHub's phone app can do, or says "stop the nisse" in any
  conversation with the skill, which logs `stop`. Either way the
  keeper's next wake gets `close`.

### `nisse next`

The keeper passes what only it can see:

```
nisse next --me <session> --helper <none|working|idle|stuck|failed|limit> --usage <ok|limit:<reset time>>
```

`stuck` is a helper waiting on a permission prompt or a question
that nobody will answer.

It reads the run issue, the module docs on `origin/main`, and the
open pull requests, and prints exactly one action:

| Action | When |
|---|---|
| `land` | the slice's pull request has a green run on its head commit, and `finish` logged that commit. A green run on the empty first commit lands nothing |
| `send_back` | the pull request is red on its merits with attempts left, conflicts with `main`, or is green with a diff that `land` refuses. The reason and the failing lines are given |
| `rerun` | a red run that passed locally and has not been rerun yet |
| `wait` | the helper is working, a CI run is in progress, or usage is at a limit. A wake time is given |
| `recover` | the helper is idle, stuck or failed and left no finished push, park or blocked report. A fresh helper continues on the pushed branch |
| `defer` | the slice has had its two tries beyond the first, each a `send_back` or a `recover`, or `finish` gave up on it. Its pull request stays open |
| `review` | two slices in a row were flagged and the analyst has not looked since. The analyst's pass runs before anything else starts |
| `start` | nothing is in flight, usage allows, and a slice is ready |
| `close` | the run is over. The reason is given: the count of modules is reached and the designs ahead are written; the phase has ended; nothing is ready (with what is held, and by what); the run was switched off; a pull request went unchecked; a parking cannot land; the environment is broken; main changed by a commit no landing made (D38) |

A slice is ready when its module is not parked, has no deferred
slice, is not left alone by the settings, and:

- **design:** its module is a `stub` (or `review: true`), belongs to
  the current phase or the next, and the modules it depends on are at
  least `designed`;
- **build, pin, release:** its module is `approved` or `building`,
  and neither it nor a module it depends on is marked `review:
  true`. The modules it depends on are built through the current
  phase: every slice of theirs whose phase is at or before the
  current one has landed;
- **fix:** a defect line from `docs/QUEUE.md` that the run's settings
  took in, for a module that is `building` or `built`;
- **garden:** always.

A `start` action names the model the slice gets: the lighter one
for a garden slice, the owner's for every other kind (D25). It also
carries the helper's first message, whole, for the keeper to pass
on unchanged (see [`helper`](helper.md)).

Modules are taken by `phase`, then `order`, then name; a module's
slices by id. Building comes first.
When the run's count of modules is reached, the design slices for the
next phase follow (D15), and then `close`.

### `nisse begin`

Run by the helper as its first step. The helper's first message
gives the goal and names this command for the details, so the brief
reaches the helper from the script, word for word. The brief adds
detail to a task the first message gave. It cannot give the task
(F18).

1. Checks out `nisse/<module>-<slice id>`, the branch the keeper
   opened with `nisse open`, with whatever an earlier helper pushed
   to it.
2. Confirms the hooks are installed and ran in this session, and
   that the checks start. Otherwise: `nisse blocked`.
3. Prints the brief, copied and never composed: the slice (module,
   title, kind), the module's acceptance lines and the done-check,
   the must-read by path, and, for a design slice, the module's
   `sources`. A look's brief names the landings that set its mark,
   what each changed of the module's files, and what a look may
   change. A slice whose parking landed is told the commit of the
   work it kept out of main.

### `nisse finish`

In order, stopping at the first failure:

1. what `land` refuses in a diff (its steps 3 and 4), said here
   while the helper can still put it right; then the quick checks;
2. the project's full check, which is exactly what CI runs;
3. the module's done-check, whose command and last lines of output
   are kept as evidence. A design slice runs none: nothing is built
   yet for it to prove;
4. the doc updates: the slice becomes `landed`, the module's state
   moves on, `review: true` is set on modules listed under
   `affects:`, the index is regenerated, and the docs check runs;
5. the review record for the current diff is present, for kinds that
   are reviewed (see [`helper`](helper.md));
6. `nisse measure`. If the slice is flagged, it asks the helper for
   five lines (below) and stops until they are given;
7. the commit and the push; then the evidence, the review and the
   figures are written into the pull request's body, and a `pr`
   entry naming the pushed commit goes to the run issue.

It counts failed attempts in a file outside the checkout, named for
the session (F19, F20). At the third failure in a row of the same
step it stops and has the helper report it with `nisse blocked`,
which defers the slice. That limit is enforced here, not shown to the
helper in advance (R22).

### `nisse land`

The keeper runs it from its own checkout of `main`, so a helper
cannot change the gate it passes through. It lands only the commit
`finish` logged, with docs that say the slice has landed.

The gate judges what a helper pushed. It cannot stop a helper that
runs `land`, or GitHub's own merge, itself: every session has the
same GitHub access. A helper's first message and the platform's
check on it stand in the way (F18), tried for a push and never for
a merge. D38's two guards back them: the owner's rule on main
refuses a merge without green checks, and `next` closes the run when
main has changed by anything but a landing of its own.

1. Finds the check runs on the pull request's head commit. Not all
   green: it prints the failures, one line each, and stops.
2. No run at all after 20 minutes: `next` closes the run as
   unchecked. Nothing merges unchecked.
3. **Protected paths.** The diff may not touch `tools/nisse/`,
   `.claude/`, `CLAUDE.md`, `CLAUDE.local.md`, `.mcp.json`,
   `.github/workflows/`, `docs/sources/` or `docs/NISSE.md`.
   `.claude/` and the three files named after it count in every
   folder: what a session loads from one further down is untried
   (F1). Those change only with the owner present, through start
   or adapt, which land with `nisse land --setup`. That form refuses
   to work while a run is open.
4. **The proof is the design's, and the plan is the owner's** (D28,
   D35). A design slice may set its own module's `done_check` and
   `connectors`. No other diff may change either. A builder who
   finds the command wrong parks the module with the change as the
   question. Of another module's front matter a diff may set only
   `review: true`, and it adds no module doc. A design that names
   an account its module did not have lands as `designed`, behind a
   question that blocks the build: the owner gives that leave (D33).
   No slice takes a module on from `designed`. `nisse answer` does.
   Of its own module's list of slices a diff may set only its own
   slice's state (D37), and a look add build slices at its end
   (D40).
5. **The done-check ran.** CI runs the kit's two commands as steps
   named `nisse check` and `nisse done-checks`. The second runs the
   done-check of every module whose files the diff touches. `land`
   finds that step by its name in the green run.
6. `main` has moved and the branch conflicts: `send_back`. It has
   moved without conflict: it updates the branch through the API,
   logs the new head commit as the finished one, and prints `wait`.
7. Merges with the head commit's hash as a guard, so a commit pushed
   after the checks ran cannot be merged. It leaves the branch: a
   session cannot delete one (F16). GitHub deletes it instead, once
   the owner has turned on "Automatically delete head branches".
8. Logs the landing with three things for the return report: the
   count of test lines the diff removed, any dependency it added,
   and whether it is worth a coder's look. That last mark is set
   when the diff adds a dependency, removes tests, touches a path
   `docs/NISSE.md` lists as sensitive (sign-in, payments, stored
   data, deletion), or carries a review finding rated high. The mark
   never blocks a landing.

### The analyst's figures (D14)

The analyst is a nisse in two halves. This half is a script: it
measures every slice the same way, at no cost. The other half is a
short thinking pass over these figures, which the keeper calls (see
[`keeper`](keeper.md)).

- **`nisse measure`** reads the helper's own conversation record in
  its container and writes a fixed table of figures, the ones
  `SCHEMA.md` lists, into the pull request. `finish`, `park` and
  `blocked` put them in their entries in the run issue.
- **A slice is flagged** when a figure passes its ceiling. The cost
  per changed line is held to the project's own medians, carried
  from run to run; `SCHEMA.md` gives the rule and the ceilings, which
  are guesses: `review` and `report` set each beside the median of
  the run's figures, for the analyst to weigh (D42). The ceiling on
  one output is no lower than a whole read of the project's largest
  module doc, which its rules may have a helper read.
- **A flagged helper explains itself** before it ends, while its
  context is still warm and the answer is nearly free: five lines in
  the pull request on what cost most and which missing fact would
  have prevented it. If the fact belongs in the module's Map or in
  `docs/QUEUE.md`, it puts it there in the same pull request.
- **`nisse report`** adds up the entries: cost per built module over
  every conversation that touched it, usage spent on slices that did
  not land, first-attempt passes of the full check, cold rebuilds,
  flags by kind. `nisse run close` writes the run's medians into
  its closing entry, so they live with the run and in no file. It
  writes the deferred states, and the analyst's lines for the queue,
  in one pull request that lands through the same gate.

Dollar cost comes from the keeper, which reads it from each
helper's session and logs it: for a parking, as `priced`.

### Reminders for settings only the owner can change

A session cannot change a repository's settings (F9), but it can
read them. `nisse run open` and `nisse status` read whether
"Automatically delete head branches" is on. While it is off, they
print a one-line reminder with the steps for a browser, and the
count of merged branches left behind. The reminder stops by itself
when the setting is on. Any later setting of this kind is handled
the same way: read it, remind, never try to change it.

### The kit's integrity

`tools/nisse/VERSION` names the kit's version and
`tools/nisse/MANIFEST` lists a checksum for every kit file.
`nisse manifest` writes the list, and this repository's CI fails
when it is stale. `nisse check` verifies both, so drift is caught in
CI and adapt knows which version a project has.

## 3. Interface

`nisse <subcommand> [args] [--json]`. Exit codes: 0 done, 1 a check
failed, 2 stop and report, 3 the environment is broken (GitHub not
reachable, no CI). The JSON forms, the run issue's entry formats and
the starting ceilings are fixed in `tools/nisse/SCHEMA.md`, which
holds every subcommand the kit has.

## 4. Acceptance

1. WHEN two slices are ready, `nisse next` SHALL choose by phase,
   order, module name and slice id, and SHALL give the same answer
   every time for the same state.
2. WHEN a helper is in flight, `nisse next` SHALL never print
   `start`.
3. For every combination of helper state, pull-request state and
   usage state, `nisse next` SHALL print exactly one action. No
   state SHALL lead to `wait` with no wake time.
4. WHEN `--me` is not the keeper the run issue names, `nisse next`
   and `nisse land` SHALL refuse. Proved by `tests.test_toolkit.Next`
   and `tests.test_landing.Land`.
5. WHEN the head commit of a pull request has changed since its
   checks ran, `nisse land` SHALL refuse to merge. Proved by
   `tests.test_landing.Land`.
6. WHEN no check run exists for the head commit, `nisse land` SHALL
   NOT merge. Proved by `tests.test_landing.Land`.
7. WHEN a diff touches a protected path, `nisse land` SHALL refuse
   unless called with `--setup` and no run is open. Proved by
   `tests.test_landing.Land` and `tests.test_landing.Setup`.
8. WHEN the full check fails, `nisse finish` SHALL NOT commit or
   push. Proved by `tests.test_landing.Finish`.
9. WHEN run twice with nothing changed, `nisse finish` and
   `nisse land` SHALL do nothing more the second time. Proved by
   `tests.test_landing.Finish` and `tests.test_landing.Land`.
10. WHEN a kit file differs from its checksum, `nisse check` SHALL
    fail and name the file. Proved by `tests.test_toolkit.Kit`.
11. WHEN `nisse revert` is run for a closed run, `main` SHALL end
    with the same files it had before that run, apart from the run's
    own log, and the revert SHALL pass the same gate as any landing.
12. WHEN "Automatically delete head branches" is off,
    `nisse run open` SHALL print the reminder with its steps, and
    SHALL NOT print it once the setting is on. Proved by
    `tests.test_toolkit.RunOpen`.
13. Every failure message SHALL name the file or step, the rule, and
    the fix.
14. No subcommand SHALL call GitHub's GraphQL API or change a
    repository's settings.
15. WHEN a diff from a slice that is not a design slice changes a
    module's `done_check`, `nisse land` SHALL refuse. Proved by
    `tests.test_landing.Land`.
16. WHEN a run-issue entry was written by an author who cannot
    write to the repository, every subcommand SHALL ignore it.
17. WHEN the run issue is closed by hand or holds a `stop` entry,
    `nisse next` SHALL print `close`.
18. WHEN a pull request's head commit is green and `finish` has not
    logged that commit, `nisse next` SHALL NOT print `land`.
19. WHEN a slice's diff changes a module's `connectors` outside that
    module's own design slice, changes another module's front matter
    beyond setting `review: true`, or adds a module doc, `nisse land`
    SHALL refuse. Proved by `tests.test_landing.Land` and
    `tests.test_landing.NotItsOwn`.
20. WHEN a design slice's diff names a connected account its module
    did not have and does not leave the module `designed` behind a
    question that blocks the build, or a diff takes its module out
    of `designed`, `nisse land` SHALL refuse. Proved by
    `tests.test_landing.FinishADesign`.
21. WHEN a slice's diff changes its own module's list of slices
    beyond that slice's own state, and for a look beyond build
    slices still to do added at its end, `nisse land` SHALL refuse.
    Proved by `tests.test_landing.Land`,
    `tests.test_landing.NotItsOwn` and `tests.test_landing.ALook`.
22. WHEN a parking's diff changes more than its module's state, its
    open questions and the index, `nisse land` SHALL refuse. Proved
    by `tests.test_parking.LandAParking`.
23. WHEN a slice's figures pass a ceiling, `nisse finish` SHALL NOT
    commit until its helper says why. Proved by
    `tests.test_measure.Flagged`.
24. WHEN the last two landings were both flagged since the analyst
    last looked, `nisse next` SHALL start nothing until a `reviewed`
    entry. Proved by `tests.test_toolkit.Decide`.

Each is proved by unit tests against a fixture repository and
recorded API responses. No model is needed to test the toolkit.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| The control decisions are code | The same state always gives the same action. The keeper's wakes shrink to one command. The best-performing loops keep no model in the control path (B1) | A keeper skill that reasons through an ordered list on every wake |
| The keeper passes session state in | A script cannot see sessions, and without that it would wait for ever on a helper that had died | The script guessing from the time since the last entry |
| The helper fetches its own brief | The first message stays short, nothing is paraphrased on the way, and the keeper's context does not grow with every brief. The first message itself is written by `next`, since only it carries the owner's word (F18) | The keeper pasting `nisse brief` into the first message; a first message naming only the command |
| The analyst's measuring is code, on every slice | A model reading a helper's record costs a fifth to a third of a slice and sees only outliers. A script costs nothing and sees waste that every slice shares. The thinking is saved for the tables, which are small (D14) | An analyst that reads helpers' records on overruns and once a day |
| Protected paths in the gate | A helper that could edit the checks, the hooks or the kit could pass any gate | Trusting the helper's Never list alone |
| The done-check and the settings file are out of a builder's reach | The done-check is the proof and `docs/NISSE.md` holds the commands and the publish steps the keeper runs with the owner's accounts. A builder who could change either could pass any gate, or send the keeper anywhere (D28) | Marking such a change for a coder's look |
| The plan's front matter is out of a builder's reach too | `connectors` is the owner's leave to use an account (D33). Another module's state, slices and approval decide what is built next, so a builder who could write them could approve a design nobody saw. `.mcp.json` and `CLAUDE.local.md` are files Claude Code reads from a project, as it does `.claude/` (D35) | The gate's list as D28 left it; guarding `connectors` alone |
| Only an author who can write to the repository can write to the run's log | On a public project anyone can comment on an issue, and the log decides what the keeper does next (D28) | Trusting every comment on the run issue |
| The medians live in the run issue | `docs/NISSE.md` can then be the owner's alone, and one more generated file is gone | `nisse run close` writing them to `docs/NISSE.md` |
| The pull request is opened first, by the keeper's script | A helper cannot tell the keeper it is done: its message stops at a permission prompt, rule or no rule. With the pull request open and subscribed to before the helper starts, CI's result on the helper's push wakes the keeper as an event. Tried: 49 seconds from start to wake (D34, spike S11) | The helper messaging the keeper; the keeper looking every ten minutes |
| One landing before the rest | The measuring reads a helper's record, and no real one exists until a helper has run. An early landing also shows what the keeper and helper need from the scripts before the rarer commands are fixed (D30) | The whole command in Phase 1 |
| Vendored into each project, not installed on the machine | A helper's clone always has the version the project was set up with (F1, I40) | A package installed by a setup script |
| REST through `gh api` only | `gh pr` and `gh issue` use GraphQL, which the cloud proxy refuses (F9) | `gh pr checks --watch`, `gh pr merge --auto` |
| The keeper merges; no auto-merge | Auto-merge needs a repository setting and GraphQL, and a cloud session can change neither (F9) | Auto-merge on GitHub Pro |
| The retry limit sits in `finish` | Limits a model is shown do not change what it does; limits enforced outside it do (R22) | "Stop after three failures" in the helper's instructions |
| Undoing a run is one command | One slice is one pull request, so a run is a short list of merges and reversing it is mechanical. An owner who cannot read the code needs a way back that does not depend on reading it (D22) | Reverting pull requests one by one by hand |
| Python standard library only | Runs in any cloud container with no install step | Node; a compiled binary |

## 6. Map

- Blocked and allowed GitHub calls in cloud sessions:
  [`../PLATFORM.md`](../PLATFORM.md) F9.
- What one session can see and do to another:
  [`../PLATFORM.md`](../PLATFORM.md) F4, F13.
- Flaky-test handling behind `rerun`:
  [`../RESEARCH.md`](../RESEARCH.md) R12.
- Why cost estimates are medians, enforced outside the helper:
  [`../RESEARCH.md`](../RESEARCH.md) R22.
- A module doc that says which acceptance lines each slice covers:
  [`commands`](../../fixtures/structured/docs/modules/commands.md)
  in the fixture, under Acceptance. It says so in a sentence, and
  no field carries it yet for `begin` to read.

## 7. Open questions

None.

## 8. Built

- **Slice 1, 8 December 2026.** `check`, `index`, `status` and
  `manifest`. The build settled:
  - The project is the nearest folder upward that git keeps. The
    kit checked is the one running, from its source alone.
  - The phase being built is the lowest with a slice not landed. A
    module offers its first such slice by phase, then id, and a
    build slice waits for its own phase. Ready slices come by their
    own phase, then their modules' order.
  - In a project only `tools/nisse/` must hold nothing unlisted.

  Sized M: about 830 lines of code, 1,100 of tests.
- **Slice 2, 8 December 2026.** `run open`, `run close`, `log`, and
  the run in `status`. `SCHEMA.md` holds what the build settled.
  The run is read by its number: a listing lags.

  Sized S: about 810 lines of code, 1,280 of tests.
- **Slice 3, 9 December 2026.** `next`, `open` and `begin`, for the
  plain path. `SCHEMA.md` holds their forms. The build settled:
  - `next` brings `origin/main` up to date itself and reads the
    docs there with no checkout.
  - One slice is in flight at a time: from its `started` or `pr`
    entry until the log or the docs on main say it landed. Docs on
    main that no longer name it as a slice to build close the run.
  - `land` is given only for the commit the newest `pr` entry names.
    Green is every check ended, none failed, and one at least
    passed. A finished push with no check 20 minutes on closes the
    run as unchecked.
  - A module counts for the run once a slice of it landed in this
    run and its state is `built`. The phase a run stops at the end
    of is the one it began in. Past either, only the designs one
    phase ahead are started.
  - A garden slice a module doc lists is always ready.

  Sized M: about 880 lines of code, 1,740 of tests.
- **Slice 4, 9 December 2026.** `finish`, `land` and `done-checks`,
  and the Phase 1 walkthrough, in `tests/test_walkthrough.py`.
  `SCHEMA.md` holds their forms. The build settled:
  - `finish` first asks of the helper's own diff what `land` would
    refuse. A step's failures count in a row: a pass sets them back.
    A done-check that names a trial is never run as a command.
  - `finish` finds the modules to look over on an `affects:` line of
    the slice's entry under Built, as `affects: history, look-back`.
    A name that is no other module stops it.
  - `land` reads the diff with git, from the head commit back to
    where the branch left main.
  - Front matter is compared as the scripts read it, so a comment
    there is no change. A slice adds no module doc: nothing in the
    design has one do so. A `review` mark that main still has is
    not taken off, and `finish` sets each mark itself (D35).
  - A design slice does not approve an account it names itself: its
    module lands as `designed`, behind a question that blocks the
    build, and no later slice takes it on from there. A helper's
    first message gives a module's accounts as leave only once the
    module is approved.
  - A module doc that is a link counts as a doc that cannot be read.
  - A slice changes nothing in its module's list of slices but its
    own state (D37). What `park` and `blocked` write there lands
    by rules of its own, and so will `revert`'s.
  - When main has moved, the commit GitHub makes is a merge of the
    finished commit with main that holds just what git's own merge
    gives, and `land` takes no other for it. The checks run again on
    it before it lands.
  - Docs that fail their check are put back as the helper had them,
    so a slice that is not finished never says `landed`.
  - Of a green run `land` asks its app, repository, job and commit,
    not its workflow, event or pull request: a helper's second pull
    request could carry the two step names.
  - A changed path counts for the module that owns it on the branch
    and for the one that owned it where the branch left main. So a
    branch cannot take a file out of its module's done-check by
    rewriting `files:`.
  - `--setup` lifts the rules about the diff and about `finish`. It
    keeps the green checks and the two steps of CI.
  - `begin` tells a slice still to build by main's docs: on its own
    branch a finished slice says `landed` already.
  - Left for slice 7, with its two marks: the count of test lines a
    diff removed, in step 8 of `land`. The three serve D24, an
    extra (D26).

  Sized M: about 1,290 lines of code, 2,170 of tests.
- **Slice 5, 9 December 2026.** `park`, `blocked`, `answer`,
  `run take`, and `next`'s `send_back`, `rerun`, `recover` and
  `defer`. `SCHEMA.md` holds their forms. The build settled:
  - `defer` is an action of its own. `recover` and `defer` carry
    `interrupt` where the helper is `stuck`.
  - One `send_back` and one `rerun` for a commit, and no `rerun` for
    a merge with main that `land` made.
  - A helper cut off by a limit that has lifted is recovered: S8's
    fallback, applied.
  - D38's guard: the `opened` entry names main, and a first-parent
    commit since that no landing of the run made closes the run. So
    `land` logs a merge it finds done only for the logged commit,
    with green checks. One cut short after GitHub merged closes it.
  - A parking is main with the module `parked`, the question and the
    index, with the work in hand as its first parent. It lands by
    rules of its own, logged `parked`, not `landed`.
  - `blocked` after `finish` gave up defers the slice. Any other
    closes the run.
  - `answer` refuses while a run is open, and builds only on answers
    in an open pull request that change docs alone. A question for an
    account takes a yes or a no; a no takes it out of `connectors`.
  - From the first landing: `check` on a slice's branch only notes
    a stale index.

  Sized M: about 1,290 lines of code, 1,390 of tests.
- **Slice 6, 9 December 2026.** `measure`, the flag, `review`,
  `report` and the medians; fixes, looks, and the helper in flight
  in `status`. `SCHEMA.md` holds every subcommand, and the ceilings.
  The build settled:
  - The record is the session's own file in Claude Code's folder,
    its subagents' beside it.
  - A flag stops `finish`, uncounted, until the helper gives
    `--why`. It writes `flagged` before `pr`. Figures go into `pr`,
    `parked` and `blocked` entries.
  - `review` carries both slices' figures and why, and waits out a
    usage limit. The analyst's brief is `skills/nisse/analyst.md`;
    it answers carry on or close.
  - A fix is `<module>-fix-<mark>`, landed once its line leaves the
    queue; a look is `<module>-look`, landed once the mark is off,
    and due again once a later landing marks it. The run's queue
    comes first. A diff that cannot be read flags no cost.
  - `run close` keeps 25 landings a size, and writes deferred
    states in one pull request, landed with `--setup`. `open` puts
    back the work of a parking whose run closed first.
  - The keeper gives a helper's cost on `deferred` and `recovered`
    too, and on `priced` since slice 8.
  - Whether a limit spends a try waits for S8.

  Sized M: about 1,230 lines of code, 1,000 of tests.
- **Slice 8, 10 December 2026.** The Phase 2 trial's asks.
  `SCHEMA.md` holds the forms. The build settled:
  - The landings that set a look's mark are read from main's own
    line of commits, the newest 30 that changed a module doc or the
    queue.
  - A ceiling is set beside the median of one helper's newest
    figures each. The cost per changed line has one to each size.
  - A close over a slice in flight names it, a stop's too, and its
    helper is priced. `report` counts the helpers none prices, and
    its `why` holds a parking's question and a blocked report's
    words. A parking's pull request has its figures table.

  Sized S: about 290 lines of code, 380 of tests.
- **Slice 9, 12 December 2026.** The Phase 3 trial's asks, its
  findings 3 to 5. `SCHEMA.md` holds the forms. The build settled:
  - A parking is found by its commit's message in main's history,
    and its landing as the first commit of main's own line after
    it. The newest that kept work is named, and none on a branch
    with work of its own.
  - A look counts only a parking that landed while its mark was on:
    one before was an earlier look's.
  - `finish` sets the ceiling on one output from the larger of the
    branch's docs and main's, `review` and `report` from main's.

  Sized M: about 200 lines of code, 130 of tests.

This doc's cap is 36 KB, raised by the owner: see "Left for others"
in [`doc-model`](doc-model.md).
