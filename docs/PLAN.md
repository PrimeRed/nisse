# The plan to build the nisse

Status: second draft, 7 December 2026. It replaces the first draft
(`PLAN-v1.md`, kept until this one is approved).

This file is the map. The design of each part lives in its own doc
under `docs/modules/`, written in the nisse's own module-doc format,
so the plan is also the first test of that format.

Companions:

- `IDEAS.md`: the owner's ideas, I1–I40, and where each landed.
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
  antikron's, or better (I2, I12).

## 2. Goals and measures

| Goal | Measured by |
|---|---|
| Unattended progress | modules landed per run; owner interruptions per module |
| Stateless hand-off | a fresh conversation can name its next step from the repository alone (tested) |
| Checks decide | every merge has a green CI run on its exact commit, a passing done-check and a review verdict |
| Efficiency | usage per landed slice (median and spread); share of usage spent on slices that did not land; share of steps that re-read context; idle rebuilds |
| Quality | first-pass green on CI; review findings per slice; defects found later per module |
| Learning | each change to the process is one change, measured on the next slices, kept or reverted |

The baseline is the old nisse on antikron: about $13–14 a round, with
four fifths of it spent holding and re-reading context.

A figure from the session that wrote this plan shows where usage goes.
Of 13.8 million input tokens, 12.8 million were re-reads of context
already held. So the cost of a conversation is roughly its steps times
what it holds, and those are the two numbers the design works on.

## 3. Principles

Each part of the design follows from one of these.

1. **Scripts decide, models build.** What comes next, the brief, the
   merge gate and the run log are worked out by scripts from the
   repository and GitHub. Models do the work that needs judgment:
   designing, building, reviewing, diagnosing (B1, R17).
2. **State lives in the repository and on GitHub.** Every
   conversation is disposable, the keeper included (I15).
3. **One slice, one helper, one pull request.** A conversation ends
   at a task boundary, never because its context reached a threshold.
   Current models no longer need context resets, and each reset throws
   away working state (R17).
4. **Small owned docs that say what and why, not how.** One doc per
   module, growing from design into readme (I14). Steps for building
   and implementation detail are left out: they decay fastest and the
   helper plans better itself (R18, R19).
5. **Done is a command.** Every module names one check that proves it.
   The keeper trusts CI, the diff and the doc, never a helper's own
   account. About a third of agent reports overstate success (R21,
   unverified figure).
6. **Goals and boundaries, not checklists.** Instructions say what
   done looks like and what is off limits. Step-by-step procedures
   written for older models now lower quality (R17).
7. **Rules live in checks, and checks teach.** A rule the build
   enforces does not need to be read first. Its error message says how
   to fix the problem (R16).
8. **Nobody waits expensively.** A helper never idles on CI. A wake
   inside the cache window is cheap; one after it re-reads everything
   (F7).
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
  ┌──────── start ────────┐        ┌──── keeper (thin) ────┐
  │ rough plan → modules, │        │ each wake: run        │
  │ docs, checks, the kit │        │ `nisse next`, do it   │
  └───────────┬───────────┘        └──┬──────────────▲─────┘
              │ installs              │ starts       │ one line,
              ▼                       ▼              │ then idle
        the project repository ──► helper (fresh, one slice)
        docs/  .claude/  tools/nisse   builds → done-check → review
                                       → `nisse finish` → pull request
```

1. **Start**, with the owner: turns an idea, a rough plan or an
   existing repository into module docs, working checks and the
   project kit.
2. **A run.** The owner assigns it. The keeper asks "same settings as
   last time?" and opens the run's issue.
3. **Each wake of the keeper** is the same: run `nisse next` and do
   what it prints: start a helper, land a pull request, send a red
   check back, wait, or stop.
4. **A helper** is a fresh conversation for one slice. The project's
   own repository gives it its instructions, its reviewer and its
   hooks. It builds, proves the done-check, gets one fresh-eyes
   review, and runs `nisse finish`, which opens the pull request. Then
   it ends its turn.
5. **CI reports to the keeper** as an event. Green: `nisse land`
   merges that exact commit and the keeper starts the next slice. Red:
   the failure goes back to the same helper while it is still cheap to
   wake, or to a fresh one.
6. **The analyst** is called when a slice runs far over the project's
   median, and once a day while a run is open.
7. **The return report** tells the owner what landed, what it cost and
   what waits on them, as tap questions.

## 5. The parts

| Module | What it is | State | Depends on |
|---|---|---|---|
| [`doc-model`](modules/doc-model.md) | the documents a project gets, the module-doc format, and what the docs check enforces | designed | — |
| [`toolkit`](modules/toolkit.md) | the `nisse` command: the scripts that decide and gate | designed | doc-model |
| [`helper`](modules/helper.md) | what runs inside a helper: its skill, reviewer and hooks | designed | toolkit |
| [`keeper`](modules/keeper.md) | the skill that runs a run | designed | toolkit, helper |
| [`analyst`](modules/analyst.md) | diagnosis, the daily report, and how the process learns | designed | keeper |
| [`start`](modules/start.md) | the skill that sets a project up or converts it | designed | doc-model, toolkit, helper |
| [`trials`](modules/trials.md) | spikes, fixtures, trials and removal tests | designed | all |

Where each part lives:

- **On the owner's account:** two skills, `nisse` (the keeper, with
  the analyst's brief) and `nisse-start`.
- **In each project's repository** (the kit, I40): the helper skill,
  the reviewer and two hooks under `.claude/`, and the scripts under
  `tools/nisse/`. Cloud sessions load these from the clone (F1).

## 6. What changed from the first draft

| First draft | Now | Why |
|---|---|---|
| The keeper, a model, chose the next piece, wrote the brief and gated merges | Scripts do all three; the keeper runs them | cheaper, and the same every time (principle 1) |
| Helpers carried several pieces, waited awake for merges and built on stacked branches | One slice, one pull request; the helper ends its turn and is woken only if needed | simpler; a wake within the hour is cheap (F7) |
| A fresh helper when context passed 60–70% | A helper ends at its task boundary only | context resets are a guard current models no longer need (R17) |
| Read every listed document whole before building | A small must-read, plus a map of where to look (I39) | pre-loaded context is paid again on every step (R17) |
| Module doc of 17 sections, including a rules checklist and a reading list | 8 sections plus machine-readable front matter; what and why, not how | heavy specs cost review and drift (R18) |
| The index and status were files helpers edited | The index is generated from the module docs | no shared file to drift or collide |
| Auto-merge where the GitHub plan allowed | The keeper merges through `nisse land` | cloud sessions cannot change repository settings or use GitHub's GraphQL API (F9) |
| Background loops waited on CI | CI results arrive as events; a scheduled check-in is the fallback | background commands do not survive a restart (F8) |
| Four account skills, the helper's loaded by name | Two account skills, and a kit in each repository | the repository itself carries what a helper needs (F1, I40) |
| The analyst as its own daily conversation | A subagent the keeper calls, daily and on overruns | one part fewer; same two triggers (I22) |
| Estimates written into the brief | Medians kept by the keeper and enforced outside the helper | agents ignore budgets they are shown and cannot predict their own cost (R22) |
| Phases built everything before the first real use | Spikes first, then a thin slice end to end, then the rest | each later part is added on a measured need |

## 7. The build order

Each phase ends when its line is met. Slices are listed in each
module's doc.

| Phase | What | Ends when |
|---|---|---|
| 0. Spikes | the eight platform checks in [`trials`](modules/trials.md) | each has a yes or no, and any no has changed the design |
| 1. The deterministic core | `doc-model` templates and the `toolkit`, with unit tests | `nisse check`, `index`, `next`, `brief`, `finish` and `land` pass their tests on a fixture, with no model involved |
| 2. A thin slice end to end | the `helper` kit and a minimal `keeper` | on a fixture: three slices land unattended, one forced red is sent back and fixed, figures are recorded in the run issue |
| 3. Start, for new projects | `start` (new) | the idea and rough-plan fixtures become structures that pass the rubric; a first real small project runs |
| 4. The analyst | watchdog, diagnosis, daily report | a forced overrun is diagnosed with figures; the daily report posts |
| 5. Start, for existing projects | `start` (convert, check-up, re-plan) | the messy fixture is mapped and pinned by tests; the check-up of antikron gives the owner its list of issues, each with its reason |
| 6. Roll-out | packaging, retiring the old skill | a real trial beats the baseline on usage per landed slice with first-pass green at least as high |

After roll-out, one part is switched off on a fixture every few
months and after each new model, to see whether it still pays
(principle 9).

## 8. The owner's decisions

| # | Decision | Date |
|---|---|---|
| D1 | The helper writes its module's doc, once, at the end of its slice | 7 Dec 2026 |
| D2 | The analyst runs daily and when a problem is detected; its fixes may go to the next helper | 7 Dec 2026 |
| D3 | At a usage limit: wait for the reset, same model | 7 Dec 2026 |
| D4 | Start runs with the owner, asking tap questions | 7 Dec 2026 |
| D5 | Existing projects are converted where needed. For antikron: list the issues and ask the owner before any change, with reasons | 7 Dec 2026 |
| D6 | Run settings: as last time, one tap to confirm | 7 Dec 2026 |
| D7 | The run log is an issue in the project's own repository | 7 Dec 2026 |
| D8 | Every design is written up front; just in time is a mode for stubs and redesigns | 7 Dec 2026 |
| D9 | A fresh reviewer checks every slice | 7 Dec 2026 |
| D10 | Skills have plain names; conversations are `<folklore name>-<role>` | 7 Dec 2026 |
| D11 | A run's budget is a number of modules | 7 Dec 2026 |
| D12 | Helpers read a small must-read and use a map for the rest | 7 Dec 2026 |
| D13 | The nisse installs a kit in each project's repository | 7 Dec 2026 |

## 9. Risks

| Risk | What reduces it |
|---|---|
| A platform fact is wrong or changes | Phase 0 checks each one first; `PLATFORM.md` records what was verified and when; tool calls live in one place |
| The nisse grows into the over-built system the owner was warned about | principle 9; every skill under 200 lines; removal tests |
| Reading on demand misses a rule | rules are enforced by checks that teach; the review checks the result against the module's criteria; the analyst counts rule failures |
| Designs written up front go stale | designs hold what and why only; a slice that changes another module's ground marks it for a design review before it is built |
| A helper claims success it did not reach | the keeper gates on CI, the done-check and the diff; the Stop hook blocks an early stop |
| Review on every slice costs more than it catches | the analyst reports what reviews cost and caught, so the owner can revisit D9 on figures |
| Research figures marked "unverified" are wrong | none of them is load-bearing: each shaped a default that the first runs will measure |

## 10. Words

| Word | Means |
|---|---|
| Run | one assignment of the nisse to a project, from "assign a nisse" until it stops |
| Module | a part of a project with a doc of its own |
| Slice | what one helper lands as one pull request. A small module is one slice; a large one lists several |
| Keeper | the conversation that runs a run. It runs scripts and holds almost nothing |
| Helper | a fresh conversation that lands one slice |
| Kit | the nisse's files inside a project's repository |
| Done-check | the one command that proves a module works |
| Must-read | the few documents a helper reads before it builds |
| Map | a module doc's list of where to look, and why, when the need arises |
| Run issue | the run's log: an issue in the project's repository |
| Return report | what the owner reads when they come back |
| Parked | a module waiting on an answer only the owner can give |
| Deferred | a slice set aside after its retry budget, with a diagnosis |
