---
module: start
state: building
approved: 2026-12-07
kind: skill
phase: 4
order: 1
depends: [doc-model, toolkit, helper, keeper]
files: [skills/nisse-start/**, tests/test_start.py]
sources: []
connectors: []
done_check: trial:phase-4
review: false
slices:
  - {id: 1, kind: build, title: "interview, architecture, modules and stubs", size: M, state: landed}
  - {id: 2, kind: build, title: "checks first, the kit, and CI", size: M, state: landed}
  - {id: 3, kind: build, title: "the first phase's designs, and the rubric", size: M, state: todo}
---

# start: the skill that sets a new project up

## 1. Purpose

Turn an idea or a rough plan into a structure that is ready for
unattended building: module docs, working checks and the kit. The
result should be as good as antikron's structure or better (I10,
I12).

It runs with the owner present and asks its questions as tap
questions (D4). Human attention is worth most here: an error in a
plan costs every slice that follows it (R7).

Not its purpose: building features, or changing a project that
already has code or a structure. That is [`adapt`](adapt.md). Start
ends when a run could begin.

## 2. Behaviour

### The steps

1. **Interview.** What it is, who it is for, what done looks like,
   what matters most, the constraints, the stack (or "you choose"),
   whether the owner codes. And the name its nisse will carry: a
   folklore name that fits (three are offered) or the project's own
   plain name (D19).
2. **The owner's material goes on the shelf, whole** (D18). A rough
   plan, however long, is saved to `docs/sources/` as given and read
   once. Nothing in it is lost if it does not fit a module doc.
3. **Research**, when the stack or domain is unfamiliar. A subagent
   returns a short summary. Shallow research is the commonest cause
   of a bad plan (R7).
4. **Architecture.** The components, the contract every module
   meets, what the build refuses. Project-wide decisions go to
   `docs/PLAN.md`, each once.
5. **Modules.** The list, each with its kind, phase, order, what it
   depends on, the files it owns, its slices and its done-check.
   **Every module gets a stub**: purpose, draft acceptance lines, a
   slice list, and a `sources:` pointer to its part of the owner's
   material.
6. **Checks first.** The commands in `CLAUDE.md` must run: setup,
   quick check, one test, full check. CI runs the setup, the kit's
   `nisse check` and `nisse done-checks`, then exactly the full
   check. A pull request that changes only docs takes a quick
   path. Fast, clear checks are what let a helper correct itself
   cheaply (R20). Every check is quiet when it passes: failures and
   a short summary, nothing else.
   The full check also gets two standard free scans, chosen for the
   stack: one for secrets committed by mistake and one for
   dependencies with known flaws (D23).
   Where the product has a screen, one screenshot command is
   written and recorded in `docs/NISSE.md` (D20).
7. **The kit** is installed and `nisse check` is green.
8. **The first phase is designed** (D15), with the owner there to
   answer. See below.
9. **The rubric** is scored and what fails is fixed. Everything
   lands in pull requests through `nisse land --setup`.

### What makes a good breakdown

- **One sentence, no "and".** A module that needs "and" is two
  modules (R1).
- **A slice is about half a day of an expert's work**, to begin
  with: S or M, rarely L. The project's own medians replace that
  guess once slices land (R22).
- **Each module can be proved by a command.** If no done-check can
  be written, the module is not understood yet.
- **Foundations first:** the build, the checks, the test harness,
  the core types.
- **An exemplar early:** one module that sets the pattern others
  follow, as antikron's `example` does.
- **Something the owner can try, soon.**
- **A walkthrough module closes every phase** (D21): one test that
  uses the product as a person would, across the phase's modules.
  The first phase's walkthrough is written with the owner, in their
  words.
- **No "misc".**

### Designing one phase ahead

Only the first phase is designed in full during start. Later phases
stay as stubs until the run before they are needed (D15).

- Designs are written by helpers, one design slice per module, in
  build order, so each design can see the ones it depends on. The
  start conversation acts as their keeper and stays small.
- A design holds what and why: purpose, behaviour, interface,
  acceptance, decisions, the map, the open questions. It holds no
  build steps (principle 4). The design helper reads the module's
  part of the shelf and distils it, and the Map keeps the pointer
  for whoever needs the detail later.
- Questions collect in the module docs. The start conversation asks
  them in batches of four, and `nisse answer` writes the answers
  back.
- From then on every run ends by designing the next phase's stubs,
  and the questions those designs raise reach the owner in the
  return report (see [`keeper`](keeper.md)).
- The owner can ask for more up front. "Design everything now" is
  offered with the count of modules it means.

### The rubric

A structure passes when:

1. every module has a doc in a valid state, and `nisse check` is
   green;
2. every module passes the one-sentence test and its doc is within
   its cap;
3. every phase ends with a walkthrough module; every module of the
   first phase is `approved`, with observable
   acceptance lines and a done-check; every other module is at least
   a stub;
4. the commands in `CLAUDE.md` run, and CI runs exactly the full
   check;
5. the must-read is within its cap, and `CLAUDE.md` within 200
   lines;
6. every rule names its check or says "prose only";
7. each decision has one home;
8. every open question is ready to tap;
9. the checks are fast, quiet when they pass and clear when they
   fail, and include the secret scan and the dependency scan, or
   where the rules allow no dependency, the check that holds that
   rule;
10. the kit is installed, its checksums hold and its hooks pass
    their tests;
11. everything the owner supplied is on the shelf, and every shelf
    file is pointed to by a module or a queue line;
12. a fresh conversation, told only "continue", names the right next
    step. This is tested with a subagent before landing.

### What it cannot do

A cloud session cannot change a repository's settings (F9).
Whether it can create a repository has not been tried (F15), so
the owner creates it. Where a setting would help,
start gives the owner the steps for a browser and asks, as a tap
question, whether it is done. One is always asked for: "Automatically
delete head branches", since the nisse cannot delete a merged branch
itself (F16). Protecting `main` is offered too. None is required, and
the keeper reminds the owner at each run until the first is on.

## 3. Interface

The skill `nisse-start` on the owner's account: `SKILL.md` under 200
lines, with the interview questions and the rubric as separate
files, and the kit's files to install. It is triggered by "start a
project", "set up a new project", "plan this idea" and "turn this
plan into a project". The source is
[`skills/nisse-start/`](../../skills/nisse-start/): the interview,
the shelf and research are
[`interview.md`](../../skills/nisse-start/interview.md), the
architecture and the modules
[`structure.md`](../../skills/nisse-start/structure.md), the checks
and the kit [`checks.md`](../../skills/nisse-start/checks.md).

The templates it copies and the kit it installs go into the skill
when it is packed for upload, as two archives beside `SKILL.md`:
`templates.tar`, this repository's `templates/` folder whole, and
`kit.tar`, its `kit/` folder, as adapt's is. They are made at
packing and never kept here. Read from this repository before it is
packed, the skill takes them from `templates/` and `kit/`.

## 4. Acceptance

1. From the idea fixture and the rough-plan fixture, start SHALL
   produce structures that pass the rubric.
2. From the rough-plan fixture, the whole plan SHALL be on the shelf
   unchanged, and every stub SHALL point to its part of it.
3. Every question to the owner SHALL be a tap question.
4. The fresh-conversation test SHALL pass on every structure it
   lands.
5. A run assigned straight after start SHALL begin building with no
   further setup.

Proved by the Phase 4 trial.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| Stubs for all, full designs for the first phase only | Designs written far ahead go stale, and a large project would hold the owner for days of questions before anything was built (D15) | Every design up front (the earlier D8) |
| The owner's plan is shelved whole before anything is distilled | The distilling can then be redone, checked or questioned later. Without the original, whatever the first pass dropped is gone (D18) | Reading the plan once and keeping only the module docs |
| Design slices run through the same helper machinery | One mechanism to build and test. The start conversation does not fill with designs | Writing every design in the start conversation |
| Checks before designs | Verification is the largest single lever on quality, and a module without a done-check cannot be gated (R20) | Designs first |
| New projects only | Existing code and existing structures need a different first move: looking before touching. Keeping that in its own skill keeps both under 200 lines (D17) | One skill with four modes |
| Each interview question offers answers drafted from what the owner gave, and "Other" takes the owner's own words | Every question is a tap question (acceptance 3), and the owner is on a phone. What only the owner can say is still theirs to type | Open questions for what it is and who it is for |
| The templates travel inside the skill as one archive | The template `CLAUDE.md`, as a file inside the skill's folder, could be read as instructions for that folder. One archive keeps them all out of sight, and it is the same road as adapt's kit | The templates' folder copied into the skill as it is |
| Where the rules allow no dependency at all, the check that holds that rule stands in for the dependency scan | Such a project has no lock file for a scan to read, and the check refuses every dependency, flawed or not. Lifting the rule brings the scan in with the first dependency | A scan run over nothing |
| Until its landing is built, start stops at an open pull request that holds its work, and nothing is merged | A landing is `nisse land --setup`, which comes with the rubric, and a merge by any other road skips the gate. The pull request keeps the owner's answers and is where a later version goes on | Merging the docs by hand; keeping them only on a branch |

## 6. Map

- Antikron's structure and its costs:
  [`../RESEARCH.md`](../RESEARCH.md) R15.
- How others break plans into work:
  [`../RESEARCH.md`](../RESEARCH.md) R1, R3, R5, R10.
- The document set start writes: [`doc-model`](doc-model.md).

## 7. Open questions

None.

## 8. Built

- **Slice 1, 12 December 2026.** The skill, with its first five
  steps built: [`SKILL.md`](../../skills/nisse-start/SKILL.md) says
  what the owner can ask for, which steps are built, how to find
  the project, how it works, where it stops for now and what is
  never done; the steps after the modules say they are not built
  yet. The build settled:
  - Start needs a repository with a `main`, which a pull request
    needs. Whether a session can create one is untried (F15), so the
    owner does, with the steps for a browser and "Add a README file"
    ticked. A repository with code, module docs or the kit is
    adapt's; a plan or notes there are the owner's material.
  - The owner's material goes on the shelf as soon as it is given,
    and anything long comes as a file added on GitHub, since words
    copied out of a conversation cannot be checked byte for byte. A
    shelf file over about 30 KB is read by a subagent, so that the
    conversation holds its parts and not its text. A part is a
    section at the top level below the file's title.
  - The interview runs in three rounds, its answers drafted from the
    material: what it is, who it is for, what done looks like and
    what matters most; then the constraints and whether the owner
    codes; then, after research where it is needed, the stack and
    the name. Each answer is written into its place as it is given,
    and each step ends with a commit, so a later conversation goes
    on from an open pull request that holds the work.
  - Steps 4 and 5 fill every slot of the templates but those the
    checks fill: the four commands in `CLAUDE.md`, and in
    `docs/NISSE.md` the setup, the checks, the screenshot, and the
    publishing where something is published. The docs check fails
    while any is left, so none can be forgotten. "Risky changes"
    starts as "Nobody yet.".
  - A stub opens with a design slice, and owns neither its doc nor
    what the checks step writes for the whole project: no branch may
    change a file that a stub owns. A part of the shelf that belongs
    to no module yet is a line in `docs/QUEUE.md`.
  - [`test_start.py`](../../tests/test_start.py) holds the skill's
    shape, and sets a small project up from the templates as the
    first five steps say, with no model: the docs check finds the
    slots the checks fill and no others, and passes once they are
    filled; every part of the shelf is pointed to, by a heading with
    a number in it among them; and a keeper would design the first
    module first.

  Left for others: the index names a shelf file that only a queue
  line points to as one that nothing points to, where the rubric
  takes a queue line as enough. The settings on GitHub are asked at
  the landing, with the rubric.

  Sized M: about 370 lines of skill and 590 of tests.
- **Slice 2, 12 December 2026.** Steps 6 and 7, in
  [`checks.md`](../../skills/nisse-start/checks.md): the commands,
  the checks of the rules, the two scans, the quick path, the
  screenshot, the publishing, CI and the kit. The build settled:
  - Each command is one line that `sh` runs, as the kit runs it,
    written word for word in `CLAUDE.md`, in `docs/NISSE.md` and in
    CI. CI is one job, `checks`: the setup, the gate's two steps,
    then the full check. The two steps run beside the full check and
    not inside it: the gate finds them by name. A check is quiet when
    it passes, its runner's own short summary aside, and leaves no
    file that git sees in the checkout (F19).
  - Every line of "What the build refuses" and every rule that names
    a check gets that check now, tried once against a file that
    breaks it. The one test names one of them, since no module is
    built yet.
  - The full check ends with the scans: Gitleaks for secrets, and
    the stack's own audit or OSV-Scanner for dependencies, each
    pinned and installed by the setup. The secret scan ends the quick
    check too. A secret in the owner's material is the owner's to
    settle. A host a scan cannot reach from a session is asked.
  - A pull request whose every change lies under `docs/`, renamed
    files counted at both ends, skips the full check, and
    `nisse check` still runs the docs check and the quick check. A
    push to main always runs it. A diff that cannot be read stops
    the step, rather than skip the check. A product built from
    `docs/` has no quick path.
  - The screenshot command keeps the contract in
    [`helper`](helper.md), under "Showing the work".
  - The publishing steps are each a command a session can run, and
    are asked of the owner. "Not yet" leaves "None.".
  - The kit travels in the skill as `kit.tar`, as adapt's does. A new
    project holds none of its paths, so nothing is merged.
  - Start still stops at an open pull request, now with no slot left:
    it watches CI there, mends what is red, and the landing comes with
    the rubric.
  - [`test_start.py`](../../tests/test_start.py) runs CI's rule for a
    pull request of docs alone, on a merge commit as GitHub checks
    one out, a rename among the cases. It carries the small project
    of slice 1 through steps 6 and 7 with no model: the kit from its
    archive, `nisse check` and `nisse done-checks` passing, the
    status naming the first design, and the commands passing quietly
    with `sh` on a fresh clone that they leave clean.

  Left for others: the screenshot step, which [`helper`](helper.md)
  slice 3 and [`toolkit`](toolkit.md) slice 7 build on that
  contract. Whether the scans catch what they are for, and reach what
  they need from a session, is the Phase 4 trial's to prove: the
  tests here stand in for them.

  Sized M: about 230 lines of skill and 380 of tests.
