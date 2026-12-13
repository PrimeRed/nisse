---
module: trials
state: building
approved: 2026-12-07
kind: test
phase: 0
order: 1
depends: []
files: [fixtures/**, trials/**, tests/test_fixture.py]
sources: []
connectors: []
done_check: trial:spikes
review: false
slices:
  - {id: 1, kind: build, title: "the seventeen spikes", size: M, state: todo}
  - {id: 2, kind: build, title: "the structured fixture in fixtures/, and recorded API responses", size: S, state: landed, phase: 1}
  - {id: 3, kind: build, title: "the structured fixture on nisse-test, and the first unattended landing", size: S, state: landed, phase: 2}
  - {id: 4, kind: build, title: "the Phase 2 trial, and the first install on the owner's account", size: M, state: landed, phase: 2}
  - {id: 5, kind: build, title: "antikron adopted: the Phase 3 trial", size: S, state: landed, phase: 3}
  - {id: 6, kind: build, title: "the idea and rough-plan fixtures; the Phase 4 trial", size: M, state: todo, phase: 4}
  - {id: 7, kind: build, title: "the messy fixture; the Phase 5 trial", size: S, state: todo, phase: 5}
  - {id: 8, kind: build, title: "the packaging test and the three real runs", size: M, state: todo, phase: 6}
  - {id: 9, kind: build, title: "removal tests, after roll-out", size: S, state: todo, phase: 6}
  - {id: 10, kind: build, title: "the enterprise trial, once, judged by a coder", size: M, state: todo, phase: 7}
---

# trials: how the nisse is proved

## 1. Purpose

Show, with figures, that each part of the nisse works and pays for
itself, before it is trusted with a real project and again each time
a model changes.

Not its purpose: testing the projects the nisse builds. Those have
their own checks.

## 2. Behaviour

### The spikes (Phase 0)

Each is a small, real try on the throwaway repository
`PrimeRed/nisse-test`, which the owner created empty (F15). Nothing
in it needs keeping. The files pushed to it, and a short note per
spike, are kept in `trials/spikes/` here.

**Setting up.** The session attaches `nisse-test` to itself with
push access (F17); the owner may be asked to approve. Sessions
started for a spike run on the lighter model, unless the spike is
about the model. The first step of S2 is to push a CI workflow to
`nisse-test` that can be made to pass or fail on demand. Pushing a
file under `.github/workflows/` may need a GitHub permission a
session lacks. If it is refused, that is recorded as a no, and the
owner adds the file in a browser, from the steps the session gives.
The same goes for the `nisse-run` label if it cannot be made through
the API.

**The owner's old skill** was removed from the account on 8
December 2026, before Phase 0. A copy is kept for reference in
[`../sources/old-nisse-skill.md`](../sources/old-nisse-skill.md).
Until packaging, the new parts are tried from the test repository's
own `.claude/skills/`.

**Recording.** Each result goes into the spike table at the end of
[`../PLATFORM.md`](../PLATFORM.md): yes or no, the date, and what it
changed. Two spikes also leave what Phase 1 tests against, in
`fixtures/`: S2 the API's real answers, and S9 one helper's record
with nothing private in it.

**When a spike says no.** The fallback in the last column is
approved in advance: the session applies it to the design docs and
says so in its report. A no with no fallback written (S7), or one
whose fallback would change what the owner sees or does, is put to
the owner as a tap question first.

**What cannot be finished in an afternoon.** S4 needs a helper left
idle for over an hour, S8 needs a real usage limit, and the full S13
needs `nisse next`, which Phase 1 builds. So Phase 0 ends when the
other thirteen have an answer and S13 has been tried in its small
form.
S4 is answered in Phase 2, S8 at the first real limit, and the full
S13 in the Phase 2 comparison. Phase 1 can start meanwhile, because
it involves no model. S17 was added after Phase 1's last slice. It
could not be run, and two guards take its place (D38).

| # | Question | The design leans on it for | If no |
|---|---|---|---|
| S1 | Does a helper started by `create_session` load the repository's `.claude` skill, reviewer and hooks? Does it act on a brief printed by a command it was told to run? | the kit; `nisse begin` | `nisse begin` prints the skill's text with the brief; the reviewer's instructions go in the call |
| S2 | Can a session push a CI workflow file? Do the REST calls work through the cloud proxy: open a pull request, read check runs, merge with a commit guard, rerun failed jobs, update a branch, create, label and comment on an issue? (Deleting a branch is already known to fail, F16.) | `finish`, `land`, the run issue | the failing call is replaced or its feature dropped, call by call |
| S3 | Does a CI result reach an idle keeper as an event, and how fast? | the wake | the check-in is the only wake; shorten it while CI is running |
| S4 | What does waking an idle helper cost inside the hour, and after it? | sending a red check back | past the hour, a fresh helper takes the fix |
| S5 | Does a Stop hook block a helper in a cloud session, and does the session-start hook's output reach it? Can that hook run a setup that takes minutes? | the hooks | the keeper's `recover` is the only guard; `begin` prints the status and runs the setup |
| S6 | Do a helper's session figures include its reviewer subagent? | cost per module | the table from `nisse measure` supplies the reviewer's share |
| S7 | Can a helper push and call the API with no permission prompt? Tried with the kit's list of allowed commands in `.claude/settings.json` and a session started in a mode that does not ask, before a no is recorded (F1, F13) | unattended running | none. Unattended running is not possible; stop and tell the owner |
| S8 | What does a helper cut off by a usage limit look like from outside, and does "continue" resume it? Does a wake the keeper scheduled still arrive when it falls inside a limit? | waiting out a limit | `recover` on the pushed branch at the reset; the wake is set a few minutes after the reset |
| S9 | Can a script or hook inside a helper read that helper's own conversation record? | `nisse measure` | measure only what is visible from outside: cost, tokens, minutes, CI attempts |
| S10 | Does a SubagentStop hook fire for the reviewer, and say which subagent it was? | the review record | the helper writes the record itself; the review stays an aid, not a gate, as designed |
| S11 | Can a keeper read a helper's state (working, idle, stuck on a prompt, failed), message it when idle, and end it? Can a helper message the keeper? | `next --helper`, `recover` | liveness is judged by the last push and the check-in |
| S12 | Is a pull-request event delivered to a keeper that did not open the pull request? | the wake | as S3 |
| S13 | Can a scheduled task stand in for the keeper? In Phase 0, the small form: a one-time scheduled task starts a fresh session that pushes a commit and opens a pull request with no prompt, then switches its own task off. In Phase 2, the full form: each firing runs `nisse next`, lands the last green pull request, and builds one slice itself | whether a keeper conversation is needed at all | the keeper stays, as designed |
| S14 | Can a keeper started by `create_session` on the lighter model do a keeper's whole job: start a helper, receive a pull request's events, schedule its own wake, ask the owner a tap question, and use the owner's connectors? | the lighter keeper (D25, D31) | the conversation the owner assigns the run in is the keeper, on the model it was opened with |
| S15 | How does a skill reach the owner's account, can the owner do it from a phone, and can a session update it? | the first install at the end of Phase 2; every later phase (D31) | until the owner is at a computer, the owner's conversation is opened with the nisse repository beside the project and reads the skill from there |
| S16 | Can a session send a notification to the owner's phone? | the one notification at a run's close (D29) | no notification; the return report waits for the owner, as first designed |
| S17 | Is a helper stopped when it sets out to land its own work, by `nisse land` or by GitHub's merge call, as a push its first message did not ask for is stopped (F18)? Tried with a first message as `nisse next` writes it, in the mode a run uses. Also: can a second pull request of the helper's own put the gate's two step names on its commit? | the gate: only the keeper lands, and only what the gate passed | none written. The owner was asked on 9 December 2026, when the spike could not be run: two guards take its place before antikron (D38) |

One thing cannot be spiked: how cached reads count toward the
subscription's limits is not documented and cannot be read from
inside (F10). The design does not depend on the answer. The first
real runs will show how many slices fit in a limit window.

### The fixtures

- **structured:** Tally, a tiny command-line counter already in the
  nisse's format. It has five modules over two phases: one built,
  two approved and two stubs, and each phase closes with its
  walkthrough. It lives in the throwaway repository, with the kit,
  because the keeper and helper trials need real pull requests and
  real CI. The copy in
  [`fixtures/structured/`](../../fixtures/structured/) is its
  starting state, for the unit tests. It holds the project's own files only: a test
  installs the kit over a copy of it, and `nisse index` writes its
  `docs/INDEX.md`. It has no security scans: those come with the
  extras (D26).
- **idea:** three sentences describing a small tool, a list of what
  is in a freezer that says each week what has been there longest,
  in [`fixtures/idea/idea.md`](../../fixtures/idea/idea.md). They
  are typed as the owner's first message, and name no kind and no
  stack.
- **rough plan:** one long document mixing goals, design and to-dos,
  longer than the format can hold: the plan of a tool-lending
  library run by volunteers, 33 KB in 28 parts, in
  [`fixtures/rough-plan/plan.md`](../../fixtures/rough-plan/plan.md).
  It is over the size start has a subagent read, uses one heading
  twice, names a stack for one kind and other kinds in passing, and
  holds the owner's own `TODO` words bare. It goes into its
  repository as the owner's material before start begins.
- Start runs on each in a new, empty repository that the owner
  creates: one with code or the kit, as `nisse-test` has, is
  adapt's.
- **messy:** working code with no tests, stale docs and unclear
  commands.

### The trials

| Phase | Trial | Passes when |
|---|---|---|
| 1 | unit tests of the toolkit, on the structured fixture and recorded API responses; then a walkthrough: `next`, `begin`, `finish` and `land` run in sequence on the fixture, as a run would | all green in this repository's CI, with no model involved |
| 2 | first, one slice on the structured fixture, as soon as the helper's skill and the keeper's wake exist (D30); then a run on it, with the keeper on the lighter model | first: the one slice lands with no owner input after "Go". Then: three slices land unattended; one forced red is sent back and fixed; one helper ended from outside is recovered; two slices forced over a ceiling bring the analyst's pass, which names the cause; a second conversation takes over as keeper; every slice has its figures table. If S13 was a yes, the same three slices are run again with a scheduled task in place of the keeper, and the cost and the failures of the two are set side by side for the owner |
| 3 | antikron adopted, then one module built by a run, once the owner has uploaded the skills again as this repository has them | adopt changes only what it says; the module lands; its cost per module is set beside the old nisse's rounds for a module of like size |
| 4 | start, on the idea and rough-plan fixtures; then a first real small project | the rubric passes; the rough plan is on the shelf whole; the fresh-conversation test passes |
| 5 | shelve and align on a copy of antikron; convert on the messy fixture | antikron's issues are listed and nothing is changed; a verified map and pin tests exist before any change |
| 6 | packaging: the parts installed as one skill, then as three, each given the same twenty owner phrases and the same five helper conversations | the owner is shown, for each: how often the right part answered, whether anything triggered inside a helper, and the tokens loaded; the owner picks (D27) |
| 6 | three real runs on two projects | cost per built module is below the baseline, and first-attempt passes of the full check are no lower |
| 7 | enterprise, once (D46): start plans a large, business-sized system, and a run builds its first phase | a coder the owner names reviews the plan and the code, and what they found is put to the owner |

### How a change is judged

Every change to the nisse is a guess until measured (R17). Cost
varies widely between identical runs, so a single before-and-after
proves nothing.

- **A change names the one counter it targets:** must-read tokens,
  full-check runs per slice, files read more than once, cold
  rebuilds. Those barely vary, and one or two slices show whether
  they moved.
- **Cost is compared only on the fixture:** the same slice, model
  and effort, five runs a side, counting every conversation and
  subagent.
- **Production figures are for watching, not judging.** They are
  given as a median with its range and count, and no verdict is
  drawn from fewer than twenty slices a side.
- When a change does worse, the record is read before it is
  reverted.

### Removal tests

After roll-out, and after each new model, one part is switched off
on the structured fixture: the Stop hook, the reviewer, a rule in
the helper's skill, the flag-and-explain step, the analyst's pass.
Five runs a side. If the figures hold without it, the owner is asked
whether to remove it. Every part encodes a guess about what the
model cannot do, and those guesses age (B15).

## 3. Interface

`fixtures/` and `trials/` in the nisse repository, the throwaway
repository on the owner's account, and a short write-up per trial in
this doc's Built section. A part whose `done_check` is
`trial:<name>` is proved by the write-up of that name.

## 4. Acceptance

1. Each spike SHALL have a recorded yes or no in `PLATFORM.md`, with
   its date.
2. Each trial in the table SHALL have its figures recorded here.
3. No phase SHALL begin before the trial of the phase before it has
   passed.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| Spikes before anything else, each with its fallback written first | Several facts the design rests on were read from documentation, not tried. Two things the first draft assumed turned out to be blocked | Finding out during Phase 2 |
| A thin slice end to end in Phase 2, and one landing before the rest of the toolkit | The first draft would have built every part before its first real use (D30) | Building in layers |
| A real project in Phase 3 | Fixtures cannot show what a 75-module project does to a helper. Antikron is where the old figures come from, so it is where the comparison means something (D16) | Antikron at roll-out |
| Cost compared on repeated fixture runs only | Between identical runs cost can differ by a third or more, so one change measured on "the next few slices" would be noise (R22) | One change at a time, measured on production slices |
| Removal tests on a schedule | Without them a harness only grows (principle 9) | Removing parts when someone notices |

## 6. Map

- The facts under test: [`../PLATFORM.md`](../PLATFORM.md).
- Anthropic's method for testing a harness change:
  [`../RESEARCH.md`](../RESEARCH.md) R17.
- The baseline figures from the old nisse: [`../PLAN.md`](../PLAN.md)
  §2.

## 7. Open questions

None.

## 8. Built

- **Phase 0, 8 December 2026.** Thirteen spikes answered and S13
  tried in its small form; the answers are in
  [`../PLATFORM.md`](../PLATFORM.md) and what was seen is in
  `trials/spikes/NOTES.md`. Four answers changed the design: a
  helper's first message carries its goal and its leave (D32), the
  pull request is opened before the helper starts (D34), the keeper
  is always the owner's own conversation (S14), and helpers are told
  when they may use a connected account (D33). `fixtures/api/`,
  `fixtures/records/` and `fixtures/hooks/` hold real answers and
  shapes for Phase 1's tests. Still open: S4 past the hour, S8, the
  full S13 only if the owner asks, S15's upload from a phone. S16
  got its yes at the first run's close. Slice 1 stays `todo` until
  those are in.
- **Slice 2, 8 December 2026.** The structured fixture, Tally, in
  `fixtures/structured/`. Its docs are the templates filled in. Its
  `store` module is built, with six tests, and its queue holds one
  idea and one real defect, for a fix slice to take. Nine more
  answers were recorded from GitHub, read-only, and
  [`fixtures/api/README.md`](../../fixtures/api/README.md) now names
  the call behind every recording. One Phase 0 recording did not
  parse and was repaired. `tests/test_fixture.py` holds the fixture
  to its starting state, which the toolkit's tests build on. The
  fixture's CI file names the steps `land` looks for; the kit it
  calls arrives with the toolkit. Filling the templates in showed
  that a project may need no setup, so `templates/NISSE.md`, which
  is doc-model's, now lets `setup` be left empty.
- **The Phase 1 trial, 9 December 2026.** Passed. 387 unit tests
  run in about four minutes, with no model and no network: the
  toolkit's are on the structured fixture, with a stand-in for
  GitHub that answers as the recorded responses do. The
  walkthrough, `tests/test_walkthrough.py`, takes one slice from
  the first `next` through `open`, `begin`, `finish` and `land` to
  main, in six writes to GitHub, all REST. This repository's CI
  runs them on every push to `main`, with `nisse check` on these
  docs, and was green on the commit that closed the phase.
- **Slice 3, the first landing, 9 December 2026.** Passed. Tally and
  the kit went onto `nisse-test`, with the keeper's skill beside
  them until one is on the owner's account. The owner chose the two
  models and said "Go", and was asked nothing more. Four slices
  landed in 78 minutes, two builds and two designs: each helper
  opened the kit's skill unasked, called the reviewer, passed
  `finish` at its first call and was green on its first CI run. The
  helpers cost $6.47 together on Opus 5.5, from $1.02 to $2.08 a
  slice. One CI result never reached the keeper, and the check-in
  landed that slice 49 minutes late. Three helpers took choices
  about what a person sees that the run's setting would have parked.
  What was seen, the eight things that did not go as designed and
  the slice each is for are in
  [`trials/first-landing.md`](../../trials/first-landing.md). S16
  was tried again at the close and is a yes: the notification
  arrived. S4 past the hour and S8 stay open.
- **Slice 4, the Phase 2 trial, 10 December 2026.** Passed the
  plan's line for Phase 2, over five runs on `nisse-test` with the
  keeper's skill on the owner's account, uploaded from a phone (S15).
  Seven slices landed unattended, a forced red was sent back and
  fixed, a helper interrupted mid-slice was recovered at the next
  check-in, and a second conversation took a run over while the
  first stood down. The helpers cost $16.93 and the keepers about
  $8.60. Of the trial's own line, two items fell short: the
  analyst's pass came after two flagged slices but did not name the
  ceiling set low on purpose, and parkings carry no figures table.
  Two defects were fixed between runs: the review hook read no
  answer handed back (F14), and a build began before the look over
  a module it depends on (D39). The owner decided D40 to D42 on the
  figures. What was seen, and the slice each finding is for, are in
  [`trials/phase-2.md`](../../trials/phase-2.md).
- **Slice 5, the Phase 3 trial, 11 December 2026.** Passed the
  plan's line for Phase 3, on antikron. The owner adopted it with
  `nisse-adapt`, each change asked first, and the kit, the headers
  and the settings landed with only the two gate changes the owner
  agreed (D43). One more change followed at the owner's word:
  antikron's docs page showed the headers. Two runs built `power`'s
  round D. The first helper built it and then parked it on the
  owner's question, and the second landed the work kept. Four looks
  put right what the round had made stale in other modules' docs,
  and one added `time` 2, which the run built too. Every landing
  was green at its first CI run. Beside the old
  nisse's $11.53 and $13.12 a thousand changed lines, on Fable 5.2,
  the helper that landed round D cost $8.74, and the round with its
  parked try $20.61, on Opus 5.5. What was seen, and the slice each
  finding is for, are in
  [`trials/phase-3.md`](../../trials/phase-3.md).
