---
module: adapt
state: building
approved: 2026-12-07
kind: skill
phase: 3
order: 1
depends: [doc-model, toolkit, helper, keeper]
files: [skills/nisse-adapt/**, tests/test_adapt.py]
sources: []
connectors: []
done_check: trial:phase-3
review: false
slices:
  - {id: 1, kind: build, title: "adopt: the kit and headers, nothing else changed", size: M, state: landed}
  - {id: 2, kind: build, title: "shelve: keep the owner's material whole and point to it", size: S, state: todo, phase: 5}
  - {id: 3, kind: build, title: "align: the rubric as tap questions, one change at a time", size: M, state: todo, phase: 5}
  - {id: 4, kind: build, title: "convert: a verified map, zones and pin tests", size: M, state: todo, phase: 5}
  - {id: 5, kind: build, title: "re-plan, and upgrading the kit", size: S, state: todo, phase: 5}
  - {id: 6, kind: build, title: "adopt as antikron is: its width, its record of questions, the old nisse's settings", size: M, state: landed}
  - {id: 7, kind: build, title: "the dry run also builds what the project makes from its docs", size: S, state: landed, phase: 4}
---

# adapt: the skill that brings what exists into line

## 1. Purpose

Bring a project, a plan or an idea that already exists into the
nisse's way of working, as far as the owner wants and no further
(D17). It is the partner of [`start`](start.md): start begins from
nothing, adapt begins from something.

It runs with the owner present. It looks before it touches, lists
every change with its reason before making it, and asks each as a
tap question (D5).

Not its purpose: building features, or forcing a working project
into a new shape. A project can stop at the lightest level for good.

## 2. Behaviour

### What the owner can ask for

Adapt first looks at what is there and recommends a level. The owner
picks.

| Level | For | What changes |
|---|---|---|
| Adopt | a project that already has a good structure of its own | the least possible: the kit, a header on each module doc, `docs/NISSE.md`, two steps in CI, and a check or a build of the docs changed only to leave the nisse's files alone (D43). The project's own rules stand |
| Shelve | a plan too extensive for the format; an idea written out in more detail than a stub | nothing existing. The material is kept whole and stubs point to it |
| Align | a structured project whose structure costs more than it should | one change at a time, each proposed with its reason and figure |
| Convert | code with weak structure or none | a verified map, then tests that pin today's behaviour, then the structure around it |
| Re-plan | a change of direction | the plan, the architecture and the affected module docs. Built modules change only by decision |
| Upgrade | a project on an older kit | the kit's files, by version |

### Adopt

The smallest step that lets a keeper run the project.

1. Read the project's own instructions and follow them.
2. Install the kit, merging it into any settings the project keeps
   under `.claude/`. Write `docs/NISSE.md`: the name the owner picks
   (a folklore name or the project's own, D19), the commands the
   project already uses, its publish steps.
3. Add front matter to each existing module doc: state, phase,
   order, what it depends on, the files it owns, its done-check and
   its slices. The body is left as written.
4. Tell the docs check what this project is: its own section names,
   its own size limits, where its docs live. The check enforces the
   project's format, not the nisse's.
5. Add `nisse check` and `nisse done-checks` to the project's CI.
6. Ask the owner, with the steps for a browser, to turn on
   "Automatically delete head branches", since a session cannot
   change the setting or delete a merged branch itself (F9, F16),
   and to set the rule on main that refuses a merge without green
   checks (D38). Each is read back once the owner says it is done.
7. Land it with `nisse land --setup`, which makes a merge commit, so
   "Allow merge commits" is asked for first where it is off. A run
   can now be assigned.

The project keeps its reading rule, its gates and its hand-over
format. If its instructions say "read these four documents first",
its helpers do. What that costs shows up in the measured tables, and
becomes a question for Align later, on figures.

Before it asks, Adopt tries itself on a scratch copy. It runs the
project's full check, and proposes the smallest change to a check
that refuses the nisse's files (D43). It builds what the project
makes from its docs, from main and from the adoption, and asks of
each build where the two differ, since a header that only shows
fails no check, and of what it could not build.

### Shelve (D18)

For material that is fuller than a stub or larger than the format.

1. The owner hands it over in any form: pasted, a file, a link to a
   document.
2. It is saved whole in `docs/sources/` under a plain name. It is
   never trimmed or rewritten.
3. Adapt reads it once and proposes where it belongs: which existing
   modules it informs, which new stubs it calls for, what is a
   project-wide decision. The owner confirms with taps.
4. Each module it touches gains a `sources:` pointer and a Map line
   to the right section. A part with no home yet becomes a line in
   `docs/QUEUE.md` that points to it.
5. Nothing is designed now. When a module's design slice runs, the
   helper reads that module's part of the shelf and distils it. If
   the source asks for more than a module can hold, that is a
   question for the owner, not a reason to cut.

The same works for a single idea. "Shelve this" in any conversation
with the skill files the note and links it, in a minute or two.

### Align

1. Score the project against start's rubric and measure it with
   `nisse measure`: doc sizes, the must-read, what a helper reads
   before it reaches its module.
2. Each failure becomes one tap question: the issue, the reason, the
   figure, and what the change would be. Nothing changes without a
   yes.
3. Each yes is its own pull request, so each can be undone alone.
4. Four additions are always offered, each as its own question,
   since each adds to the project's checks or settings: the two
   security scans (D23), a walkthrough test for the current phase
   (D21), a screenshot command (D20), and quiet checks.

For antikron, the issues already seen, to be put to the owner one by
one (D5, D16). None is part of Adopt.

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
| Seventy-five modules, sixty-one unbuilt, designed at different depths | 75 docs | leave them as they are; treat the fuller ones as the shelf for their modules and design one phase ahead (D15) |

What makes antikron good is kept: the legacy rules, the gates, the
budgets, the hand-over format, plain words for the owner.

### Convert

A repository nobody has mapped is not safe to change. So:

1. **A read-only first pass.** A verified map: each claim about the
   code is tied to a file and line, and each command it lists has
   been run (R24).
2. **Zones.** Each area is marked green (tested, understood), yellow
   (works, unpinned) or red (unknown, fragile). The owner sees the
   map.
3. **Pin before change.** A yellow area gets a pin slice first:
   tests that capture what the code does today, bugs included,
   committed apart from any change (R24).
4. **Module docs from what exists.** Behaviour found in the code is
   marked "found in code". What is unknown becomes an open question.
   Old docs worth keeping go on the shelf.
5. Then as start, from "checks first".

### Re-plan

The owner says what changed. Adapt lists the modules it touches,
marks each `review: true`, updates `docs/PLAN.md` and
`docs/ARCHITECTURE.md`, and supersedes the decisions that no longer
hold. Built modules are changed only by a decision the owner takes,
through fix or build slices in a later run.

### Upgrade

`tools/nisse/VERSION` says what a project has. Adapt shows what
changed between that and the current kit, in a few lines, replaces
the kit's files, runs the hooks' tests and `nisse check`, and lands
with `--setup`. Accepted process proposals from a return report,
which wait in the queue under Ideas and discoveries, arrive the
same way.

## 3. Interface

The skill `nisse-adapt` on the owner's account: `SKILL.md` under 200
lines, with one file per level beside it and the kit's files to
install. It is triggered by "adapt this project", "adopt the nisse
here", "shelve this", "check this project up", "re-plan" and
"upgrade the kit". The source is
[`skills/nisse-adapt/`](../../skills/nisse-adapt/); Adopt is
[`adopt.md`](../../skills/nisse-adapt/adopt.md).

The kit's files go into the skill when it is packed for upload, as
one archive beside `SKILL.md`, `kit.tar`: this repository's `kit/`
folder whole, without Python's `__pycache__`. It is made at packing
and never kept here, so there is one kit. Read from this repository
before it is packed, the skill takes the kit from `kit/`.

## 4. Acceptance

1. On antikron, Adopt SHALL change only the kit's paths, module-doc
   front matter, CI, `docs/NISSE.md`, the index the kit writes, the
   old nisse's settings, moved whole to the shelf, and the smallest
   change to a check of antikron's that refuses those files (D43),
   each asked first, and a run SHALL then build one module.
2. On a copy of antikron, Align SHALL list the issues above with
   figures and SHALL change no file before a yes.
3. WHEN material is shelved, the file in `docs/sources/` SHALL be
   byte for byte what the owner gave, and every part of it SHALL be
   pointed to by a module or a queue line.
4. From the messy fixture, Convert SHALL produce a verified map and
   pin tests before any module doc proposes a change.
5. Every question to the owner SHALL be a tap question, and every
   proposed change SHALL state its reason.
6. WHEN a project builds anything from its docs, Adopt SHALL build
   it from main and from the adoption before it asks, and SHALL ask
   the owner of each build the adoption shows in, and of each it
   could not build, before it changes a build or lands.

1 is proved by the Phase 3 trial; 2–5 by the Phase 5 trial. For 6,
`tests.test_adapt.Adoption` builds a page from a project's docs with
no model: the headers show in it while the kit's check passes, and the
smallest change builds main's page again. The next adoption of
such a project shows whether a conversation acts on it.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| A skill of its own, beside start | The owner asked for one (D17). Existing work needs "look, list, ask" before anything is written, and that is a different skill from an interview about a new idea | Modes inside start |
| Levels the owner chooses, lightest first | A project that works should not be reshaped to be run. Adopt lets the figures from real runs make the case for anything further | Converting in one pass |
| Adopt leaves the project's own rules in force | Antikron's structure is good and its owner has not asked to change it. The docs check takes the project's format as given | Requiring the nisse's eight sections before any run |
| Adopt is built first, in Phase 3 | It puts the nisse on a real project straight after the first end-to-end version works, so every later part is designed on real figures (D16) | Antikron last, after everything is built |
| Material is shelved whole, and distilled only when its module is designed | Distilling everything at once is the up-front design work D15 set aside. A pointer costs nothing until it is followed (D18) | Breaking a long plan into module docs on arrival |
| Pin before change, for existing code | Tests that capture today's behaviour are the only safe ground for changing code nobody has mapped (R24) | Trusting a generated summary of the codebase |
| Every change asked first, with its reason | The owner's rule for antikron (D5), and right for any project that already works | A list of changes approved as a batch |
| The kit travels inside the skill as one archive | A single file keeps the kit's `.claude/` folder and the launcher's leave to run, whatever an upload does with folders whose names start with a dot. It also keeps the helper's `SKILL.md` from reading as a second skill of the upload | The kit's folder copied into the skill as it is; the kit taken from this repository at each adoption, which would change the Interface |
| A fault the docs check finds in the project's own text is the owner's, mended in a pull request of its own before the adoption | Adopt changes nothing but what it names (acceptance 1), and every change is the owner's to allow (D5) | Mending it inside the adoption; a setting that switches the rule off |
| The kit fits a project's own rules, where they are sound, rather than the project fitting the kit's | Antikron's first adoption stopped on three: its width of 72 characters, its own record of answered questions, and the old nisse's settings in the kit's file. Changing its rules would have cost a day by hand and every later design. The owner chose that the nisse fit antikron (11 December 2026) | Changing antikron's rules first; leaving antikron for Align |
| What the project builds from its docs is built from main and from the adoption, and each build where they differ is asked of the owner | A header that only shows fails no check: antikron's docs page printed each one as text, mended after the adoption (Phase 3 trial, finding 1). The difference finds whatever shows, in any build | Searching what is built for a header's fields; leaving it for the owner to notice |
| A no to a build's change leaves the adoption going on | What only shows stops no landing, where a check that refuses the kit stops every one | Ending the adoption, as for a check |
| Where nothing in the kit can meet a check of the project's, the check is changed as little as will leave the nisse's files alone, asked first | Antikron's gate on where each file sits is a list of places, and its gate on repeated lines reads its tools folder: the kit's files fail both wherever they are. The owner decided D43 | Adopt stopping there; the kit rewritten to suit one project |

## 6. Map

- Antikron's structure and its costs:
  [`../RESEARCH.md`](../RESEARCH.md) R15.
- Existing codebases: [`../RESEARCH.md`](../RESEARCH.md) R24.
- What GitHub's plans let a rule on main do, for adopting a private
  repository: [`../RESEARCH.md`](../RESEARCH.md) R12.
- The rubric Align scores against: [`start`](start.md), "The
  rubric".
- The shelf's rules: [`doc-model`](doc-model.md), "The shelf".

## 7. Open questions

None.

## 8. Built

- **Slice 1, 11 December 2026.** The skill, with Adopt its one
  level built: [`SKILL.md`](../../skills/nisse-adapt/SKILL.md) says
  what the owner can ask for, which levels are built, how to look
  before touching and what is never done; the rest say they are not
  built yet and change nothing. The build settled:
  - Adopt stops and asks before anything where the default branch
    is not `main`, which is the only one the kit works on; where
    Issues are off, since a run's log is one; where a path it writes
    is the project's own already; where a module doc has a header
    of its own, or the docs' folder holds a file that is no module
    doc; where the docs share no headings in one order; and where
    main's checks are red.
  - The project's format is `sections`, the headings every module
    doc has, and `extra_sections`, those only some have, with
    `Built` and `Open questions` added where the docs lack them, so
    that a helper may write them. A cap is set where the largest doc
    sits under nine tenths of it, so that the check does not warn on
    every run.
  - No module is `designed` at adoption: `nisse answer` reads a
    question only in the kit's shape. A design that waits on the
    owner is asked then, or stays a stub.
  - A module's `files` never hold its doc: a branch that changes a
    file of a module not yet approved fails the check, and the
    adoption changes every module doc. So at adoption every doc's
    text is held to the check too: no placeholder, no broken link,
    a `built` module's `Acceptance` lines each naming a check, and
    questions in the tap shape. A fault there is put to the owner.
  - The kit needs a section `Open questions` on main to park a
    module. Without one a helper can only report itself blocked,
    which closes the run. The owner is told, and it waits for Align.
  - The rule on main is read back. On a private repository GitHub
    keeps one only on a paid plan (R12), and then the keeper's own
    check stands alone, if the owner accepts it.
  - The project's own `.claude/settings.json` is merged with the
    kit's, and `nisse manifest` lists the merged file. The project's
    other files under `.claude/` are not the kit's.
  - [`test_adapt.py`](../../tests/test_adapt.py) holds the skill's
    shape, and adopts a project in a format of its own with no
    model: the kit's check passes, the kit arrives whole from its
    archive, and each module doc gains one hunk above its first line.

  Sized M: about 390 lines of skill and 520 of tests.
- **Slice 6, 11 December 2026.** What antikron's first adoption
  asked for. That conversation looked, found three of antikron's own
  rules in the kit's way, and stopped before any change, as it
  should. The build settled:
  - A width. Antikron's docs check counts every line outside a
    fence, a heading or a table, front matter too, and holds it to
    72 characters. A slice on one line leaves a title 13 of them, so
    a slice may now be written one field to a line, `limits` one cap
    to a line, and a list one item to a line. The kit reads all
    three, and `nisse finish` keeps a slice's shape when it lands.
    The index, the one text the kit wrote unwrapped, is wrapped at
    72 like the rest.
  - A record of questions. Antikron writes its questions as a
    numbered list with lettered answers and a `Decided:` line, near
    the kit's shape but not it, and every one there is answered. In
    a project's own format the check now leaves such a record above
    the first question in the kit's shape, and reads only those.
    New questions take the kit's shape, below the record.
  - The old nisse's settings. Antikron's `docs/NISSE.md` holds the
    settings of the skill this one replaces, which is gone from the
    owner's account. Adopt takes the project's commands from them,
    moves them whole to `docs/sources/old-nisse-settings.md`, and
    asks the owner first; what `CLAUDE.md` still says of the old
    nisse is told to the owner, and left as it is.
  - Two more of antikron's gates refuse the nisse's files, and only
    its full check runs them, which the first try did not: the one
    on where each file sits, a list of places that holds neither the
    kit's folders nor the shelf, and the one on repeated lines, which
    reads its tools folder. Nothing in the kit can meet them, so
    Adopt now runs the project's full check over a scratch copy
    before it asks, and proposes the smallest change to each such
    check, one question each (D43). An earlier build of slice 1 had
    found them and the owner had decided D43 then; that build never
    reached main.
  - Tried on a scratch copy of antikron, with this slice's kit, a
    header on each of its sixteen module docs a field to a line, and
    its old settings on the shelf: the kit's check passes, and so do
    antikron's gates on its docs and its style. Its gate on where
    files sit refuses 26 files, the kit's, those in `.claude/` and
    the shelf's, and its gate on repeated lines 8 places in the kit.
  - [`test_adapt.py`](../../tests/test_adapt.py) adopts a project
    with all three, and holds every line the adoption writes to 72.

  affects: doc-model, toolkit
- **Slice 7, 12 December 2026.** What the Phase 3 trial asked of
  adapt (finding 1): antikron's docs page printed each header as
  text, and no check refused it. The build settled:
  - The dry run builds what the project makes from its docs, from
    main and from the adoption, outside the checkout, and never
    publishes. Where the two differ, but for a date, the adoption
    shows: a header, or a page for a file it adds or moves.
  - Each such build is one question: the smallest change that
    leaves the nisse's out (recommended), leave it showing, or stop.
    What cannot be built here is one too: land and look, or stop.
  - [`test_adapt.py`](../../tests/test_adapt.py) holds the step's
    words, and builds a page from its project's docs: the headers
    show while the kit's check passes, and the smallest change
    builds main's page again.

  Sized S: about 70 lines of skill and 90 of tests.
