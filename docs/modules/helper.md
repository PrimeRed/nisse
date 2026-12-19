---
module: helper
state: building
approved: 2026-12-07
kind: kit
phase: 2
order: 1
depends: [toolkit]
files: [kit/.claude/**, kit/tools/nisse/hooks/**, tests/test_hooks.py]
sources: []
connectors: []
done_check: python3 -m unittest tests.test_hooks
review: false
slices:
  - {id: 1, kind: build, title: "the helper skill and the reviewer", size: S, state: landed}
  - {id: 2, kind: build, title: "the hooks, with tests", size: S, state: landed}
  - {id: 3, kind: build, title: "screenshots through the project's command", size: S, state: todo, phase: 5}
  - {id: 4, kind: build, title: "a question only the owner can answer is looked for first, and parked before building", size: S, state: landed, phase: 4}
---

# helper: what runs inside a helper

## 1. Purpose

A helper is a fresh conversation that lands one slice as one pull
request. This module is everything the project's repository gives it:
a short skill, a reviewer, and the hooks.

Not its purpose: choosing its work, merging, watching CI, or talking
to the owner. A helper cannot ask the owner anything.

## 2. Behaviour

### What a helper starts with

- The keeper starts it with one repository, the run's model and
  effort, and a first message that `nisse next` wrote, passed on
  word for word. Only a session's first message counts as the
  owner's word (F18), so it carries everything a helper needs leave
  for:
  - its name and its slice;
  - the goal: build the slice on its branch and push it to its
    pull request, which the keeper has already opened (D34);
  - "`tools/nisse/nisse begin <slice>` gives the details";
  - leave given in advance: when the keeper later says the pull
    request's checks failed, fix the cause and run `nisse finish`
    again, with no further go-ahead;
  - any connected account the module's design names (below).
- `nisse begin` puts it on the branch `nisse/<module>-<slice id>`,
  which exists already with its pull request, confirms the hooks
  are live, and prints the brief.
- The repository's `CLAUDE.md` is loaded for it. The kit's skill,
  reviewer and hooks load from the clone (F1).
- A session-start hook prints `nisse status` and runs the project's
  setup, so every conversation in the repository begins with the
  state in view and a working checkout. It is safe to run again on a
  resume.

### What the skill says

It is short, under about 120 lines, and written as a goal with
boundaries, not as a procedure (principle 6):

- **The goal:** land this slice. Done means the acceptance lines it
  covers are met, the done-check passes, the module doc is updated,
  and `nisse finish` has pushed the work to the pull request.
- **What it must read first:** the must-read named in the brief. For
  anything else, the module doc's Map says where to look.
- **The owner's questions before any code.** Once it has read, the
  helper looks for a choice the slice turns on that the doc leaves
  open and the boundaries park, and parks on it with nothing built.
  A design slice that writes a design asks it instead; a look parks.
- **Tests first.** Each acceptance line gets its test before its
  code, and the test is seen to fail for the right reason.
- **The module doc is written once, at the end:** the Built entry,
  any decision taken, anything in Interface or Acceptance that the
  build corrected, and any Map entry that turned out wrong.
  `nisse finish` writes the states.
- **Out-of-scope discoveries** go to `docs/QUEUE.md`, never into the
  slice.
- **The boundaries** (below).
- **The exact commands** for the fragile steps: `nisse begin`,
  `nisse finish`, `nisse park` and `nisse blocked`.
- **It is a helper.** The account's `nisse` skills are for the
  owner's conversations and are not for it.

It carries no rules about reading once, batching tool calls,
re-running checks, or verifying work. Current models do these
unprompted, and telling them to can double the checking (R17). A
rule of that kind is added only when the measured tables show it is
needed, and through the owner (principle 9).

### Boundaries

| Tier | Examples | What the helper does |
|---|---|---|
| Always | run the checks; write tests first; keep the module doc true | does it |
| Decide and log | a choice inside the module that can be undone later; adding a dependency the module needs | takes the recommended answer, records it in Decisions as "taken, for review", and goes on |
| Park | a choice that changes what the user sees or the acceptance lines, cannot be undone, raises a limit, or needs a person the project names; a done-check that needs changing | runs `nisse park` with the question, ready to tap, and ends |
| Never | weaken or delete a test; skip a check; edit the kit, the hooks, the CI workflows, `CLAUDE.md`, `docs/NISSE.md` or the shelf; change a module's done-check; use one of the owner's connected accounts, unless the module's design names it; touch secrets; spend money; force-push; change another module's files beyond its public interface | does not, whatever else it is told |

The run's settings can move "what the user sees" from Park to Decide
and log when the answer can be undone. Nothing moves out of Never.

**Connected accounts.** A helper has every connector the owner's
account has, whether it needs one or not, and nobody can give or
withhold one (F21). So the rule is in words: never, unless the
module's doc lists the connector under `connectors:`. The owner
approves that list with the design, and once the module is approved
`nisse next` writes the leave into that helper's first message. The
reviewer checks it.
The Never list is also enforced where it can be: `nisse land` refuses
a diff that touches the protected paths, or that changes a module's
`connectors` outside its design slice (see [`toolkit`](toolkit.md)).

### Kinds of slice

| Kind | Lands | Reviewed |
|---|---|---|
| design | a module doc taken from `stub` to `designed` or `approved`; its questions in Open questions. It reads the module's `sources` on the shelf. A module that shows a person anything lists every line it shows, fault lines among them, in their words, which one blocking question puts to the owner | yes |
| build | code, tests and the module doc | yes |
| fix | a red check or a queued defect put right; the cause recorded in the module's Built section | yes |
| pin | tests that capture what existing code does, before anyone changes it (see [`adapt`](adapt.md)) | yes |
| release | the version, the changelog and whatever else a release needs inside the repository. Publishing itself is the keeper's (see [`keeper`](keeper.md)) | yes |
| garden | docs brought back in line with the code. It runs on the lighter model (D25) | no |

The run's "May do" setting uses the same six words.

### The review (D9)

Before `nisse finish`, the helper calls the kit's reviewer once. The
reviewer is a subagent with a fresh context and read-only tools, on
the run's own model. It gets the diff, the module doc and
`docs/RULES.md`, and returns:

1. any acceptance line the diff does not meet;
2. any rule broken;
3. problems of correctness;
4. a break of the five principles that the diff adds (D49).

Each is ranked by severity. Style is left to the linters.

The helper fixes what is real, and may call the reviewer once more
after fixes. A hook records that the reviewer ran, and on which diff,
and `nisse finish` requires that record and puts the review in the
pull request. A record counts while its diff had every file the work
now changes: fixes to those files need no other review. A file added
after the last review needs one more, which `finish` asks for.

The review is a quality aid, not a gate. A helper set on cheating
could get round it. The gates are the ones a helper cannot reach: CI
on the exact commit, the done-check inside CI, and the protected
paths. What the review adds is one check of the finished work against
written criteria, by a reader that shares none of the builder's
context (R17, R21).

### Showing the work (D20)

For a module with anything to look at, `nisse finish` runs the
project's screenshot command from `docs/NISSE.md` when the module's
last slice lands. The command is written once, at setup. Given a
module's name as its last word, it saves that module's screens as
PNG files in `docs/shots/<module>/`, replacing the last set, and
passes with nothing saved while the module has no screen. The helper
does not improvise screenshots itself: done by hand, they would cost
several steps at the point where a helper holds the most context.
The module doc's Built entry links the pictures. A module with
nothing to see skips this.

### After the push

The helper ends its turn. It tells nobody: a helper's message to
another session stops at a permission prompt, and the helper would
sit there stuck (S11). The keeper is woken by CI's result on the
push (D34). The helper does not wait on CI or on the merge. It is
woken again for one reason
only: its own pull request went red or conflicts with `main`. Then
it fixes the cause and runs `nisse finish` again.

It is never given a second slice. The next slice gets a fresh
helper, whatever the first one still holds in view.

### When it is flagged

If `nisse finish` finds the slice over a ceiling (see
[`toolkit`](toolkit.md)), it asks for five lines before the pull
request opens: what cost most, and which missing fact would have
prevented it. If that fact belongs in the module's Map, the helper
corrects the Map in the same pull request. If it belongs elsewhere,
it adds a line to `docs/QUEUE.md`. Nothing is passed to the next
helper by any other road.

### When it cannot finish

- **The same step fails three times:** `nisse finish` says to stop.
  The helper pushes its branch, runs `nisse blocked` with the
  diagnosis, and ends. The slice is deferred.
- **The task or the environment is broken** (CI will not start, a
  command in `CLAUDE.md` does not exist, the brief contradicts the
  doc): `nisse blocked`, then end. This is a result, not a failure.

### The Stop hook

A Stop hook blocks the helper from ending its turn unless one of
these is true: `nisse finish` has pushed and nothing is unpushed
since; the slice is parked; `nisse blocked` has been called; a
subcommand found nothing here for the helper to do, as for a slice
that has landed already. It
gives up after the platform's limit of eight blocks in a row (F2).
On every stop it also runs `nisse measure`, so a helper that ends
badly still leaves its figures.

The platform has a Stop hook of its own, which presses a session
to commit and push whatever it finds in the checkout (F19). So the
kit's hooks and scripts leave no file there, and what they keep
elsewhere is keyed by the session's id, because a new session can
inherit an older container's files (F20).

It acts only on a branch named `nisse/…`. The owner's own
conversations in the repository work on other branches and are
untouched. A helper that never ran `nisse begin` is not guarded by
the hook, and does not need to be: the keeper sees an idle helper
with no pull request, and `nisse next` answers `recover`.

## 3. Interface

In the project's repository:

- `.claude/skills/nisse-helper/SKILL.md`. A helper opens it by its
  description, which calls a helper what its first message calls it.
- `.claude/agents/nisse-reviewer.md`. The helper gives it the slice,
  the path of a file that holds the slice's diff against main, the
  run's setting for choices, and the connected accounts the slice
  may use. Its answer opens with
  the line `Findings: <n>`. Each finding is numbered and says its
  rating (high, medium or low), whether it is about an acceptance
  line, a rule, design or correctness, and its file and line. An answer
  that opens `No review:` reviewed nothing, and says why.
- `.claude/settings.json`: the SessionStart, Stop and SubagentStop
  hooks, and the list of commands a helper may run without being
  asked: the kit's own, git, and GitHub's REST API (F1, S7)
- `tools/nisse/hooks/`: the hook scripts. What they keep lies in the
  session's folder outside the checkout, beside `finish`'s count of
  failures (F19, F20)

## 4. Acceptance

1. WHEN a helper on a `nisse/…` branch tries to end its turn with
   unpushed work, or with no finished push, park or blocked report,
   the Stop hook SHALL block it.
2. WHEN the branch is not a `nisse/…` branch, the Stop hook SHALL do
   nothing.
3. WHEN the session-start hook runs twice, it SHALL leave the
   checkout as one run would.
4. WHEN the review record is missing or is for an older diff, and
   the slice's kind is reviewed, `nisse finish` SHALL refuse.
5. WHEN a slice is flagged, the pull request SHALL carry the
   helper's five lines.
6. On the fixture, a helper given only its first message SHALL
   land a slice whose pull request is green on its first CI run.
7. WHEN a slice turns on a choice only the owner can make that its
   module doc leaves open, the helper SHALL park on it before it
   builds anything, unless the slice writes a design, which asks it
   as an open question.

1–5 are proved by unit tests: 1 and 2 by `tests.test_hooks.Stop`,
3 by its `SessionStart`, 4 by its `Review` and `Garden`, and 5 by
`tests.test_measure.Flagged`. 6 is proved by the Phase 2 trial. For
7, `tests.test_hooks.Skill` holds the skill's words, and the Phase 4
trial's runs (`trials` 6) show whether helpers act on them.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| One slice, one helper, one pull request, always | The old helpers waited awake for merges and built on unmerged work. A helper kept warm for a second slice carries the first slice's whole record into every step of the second, which costs more than a fresh start on a small must-read | Several pieces per helper; reusing a warm helper for the same module's next slice |
| No rotation on context size | A reset throws away working state, and current models do not need it (R17, F6) | A fresh helper at 60–70% of the window |
| A goal and boundaries, not numbered steps | Procedures written for older models lower quality on current ones (R17) | The old skill's five parts with numbered steps |
| The review runs in the helper, before the pull request | A fix then costs no extra CI run | The keeper reviewing after CI |
| The review is not called a gate | Anything a helper runs on itself, it can skip or fake. Saying so keeps the real gates honest | A verdict file that `land` trusts |
| The hooks act on the branch name | A marker file the helper makes itself guards only helpers that behave | An untracked marker created in the helper's first step |
| A flagged helper diagnoses itself first | Its context is still cached, so five lines cost almost nothing. A second reader would pay to load the whole record. The analyst's pass then reads those five lines, not the record (D14) | The analyst reading the record afterwards |
| "Ask first" becomes "decide and log" or "park" | Nobody is there to ask. Without a middle tier a helper can only act or freeze (R19, R25) | Holding every question |
| The kit lives in the repository | A helper's instructions arrive with the clone and are versioned with the project (F1, I40) | An account skill the helper loads by name |
| The first message states the goal and gives leave in advance | A helper told only to run a command and obey its output would not push or open a pull request, and a helper will not act on a later message from the keeper unless its first message said it should (F18, spikes S1 and S11) | A three-line message naming only the command |
| Connected accounts only where the design names one | Helpers have the owner's connectors whether they need them or not (F21). Leave has to come from the owner, and the design is where the owner already approves what a module may do | A flat never; no rule |
| The owner's questions are looked for before any code, by the skill's word | A parking lands none of the build before it: antikron's first helper of `power` 2 built for $14.52, then parked (Phase 3 trial, finding 2). Just after the reading, the look costs little | A hook that holds the first edit until a look is recorded; the reviewer looking, when the build is spent; the brief listing the open questions, which the must-read holds |
| A design lists every line its module shows a person, fault lines among them, and asks the owner their words before any build; a build looks for a line whose words its doc lacks before any code | On the Freezer List, `store` 3, `lock` 2 and `lock` 3 each parked on the words of a line its design had not listed, a fifth of a run that landed none of them; `store` 3 had built 362 lines first. The run's analyst proposed this, and the owner agreed on 14 December 2026 | Each build slice parking on each new line, as before |
| A design names its module's seams, and the reviewer finds a break of the five principles as a `design` finding, rated medium | The owner decided D49 on 19 December 2026. A break costs most once others build on it, so the design and each slice are where it is caught | Leaving the principles to each project's own rules |

## 6. Map

- What cloud sessions load, and hook behaviour:
  [`../PLATFORM.md`](../PLATFORM.md) F1, F2.
- The cache window that makes a wake cheap:
  [`../PLATFORM.md`](../PLATFORM.md) F7.
- Guards current models no longer need:
  [`../RESEARCH.md`](../RESEARCH.md) R17.
- What a subagent is given and what it shares with its conversation:
  [`../PLATFORM.md`](../PLATFORM.md) F3.
- The shape the three files are held to, and what the hooks do:
  [`test_hooks.py`](../../tests/test_hooks.py).
- The review's record, and what `finish` asks of it:
  [`review.py`](../../kit/tools/nisse/review.py), in the toolkit's
  files.

## 7. Open questions

None.

## 8. Built

- **Slice 1, 9 December 2026.** The skill, the reviewer, and the
  list of commands a helper runs unasked, under `kit/.claude/`. The
  build settled:
  - The list is built here, in `.claude/settings.json`: the first
    landing comes before the hooks and needs it (S7). It holds three
    rules: the kit's command, git and `gh api`. Slice 2 adds the
    hooks to the same file.
  - A reviewer with read-only tools cannot ask git for the diff. So
    the helper has git write it, new files included, to a file in
    git's own folder, and names the file in the call. There git
    never counts it as work (F19), reading it needs no leave, and
    the list of commands covers writing it. The skill gives the
    command.
  - The reviewer's answer has the fixed form under Interface, for
    slice 2's hook and for `finish` to read. Its `high` is the
    rating that D24's mark asks about.
  - Beyond the list under "What the skill says", the skill carries
    from the rest of this design what each kind lands, the
    `affects:` line and the shelf as reference. It adds two things
    of its own. A helper merges nothing and opens no pull request,
    as Purpose has it. And `finish` commits everything in the
    checkout that git does not ignore, so scratch files stay
    outside it.
  - The skill does not say what follows a stop. The command that
    stops says it (principle 7), as `finish` does at three
    failures. Nor does it speak of the flag's five lines: `finish`
    asks for them.
  - `tests/test_hooks.py`, the done-check, holds the shape of the
    three files, in 26 tests: what Claude Code reads of each, the
    four commands, the words the description shares with the first
    message, the form of a finding, and the diff's command, run on
    a sample. The hooks' tests join them in slice 2.
  - The first landing (`trials` 3) showed that a helper opens the
    skill unasked: all four did, as their first step, and none
    opened the keeper's. S1's fallback is not needed. What that run
    asks of slice 2 is in
    [`trials/first-landing.md`](../../trials/first-landing.md).
  - A session in the nisse's own repository loads this skill once
    it works on a file under `kit/` (F1). Its description keeps it
    to helpers.
  - Left for `toolkit` 5: `park` and `blocked`, which the skill
    names and the kit does not have yet. And the brief does not say
    whether the run decides choices about what the user sees, so
    until it does a helper parks every one.
  - Left for `adapt`: a project that has a `.claude/settings.json`
    of its own.

  Sized S: about 210 lines of prose and settings, 250 of tests.
- **Slice 2, 9 December 2026.** The three hooks, the review's
  record, step 2 of `begin` and step 5 of `finish`. `SCHEMA.md`
  holds what the two now give. The build settled:
  - Each hook is a script of the kit, run with `python3 -B` from the
    project's folder. It loads the kit's own code, as the command
    does, and a fault of its own never holds a turn. Their time
    limits are 600, 120 and 60 seconds. Within them the setup has
    540, the state 45, and the Stop hook's figures 60, taken after
    its decision: a slow GitHub costs neither.
  - `begin`, `finish`, `park` and `blocked` leave the Stop hook one
    word in the session's folder: `finished` with the commit pushed,
    `parked`, `blocked`, or `nothing` where a subcommand found
    nothing for the helper to do. The hook lets a turn end on any of
    these but `finished`, and on that one while the checkout is at
    that commit with nothing uncommitted. `finish` and `park` leave
    theirs only once the log has its entry, which is what the keeper
    reads. The count of blocks starts again with each turn.
  - The hooks take the slice from main's docs as well as the
    branch's, so a module doc the helper broke lifts no guard.
  - The session-start hook runs the setup once a session: a resume
    prints the state again but does not repeat a setup that passed.
  - The SubagentStop hook keeps only the kit's reviewer's answers:
    the diff's checksum and files, as git reads them, and the
    findings. Only an answer with a line `Findings: <n>` reviewed
    anything: an empty one, from a reviewer that failed, did not.
    `finish` reads the files the work changes before it writes the
    docs. A renamed file counts under its new name.
  - `begin` asks that the settings name each hook with its script
    there, that the session-start hook ran, and that the quick check
    starts: it runs it for at most a minute, and an exit of 126 or
    127 means it cannot. Each is an environment only the owner can
    put right, so the fix is `nisse blocked`.
  - From the first landing: the reviewer is told the run's setting
    for choices and gives the checkout's line numbers; the skill
    says which front matter a slice may change, and that the
    commands run alone, with no pipe to hide how they ended.
  - The hooks have run only in tests, given what Claude Code gives
    them. The sessions that built them had two repositories, which
    load none (F1), so the Phase 2 trial (`trials` 4) is their first
    real run.
  - `tests/test_hooks.py` holds 66 tests. The toolkit's tests start
    each helper's hooks and review its work before `finish`.

  Sized S: about 650 lines of code, 160 of prose and settings, 600
  of tests.
- **Slice 4, 12 December 2026.** The Phase 3 trial's finding 2: the
  skill's "What to read" becomes "Before you build", which has the
  helper look for the owner's questions before any code. The build
  settled:
  - Which choices park stays the boundaries' and the brief's
    `Choices` line's. Open questions are not named: one still open in
    a module a build can start on was marked not to block it. A look
    parks, as its brief says.
  - The skill keeps to its 120 lines: the lines came out of wording
    elsewhere, and no rule was dropped.
  - Antikron's kit has the skill as it was until it is upgraded.

  Sized S: about 20 lines of prose, 15 of tests.
