---
module: start
state: designed
kind: skill
depends: [doc-model, toolkit, helper]
done_check: the Phase 3 and Phase 5 trials in trials.md
slices:
  - {id: 1, title: "new: interview, architecture, modules, checks, kit", size: M, state: todo}
  - {id: 2, title: "the design run and the rubric", size: M, state: todo}
  - {id: 3, title: "convert and check-up for existing projects", size: M, state: todo}
  - {id: 4, title: "re-plan", size: S, state: todo}
---

# start: the skill that sets a project up

## 1. Purpose

Turn whatever a project has (an idea, a rough plan, a messy
repository, an excellent one) into a structure that is ready for
unattended building: module docs, working checks and the kit. The
result should be as good as antikron's structure or better (I10,
I12).

It runs with the owner present and asks its questions as tap
questions (D4). Human attention is worth most here: an error in a
plan costs every slice that follows it (R7).

Not its purpose: building features. It ends when a run could begin.

## 2. Behaviour

### Modes

| Mode | For | What it does |
|---|---|---|
| New | an idea or a rough plan | builds the structure from the interview |
| Convert | a repository with code and weak or no structure | maps what exists, pins it with tests, then builds the structure around it |
| Check-up | a project that already has a structure, antikron included | scores it against the rubric and lists the issues, each with its reason and figure. Changes nothing until the owner answers (D5) |
| Re-plan | a change of direction | updates the plan, the architecture and the affected module docs. Built modules change only by decision |

### New

1. **Interview.** What it is, who it is for, what done looks like,
   what matters most, the constraints, the stack (or "you choose"),
   whether the owner codes. A rough plan is read here, once.
2. **Survey** of the repository, if there is one: languages, docs,
   commands that run, CI.
3. **Research**, when the stack or domain is unfamiliar. A subagent
   returns a short summary. Shallow research is the commonest cause
   of a bad plan (R7).
4. **Architecture.** The components, the contract every module meets,
   what the build refuses. Project-wide decisions go to
   `docs/PLAN.md`, each once.
5. **Modules.** The list, in build order, each with its kind, what it
   depends on, its slices and its done-check.
6. **Checks first.** The commands in `CLAUDE.md` must run: setup,
   quick check, one test, full check. CI runs exactly the full check.
   Fast, clear checks are what let a helper correct itself cheaply
   (R20).
7. **The kit** is installed and `nisse check` is green.
8. **The design run** (D8): every module's doc is taken to
   `designed`. See below.
9. **The rubric** is scored, what fails is fixed, and everything
   lands in pull requests through the normal gate.

### What makes a good breakdown

- **One sentence, no "and".** A module that needs "and" is two
  modules (R1).
- **A slice is about half a day of an expert's work**, to begin with.
  The project's own medians replace that guess once slices land
  (R22).
- **Each module can be proved by a command.** If no done-check can be
  written, the module is not understood yet.
- **Foundations first:** the build, the checks, the test harness, the
  core types.
- **An exemplar early:** one module that sets the pattern others
  follow, as antikron's `example` does.
- **Something the owner can try, soon.**
- **No "misc".**

### The design run

Every design is written up front, with the owner there to answer
(D8).

- Designs are written by helpers, one design slice per module, in
  build order, so each design can see the ones it depends on. The
  start conversation stays small.
- A design holds what and why: purpose, behaviour, interface,
  acceptance, decisions, the map, the open questions. It holds no
  build steps (principle 4). That is also what keeps an up-front
  design from going stale.
- Questions collect in the module docs. The start conversation asks
  them in batches of four, and writes the answers back.
- A large project can take the design run in stages: the owner is
  asked whether to design everything now or one phase now, with the
  count of modules in each.
- **Just in time** is the other mode (I34): for a project left with
  stubs, or a design that needs redoing. The design slice then runs
  inside a build run, just before its module.

### Convert

A repository nobody has mapped is not safe to change. So:

1. **A read-only first pass.** A verified map: each claim about the
   code is tied to a file and line, and each command it lists has
   been run (R24).
2. **Zones.** Each area is marked green (tested, understood), yellow
   (works, unpinned) or red (unknown, fragile). The owner sees the
   map.
3. **Pin before change.** A yellow area gets a pin slice first: tests
   that capture what the code does today, bugs included, committed
   apart from any change (R24).
4. **Module docs from what exists.** Behaviour found in the code is
   marked "found in code". What is unknown becomes an open question.
5. Then as New, from step 6.

### Check-up

For a project with a structure already. Each rubric line is scored.
Each failure becomes one tap question: the issue, the reason, the
figure, and what the change would be. Nothing changes without a yes.

For antikron, the issues already seen, to be put to the owner one by
one (D5):

| Issue | Figure | Proposed change |
|---|---|---|
| A shared rounds log | `ROUNDS.md` is 197 KB and grows every round | move each module's history into its own doc's Built section |
| Module docs mix design and history, and run large | 30–105 KB each | split the largest modules; condense history |
| Every round reads a fixed set of shared docs whole | about 29 k tokens before the module is reached | the must-read and Map (D12); rules enforced by antikron's own gates |
| `CLAUDE.md` holds rare procedures | 23.6 KB | cut to what every conversation needs |
| The same decisions restated | 29 tables | one home each |
| Two status files kept in step by a gate | `REDESIGN.md` Status, `modules/README.md` | a generated index |
| Rounds as separate pieces with waits between | several per module | slices, one pull request each |
| Instructions that went stale | 3 places | fix |

What makes antikron good is kept: the legacy rules, the gates, the
budgets, the hand-over format, plain words for the owner.

### The rubric

A structure passes when:

1. every module has a doc in a valid state, and `nisse check` is
   green;
2. every module passes the one-sentence test and its doc is within
   its cap;
3. every module has observable acceptance lines and a done-check;
4. the commands in `CLAUDE.md` run, and CI runs exactly the full
   check;
5. the must-read is within its cap, and `CLAUDE.md` within 200 lines;
6. every rule names its check or says "prose only";
7. each decision has one home;
8. every open question is ready to tap;
9. the checks are fast and fail clearly;
10. the kit is installed and its hooks pass their tests;
11. a fresh conversation, told only "continue", names the right next
    step. This is tested with a subagent before landing.

### What it cannot do

A cloud session cannot change a repository's settings (F9). Where a
setting would help, such as protecting `main`, start gives the owner
the steps for a browser. None is required.

## 3. Interface

The skill `nisse-start` on the owner's account: `SKILL.md` under 200
lines, with the interview questions, the rubric and the conversion
guide as separate files, and the kit's files to install.

## 4. Acceptance

1. From the idea fixture and the rough-plan fixture, New SHALL
   produce structures that pass the rubric.
2. From the messy fixture, Convert SHALL produce a verified map and
   pin tests before any module doc proposes a change.
3. On a copy of antikron, Check-up SHALL list the issues above with
   figures and SHALL change no file.
4. Every question to the owner SHALL be a tap question.
5. The fresh-conversation test SHALL pass on every structure it
   lands.

Proved by the Phase 3 and Phase 5 trials.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| Every design up front, holding what and why only | The owner's choice (D8). Leaving out build steps is what keeps early designs true (R18) | Stubs, with designs just in time, as the default |
| Design slices run through the same helper machinery | One mechanism to build and test. The start conversation does not fill with thirty designs | Writing every design in the start conversation |
| Checks before designs | Verification is the largest single lever on quality, and a module without a done-check cannot be gated (R20) | Designs first |
| Pin before change, for existing code | Tests that capture today's behaviour are the only safe ground for changing code nobody has mapped (R24) | Trusting a generated summary of the codebase |
| Check-up asks before every change | The owner's choice for antikron (D5), and right for any project that already works | Converting in one pass |

## 6. Map

- Antikron's structure and its costs: `RESEARCH.md` R15.
- How others break plans into work: `RESEARCH.md` R1, R3, R5, R10.
- Existing codebases: `RESEARCH.md` R24.

## 7. Open questions

None.

## 8. Built

Nothing yet.
