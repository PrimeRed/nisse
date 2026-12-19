---
module: start
state: built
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
  - {id: 3, kind: build, title: "the first phase's designs, and the rubric", size: M, state: landed}
  - {id: 4, kind: build, title: "the kind of thing it is, researched and shaped with the owner", size: M, state: landed}
  - {id: 5, kind: build, title: "a rough sketch to try before the plan is agreed", size: M, state: landed}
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

1. **Interview.** What it is, who it is for, what kind of thing it
   is (D44), what done looks like, what matters most, the
   constraints, the stack (or "you choose"), whether the owner
   codes. And the name its nisse will carry: a folklore name that
   fits (three are offered) or the project's own plain name (D19).
2. **The owner's material goes on the shelf, whole** (D18). A rough
   plan, however long, is saved to `docs/sources/` as given and read
   once. Nothing in it is lost if it does not fit a module doc.
3. **Research**, when the stack or domain is unfamiliar, and always
   for the kinds of thing it could be: several, in depth, one of them
   a less obvious idea. Where none fits well, or the owner asks, the
   shape is worked out with the owner (D44). Subagents return short
   summaries. Shallow research is the commonest cause of a bad plan
   (R7).
4. **Architecture.** The components, the contract every module
   meets, the seams the five principles need (D49), what the build
   refuses. Project-wide decisions go to
   `docs/PLAN.md`, each once. Before the owner agrees it, a rough
   version of the main thing is made for the owner to try, and
   thrown away whatever the answer: a wrong shape is found and
   scrapped here, before anything is designed (D45).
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
   lands in pull requests through the gate: what start writes with
   `nisse land --setup`, the designs with the keeper's landing. Last,
   the owner is told that any checks by hand on the design are best
   made now, before anything is built (D47).

### What makes a good breakdown

- **One sentence, no "and".** A module that needs "and" is two
  modules (R1): each has one reason to change.
- **Calls go one way.** A module uses what it builds on through
  that module's Interface, the narrowest it needs, and never its
  insides (D49).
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
  start conversation acts as their keeper and stays small: it opens
  a run that may only design, and the keeper's skill keeps it.
- The structure lands before the first design starts, and the
  rubric is scored on either side of the designs (see Decisions).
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
  offered with the count of modules it means, where the project has
  two phases; where it has more, the first two are offered, since
  the kit writes no design more than one phase ahead of the phase
  being built.

### The rubric

A structure passes when:

1. every module has a doc in a valid state, and `nisse check` is
   green;
2. every module passes the one-sentence test, the architecture
   names its seams, and each doc is within its cap;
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
itself (F16). Protecting `main` is offered too. Neither is required,
and the keeper reminds the owner at each run until the first is on.
"Allow merge commits" is, where it is off: the landing makes one.

## 3. Interface

The skill `nisse-start` on the owner's account: `SKILL.md` under 200
lines, with the interview questions and the rubric as separate
files, and the kit's files to install. It is triggered by "start a
project", "set up a new project", "plan this idea" and "turn this
plan into a project". The source is
[`skills/nisse-start/`](../../skills/nisse-start/): the interview,
the shelf and research are
[`interview.md`](../../skills/nisse-start/interview.md), the
sketch [`sketch.md`](../../skills/nisse-start/sketch.md), the
architecture and the modules
[`structure.md`](../../skills/nisse-start/structure.md), the checks
and the kit [`checks.md`](../../skills/nisse-start/checks.md), the
first phase's designs
[`designs.md`](../../skills/nisse-start/designs.md), and the rubric,
the landing and the settings on GitHub
[`rubric.md`](../../skills/nisse-start/rubric.md).

The templates it copies and the kit it installs go into the skill
when it is packed for upload, as two archives beside `SKILL.md`:
`templates.tar`, this repository's `templates/` folder whole, and
`kit.tar`, its `kit/` folder, as adapt's is. They are made at
packing and never kept here. Read from this repository before it is
packed, the skill takes them from `templates/` and `kit/`.

## 4. Acceptance

1. From the idea fixture and the rough-plan fixture, start SHALL
   produce structures that pass the rubric. Proved by the Phase 4
   trial. By hand.
2. From the rough-plan fixture, the whole plan SHALL be on the shelf
   unchanged, and every stub SHALL point to its part of it. Proved
   by the Phase 4 trial. By hand.
3. Every question to the owner SHALL be a tap question. Proved by
   the Phase 4 trial. By hand.
4. The fresh-conversation test SHALL pass on every structure it
   lands. Proved by the Phase 4 trial. By hand.
5. A run assigned straight after start SHALL begin building with no
   further setup. Proved by the Phase 4 trial. By hand.
6. Before the architecture is shown, the owner SHALL have chosen the
   kind of thing a project is from kinds that research looked at in
   depth, or worked its shape out with start. Proved by the Phase 4
   trial. By hand.
7. Before the architecture is written, the owner SHALL have tried a
   rough sketch of the main thing from a phone, and nothing of it
   SHALL be in the project. Proved by the Phase 4 trial. By hand.

Each is proved by the Phase 4 trial, which
[`trials`](trials.md) runs. How a line proved by a trial names its
check is not settled yet, so each ends "By hand.", as
[`doc-model`](doc-model.md) leaves such a line. The unit tests in
[`test_start.py`](../../tests/test_start.py) hold, with no model,
what the steps rest on.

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
| Superseded by the next row, with slice 3. (Until its landing is built, start stops at an open pull request that holds its work, and nothing is merged) | A landing is `nisse land --setup`, which comes with the rubric, and a merge by any other road skips the gate. The pull request keeps the owner's answers and is where a later version goes on | Merging the docs by hand; keeping them only on a branch |
| The structure lands, through `nisse land --setup`, after a first pass of the rubric and before the designs; the rubric is scored again on the whole once they have landed | A helper's branch is cut from main, so the designs need the structure there. Scoring before the landing keeps an unscored structure off main | Designs on the start branch, landed with it; the rubric once, at the end |
| The kind is asked in a round of its own, after the constraints and before the stack | Research into the kinds needs what the project must keep to, and the stack is chosen for the kind (D44) | The kind in the first round, with what it is |
| The kind is asked even where the owner's material names one: that kind is looked at and always offered beside the others | The owner asked for kinds a person would not name first, and a kind named in passing may not be the one that fits best (D44) | Taking the kind named, as the material settles other topics |
| Two or three kinds are offered, with "Shape it with me" beside them | A tap question holds four answers, and the shaping is then one tap away. "Other" still takes the owner's words, and the shaping builds on them | Four kinds, with the shaping reached through "Other" alone |
| The designs are a run that the start conversation keeps with the keeper's own skill. It may only design, and leaves alone every module past the phases the owner chose | One mechanism: the keeper's wake, close and questions as they are, and nothing new in the kit | A loop of its own in the start skill; a toolkit command for a design run |
| The models and the effort of the designs' run are asked, and its other settings are the keeper's recommended ones, so the first run shows them as last time; that run gives back "may do" and "leave alone" their recommended answers | A run assigned straight after start begins building with no further setup (acceptance 5) | Asking the first run's settings afresh |
| The sketch is one page that a subagent makes and publishes privately on claude.ai, and the owner opens it from a link | The owner tries it on a phone, and a page can stand in there for every kind: screens, a typed exchange, a message delivered. A subagent keeps its making out of the start conversation, which pays again for all it holds | A sketch in the project's own stack; pictures of its screens |
| Nothing of the sketch reaches the project. What the try showed is a sentence in the kind's decision, and the architecture is written after it | Rough code taken up as a start would be the base of everything, built without checks (D45). The sentence keeps what and why, and shows a later conversation that the try was made | The sketch kept on a branch, or linked from the docs; the architecture drafted first |
| A question stands on its own: it carries what it asks the owner to agree, in a line or two and whole in its answers' previews, and offers "I can't see it" | The phone may show a question without the message before it (F23). In the Phase 4 trial the owner agreed a summary once and a plan twice that no message held | A message first, and a question that points to it |

## 6. Map

- Antikron's structure and its costs:
  [`../RESEARCH.md`](../RESEARCH.md) R15.
- How others break plans into work:
  [`../RESEARCH.md`](../RESEARCH.md) R1, R3, R5, R10.
- The document set start writes: [`doc-model`](doc-model.md).

## 7. Open questions

None.

## 8. Built

**Outcome.** Five slices landed on 12 and 13 December 2026: the
first five steps, then the checks and the kit, then the first
phase's designs, the rubric and the landing, then the kind of thing
a project is (D44), then the rough sketch (D45).
[`SKILL.md`](../../skills/nisse-start/SKILL.md) says what the owner
can ask for, how to find the project, how it works, the order after
the checks, and what is never done; a file beside it holds each part
of the work, as Interface lists them. The build settled what the
design had left open:

- Start needs a repository with a `main`, which a pull request
  needs. Whether a session can create one is untried (F15), so the
  owner does, with the steps for a browser and "Add a README file"
  ticked. A repository with code, module docs or the kit is adapt's;
  a plan or notes there are the owner's material.
- The owner's material goes on the shelf as soon as it is given, and
  anything long comes as a file added on GitHub, since words copied
  out of a conversation cannot be checked byte for byte. A shelf file
  over about 30 KB is read by a subagent. A part is a section at the
  top level below the file's title.
- The interview runs in four rounds, its answers drafted from the
  material. Each answer is written into its place as it is given,
  and each step ends with a commit, so a later conversation goes on
  from the open pull request, or from `main` once the structure has
  landed.
- Three to five kinds are looked at, each by a subagent of its own
  that gives back about 20 lines with its sources. The shaping shows
  the shape so far and asks "Is this the shape?" with one or two
  variants beside it; after three rounds with no yes the owner is
  asked whether to go on. The summaries are not kept, so what step 4
  needs is written as the kind is answered: its usual parts as the
  first lines of the components, and the kinds weighed, the lessons
  and the sources in its decision. A lesson a check can hold becomes
  a line of what the build refuses, and the rest acceptance lines
  of the stubs. "Where it runs" left the constraints' drafts, since
  one tap there could settle the kind before research.
- The sketch is plain, sized for a phone, with made-up data. Where
  no page can be published, the file is sent to render, and failing
  that the main thing is shown in words. No answer to the owner's
  verdict is recommended. A wrong shape supersedes the kind's
  decision and goes back to the shaping, with the stack asked again
  where it was the old kind's; the new shape is sketched in turn,
  asked first from the third sketch. A change of shape at the
  architecture goes back to the sketch too.
- Steps 4 and 5 fill every slot of the templates but those the
  checks fill, and the docs check fails while any is left. A stub
  opens with a design slice, and owns neither its doc nor what the
  checks step writes for the whole project. A part of the shelf that
  belongs to no module yet is a line in `docs/QUEUE.md`.
- Each command is one line that `sh` runs, written word for word in
  `CLAUDE.md`, in `docs/NISSE.md` and in CI. CI is one job,
  `checks`: the setup, the gate's two steps, then the full check. A
  check is quiet when it passes and leaves no file that git sees
  (F19). Every line of "What the build refuses" gets its check, tried
  once against a file that breaks it.
- The full check ends with Gitleaks and the stack's own audit or
  OSV-Scanner, pinned and installed by the setup; the secret scan
  ends the quick check too. A pull request of docs alone skips the
  full check, but a push to main never does, and a product built
  from `docs/` has no quick path.
- The end tells the owner that checks by hand on the design are
  best made now (D47).
- The rubric's first pass is scored on the branch, its second on
  main once the designs' answers have landed. "Automatically delete
  head branches" and a rule on main are asked and read back before
  the designs' run.
- The designs' run is opened with `may_do=design`; its close says
  that nothing is ready, which here means the designs are done. The
  owner chooses how far, the models and the effort, the models in
  two calls, since the lighter one is offered against the first.
- A run that landed designs alone publishes nothing: the keeper's
  close says so, for any run.
- The second pass sends a design that fails a line to a look, on
  the owner's word, by `review: true`. A question left open is asked
  again with `nisse answer`, and a deferred design is tried again on
  the owner's word: its slice back to `todo`, landed, and the run
  opened again. The fresh-conversation test is a subagent on the
  scored commit, told only that the owner said "continue", which
  answers in a line and changes nothing.
- [`test_start.py`](../../tests/test_start.py) holds the skill's
  shape: its steps, its files, the commands it names, the rubric
  word for word, and the keeper's words where it borrows them. With
  no model, it sets a small project up from the templates, carries
  it through the checks and the kit on a fresh clone, and runs the
  kit's own choice of slices over the designs' run: the first
  phase designed in order and the run closed, both phases for
  "Everything now", nothing two phases ahead, and a first build
  slice for the run after it.

Left for others:

- The index names a shelf file that only a queue line points to as
  one that nothing points to, where the rubric takes a queue line as
  enough.
- The screenshot step, which [`helper`](helper.md) slice 3 and
  [`toolkit`](toolkit.md) slice 7 build on the contract in
  [`checks.md`](../../skills/nisse-start/checks.md).
- Nothing in the kit brings a deferred slice back to `todo`: start
  does it by hand for a design of its own run. A way for any run is
  [`toolkit`](toolkit.md)'s to give.
- Whether the scans catch what they are for, and reach what they
  need from a session, what the research into the kinds and the
  sketch cost, whether the sketch's page, or the file sent in its
  place, can be opened and tried from a phone, and every acceptance
  line above, are the Phase 4 trial's to prove.

Sized M, M, M, M and M: about 370, 230, 300, 140 and 120 lines of
skill, and 590, 380, 310, 170 and 150 of tests.
