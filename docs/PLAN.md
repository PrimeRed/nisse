# The plan to build the nisse

Status: approved by the owner on 7 December 2026. Phase 0 was run
on 8 December 2026, and Phases 1 to 3 closed on 9, 10 and 11
December, each on its line in §7, as its trial in `trials/` records.

**The one next step:** Phase 4, its ninth step: `trials` 6, the
Phase 4 trial, which proves every acceptance line of `start`, the
kind and the sketch among them. From 13 to 16 December 2026 start
ran on the idea fixture, the Freezer List on `PrimeRed/nisse-idea`,
and on the rough-plan fixture, Hob on `PrimeRed/nisse-plan`. What
was seen is in `trials/phase-4.md`: the fixtures' half met the
trial's line, and three of Hob's stubs point to no part of its plan.
The Freezer List is built whole and waits for the owner's setup to
go online. The owner chose to stop Hob after its run 51. Next a
first real small project of the owner's, started with `nisse-start`
once the owner has uploaded `nisse-start` and `nisse-adapt` again,
since each carries the kit. When the slice has landed, replace this
line with the next slice in the order given in §7.

Left open by Phase 0, each with its place: S4 past the hour. S8
was seen at the weekly limit on 15 December 2026, and its fallback
cannot be applied as written (`trials/phase-4.md`, finding 9). S17,
added since, could not be run from a session and stays without an
answer (D38).

This file is the map. The design of each part lives in its own doc
under `docs/modules/`, written in the nisse's own module-doc format,
so the plan is also the first test of that format.

Companions:

- `IDEAS.md`: the owner's ideas, I1–I65, and where each landed.
- `RESEARCH.md`: what others do, and what is borrowed (R and B tags).
- `PLATFORM.md`: what Claude Code's cloud sessions can and cannot do
  (F tags). The design rests on these facts.

---

## 1. What it is for

Unattended coding on any project, at any time. The owner assigns a
run and comes back to modules that are built, checked, reviewed and
documented as well as an attended session would leave them.

The owner cares about three things:

- **Efficiency.** No usage spent unwisely. Long run times and waits
  across limit resets are fine (I3).
- **Quality.** Efficiency never buys a drop in it (I4).
- **Any project.** A rough plan can become a structure as good as
  antikron's, or better, and a project that already has a structure
  can be run as it is (I2, I12). In time that takes in enterprise
  software (D46).

## 2. Goals and measures

| Goal | Measured by |
|---|---|
| Unattended progress | owner interruptions per built module |
| Stateless hand-off | a fresh conversation can name its next step from the repository alone (tested) |
| Checks decide | every merge has a green CI run on its exact commit, and that run includes the module's done-check |
| Efficiency | cost per built module, over every conversation that touched it; share of usage spent on slices that did not land; cold rebuilds of the cache and their causes |
| Quality | first-attempt passes of the full check; review findings per slice; defects found later, each tied to its module |
| Learning | each change to the process names the counter it targets and is judged on that (see [`trials`](modules/trials.md)) |

The baseline is the old nisse on antikron: about $13–14 a round,
several rounds to a module, with four fifths of it spent holding and
re-reading context.

A figure from the session that wrote this plan shows where usage
goes. Of 13.8 million input tokens, 12.8 million were re-reads of
context already held. So the cost of a conversation is roughly its
steps times what it holds, and those are the two numbers the design
works on.

## 3. Principles

Each part of the design follows from one of these.

1. **Scripts decide, models build.** What comes next, the brief, the
   merge gate, the run log and the measuring are done by scripts
   from the repository and GitHub. Models do the work that needs
   judgment: designing, building, reviewing (B1, R17).
2. **State lives in the repository and on GitHub.** Every
   conversation is disposable, the keeper included (I15).
3. **One slice, one helper, one pull request, always.** A
   conversation ends at its task boundary, never because its context
   reached a threshold, and is never kept on for a second task.
4. **Small owned docs that say what and why, not how.** One doc per
   module, growing from design into readme (I14). The owner's fuller
   material is kept whole on a shelf and pointed to (D18).
5. **Done is a command.** Every module names one check that proves
   it, and CI runs it. The keeper trusts CI and the diff, never a
   helper's own account (R21).
6. **Goals and boundaries, not checklists.** Instructions say what
   done looks like and what is off limits. Step-by-step procedures
   written for older models now lower quality (R17).
7. **Rules live in checks, and checks teach.** A rule the build
   enforces does not need to be read first. Its error message says
   how to fix the problem (R16).
8. **Nobody waits expensively.** A helper never idles on CI. A wake
   inside the cache window is cheap; one after it re-reads
   everything (F7).
9. **Every part earns its place.** A part is added on a measured
   problem and tested by removing it. This is the standing answer to
   "trying to save tokens always burns more" (R17, B15).
10. **The owner decides what the product does.** Questions are
    tap-to-answer (I28). Decisions that can be undone are taken and
    logged for review. Ones that cannot be undone park their module
    and wait (R25).

## 4. How it works

```
          the owner                       GitHub
              │                              ▲
   tap questions, "assign a nisse"          │ pull requests, CI, run issue
              ▼                              │
  ┌─── start / adapt ─────┐        ┌──── keeper (thin) ────┐
  │ an idea, a plan or a  │        │ each wake: run        │
  │ project → docs,       │        │ `nisse next`, do it   │
  │ checks, the kit       │        └──┬──────────────▲─────┘
  └───────────┬───────────┘           │ starts       │ CI result
              │ installs              ▼              │ on its push
        the project repository ──► helper (fresh, one slice)
        docs/  .claude/  tools/nisse   `nisse begin` → builds → review
                                       → `nisse finish` → pull request
```

1. **Start or adapt**, with the owner. Start turns an idea or a
   rough plan into module docs, working checks and the kit. Adapt
   does the same for something that exists, as lightly as the owner
   wants: at its lightest it adds the kit and changes nothing else.
2. **A run.** The owner assigns it. The keeper asks "same settings
   as last time?" and opens the run's issue.
3. **Each wake of the keeper** is the same: run `nisse next` and do
   what it prints: start a helper, land a pull request, send a red
   check back, recover a dead helper, wait, or close.
4. **A helper** is a fresh conversation for one slice. The keeper's
   script has already opened the slice's pull request (D34). The
   helper runs `nisse begin`, which gives it its brief. It builds,
   proves the done-check, gets one fresh-eyes review, and runs
   `nisse finish`, which measures the slice and pushes it to the
   pull request. Then it ends its turn.
5. **CI reports to the keeper** as an event. Green: `nisse land`
   merges that exact commit and the next slice starts. Red: the
   failure goes back to the same helper.
6. **The analyst** is a script and a short thinking pass, not a
   conversation. The script measures every slice. A slice that ran
   over a ceiling is flagged, and its helper says why in five lines
   before it ends. The pass reads those tables at the close of a
   run, and sooner if two slices in a row are flagged, thinks about
   what went wrong and proposes fixes.
7. **The run ends by designing what comes next,** one phase ahead.
8. **The return report** tells the owner what landed, what it cost
   and what waits on them, as tap questions. One notification
   reaches the owner's phone when the run closes (D29).

## 5. The parts

Six nisse. Four are conversations: start, adapt, keeper, helper.
Two are not: the reviewer, a subagent inside the helper, and the
analyst, a script with one short thinking pass that the keeper
calls. A script can be a nisse too.

| Module | What it is | Phase | Depends on |
|---|---|---|---|
| [`trials`](modules/trials.md) | spikes, fixtures, trials and removal tests | 0 on | nothing |
| [`doc-model`](modules/doc-model.md) | the documents a project gets, the module-doc format, the shelf, and what the docs check enforces | 1 | nothing |
| [`toolkit`](modules/toolkit.md) | the `nisse` command: the scripts that decide, gate and measure | 1 | doc-model |
| [`helper`](modules/helper.md) | what runs inside a helper: its skill, reviewer and hooks | 2 | toolkit |
| [`keeper`](modules/keeper.md) | the skill that runs a run | 2 | toolkit, helper |
| [`adapt`](modules/adapt.md) | the skill that brings an existing project, plan or idea into line | 3, 5 | doc-model, toolkit, helper, keeper |
| [`start`](modules/start.md) | the skill that sets a new project up | 4 | doc-model, toolkit, helper, keeper |

Each module's state, and how many of its slices have landed, is in
[`INDEX.md`](INDEX.md), which `nisse index` writes.

Where each part lives:

- **On the owner's account:** the keeper (with the analyst's
  brief), start and adapt. They are built as three separate
  folders. Whether they are installed as three skills (`nisse`,
  `nisse-start`, `nisse-adapt`) or as one `nisse` skill with a
  front page pointing to three parts is settled by a test at
  packaging (D27). The module docs use the three names until then.
  A first install on the account is made at the end of Phase 2, so
  that antikron and the first real project can use them (D31). The
  owner installs a skill by uploading a ZIP of its folder in
  claude.ai; a session cannot install or update one (S15). The
  session builds the ZIP and gives the steps. Whether the upload
  works from a phone is tried at that first install.
- **In each project's repository** (the kit, I40): the helper skill,
  the reviewer and the hooks under `.claude/`, and the scripts under
  `tools/nisse/`. Cloud sessions load these from the clone (F1).

## 6. What the review settled

Three fresh readers went through the second draft and were asked to
question the oldest assumptions.

| Assumption | Verdict | Why |
|---|---|---|
| A lasting keeper conversation | holds, kept thin, one per run | only a conversation can start sessions and receive CI events; cheap steps belong in a small context |
| Helpers one at a time | holds | the limit that binds is usage, not time |
| An analyst as a conversation that reads helpers' records | does not hold in that form | it sees outliers, not waste every slice shares; reading a record costs a fifth to a third of a slice; nobody acts on a daily report; notes to the next helper are live tuning by a side door. The analyst stays, as a measuring script and a thinking pass over its small tables |
| Every design up front | does not hold at antikron's size | 75 designs go stale before they are built |
| A helper kept warm for the next slice | does not hold | it carries the first slice into every step of the second |
| Pull requests with CI as the gate | holds | CI on the exact commit is the one check a helper cannot fake |
| Keeper and helper as separate conversations | holds | a subagent is lost on a restart and has a five-minute cache |

## 7. The build order

Each phase ends when its line is met. Slices are listed in each
module's doc.

| Phase | What | Ends when |
|---|---|---|
| 0. Spikes | the platform checks in [`trials`](modules/trials.md), on the throwaway repository the owner created | thirteen have a yes or no and S13 has had its small try; any no has changed the design. S4, S8 and the full S13 are answered later (see trials) |
| 1. The core | `doc-model`, and the part of `toolkit` that one landing needs (its slices 1 to 4), with unit tests and this repository's CI | every Phase 1 subcommand passes its tests on the fixture, and the walkthrough runs them in sequence, with no model involved |
| 2. A thin slice end to end | first the helper's skill and the keeper's wake, until one slice lands unattended (D30); then the rest of `toolkit`, the hooks and the rest of the `keeper`; last, a first install of the skills on the owner's account (D31) | first, on the fixture: one slice lands with no owner input after "Go". Then, on the fixture: three slices land unattended; a forced red is fixed; a helper ended from outside is recovered; a second keeper takes over |
| 3. Antikron, adopted | what the Phase 2 trial asked for first, then `adapt` (adopt only), with the owner asked first | antikron gains the kit and nothing else changes but what its own checks need to leave the nisse's files alone (D43); a run builds one module; its cost per module is set beside the old figures |
| 4. Start | what the Phase 3 trial asked for first, then `start` | the idea and rough-plan fixtures become structures that pass the rubric; a first real small project runs |
| 5. The rest of adapt, and the extras | shelve, align, convert, re-plan, upgrade; then screenshots, undoing a run and the coder's-look mark (D20, D22, D24) | antikron's issues are put to the owner one by one; the messy fixture is mapped and pinned; a run is undone on the fixture |
| 6. Roll-out | the one-skill and three-skill packagings tested against each other; the final packaging and install on the owner's account (the old skill was removed on 8 December 2026) | three real runs on two projects beat the baseline on cost per built module, with first-attempt passes no lower |
| 7. Enterprise | once, after roll-out: start plans a large, business-sized system, and a run builds its first phase (D46) | a coder the owner names has reviewed the plan and the code, and what they found has been put to the owner |

The first slices, in order. Phase 1: `doc-model` 1, `trials` 2,
`doc-model` 2, `toolkit` 1 to 4. Phase 2: `helper` 1, `keeper` 1,
`trials` 3 (the first landing), `toolkit` 5 and 6, `helper` 2,
`keeper` 2 and 3, `trials` 4 (the trial). The two guards of D38 are
in place before Phase 3 begins: the keeper's with `toolkit` 5, the
rule on main at the Phase 2 trial. Phase 3: `toolkit` 8 and `keeper`
5, which the Phase 2 trial asked for, then `adapt` 1, `adapt` 6
(what antikron's first adoption asked for) and `trials` 5 (antikron
adopted). Phase 4: `toolkit` 9, `helper` 4 and `adapt` 7, which the
Phase 3 trial asked for, then `start` 1 to 5 and `trials` 6.
`start` 4 and 5 were added on 12 December 2026 (D44, D45).

The nisse's own build follows D21 through its trials: each phase's
trial uses what that phase built the way a run would, so it is that
phase's walkthrough.

This repository is not itself run by the nisse. It is built by hand
in ordinary sessions that push to `main`, one slice at a time, and
its plan is kept larger than a project's would be. Its CI runs
`nisse check` on its own docs, with its caps in
[`NISSE.md`](NISSE.md).

After roll-out, one part is switched off on a fixture every few
months and after each new model, to see whether it still pays
(principle 9).

## 8. The owner's decisions

Dated 7 December 2026 unless a row gives another date.

| # | Decision |
|---|---|
| D1 | The helper writes its module's doc, once, at the end of its slice |
| D2 | Superseded by D14. (The analyst runs daily and when a problem is detected) |
| D3 | At a usage limit: wait for the reset, same model |
| D4 | Start runs with the owner, asking tap questions |
| D5 | Existing projects are converted where needed. For antikron: list the issues and ask the owner before any change, with reasons |
| D6 | Run settings: as last time, one tap to confirm |
| D7 | The run log is an issue in the project's own repository |
| D8 | Superseded by D15. (Every design is written up front) |
| D9 | A fresh reviewer checks every slice |
| D10 | Superseded by D19. (Conversations are `<folklore name>-<role>`) |
| D11 | A run's budget is a number of modules |
| D12 | Helpers read a small must-read and use a map for the rest |
| D13 | The nisse installs a kit in each project's repository |
| D14 | The analyst is a nisse made of a script and a short thinking pass, not a standing conversation. The script measures every slice and flags trouble; a flagged helper explains itself before it ends; the pass thinks over the tables at the close of a run, and sooner on repeated flags, and proposes fixes |
| D15 | Every module gets a stub; full designs are written one phase ahead, at the end of each run |
| D16 | Antikron is adopted early, right after the first end-to-end version works: the kit and a header on its docs, nothing else |
| D17 | A separate adapt skill, beside start, brings an existing plan or project into line |
| D18 | Material fuller than a stub, or a plan too extensive for the format, is kept whole on a shelf and pointed to |
| D19 | Skills have plain names. Conversations are `<name>-<role>`, and the owner picks each project's name: a folklore name or the project's own plain one |
| D20 | For anything with a screen, the helper takes screenshots and the return report shows them |
| D21 | Every phase ends with a walkthrough module: one test that uses the whole product as a person would |
| D22 | A run can be undone with one command, on the owner's word |
| D23 | Setup installs two standard scans: committed secrets, and dependencies with known flaws. New dependencies are listed in the return report |
| D24 | Risky changes are marked "worth showing a coder" in the return report, with a summary to forward. The mark never blocks |
| D25 | The keeper and tidy-up slices run on a lighter model. Design, build, fix, review and the analyst's thinking stay on the model the owner chooses, fixed for the run. Since spike S14 (8 December 2026) the keeper is lighter only when the owner opens its conversation on a lighter model |
| D26 | The extras (D20–D24) are built after the antikron trial, not with the core |
| D27 | One skill or three is decided by testing both against each other at packaging: the same phrases and the same helper conversations, scored on the right part answering, silence inside helpers, and what each loads |
| D28 | The merge gate is tightened in three places: a build may not change its own module's done-check; `docs/NISSE.md` is the owner's and a helper cannot change it; a run-issue entry counts only when its author can write to the repository (8 December 2026) |
| D29 | The keeper sends one notification to the owner's phone when a run closes, saying whether work landed or everything waits on the owner (8 December 2026). It was not to be built until a notification had been seen to arrive. The first try did not; the one at the first run's close did, on 9 December 2026 (S16), so it is built with the close |
| D30 | One slice lands unattended before the rest of the toolkit is built. The measuring, the rarer commands and the failure drills follow that first landing (8 December 2026) |
| D34 | The keeper's script opens a slice's pull request before its helper starts, and the keeper subscribes to it. CI's result on the helper's push wakes the keeper; a helper sends no message (8 December 2026, after spike S11) |
| D32 | A helper's first message states its goal, gives leave to push, and gives leave in advance to act on the keeper's red-check message. `nisse next` writes it (8 December 2026, after spikes S1 and S11) |
| D33 | A helper never uses one of the owner's connected accounts unless its module's design names it. The owner approves that with the design (8 December 2026) |
| D31 | Phase 0 also checks that a lighter keeper started as a session of its own can do a keeper's job, and how a skill reaches the owner's account. A first install on the account is made at the end of Phase 2, before antikron (8 December 2026) |
| D35 | The merge gate is tightened in three more places: a module's `connectors` change only in that module's own design slice; of another module's front matter a slice sets only the `review` mark; `.mcp.json` and `CLAUDE.local.md` are protected as `.claude/` is (9 December 2026) |
| D36 | Superseded by D38. (A helper that lands its own work is tried as a spike, S17, before the first unattended landing. No script can stop such a helper: every session has the same GitHub access) |
| D37 | A slice changes nothing in its own module's list of slices but its own state, save a look, which may add build slices (D40). Start or adapt writes the list, with the owner present (9 December 2026) |
| D38 | Spike S17 is not run: the platform's safety check stopped the session that was preparing it, and the try was not repeated. The first landing goes ahead on the throwaway repository, where a wrong merge costs nothing. Before antikron, two guards take the spike's place. A rule on main, set by the owner on GitHub, refuses a merge without green checks, whoever asks for it. And the keeper's script closes the run and tells the owner when main has changed by anything but its own landing (9 December 2026) |
| D39 | A build, pin or release slice waits until no module it depends on is marked to be looked over. In the Phase 2 trial a build began first and its helper found the work it needed missing (10 December 2026) |
| D40 | A look over a module may add build slices to its own module, for work another module's design needs of it. Each waits for the owner where it changes what a person types or sees, as any choice does. Built before antikron (10 December 2026) |
| D41 | The first check-in under a new helper is 15 minutes after it starts, and the later ones 50. A slice takes minutes, and a lost event or a dead helper was waited on for up to 50 (10 December 2026) |
| D42 | The analyst is shown each ceiling beside the run's medians, so that a ceiling every slice crosses reads as the ceiling's fault. In the Phase 2 trial it named each slice's own reason and missed a ceiling set low on purpose (10 December 2026) |
| D43 | Where a project's own checks refuse the nisse's files (the kit, the headers, `docs/NISSE.md`, the index and the shelf), adopt makes the smallest change that has them leave those alone and judge everything else as before, each change asked of the owner first. Antikron's checks on where each file sits and on repeated lines refuse the kit, and nothing in the kit can meet them (11 December 2026) |
| D44 | Start asks what kind of thing a project is (a website, a phone app, a tool a person runs, a job that runs on its own). Research looks at several kinds in depth first, at least one of them a less obvious idea, each with its usual parts, real examples and what those who built one learned the hard way. Two to four are offered, each with its trade-off in a line. Where none fits well, or the owner asks, start works the shape out with the owner over a few rounds, mixing kinds or building on the owner's words. Builders that work are said to hold to known shapes, and the kind was only implied before (12 December 2026) |
| D45 | Before the owner agrees the plan, start has a rough, throwaway version of the main thing made for the owner to try, so that a wrong shape is found and scrapped before anything is designed. It costs more on every new project, which the owner accepted over trying the shape only after the first phase (12 December 2026) |
| D46 | The nisse aims, in time, at enterprise software. It is proved once, after roll-out: start plans a large, business-sized system, a run builds its first phase, and a coder the owner names reviews the plan and the code. Nothing is built into the nisse for that trial. Until then, a design that would close the door on large systems says so among its decisions (12 December 2026) |
| D47 | At the end of start, before anything is built, the owner is told that any last checks by hand on the design, such as showing it to a coder, are best made now (12 December 2026) |
| D48 | GitHub checks only what is to land: a slice's finished push, a parking, and the answers' pull request once, as it lands. Every other commit the nisse makes asks for no check (F25), and so does a landing, whose files passed on its head; `nisse main` reads main's checks through it. A project whose push to main deploys sets `main_push: runs`. In December two projects spent about 3,600 of GitHub's minutes, past the account's allowance, half on repeats and on commits nothing landed (19 December 2026) |
| D49 | The nisse designs and builds to the five SOLID principles, in each project and in its own code: one reason to change for each module, file and function; new behaviour added at a seam, not by editing what others rely on; a stand-in that keeps the whole contract; the narrowest interface each user needs; and higher-level code that depends on interfaces, with the concrete parts passed in where the program starts. A design names its seams, and the review of each slice finds a break (19 December 2026) |

## 9. Risks

| Risk | What reduces it |
|---|---|
| A platform fact is wrong or changes | Phase 0 checks each one first, and each spike has its fallback written down; tool calls live in one place |
| The nisse grows into the over-built system the owner was warned about | principle 9; every skill under 200 lines; removal tests; the review removed a whole part |
| Reading on demand misses a rule | rules are enforced by checks that teach; the review checks the result against the module's criteria |
| A helper dies, or claims success it did not reach | the check-in, 15 minutes after a helper begins and every 50 after that (D41), and `recover`; the gate is CI, the done-check inside CI and the protected paths |
| A helper weakens the checks it must pass | `nisse land` runs from the keeper's own checkout and refuses diffs to the kit, the hooks, CI, `CLAUDE.md` and `docs/NISSE.md`, and a build that changes its own done-check (D28) |
| A helper gives itself an account, or rewrites the plan around its slice | `nisse land` refuses a diff that changes `connectors` outside the module's design slice, or another module's front matter beyond the `review` mark (D35), or its own module's list of slices (D37) |
| A helper lands its own work, past the gate | its first message and the platform's check on it stand in the way (F18), tried for a push and never for a merge. Before antikron, a rule on main refuses a merge without green checks, and the keeper closes a run when main changed without it (D38). Neither stops a merge of green work that breaks the gate's other rules |
| A stranger writes into the run's log on a public project | an entry counts only when its author can write to the repository (D28) |
| The skills are needed on real projects before packaging | S15 finds how a skill reaches the account; a first install is made at the end of Phase 2 (D31) |
| The owner does not know a run has ended | one notification at the close of a run (D29) |
| Review on every slice costs more than it catches | every slice's table shows what its review cost and found, so the owner can revisit D9 on figures |
| Adopting antikron disturbs a working project | adopt changes only the kit, headers and CI, and what the project's own checks, or what it builds from its docs, need to leave the nisse's files alone, each asked first; the project's own rules stay in force (D43) |
| A keeper conversation is more than the job needs | S13 tried a scheduled task in its place. One made by a session cannot push or start sessions, so the keeper stays. A task the owner makes by hand was not tried, and can be if the keeper proves costly |
| Every session starts at about 83 k tokens, whatever the kit does (F21) | measured on every slice; the owner can switch off connectors and account skills that no project needs, which lightens every session |
| Every module passes alone and the product still does not work | each phase ends with a walkthrough module (D21), and the return report shows screenshots (D20) |
| An owner who cannot read code cannot judge a risky change | the coder's-look mark with a summary to forward (D24); the security scans (D23); undoing a run (D22) |
| Research figures marked "unverified" are wrong | none of them is load-bearing: each shaped a default that the first runs will measure |

## 10. Words

| Word | Means |
|---|---|
| Run | one assignment of the nisse to a project, from "assign a nisse" until it closes |
| Module | a part of a project with a doc of its own |
| Stub | a module doc with a purpose, draft acceptance lines and a slice list, not yet designed |
| Slice | what one helper lands as one pull request. A small module is one slice; a large one lists several |
| Keeper | the conversation that runs a run. It runs scripts and holds almost nothing |
| Helper | a fresh conversation that lands one slice |
| Kit | the nisse's files inside a project's repository |
| Shelf | `docs/sources/`: the owner's original material, kept whole for reference |
| Done-check | the one command that proves a module works |
| Must-read | the few documents a helper reads before it builds |
| Map | a module doc's list of where to look, and why, when the need arises |
| Run issue | the run's log: an issue in the project's repository |
| Analyst | the script that measures every slice, and the short thinking pass over its tables |
| Flagged | a slice whose measured figures passed a ceiling |
| Return report | what the owner reads when they come back |
| Parked | a module waiting on an answer only the owner can give |
| Deferred | a slice set aside after its retry budget, with a diagnosis |
