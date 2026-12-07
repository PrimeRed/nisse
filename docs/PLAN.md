# The plan to build the nisse

Status: draft, 7 December 2026. The owner's decisions are in §17.
Companions: `IDEAS.md` (the owner's ideas, I1–I38), `RESEARCH.md`
(what others do, R1–R15, and the borrowed ideas B1–B15).

This plan is the design for the nisse itself. It follows its own rule
(§5). With §17 decided, Phase 1 splits it into one owned
doc per module of the nisse, under `docs/modules/`. After that, this
file shrinks to the index of phases and points to those docs.

---

## Contents

1. What the owner is trying to do
2. Goals, non-goals and how success is measured
3. The projects the nisse must handle
4. The nisse family
5. The document model (the core of everything)
6. The start nisse
7. The keeper
8. The helper
9. The analyst
10. Efficiency: where the usage goes and the rules that keep it there
11. Quality: the gates, and the four check loops
12. GitHub: who waits, and how
13. Long runs and usage limits
14. Never, whatever the settings say
15. Talking to the owner
16. The nisse's own repository, and how it is tested
17. The owner's decisions
18. The build order
19. Risks
20. Words

---

## 1. What the owner is trying to do

The owner wants projects to move forward smoothly while nobody is
watching. Any AI, at any time, should be able to pick up a piece of
work, build it as well as an attended session would, check it, record
it, and hand over to the next.

The owner is not attached to any one mechanism (I5). What they do care
about:

- No usage spent unwisely (I3).
- No drop in quality (I4).
- A project can start rough and end up as well organised as antikron,
  or better (I12).

The usage problem that started this was a structural one. One huge
plan changed with every note, and every conversation read it again:
about two thirds of the usage went on re-reading (I17). Tuning
conversations live cannot fix that. Small documents with clear owners,
written once per piece and read once per conversation, fix it at the
root. Everything below follows from that.

## 2. Goals, non-goals and how success is measured

### Goals

1. **Unattended progress at any time** (I1). A run starts when the
   owner assigns one and goes on until its scope is done, a limit in
   its settings is reached, or something only the owner can answer
   holds every remaining piece.
2. **Stateless hand-off** (I14, I15). Everything a conversation needs
   is in the repository or on GitHub. No conversation depends on
   another's memory, the keeper's included.
3. **Checks decide** (I4, I23). Nothing lands that the project's checks
   have not passed, locally and on CI.
4. **Efficiency** (I3). Low usage for each module that lands. The waste
   is named and measured: rework, re-reading, idle waiting, check
   loops, and the conversation reloading its whole context after a
   turn ends.
5. **Learning between runs** (I22, B14). Each run makes the next one
   better. Fixes found during a run go into the next helper (I21), and
   changes to the process go to the owner.
6. **Any project** (I2). It works from a bare idea, a rough plan, a
   messy repository, or an excellent one.

### Non-goals

- Speed in hours. A long run is fine (I3).
- Helpers in parallel. One at a time is cheaper per landed module and
  avoids collisions (R6, R13).
- Replacing the owner's judgment on what the product does. Questions
  about what the user sees or touches stay with the owner, unless the
  run's settings say to take the recommended answer.
- Saving usage by reading less than the rules require (I4).

### Measures

The keeper records these for every piece. The analyst reports them.

| Measure | What it is | Target, to be set from the first runs |
|---|---|---|
| Usage per landed module | the tokens or list-price dollars of every conversation that worked on it | falls run over run |
| Usage per landed round | the same, per pull request merged | median and spread |
| Reading share | the context when the first line was written, against the total context | ≤ 40% |
| First-pass green | the share of pull requests green on CI the first time | ≥ 85% |
| Rework | rounds whose task was to fix an earlier round | ≤ 10% |
| Rebuilds | turns that reloaded the whole context, and each cause | 0 without a cause |
| Idle waiting | minutes any conversation sat waiting with its turn ended | close to 0 |
| Estimate accuracy | actual against estimate, per piece | within ×1.5 |
| Owner interruptions | questions that held a piece | fewer over time, never by taking answers the settings do not allow |
| Doc accuracy | docs-gate failures, and the share of module docs that match the code at the end of a piece | 100% |

The baseline is the old skill's figures on antikron. A round cost about
$13–14 and read about 430 k tokens, and four fifths of that went on
holding and re-reading. A wake after the cache had lapsed cost about
$7 at 500 k tokens.

## 3. The projects the nisse must handle

| Kind | What the start nisse finds | What it does |
|---|---|---|
| A. An idea | a few sentences from the owner | interviews the owner (§6.2), then builds the whole structure from nothing |
| B. A rough plan | one document, often large, mixing goals, design and to-do lists | breaks it into modules and moves each fact to its one home, keeping the owner's words |
| C. A messy repository | code, few or stale docs, unclear commands | surveys the code, finds or creates the check commands, writes module docs from what exists (design taken from the code), and lists the gaps |
| D. An excellent repository | a structure like antikron's | adopts it: maps its documents onto the nisse's needs and changes only what is needed (see §6.4) |
| E. A project from the old nisse | antikron and its `docs/NISSE.md` | converts the settings, moves any shared build log into the module docs, and splits module docs that are too big |

It handles every language and stack. Where the start nisse does not
know a stack well, a research subagent looks into it before the
architecture is drafted (R7: shallow research was ACE's one failure).

## 4. The nisse family

Different nisses for different jobs (I9): four skills, each loaded
only by the conversation that needs it.

| Skill | Loaded by | When | It owns |
|---|---|---|---|
| `nisse-start` | a conversation with the owner present | a new project, a conversion, or a re-plan after a change of direction | the project's structure: the docs, the module index, the checks, the settings |
| `nisse` (the keeper) | the conversation the owner assigns a run in | "assign a nisse", "how is the nisse", "stop the nisse", and every wake during a run | the run: its setup, the briefs, starting helpers, waiting on GitHub, merging, estimates, the run log, the return report |
| `nisse-helper` | each helper, by name, from its first message | one helper per assignment | its pieces: reading, building, checking, writing its module doc, opening the pull request |
| `nisse-analyst` | a subagent of the keeper when a piece overruns, and a scheduled conversation once a day | an overrun, an anomaly, the daily report | the diagnosis, the daily report, proposals to change the process |

The return report (I30) is a section of the keeper skill, not a skill
of its own.

Why separate skills instead of one file with parts? The old skill had
helpers cut their part out of a shared file with `awk`. Separate
skills load by name, stay under the 500-line guideline (R2h), and a
helper can never read the keeper's instructions by mistake. Shared
pieces (the templates, the scripts) live once in the nisse repository
and are copied into each skill when it is packaged (§16).

**Names** (I31, I32). The skills keep plain names. Each project gets
a name from Scandinavian folklore that fits its work, and every
conversation of that project carries it, followed by its role:

- `<Name>-start`
- `<Name>-keeper`
- `<Name>-helper <n>`
- `<Name>-analyst`

For example, `Urvord-keeper` and `Urvord-helper 3` for antikron's
firmware. No two projects share a name: the keeper checks the owner's
conversation titles before it chooses one.

## 5. The document model

This section is the core of the plan. It keeps the strengths of the
antikron structure (R15): one doc per module, one-word states, design
and build kept apart, a decision recorded with its reason, questions
with a recommended answer, budgets estimated then measured, a rule for
each check. It drops the costs: shared logs, oversized docs, the same
decision restated in many places, entry files that are too large.

### 5.1 The project's documents

The start nisse writes this set. Each file has exactly one owner. Each
fact lives in one place; everything else links to it.

| File | Kind | Who writes it | When it changes | Size cap |
|---|---|---|---|---|
| `CLAUDE.md` (also linked as `AGENTS.md`) | shared, stable | start; owner decisions | rarely | about 8 KB |
| `docs/INDEX.md` | shared, small, changes | the helper finishing a piece; the keeper | each piece | about 12 KB |
| `docs/PLAN.md` | shared, stable | start; re-plan | between phases | about 12 KB |
| `docs/ARCHITECTURE.md` | shared, stable | start; a decision | rarely | about 16 KB |
| `docs/RULES.md` | shared, stable | start; owner decisions; analyst proposals the owner approves | rarely | about 12 KB |
| `docs/GLOSSARY.md` | shared, grows slowly | whoever adds a term, before using it | when a term is added | about 12 KB |
| `docs/modules/<module>.md` | per module, owned | start (stub or design); the helper of each piece | at the end of each piece, once | §5.5 |
| `docs/QUEUE.md` | shared, an inbox | anyone; the owner decides | when an idea arrives | lines leave once routed |
| `docs/DEFECTS.md` | shared, open defects only | whoever finds one; the fix moves it into its module's doc | when a defect is found or closed | open rows only |
| `docs/NISSE.md` | settings, stable | start; the owner through the keeper | between runs | about 6 KB |
| optional by kind | `docs/BUDGETS.md` (firmware, mobile, performance-bound), `docs/OVERVIEW.md` (owner not technical), `docs/patterns/*.md` (once two modules share a concern), `docs/LEGACY.md` (a port or rewrite) | start | rarely | about 12 KB each |

What each holds:

- **`CLAUDE.md`** covers only what every conversation needs, and is
  read whole by every one:
  - who decides what (owner, reviewer, the nisse);
  - the start-up steps;
  - the "continue" table;
  - the exact commands: setup, smoke test, quick check, single test,
    full check, finish (R1, R2a);
  - the "never" list;
  - a reading table that names docs and does not repeat them.

  Rare procedures (publishing, releases, branch fallbacks) go to the
  doc that owns them, and the table points there. This is the
  antikron `CLAUDE.md` (23.6 KB) cut down to what every conversation
  uses.
- **`docs/INDEX.md`** is the map, and the only status file. A short
  head says Now, Next and Waiting on the owner. Below it is the module
  table: module, kind, one line on what it is, depends on, State,
  estimate. antikron's `REDESIGN.md` Status and `modules/README.md`
  become this one file.
- **`docs/PLAN.md`** holds the phases, what ends each one, and the
  project-wide decisions with their alternatives. Each decision lives
  here once. Module docs link to it and do not restate it.
- **`docs/RULES.md`** gives each rule together with the check that
  enforces it, or says "prose only". Code style lives here too.
- **The deferred-work list** (B12) is `docs/QUEUE.md`. Anything found
  outside a piece goes there with "found in <module>, round <n>". It is
  never added to the piece.

What is gone, and where it went:

- **A shared build log** (antikron's `ROUNDS.md`, 197 KB). Each round's
  record goes into its own module doc (§5.3, section 17).
- **The run's changing state** (the counters, For review, stops). It
  moves out of the repository into the run log (§7.6), so the keeper
  never commits to a helper's branch and never starts a CI run of its
  own.
- **Decisions restated in many files.** Each one has a single home.
- **Writing a taken answer in six places.** It now goes in two: the
  module doc's open questions, marked "taken for review", and the run
  log.

### 5.2 The module doc

One owned doc per module, from design plan to readme (I14). It is
written so that any AI can restart the module from this file alone
(I15, B3). The sections are generic. Sections that do not apply to a
kind of module say "None" in one line, and the docs gate accepts that.

| # | Section | What it holds | Written |
|---|---|---|---|
| — | Head | title; one-line purpose; `State:` (one word, the same as the index); `Size:`; links | design; each piece |
| 1 | Purpose and non-goals | in the owner's words where they gave them | design |
| 2 | Acceptance | numbered, observable criteria in EARS form ("WHEN … THE SYSTEM SHALL …"), and 3–5 things a person can try by hand. This is the contract (B10) | design; may grow by decision |
| 3 | Decisions | a table, ADR-lite: decision, why, alternatives, state (accepted or superseded by #n) | design; each piece adds, never rewrites (R14) |
| 4 | Sources | prior art in this repository (the module to pattern after), the legacy code if any, the defects it closes, the pivots that touch it | design |
| 5 | Behaviour | a state table for anything interactive; operations as input → output for a service or library | design |
| 6 | Interface | its public surface in prose and signatures: functions, routes, command-line flags, events. It links to the source file and does not copy it | design; corrected by build |
| 7 | Data and state | what it keeps, for how long, versions, migration | design |
| 8 | Constraints and budget | the ceilings that apply, and the estimate. The measured figure is filled in by the build | design; each piece |
| 9 | Platform and outside world | hardware, operating system, network, services, secrets (named, never their values), permissions | design |
| 10 | Presentation | the user interface, the output text, the error messages | design |
| 11 | Dependencies and reuse | what it uses, and what was searched for before writing anything that sounds shared | design |
| 12 | Tests | which test proves each acceptance line, and the scenarios | design; each piece |
| 13 | Files | the files and folders it owns | design; each piece |
| 14 | Reading list | the exact documents, and sections of documents, a builder must read for this module, with their sizes. The keeper copies this into the brief, so it never has to be worked out again | design; corrected by each piece |
| 15 | Open questions | each one ready to ask as a tap question: the question, 2–4 answers with the recommended one first and its reason, and who answers it (owner or nisse). Once answered: "Decided: <answer>. <who>, <date>" | design; as answered |
| 16 | Build plan | a table of rounds: round, waits for, lands, proved by, size class (S, M or L), estimate, done (✓ with the pull request number) | design; each piece ticks its row |
| 17 | What was built | one short entry per round: what landed, what the build settled that the design had not, surprises (with evidence), measured figures. When the module is built, the entries are condensed into an Outcome paragraph, and the doc reads as the module's readme (R11) | each piece, once, at its end |

Compared with antikron's 16 sections:

- **Acceptance** comes first as a contract. In antikron the checks a
  person can try sat at the end, in section 16.
- **Reading list** is new. It turns briefing into copying.
- **What was built** brings each module's history home from
  `ROUNDS.md`.
- **Interface** links to the code instead of copying a whole header,
  which drifted out of date.
- **Rules checklist** moves into the docs gate and `RULES.md`. The
  module doc holds only the exceptions.

### 5.3 How a module doc changes

**States:** `stub` → `designed` → `approved` → `building` → `built`,
plus `held` (a question that only the owner can answer is holding it).

- **stub:** written by the start nisse. Only the head, sections 1, 2
  (a draft), 11, 15 and 16 (a rough plan with size classes) are filled.
- **designed:** every section is written. The open questions are with
  whoever answers them.
- **approved:** every question that blocks the build is decided. The
  date is required.
- **building:** at least one round has landed and at least one is
  left.
- **built:** every round has landed, every acceptance line is proved by
  a named test, and section 17 is condensed into the Outcome.

**When it is written** (the rule that ends the reading loops, I17,
I18): a module doc is written once, at the end of a piece, by the
helper that did the piece, in the same pull request as the code. A
helper never edits it in the middle of a piece. A shared document is
never edited in the middle of a piece either. Whatever a conversation
reads is therefore stable for as long as that conversation lives.

### 5.4 History lives with its module

There is no shared log (I16). Section 17 keeps each round to about 3–8
lines. When the module is built, the round entries become one Outcome
paragraph plus a short list of what was settled. The detail that is
dropped stays in git and in the pull requests. A finished module doc
then reads as a readme, not as a diary.

### 5.5 Size discipline

Size is what costs. Every step of a conversation re-reads everything
it holds.

| Limit | Value to start with | What happens over it |
|---|---|---|
| A module doc, sections 1–16 | about 32 KB, about 8 k tokens | the module is split. The start nisse and the docs gate both flag it |
| A module doc, section 17 | about 8 KB while building; condensed at built | the helper condenses it |
| The fixed reading every piece does (`CLAUDE.md`, `INDEX.md`, `RULES.md`, `GLOSSARY.md`) | about 40 KB, about 10 k tokens | the start nisse or the analyst proposes a trim to the owner |
| A piece's whole reading list | about 240 KB, about 60 k tokens | the piece is split, or a large reference doc is split into sections |
| A helper's context when it writes its first line | ≤ 40% of its window (B2) | the analyst looks at why |
| A helper's context before a fresh helper takes over | 60–70% of its window | the keeper starts a fresh helper for the next piece |

The test for one module: it can be described in one sentence without
"and" (R1). A module fails the test, or its doc goes over the cap: it
is split into two modules with a dependency between them.

**Reading whole stays the rule.** antikron's "read what the work needs,
whole" is right: a wrong guess costs more than a file read. The nisse
keeps the rule and makes what must be read smaller instead. A large
reference doc that only some modules need is split by section, and a
module's reading list names the section.

### 5.6 What the docs gate enforces

A small script ships with the nisse (Python, standard library only).
The start nisse wires it into the project's quick check and CI. It
checks:

- every module doc has its 17 sections in order ("None" is accepted
  where the kind allows it);
- the state in the index matches the doc's `State:` line, and the
  index head's counts match the table;
- no code exists for a module that is not approved. The index's Files
  column maps modules to paths;
- a built module: every acceptance line names a test that exists, its
  build plan is all ticked, and section 17 is condensed;
- no placeholders (`TODO`, `TBD`, `???`, `<figure>`, `MEASURED_`) in
  any doc that changed;
- every cited doc and section exists, and every file on a reading list
  exists;
- the size caps of §5.5 (a warning at 90%, a failure over);
- every open question is well formed: at least two answers, a
  recommended one, and a decider.

Antikron's gates proved their worth (R15). This gate brings the
generic half of them to every project.

## 6. The start nisse

It runs with the owner present, asking its questions as tap questions
(I11, I28). It turns whatever the project has into the structure of
§5, sized for building (I10, I12).

### 6.1 Modes

- **New** (kinds A and B): build the structure.
- **Convert** (kinds C, D and E): reshape what exists. It never deletes
  the owner's content; it moves it, and writes a map from old to new in
  the pull request.
- **Re-plan:** after a change of direction. It updates `PLAN.md`,
  `ARCHITECTURE.md`, the index, and the affected stubs. Built modules
  are touched only through a decision.
- **Check-up:** scores an existing structure against the quality rubric
  (§6.6) and proposes fixes. It changes nothing without the owner.
  A project that already has its designs up front is checked this way.
  Each design is analysed, and the owner is offered three choices: keep
  it, adjust it, or convert it completely where it is far from §5.
- **Just in time** (I34): a mode, not the default. It is for a project
  whose modules are only stubs, or one whose finished designs need
  adjusting. Designs are then written or redone as design pieces
  during runs, each just before its module is built, so it sees what
  the earlier builds settled.

### 6.2 Steps, for New

Each step ends with the owner's answers to tap questions, at most four
to a call (§15).

1. **Intake.** What the project is, who it is for, and what done looks
   like. The owner's role (writes code or not), the stack (or "you
   choose"), constraints (platform, cost, privacy, performance), what
   matters most, and whether anyone reviews. A rough plan is read here
   in full, once.
2. **Survey** (all modes). The repository: languages, size, existing
   docs and their sizes, build and test commands (found and run once),
   CI, and the GitHub plan (§12). The findings go into one table in the
   pull request, not into a doc.
3. **Research**, when the stack or domain is new to the conversation.
   A subagent researches current practice and returns a summary of
   under 2 k tokens (R2c, R7).
4. **Architecture.** Layers or components, how data flows, the module
   contract (what every module provides), and what the build refuses.
   Decisions with alternatives go into `PLAN.md` and
   `ARCHITECTURE.md`. Questions about what the product does go to the
   owner.
5. **Module breakdown.** List the modules. Apply the one-sentence test.
   Give each module a kind, its dependencies, and a size class for each
   rough round. Order them by dependency and by what the owner can try
   soonest. Write the index.
6. **Rules and checks.** Write `RULES.md`, each rule with its check.
   Make the command set work: setup, smoke test, quick check, single
   test, full check, and finish (check, commit, push, open the pull
   request). Commands for work not built yet print "skipped: waits for
   <module>" (antikron's pattern). Wire in the docs gate. Write the CI
   workflow so it runs exactly the full check (B5).
7. **Designs, all of them, up front** (I33). Every module gets its
   full design, all 17 sections, before any run builds. The owner is
   present, so every question a design raises is answered now.
   - The start conversation does not write 30 designs in its own
     context, which would bloat it. It starts one design helper per
     module, one at a time, each with a brief like a run's (§7.4).
   - It batches the questions those helpers raise into tap questions
     for the owner, four at a time.
   - It writes the answers back into the docs.

   A design can still change later. The run's settings (§7.2) offer a
   review of the next modules' designs before building. A design that
   needs adjusting is redone as a design piece (§8.4).
8. **Settings.** Write `docs/NISSE.md`: the keeper's name and lore, the
   commands, the reading parts of large files, and what the project
   adds to the "never" list.
9. **Rubric and land.** Score the result against §6.6 and fix what
   fails. Open one pull request with everything. When its checks are
   green, merge it. Give the owner a one-paragraph summary and the
   first things a run would do.

### 6.3 What a good module breakdown looks like

- Every module passes the one-sentence test.
- Each round of a module fits one helper comfortably: its reading list
  plus its code changes stay within §5.5.
- The modules that everything depends on come first: the build, the
  checks, the test harness, the core types. Antikron did this, and it
  paid off.
- One exemplar module comes early. It sets the pattern later modules
  copy (antikron's `example`).
- Something the owner can see and try lands as early as possible.
- No module is "misc". A shared helper is its own module, or a part of
  the module that owns the concern.

### 6.4 Convert: projects with an existing structure

- **Kind C** (messy): design is taken from the code. Each module doc
  says what exists, marked "found in code", and what is unknown, as
  open questions. The checks are found or written first, because
  nothing can be trusted until they run green.
- **Kind D** (excellent): adopt it, do not replace it. Map each of its
  docs onto the roles in §5.1. Where it already serves a role, it stays
  as it is and `docs/NISSE.md` names it. Only the gaps that cost usage
  or break statelessness are changed, each as a proposal to the owner.
- **Kind E** (antikron and the old nisse). The start nisse identifies
  each issue and asks the owner before changing anything. Each question
  gives the reason for the change and its figure (I37). The issues
  already found in antikron:
  1. Move each module's part of `docs/ROUNDS.md` into section 17 of its
     module doc, then retire `ROUNDS.md`.
  2. Split the module docs that are too large, and the modules behind
     them: `tests` (105 KB), `storage` (85 KB), `time` (81 KB),
     `simulator`, `kernel`. Where §5.5 says to, those modules become two
     or more.
  3. Cut `CLAUDE.md` from 23.6 KB to what every conversation needs.
     Rare procedures move to their own docs.
  4. Merge `REDESIGN.md`'s Status and `modules/README.md` into one
     index. Keep `REDESIGN.md` as the plan.
  5. Keep each decision in one place. Twenty-nine "Decisions (do not
     relitigate)" tables restate the same rules: keep one home each and
     link to it.
  6. Fix the instructions that went stale after `ROUNDS.md` was split
     out (`example.md` and `tests.md` section 16, `PIVOTS.md`).
  7. Move the run's changing state out of `docs/NISSE.md` (§7.6).
  8. Keep everything antikron-specific: the legacy rules, the `dup`
     gate, the budgets, the hardware, the simulator, the hand-over
     format, plain words for the owner.

### 6.5 Sizing: estimates from the start

Every round in a build plan gets a size class, and every module a
total:

- **S:** one file or a few, under about 150 lines changed, and a
  reading list under 30 k tokens.
- **M:** under about 400 lines, reading under 60 k.
- **L:** anything more. L is allowed only for build and tooling
  rounds, and the start nisse tries to split it first.

The keeper turns the class into an estimate in usage and minutes. It
starts from the defaults and then uses the project's own medians (§9).

### 6.6 The quality rubric ("as good as antikron or better")

The start nisse scores its own result, and the check-up mode scores an
existing project. Each line passes or fails:

1. Every module has a doc in a valid state, and the index matches.
2. Every module passes the one-sentence test, and every doc is within
   its size cap.
3. Every module has acceptance criteria someone can observe, and a
   build plan sized S, M or L.
4. The commands exist and run: setup, smoke test, quick check, single
   test, full check, finish.
5. CI runs exactly the full check.
6. Every rule in `RULES.md` names its check, or says "prose only".
7. Each decision has one home. No fact is stated in two docs.
8. The fixed reading is within its cap. Every reading list is within
   its cap.
9. Every open question is ready to tap, with a recommended answer.
10. The glossary holds every project term used in the docs.
11. The docs gate is green.
12. A fresh conversation, given only "continue", can say what it would
    do next and which files it would read. The start nisse tests this
    with a subagent before landing.

## 7. The keeper

A thin coordinator (I6, B1). It holds the run, not the project.

### 7.1 Assigning a run

1. **Find the project.** Attach and clone it if needed. Read
   `CLAUDE.md`, `docs/INDEX.md` and `docs/NISSE.md`. If the project has
   no nisse structure, say so in one line and offer the start nisse
   with a tap question. A project with no name takes one (I31, I32).
2. **Check the project can be worked on.** CI runs on `main` and is
   green. No branch holds unmerged work that the start-up step has not
   dealt with. GitHub actually starts runs (billing, minutes). A run is
   not assigned while one of these blocks it. Say in one line what the
   owner can do.
3. **The run's settings, as last time** (I29). One tap question shows
   last run's settings in a few lines, with these answers:
   - "Go"
   - "Change some"
   - "Change all"

   "Change" asks the questions in §7.2, four to a call, with last run's
   answer marked as such.
4. **Open the run's issue** (§7.6) and write its opening entry. Name
   this conversation `<Name>-keeper`. Start the first helper.
   Start the daily analyst (§9.1).
5. **Tell the owner in three lines** what it will do, what it will not,
   and where the return report will be.

### 7.2 The run's settings

Each setting is a tap question. The recommended answer comes first.

- **Modules this run** (the run's budget, I36): how many modules to
  land. A module counts when it reaches `built`. Each answer is shown
  with the remaining modules it would cover: 1 · 2 (recommended) · 3 ·
  a number typed in
- **Stop at the phase's end:** yes (recommended) · no, go on into the
  next phase
- **Designs before building** (I33): build them as they are
  (recommended when the designs passed the rubric) · review the next
  modules' designs with me first · redesign the next modules just in
  time (§6.1)
- **Questions for the owner:** take the recommended answer when it can
  be changed later, and list it for review (recommended when the plan
  is already full) · take only questions about how it works inside ·
  hold every question
- **May do** (several): design modules · build approved modules ·
  finish a phase and release · publish pages
- **How far past what the owner has tried:** one phase (recommended) ·
  two · no limit
- **Model for helpers:** the owner's choice. It never changes during
  the run (I27).
- **Effort:** extra high (recommended) · high · medium · max
- **Usage:** shown, not asked: what is left this week, and what the
  modules chosen are estimated to cost (§7.5)
- **Leave alone** (several): the next modules in the index, each with
  its one line

### 7.3 Each time the keeper wakes

The keeper keeps almost nothing in its conversation. It rebuilds its
state from the run log, `docs/INDEX.md` on `origin/main`, and GitHub,
so a wake costs a small context, not the whole project (I6). In this
order:

1. **A pull request waiting to land:** §12.
2. **The run's switch.** If it is off, stop (§7.7).
3. **Usage:** §13.
4. **A helper is running.** Check its health: context fill, time
   against its estimate, last activity. If it has overrun, run the
   analyst (§9.2). Otherwise wait.
5. **The newest helper failed.** Read how its last turn ended. If it
   hit a usage limit, see §13. If it hit something else, start one more
   helper on the same piece. If that one fails the same way, the piece
   is deferred (B6) and the run moves on.
6. **A limit in the run's settings was reached:** stop.
7. **Next piece.** Take the first module in the index that the
   settings allow and that is not held or deferred. Write the brief
   (§7.4) and the estimate (§7.5), and start the helper (§8). A helper
   that is still working on its own pieces needs nothing.

### 7.4 The brief

The brief is mechanical, because the module doc's reading list and
build plan already hold the facts. It has:

- the piece: which round, or a design, or a fix;
- what "done" means for it: the acceptance lines it lands;
- the branch it builds from;
- the reading list, copied from section 14, with sizes;
- the estimate;
- any fix the analyst found (§9.3);
- the parts of anything the helper cannot open, copied word for word
  (an artifact or a page behind a connector);
- the run's settings that apply.

The helper still reads every file on the list. The brief saves the
helper's discovery steps. It never saves reading that the rules
require.

### 7.5 Estimates

The keeper estimates each piece before it starts it (I20):

- **Usage:** from the reading list's size, the size class, and the
  project's median for that class. Defaults are used until there are
  five pieces of a class.
- **Minutes:** the same way.
- **Steps:** the same way.

It writes the estimate into the run log and the brief. It records the
actual figures when the piece lands. The gap between estimate and
actual is the analyst's trigger (§9.2) and one of the measures (§2).

### 7.6 The run log

The run's changing state lives outside the repository, so the keeper
never commits during a run and never makes CI run twice. It is also
outside every conversation, so any keeper can resume after a crash, a
limit or a summary (B13). It is append-only. It holds:

- the opening entry, with the settings;
- for each piece: the estimate, the actual figures, the pull request,
  the result;
- answers taken for the owner's review;
- the analyst's fixes;
- stops and waits.

It lives in the project's own repository as an issue, one per run,
labelled `nisse-run`, with one comment per entry (the owner, 7 Dec
2026, I38). It is per project, like everything else, but it is kept
out of the project's files:

- it survives every conversation;
- it is readable on a phone;
- it needs no commit and starts no CI run;
- the keeper writes to it with one `gh api` call.

What lasts past the run goes into `docs/NISSE.md` between runs, through
the owner: the Tuning section and the settings.

### 7.7 Stopping, and the return report

**Stopping:**

1. Land nothing unchecked. Work in hand stays on its branch, pushed.
2. Write the stop and its reason to the run log.
3. Delete the run's check-ins and the daily analyst.
4. Write the return report.

**The return report** (I30) is the keeper's last message. It is also
the first thing the keeper says when the owner comes back. It gives:

- why it stopped, in plain words, and the one thing the owner must do
  about it;
- what landed, with the modules and pull requests, all green;
- what it cost: the total, per module, against the estimate, and each
  rebuild with its cause;
- what the analyst changed during the run, each with its figure;
- the decisions waiting on the owner. Each one is a tap question in
  this conversation, asked right after the report (§15), and the
  answers go back into the module docs in one small pull request;
- what to try, and where.

Never a list of everything that was tried.

## 8. The helper

A fresh conversation for one assignment: one module by default, or a
few small ones, or one round of a large one. It is started by the
keeper and never by a scheduled task or by another helper.

### 8.1 Preflight

1. It loads the `nisse-helper` skill by name. Then it reads
   `CLAUDE.md`, `docs/INDEX.md`, `docs/NISSE.md` and the brief.
2. It runs the project's setup and smoke test (B4). If `main` is
   broken, it does not build on it: it tells the keeper and ends, and
   the keeper's next piece is to fix `main`.
3. It checks that the piece is still the one the brief names, on
   `origin/main`. If another piece has landed it, it tells the keeper
   and ends.

### 8.2 Reading

- Every document on the reading list is read once, whole (or the named
  section of a large reference doc), each in its own command. It is all
  read before the first line is written.
- Every file the piece will change is read whole before it is changed.
- After that, a changed file is read again only as its `git diff`, and
  a small fact is looked up with one `grep` (the old skill's "read
  once, check once", kept).
- Within the same assignment, what was read for an earlier piece counts
  as read.

### 8.3 Building and finishing a piece

1. **Tests first.** Each new acceptance test is written first and run
   alone with the single-test command. It must fail on its assertion,
   not on a missing file. Then the code is written.
2. **The quick check while working.** The full check runs once, last,
   inside the finish command (§11.2).
3. **A fresh review, every piece** (§11.4, I35). A review subagent with
   a fresh context checks the diff against the acceptance lines, then
   for quality. There are at most two review cycles.
4. **Measure once.** Every figure the doc needs is measured in one
   script.
5. **Write the module doc, once** (§5.3): sections 8, 12, 13 and 14 as
   they turned out; the round's row ticked in section 16; its entry in
   section 17. Update its row in `docs/INDEX.md`. Any discovery outside
   the piece goes to `docs/QUEUE.md`. A decision taken for the owner
   goes into section 15, marked "taken for review".
6. **The finish command:** the quick check, the full check, the commit,
   the push and the pull request, in one foreground command with its
   output kept short.
7. **One line to the keeper:** the pull request number, what it lands,
   any answers taken, the minutes for reading, building and checking,
   and whether more pieces follow.

### 8.4 Kinds of piece

| Kind | What it does | Its finish |
|---|---|---|
| Design | writes a stub up to `designed`, all 17 sections, against §5.2 | a pull request with the doc only. Its questions go to the run log |
| Build round | one row of section 16 | a pull request with the code, the tests and the doc |
| Fix | makes a red check green: `main`, or a pull request the keeper could not land | a pull request. The cause is recorded in the module's section 17, or in `DEFECTS.md` |
| Condense | at built: turns section 17 into the Outcome | usually part of the last build round |
| Convert | one module's share of a conversion (§6.4), when the owner allowed it to run unattended | a pull request with the docs only |

A piece that hits a question the settings do not let it take is
handed over as held. The question goes into section 15, the work stays
on its branch, pushed, and a docs-only pull request records the hold.

### 8.5 Between pieces

The helper never ends its turn between pieces. Ending it would mean
paying again to reload everything it has read.

- After telling the keeper, it starts the next piece at once, on a new
  branch from its last one. It reads only what that piece adds.
- A background loop (`gh pr view --json state` every 30 seconds, for at
  most 45 minutes) tells it when the earlier pull request is merged.
  Then it rebases onto `origin/main` and goes on.
- **If the earlier pull request goes red,** the keeper interrupts the
  helper with the failure. Fixing it becomes the helper's next piece,
  while everything it needs is still in its context.
- **Hand over to a fresh helper** when: its context passes the
  threshold in §5.5; it has been shortened to a summary; or its
  assignment is done. In each case it tells the keeper and ends.

## 9. The analyst

Two triggers (I22), one skill.

### 9.1 The daily report

A scheduled conversation, once a day while a project has a run open or
had one in the last day. It needs no copy of the repository. It reads
the run log, `list_sessions`, each helper's `result` events, and
GitHub. It writes:

- per piece, the estimate against the actual usage, minutes and steps;
  the median per size class;
- rebuilds and their causes; idle waits; check loops (§11.3); first-pass
  green; rework;
- the week's usage against the limits, and when it resets;
- anything unusual, each with its figure;
- proposals for the project's settings, its rules, or the nisse skills
  themselves. Each proposal has its evidence and expected saving.

The report is a comment on the run's issue, and a push notification
with one line. The keeper reads it at its next wake and puts the
proposals to the owner as tap questions, at the next return report or
the next "assign a nisse". Nothing in a proposal takes effect without
the owner.

### 9.2 Triggered by a problem

The keeper starts the analyst as a subagent when any of these happen:

- a piece takes more than 1.5 times its estimate in minutes or usage;
- a helper's context passes 70% before its first commit;
- the same check fails three times in a row in one piece;
- a rebuild happens with no cause the keeper knows of;
- a helper has done nothing visible for 20 minutes.

The subagent reads that helper's transcript (`list_events`) and returns
under 1 k tokens to the keeper. It gives: where the usage went, with
figures; the cause; and one or two fixes, each sorted into a class
(§9.3).

### 9.3 What its fixes may change, during the run

The owner chose that the analyst's fixes apply to the next helper
(I21). The limits keep that safe:

| Class | Examples | During the run? |
|---|---|---|
| Unstick | interrupt a helper looping on a check and give it the diagnosis; end a helper stuck past help and start a fresh one on the same piece | yes, at once |
| Brief | a better reading list (a missing doc, a stale part); a warning about a trap ("the single-test command for X is Y"); excerpts it lacked | yes, for the next helper. Logged with the figure |
| Shape | how much work one helper carries; when a fresh helper starts; splitting a piece that is too big into two | yes, for the next helper. Logged with the figure |
| Process | what is read, how decisions are taken, what is checked, the effort, the budget | no. It is a proposal for the owner (§9.1) |
| Never | the model, a check skipped or weakened, reading less than a rule requires | never (§14) |

### 9.4 Learning between runs

What compounds (R8, B14):

- **The project's settings.** Medians per size class, the shape that
  worked, reading parts, traps found. These go into `docs/NISSE.md`,
  Tuning, through the owner.
- **The project's rules.** A rule that would have stopped a failure
  goes into `RULES.md`, through the owner, with its check where
  possible.
- **The nisse skills.** A pattern seen in two or more projects becomes
  a proposal to change a skill, filed as an issue on the nisse
  repository.
- **Pruning.** Every proposal to add a line also asks what can go. A
  rules file that grows costs every conversation (R1).

## 10. Efficiency: where the usage goes, and the rules that keep it there

What makes up the cost of a conversation:

- Every step reads again everything the conversation holds. A piece
  costs about steps × context, plus what it writes.
- A turn that ends and is woken later, after the cache has lapsed,
  pays to store everything again.
- A long conversation costs more per step, and is shortened near the
  end of its window, which loses what it read.

So the levers, from the most to the least they save:

1. **No rework.** A design that is clear before the build, acceptance
   agreed first (B10), small modules (B2), and checks that catch
   problems before the pull request. Rework costs a whole piece, so it
   is the largest waste. This is why the start nisse matters most.
2. **Small, stable reading.** The document model (§5) and its caps
   (§5.5). Nothing a conversation reads changes while it lives.
3. **No idle turns.** The helper never ends its turn between pieces
   (§8.5). The keeper waits in background commands (§12). The keeper's
   own context is small, so its wakes are cheap even when the cache has
   lapsed (§7.3).
4. **Few steps.** Edits grouped by file; one script where several
   commands would do; one finish command; checks run once (§11).
5. **Fresh helpers at the right time.** Not so often that they re-read
   too much. Not so late that each step costs more and the context is
   cut (§5.5, §8.5).
6. **Scripts for what is deterministic.** The docs gate, the size
   measures and the wait loops cost tokens only for their output
   (R2h).
7. **Short tool output.** Checks print a summary and send detail to a
   file. Errors are one line, easy to search (B5).
8. **Briefs that carry everything.** A message to a helper that is
   working waits until its turn ends, so whatever it needs goes in the
   brief (from the old skill).

**What the nisse does not do to save usage** (the warning in the owner's notes,
and the owner's own rule):

- read less than the rules require;
- switch the model;
- skip a check;
- make changes to the process during a run beyond §9.3;
- add a part to the system without a measured problem behind it (R2b:
  every part rests on an assumption; remove parts as models improve).

## 11. Quality: the gates, and the four check loops

### 11.1 The gates

- Tests first; never weakened, skipped or deleted to get green (R2a).
- The project's full check, locally, once, last before the commit.
- CI runs the same full check. No merge without it green on the pull
  request's head commit.
- The docs gate (§5.6).
- A check that GitHub never started is not a pass. That is a stop
  (§12).

### 11.2 Checks run once

- The quick check while working. The full check once, in the finish
  command.
- A check that passed is not run again unless something it covers has
  changed since.
- The keeper alone watches CI.

### 11.3 The four check loops the owner has seen (I24)

| Loop | Rule that ends it |
|---|---|
| Re-running tests | The finish command runs the full check once. A helper runs a single test by itself while working. A second full run for one change needs a written reason, and the analyst counts them. |
| Waiting on CI | Only the keeper waits, and only in a background command (§12). A helper never polls CI. |
| Red it could not fix | Three consecutive failures of the same check in one piece: the helper stops trying. It writes the diagnosis (what it tried, the error in one line), pushes the branch, and tells the keeper. The keeper defers the piece, starts the analyst, and moves on to the next piece in the index that does not depend on it. A failure in the environment (CI not starting, a usage limit) does not count (B6). |
| Flaky CI | A red on CI that passed locally: the keeper reruns the failed jobs once (`gh run rerun --failed`). Green on the rerun: it merges, and logs the test as flaky in `DEFECTS.md` with a fix-by date. The next fix piece makes it deterministic. Red again: it counts as a real red. A test is never skipped or quarantined without the owner (B8). |

### 11.4 A fresh reviewer, on every piece

The owner chose this for every piece (I35). After the code passes and
before the finish command, one subagent with a fresh context gets:

- the diff;
- the module's acceptance lines and decisions;
- `RULES.md`.

It returns a short list: first, any acceptance line not met; then
quality problems ranked by severity. The helper fixes what is real.
There are at most two cycles. A design piece is reviewed too, against
§5.2 and the rubric. A review costs a fraction of a piece; the rework
it prevents costs a whole one (R2b, R9). The analyst reports what the
reviews cost and what they caught, so the owner can revisit this choice
on figures.

## 12. GitHub: who waits, and how

The owner asked: wouldn't it be more efficient for the keeper to wait
on GitHub's checks (I25)? Yes. That is already the design, and the
plan keeps it. Here is why, and how to make it cheaper still.

- **The waiting itself costs nothing.** A command running in the
  background (`gh pr checks <n> --watch --required --fail-fast`) uses
  no tokens while it runs.
- **What costs is the wake afterwards.** Waking reloads the waiting
  conversation's whole context if the cache has lapsed. The keeper's
  context is small, so its wake is cheap. A helper's is large, so a
  helper never sits waiting with its turn ended. It goes on to the
  next piece (§8.5).
- **Cheaper still:** let GitHub do the merge. With auto-merge
  (`gh pr merge --auto`) and required checks, GitHub merges the
  moment the checks pass. The keeper only learns that it happened, and
  CI runs once per pull request. This needs GitHub Pro (or Team) for a
  private repository. On Free, auto-merge and required checks exist
  only for public repositories (R12). GitHub does not show the plan to
  a session, so the start nisse finds out by trying. It turns on
  auto-merge for the repository and adds a ruleset that requires the
  full check. If GitHub accepts both, GitHub does the merging. If it
  refuses, the keeper does the gating itself: the background watch, then
  `gh pr merge --merge --match-head-commit <sha>`, so a commit pushed
  after the checks started can never be merged unchecked.
- **`main` has moved since the pull request was opened.** The keeper
  merges `main` into the branch, pushes, and waits once more. With one
  helper at a time this is rare.
- **CI never starts** (billing, minutes used up, no runner), or nothing
  reports for 20 minutes: a stop. Landing then would be landing
  unchecked.
- **Merge commits, not squashes.** One round, one pull request, one
  merge commit (antikron's rule). Squashing is a project setting.

## 13. Long runs and usage limits

The owner's choice: wait for the reset and go on with the same model
(I26). Long run times are fine (I3).

- **Before starting a helper,** the keeper checks the account's usage
  (`rate_limit_info`). A piece whose estimate will not fit in what is
  left of the 5-hour window is not started. The keeper waits for the
  reset instead. A helper cut off by a limit comes back after its cache
  has lapsed and pays to read everything again.
- **A helper hits a limit:**
  1. The keeper schedules a check-in at the reset time from the message
     (`send_later`).
  2. At the reset, it sends the same helper a message to continue,
     because its work and its branch are in hand.
  3. If the helper's context is past the fresh-helper threshold, the
     keeper starts a fresh helper instead.
- **The weekly limit:** wait for the reset as well, as the owner chose.
  The return report says how long the run waited. The run still stops
  at its number of modules (§7.2).
- **The model is never changed** (I27).

## 14. Never, whatever the settings say

Kept from the old skill, made general:

- Change the helpers' model.
- Land a change whose required checks did not run, or count a check
  that never started as a pass.
- Skip, weaken or delete a test or a check to get green.
- Raise a limit, a ceiling or the run's budget; add anything that makes
  the product use more while nothing is happening; or turn the run on
  again after a stop. Each of these needs the owner.
- Take an action that cannot be undone:
  - spend money;
  - make or use an outside account;
  - send anything to an outside service;
  - write a secret;
  - rewrite history or force-push;
  - delete what the owner made.
- Take an answer that only another person can give.
- Read less than the project's rules ask, to save usage.
- Start a helper from a scheduled task or from a helper, or run two
  helpers at once.

## 15. Talking to the owner

- **Every question is a tap question** (I28). Use the AskUserQuestion
  tool, at most four questions to a call, 2–4 answers each, the
  recommended answer first and marked as such. Each question stands on
  its own: the owner may see only the question dialog.
- **Where the tool is not available** (a scheduled conversation, a
  helper), a question is never asked there. It goes into the module
  doc's section 15 and the run log, and the keeper asks it the next
  time the owner is in the conversation.
- **Plain words.** Each project says how technical the owner is
  (`docs/NISSE.md`). antikron's way of writing for an owner who does
  not code is the default.
- **Short replies:** what was done, what to try, what comes next.

## 16. The nisse's own repository, and how it is tested

### 16.1 The layout

```
README.md                    what the nisse is, how to install it
CLAUDE.md                    how a conversation works on this repository
docs/
  IDEAS.md                   the owner's ideas (I1…)
  RESEARCH.md                what others do (R1…, B1…)
  PLAN.md                    this file; later the index of phases
  INDEX.md                   the module index (from Phase 1)
  modules/<module>.md        one owned doc per module (from Phase 1)
skills/
  nisse-start/SKILL.md       + references/ (rubric, conversion guide)
  nisse/SKILL.md             the keeper + references/ (return report, settings questions)
  nisse-helper/SKILL.md      + references/ (piece kinds)
  nisse-analyst/SKILL.md     + references/ (measures, report format)
shared/
  templates/                 the project doc set (§5.1), the module doc (§5.2), NISSE.md
  scripts/                   docs_check.py, measure.py, wait_checks.sh, run_log.sh
tools/
  package.sh                 copies shared/ into each skill and zips each for upload
evals/
  fixtures/                  small sample projects: idea, rough plan, messy, excellent
  cases/                     a prompt and what a good result is, per case
.github/workflows/check.yml  lints the skills, tests the scripts, checks the docs
```

The nisse repository uses its own document model (§5). Its modules are
listed in §18. Each skill stays under 500 lines, with references one
level deep (R2h).

### 16.2 How it is tested

1. **The scripts:** unit tests on their own fixtures (`docs_check.py`
   above all), in CI.
2. **The skills' wording:** evals with the skill-creator skill. Each
   case is a prompt plus a check of the result, run with and without
   the skill.
3. **Dry runs on fixtures.** A small project of each kind (§3) goes
   through start, then a run of two or three pieces. Measured against
   §2.
4. **A real trial,** on one module of a real project, compared with
   the old skill's figures on antikron.
5. **Removal tests** (B15). Every few months, and after each new model,
   one part at a time is switched off on a fixture to see whether it
   still pays for itself.

### 16.3 Installing

The skills are packaged by `tools/package.sh` and uploaded to the
owner's account, the way the current `nisse` skill was. The old `nisse`
skill stays until the new family has passed its real trial. Then it is
replaced.

## 17. The owner's decisions

Asked as tap questions on 7 December 2026.

| # | Question | Decision |
|---|---|---|
| 1 | GitHub plan | Not known. The start nisse tries to turn on auto-merge and a ruleset, and the keeper gates merges itself if GitHub refuses (§12) |
| 2 | Where the run log lives | An issue in the project's own repository, one per run (§7.6, I38) |
| 3 | Designing ahead | Every design up front, with the option to revisit at the start of a run. An existing up-front design is analysed and then adjusted or converted. Just in time is a mode for stubs and for redesigns (§6.1, §6.2, §7.2, I33, I34) |
| 4 | A fresh reviewer | On every piece (§11.4, I35) |
| 5 | Names | Plain skill names. Each project's conversations are `<folklore name>-<role>` (§4, I32) |
| 6 | Antikron | The start nisse identifies the issues and asks the owner before any change, giving its reasons. Not the owner's brother (§6.4, I37) |
| 7 | Human review of plans | Covered by 3: the owner is present for every design at the start |
| 8 | The run's budget | A number of modules (§7.2, I36) |

## 18. The build order

Each phase ends when its acceptance is met. The modules named here
become the nisse repository's own module docs in Phase 1.

| Phase | Modules | Ends when |
|---|---|---|
| 0. Decisions | — | done, 7 December 2026 (§17) |
| 1. Foundations | `repo` (the layout, CLAUDE.md, CI) · `templates` (the project doc set, the module doc, NISSE.md) · `docs-check` (the gate, with tests) · `measure` (sizes and token estimates for reading lists) | the docs gate passes on the nisse repository itself and on a fixture, with tests green in CI |
| 2. The helper | `helper` (skill) · `wait-scripts` | a helper, started by hand with a brief, builds one round on a fixture: reads once, tests first, finish command, module doc written once, pull request. Usage recorded |
| 3. The keeper | `keeper` (skill) · `run-log` · `estimates` · `return-report` | a keeper runs three pieces on a fixture across one simulated usage wait, merges each on green, defers a piece forced red, and writes the return report with tap questions |
| 4. The start nisse | `start-new` · `start-convert` · `rubric` | start turns the idea fixture and the rough-plan fixture into structures that pass the rubric (§6.6). The fresh-conversation test passes. Convert passes on the messy fixture and on a copy of antikron, without touching the real repository |
| 5. The analyst | `analyst` (skill) · `daily-report` | an overrun forced on a fixture triggers a diagnosis with figures, and a brief fix appears in the next helper's brief. The daily report posts to the run's issue |
| 6. Evals and trials | `evals` | the evals pass with the skills and fail without them where they should. A real trial on one module beats the old figures in usage per landed module, with first-pass green at least as high |
| 7. Roll-out | `package` | the skills are uploaded. The old skill is retired. The start nisse's check-up has run on antikron and the owner has decided each issue (§6.4) |

Phases 2 and 3 come before 4 on purpose. The run machinery can be
tried on the fixtures' hand-made structure, and the start nisse then
has a proven target to build towards.

**The first thing to check in Phase 2:** that a helper started with
`create_session` can load a skill synced to the owner's account by
name. The old skill's `awk` workaround suggests it may once have
failed to. If it cannot, the helper skill is read from the repository
or from disk instead, and that design is changed before anything else.

## 19. Risks

| Risk | What reduces it |
|---|---|
| The nisse becomes the over-engineered system the owner's notes warned about | each part answers a measured problem (§2), removal tests (§16.2), skills under 500 lines |
| The platform's tools change (`create_session`, triggers, limits) | the scripts keep the tool calls in one place. The Phase 2 spike. Each skill names its tools in one table |
| Helpers cannot load synced skills | the Phase 2 spike first |
| A private repository on GitHub Free has no auto-merge | the keeper gates merges itself (§12). Same safety, one wake more per pull request |
| The analyst's fixes make helpers inconsistent | fixes are limited to unstick, brief and shape. Each is logged with its figure. Process changes go only through the owner (§9.3) |
| Taken answers pile up unreviewed | the return report asks them as tap questions. A setting can hold every question instead |
| A convert run damages a good structure (kind D) | adopt, do not replace. Every change is a proposal. Nothing is deleted, only moved, with a map |
| Estimates are poor at first | defaults until five pieces of a class, then the project's medians. The analyst's trigger is ×1.5, not a tight margin |

## 20. Words

| Word | Means |
|---|---|
| Run | one assignment of the nisse to a project: from "assign a nisse" until it stops. Replaces "night" (I1) |
| Piece | one unit of work a helper does and lands as one pull request: a design, a build round, a fix, a conversion |
| Round | a build piece: one row of a module's build plan |
| Module | any part of a project with a doc of its own |
| Keeper | the conversation that runs a run. Thin; holds the run, not the project |
| Helper | a fresh conversation that does one assignment of pieces |
| Analyst | the skill that diagnoses overruns and writes the daily report |
| Start nisse | the skill that sets up or converts a project's structure, with the owner |
| Brief | the keeper's first message to a helper: the piece, its acceptance, its reading list, its estimate |
| Run log | the run's append-only record, outside the repository |
| Return report | what the owner reads when they come back |
| Size class | S, M or L: a piece's expected size, the basis of its estimate |
| Held | a piece waiting on an answer only the owner can give |
| Deferred | a piece set aside after its retry budget, with a diagnosis |
