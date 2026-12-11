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
| Adopt | a project that already has a good structure of its own | the least possible: the kit, a header on each module doc, `docs/NISSE.md`, two steps in CI. The project's own rules stand |
| Shelve | a plan too extensive for the format; an idea written out in more detail than a stub | nothing existing. The material is kept whole and stubs point to it |
| Align | a structured project whose structure costs more than it should | one change at a time, each proposed with its reason and figure |
| Convert | code with weak structure or none | a verified map, then tests that pin today's behaviour, then the structure around it |
| Re-plan | a change of direction | the plan, the architecture and the affected module docs. Built modules change only by decision |
| Upgrade | a project on an older kit | the kit's files, by version |

### Adopt

The smallest step that lets a keeper run the project.

1. Read the project's own instructions and follow them.
2. Install the kit. Write `docs/NISSE.md`: the name the owner picks
   (a folklore name or the project's own, D19), the commands the
   project already uses, its publish steps, and what a helper does
   where the project's instructions would have it save to main or
   wait for an answer.
3. Add front matter to each existing module doc: state, phase,
   order, what it depends on, the files it owns, its done-check and
   its slices. The body is left as written.
4. Tell the docs check what this project is: its own section names,
   its own size limits, where its docs live. The check enforces the
   project's format, not the nisse's.
5. Add `nisse check` and `nisse done-checks` to the project's CI.
   Where one of the project's own checks refuses the nisse's files
   (the kit, the headers, `docs/NISSE.md`, the index, the shelf),
   make the smallest change that has it leave them alone and judge
   everything else as before, each asked first (D43).
6. Ask the owner to turn on "Automatically delete head branches",
   with the steps for a browser, since a session cannot change the
   setting or delete a merged branch itself (F9, F16).
7. Land it with `nisse land --setup`. A run can now be assigned.

Nothing else changes. A file at a path adopt writes, which the
project has already, is the project's: it is asked about before
anything is written over it, and one replaced is kept whole on the
shelf. So is a line of a doc's text that the docs check cannot
pass. The work lands through a pull request and the gate, even
where the project's own instructions save work another way. A module the project names without a
doc gets none: adopt writes no doc.

The project keeps its reading rule, its gates and its hand-over
format. If its instructions say "read these four documents first",
its helpers do. What that costs shows up in the measured tables, and
becomes a question for Align later, on figures.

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
"upgrade the kit".

The kit goes with it as one file, `kit.tar`, which keeps the kit's
folders, `.claude/` among them, and its launcher's mode, and which
no skill loader reads as a skill. It is made at packaging, from this
repository's folder, with
`tar -cf skills/nisse-adapt/kit.tar --exclude=__pycache__ -C kit .`,
before the folder is zipped, and it is not committed: the skill and
the kit it installs are always of one version.

## 4. Acceptance

1. On a copy of antikron, Adopt SHALL change only the kit's paths,
   module-doc front matter, CI, `docs/NISSE.md` and the index; and,
   each with the owner's yes, a file of the project's that these
   replace, kept whole on the shelf, and what the project's own
   checks need to leave the nisse's files alone (D43). A run SHALL
   then build one module.
2. On a copy of antikron, Align SHALL list the issues above with
   figures and SHALL change no file before a yes.
3. WHEN material is shelved, the file in `docs/sources/` SHALL be
   byte for byte what the owner gave, and every part of it SHALL be
   pointed to by a module or a queue line.
4. From the messy fixture, Convert SHALL produce a verified map and
   pin tests before any module doc proposes a change.
5. Every question to the owner SHALL be a tap question, and every
   proposed change SHALL state its reason.

1 is proved by the Phase 3 trial; 2–5 by the Phase 5 trial.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| A skill of its own, beside start | The owner asked for one (D17). Existing work needs "look, list, ask" before anything is written, and that is a different skill from an interview about a new idea | Modes inside start |
| Levels the owner chooses, lightest first | A project that works should not be reshaped to be run. Adopt lets the figures from real runs make the case for anything further | Converting in one pass |
| Adopt leaves the project's own rules in force | Antikron's structure is good and its owner has not asked to change it. The docs check takes the project's format as given | Requiring the nisse's eight sections before any run |
| A check of the project's that refuses the nisse's files is taught to leave them alone, each change asked first | Antikron's own gates judge every file's place, repeated lines and the width of a doc's lines, so the kit alone cannot pass them. The smallest change keeps every other rule in force (D43) | Adopt changing nothing else, and stopping there; the kit rewritten to suit one project |
| The kit travels in the skill as one tar | A ZIP uploaded from a phone may drop a folder whose name starts with a dot, or a file's mode, and the helper's skill inside the kit could be read as one of the account's own | The kit's files loose beside the skill; the kit read from this repository on GitHub |
| Adopt is built first, in Phase 3 | It puts the nisse on a real project straight after the first end-to-end version works, so every later part is designed on real figures (D16) | Antikron last, after everything is built |
| Material is shelved whole, and distilled only when its module is designed | Distilling everything at once is the up-front design work D15 set aside. A pointer costs nothing until it is followed (D18) | Breaking a long plan into module docs on arrival |
| Pin before change, for existing code | Tests that capture today's behaviour are the only safe ground for changing code nobody has mapped (R24) | Trusting a generated summary of the codebase |
| Every change asked first, with its reason | The owner's rule for antikron (D5), and right for any project that already works | A list of changes approved as a batch |

## 6. Map

- Antikron's structure and its costs:
  [`../RESEARCH.md`](../RESEARCH.md) R15.
- Existing codebases: [`../RESEARCH.md`](../RESEARCH.md) R24.
- The rubric Align scores against: [`start`](start.md), "The
  rubric".
- The shelf's rules: [`doc-model`](doc-model.md), "The shelf".

## 7. Open questions

None.

## 8. Built

- **Slice 1, 11 December 2026.** Adopt, as
  [`adopt.md`](../../skills/nisse-adapt/adopt.md), and the front
  page that picks a level and says which are built. The build was
  tried on a scratch copy of antikron, with the kit put over it and
  rough headers, and settled:
  - Three of antikron's gates refuse the kit: its layout gate every
    file of the kit, its gate on repeated lines eight places in the
    kit, and its docs gate every line over 72 characters in what
    adopt writes: a header, `docs/NISSE.md`'s settings, a line the
    index can hold. The shelf, where the old settings file would
    go, fails its layout gate too. The owner decided D43, for all
    of the nisse's files. Its other gates that could run without a
    build took the kit and the headers; three need a build and were
    not tried.
  - The docs check refused antikron's own open questions. With its
    own `sections` a project's text there is now its own (see
    [`doc-model`](doc-model.md)).
  - Antikron already has a `docs/NISSE.md`, the old nisse's: what
    the project has already is asked about before adopt changes it,
    and so is a line of a doc's text the docs check cannot pass.
  - A project's own `.claude/settings.json` keeps all it had and
    gains the kit's entries; `nisse manifest` then lists it.
  - Antikron's instructions tell every conversation to save to main
    and ask before a push, and send a nisse's conversations to
    `docs/NISSE.md`. So that file says what a helper does instead.
  - The header's lists may go one item a line, to keep a project's
    width. `limits` and the index cannot, so on antikron its docs
    gate leaving the nisse's files alone is one of D43's changes.
  - What is the project's to say, the commands among it, adopt
    settles itself. The owner is asked only what is theirs, in
    plain words.
  - `land --setup` runs on the branch: main has no kit before it
    lands.

  Left for the Phase 3 trial: antikron's modules without a doc,
  which a run cannot reach, and its own open questions, which `nisse
  answer` cannot write. Sized M: about 340 lines of skill and 290
  of tests.
