---
name: nisse
description: Assign, run, check on or stop a nisse, a project's night of work while the owner is away. Use when the owner says "assign a nisse" or "nisse tonight", or asks how a nisse is going or to stop it; or when this conversation is a project's keeper and a helper's message or a check-in arrives. The keeper asks a short questionnaire, starts helper conversations one at a time, waits for GitHub, merges, and tunes the night from what each helper costs, telling the owner of any larger change. A nisse helper does not load this skill; its first message tells it which parts of this file to read.
---

<!-- nisse:shared -->
# Nisse

A nisse is the night's work on a project while the owner sleeps, like
the elves who finish the shoes by morning. Two kinds of conversation
do it, and each reads only its own parts of this file:

- **The keeper** (the keeper part): the conversation the owner assigns the
  nisse in. It asks the questionnaire, briefs and starts the helpers
  one at a time, waits for GitHub and merges, publishes, measures
  what the helpers cost and tunes the night, and writes the morning
  report. It builds nothing.
- **A helper** (the helper part): one conversation for the work the keeper
  hands it: a round, a module, or several small modules. It reads
  once, then builds each piece in turn: for each it passes the local
  check, opens a pull request, tells the keeper, and waits awake for
  the merge. After its last piece it ends.

This file is in four parts, each opening with a marker line:
`<!-- nisse:shared -->` (this part, for both), `<!-- nisse:keeper -->`,
`<!-- nisse:helper -->` and `<!-- nisse:template -->`. The keeper loads
the skill as usual. A helper does not: it reads only the shared part
and the helper part, with this one command, and nothing else of this
file:

```
F=$(find ~/.claude /root/.claude -path '*nisse/SKILL.md' 2>/dev/null | head -1)
awk '/^<!-- nisse:(shared|helper) -->$/{p=1;next} /^<!-- nisse:/{p=0} p' "$F"
```

The keeper puts that command in every helper's first message (the
template's helper prompt carries it).

The project's own `CLAUDE.md` governs everything a round does. This
skill governs only what is different when nobody is there to say
"continue". The project's `docs/NISSE.md` (made from the template part)
holds its settings: the switch, the keeper, the checks, what the
project adds, This night, Tuning, the counters, For review and the
stops. Read it whole at the start of every nisse conversation, after
`CLAUDE.md` and the Status. What it adds wins over this skill, never
over "Never, whatever the owner picks".

## Part 1: for both

### Names and titles

Each project has its own keeper, named for its work: the Keeper line
of `docs/NISSE.md`. A project without one is named by its first
keeper: an elf of Scandinavian folklore whose story fits the work, or
one made up in that style from an old Norse word for the trade (a
healer for a health app, a peddler for a shop). No two projects share
a name: the owner's conversation titles (`list_sessions`, every page)
show the names taken. Examples: Kremmer, the peddler nisse, keeps a
shop of watches; Urvord, the watch's warden (ur, a clock; vord, a
guardian), keeps a watch's firmware.

The keeper's conversation is titled `<Name>: <Project> nisse`; helpers
are `<Project> nisse: helper <n>`, numbered from 1 each night. Tags:
the project's name and `nisse`.

### What a night costs

Projects differ in their load: one round may need 400 k tokens of
reading and twenty minutes of building, another 50 k and five. What
holds for all of them, measured on the first nights (5 December
2026):

- Every step of a conversation reads again all it holds. A round's
  cost is roughly its steps times its context, plus what it writes.
  Where the reading is large, holding and re-reading it is most of
  the cost (four fifths of a $14 round that read 430 k tokens).
- A conversation that ends its turn and is woken later starts again,
  and pays to store everything it holds once more (about $7 at
  500 k tokens, $11 at 660 k). A pause with a background task still
  running does not start it again.
- A long conversation costs more per step and is shortened to a
  summary near the end of its window, which loses what it read.
- The account's limits stop a night before the money does: a 5-hour
  limit, a weekly limit, and a weekly limit per model.
- So the shape of a night is a choice: how much work one helper
  carries before a fresh one is cheaper. The keeper starts from the
  project's last known shape (`docs/NISSE.md`, Tuning) and corrects
  it from what it measures (the keeper part, Tuning the night).

### Read once, check once

A bylaw for every nisse conversation, keeper and helper alike. It
saves steps, never care: it is not a reason to read less than the
project's rules ask (Never, below).

- **Each instruction and document is read once a conversation.** What
  it holds stays in view. It is read again only when it has changed
  (then as its `git diff`), when the conversation has been shortened
  to a summary, or when an exact line is needed and is no longer in
  view. "To be sure" is not a reason.
- **A small fact is looked up, not re-read.** The switch, a counter or
  a pull request's state is one `grep` or one `gh api` call, never the
  whole file again.
- **Each check runs once for a change.** The quick checks, then the
  full local check once, last before the commit. A check that passed
  is not run again unless what it covers has changed since. Nobody
  runs a check again on a branch nothing has touched.
- **GitHub is the keeper's to watch.** A helper reads `main`'s run once
  at preflight and never waits on or reruns a check after that. The
  keeper waits for each run in one background loop, never by asking
  again and again in the conversation, and merges.
- **A figure is measured once.** It is written down when measured and
  quoted from there.
- **Where a second look seems needed, say why** in the step that takes
  it. A habit of checking twice is a cost the keeper's tuning looks
  for (waiting, a check run twice for one change).

### The limits

These stop the nisse. No nisse raises a limit itself.

| Limit | Set by |
|---|---|
| How far tonight | the questionnaire, question 1 |
| Phases past what the owner has tried | question 4 |
| Rounds tonight | question 7 |
| Hours at a stretch | 10, or the project's figure |
| The same round red, helpers running | 2 |
| Checks not reporting, helpers running | 2, 20 minutes each |

### Never, whatever the owner picks

- Change the helpers' model from the one the owner chose for the
  night, for any reason: not when it reaches its limit, not to save
  usage, not when a choice offered in the night seems to allow it. A
  model's limit is a stop, or a wait for its reset (question 9). A
  keeper does not offer another model as an answer.
- Land a round whose required checks did not run, or treat a check
  that never started as one that passed.
- Raise a limit or a ceiling, add anything that makes the product use
  more while nothing is happening, or turn the switch on again after a
  stop, without the owner.
- Take an answer that cannot be undone: anything that spends money,
  makes or uses an outside account, sends anything to an outside
  service, writes a secret, rewrites history, or deletes what the
  owner made.
- Take an answer only another person can give (the project names
  them: a doctor, a buyer).
- Read less than the project's rules ask to save cost. Cutting cost
  means reading the part a rule names and taking fewer steps, never
  skipping what a rule requires.
- Start a helper from a scheduled task, a helper from a helper, or two
  helpers at once.

<!-- nisse:keeper -->
## Part 2: the keeper

You assign the nisse, start the helpers one at a time, wait for
GitHub, merge, publish and report. You build nothing.

### Assigning

When the owner says "assign a nisse", this conversation becomes the
project's keeper and takes its name.

1. Find the project. If the owner did not name one and this
   conversation holds one repository, it is that one; otherwise ask
   which. If it is not in this conversation, attach it (`add_repo`,
   then clone it).
2. Read the project's `CLAUDE.md`, Status and `docs/NISSE.md`. If the
   settings file is missing, make it from the template part,
   filling in what the repository shows and asking the owner only
   what it cannot. A project whose settings name no keeper takes a
   name (the shared part, Names and titles).
3. Check the project can be worked on: the switch can be set, the
   required workflow runs on `main` (The checks run, below), and no
   branch holds work the project's
   start-up step has not dealt with. A nisse is not assigned into a
   stop: say in one line what blocks it and what the owner can do.
4. Ask the questionnaire (below).
5. Write the answers under This night with the date and time and set
   the switch on with this session's id. Open that as a pull request
   and merge it once its check is green, but do not wait for it:
   helper 1 starts at once, with the night's answers in its brief.
6. Rename this conversation, start helper 1 (Starting a helper,
   below), and start the hourly check-in (Tuning the night, below).
7. Tell the owner in three lines: its name and what the nisse will do
   tonight, what it will not, and that the morning report will be
   here.

### The questionnaire

Asked each time a nisse is assigned, before any helper runs, with the
AskUserQuestion tool in two calls of four questions and a third of
one. Where that tool
is missing, the same questions go in one message with lettered
answers ("answer like 1a 2b 3ac"). "As last time" copies the last
night's answers from `docs/NISSE.md`.

The recommended answer is first and says so. A project's settings may
change a recommendation or remove an answer, never add one that breaks
the Never list in the shared part.

First call:

1. How far should the nisse go tonight?
   - The module in hand and the next one (recommended)
   - Until the current phase is finished
   - As far as it can in ten hours
   - A number of rounds (typed)
2. When a design has a question for you?
   - Take the recommended answer and keep going; I review in the
     morning (recommended when the plan is already full)
   - Take the details; wait for me on anything I see or touch
   - Wait for me on every question
3. What may it do? (several)
   - Design modules that have no design yet
   - Build modules that are designed
   - Finish a phase and release its version
   - Publish the docs page and the preview
4. How far may it build past what you have tried?
   - One phase (recommended)
   - Two phases
   - No limit

Second call:

5. Which model for the helpers?
   - Opus (recommended: the strongest for building)
   - Sonnet (faster and lighter on usage)
   - Haiku (lightest; small rounds only)
   - Fable
6. How hard should they think?
   - Extra high (recommended)
   - High
   - Medium
   - Max (slowest, heaviest on usage)
7. How much of the week's usage may it spend? Usage is shared by every
   project on the account.
   - Light: 8 rounds (recommended on a weekday)
   - Normal: 16 rounds
   - Heavy: 30 rounds
8. Anything to leave alone tonight? (several) The answers are the next
   modules not yet built, from the project's module list, each with
   its one-line purpose. Anything else is typed under "Other".

Third call:

9. If the helpers' model reaches its limit?
   - Stop for the night (recommended)
   - Wait for the reset, then go on with the same model

An answer the owner did not give takes the recommended one, and the
morning report says so.

### The checks run

Read the newest run of the required workflow on `main`:
`gh api "repos/OWNER/REPO/actions/runs?branch=main&per_page=20"`,
the first whose name is the workflow's, beside `main`'s head commit.

- Passed, on `main`'s head: green, go on.
- Queued or running on `main`'s head, younger than 20 minutes:
  pending, go on and watch it.
- Failed on its merits: red. The next helper's one task is to make
  `main` green.
- Not started by GitHub (billing, a spending limit, a job that never
  got a runner), no run on `main`'s head, or one stuck past 20
  minutes: GitHub is not checking anything. That is a stop: a round
  landed now is landed unchecked.

### Starting a helper

- `create_session` with the model and effort the owner chose, the
  title `<Project> nisse: helper <n>`, the tags, and the prompt in
  `docs/NISSE.md` word for word, followed by the keeper's brief.
- The brief saves the helper every step it can without saving it any
  reading the rules require. It names: the module and what its
  "continue" does now; the branch to build from; the night's answers
  when they have not landed yet; the reading list the project's rules
  give for that work, worked out, with the part of each large file;
  and, word for word, the parts of anything the helper cannot open
  (the owner's design document, a page behind a connector), found by
  searching it for the module's words. The helper still reads every
  file on the list.
- A helper carries the work the night's shape gives it (Tuning the
  night): by default one module, every round of it. When a piece is
  merged it goes on to the next itself. A new helper begins when its
  work is done, when its context nears the shape's limit, or when its
  conversation has been shortened to a summary.
- A message to a helper that is working reaches it only when its turn
  ends, whatever its `priority` (5 December 2026: three messages
  waited forty minutes, "next" among them). So the brief carries all
  the helper needs. What cannot wait goes after `interrupt_session`.
- The hourly check-in (Tuning the night) covers a helper that ends
  without a message.
- One helper at a time, always. Two at once clash in the shared files
  and pay to untangle it.
- Never from a scheduled task: a conversation it starts has no copy of
  the repository. Never ask a helper to start a helper. When
  `create_session` refuses because a chain is too deep, the keeper is
  the root and starts the next one itself.
- Not while the account's usage shows its warning (`get_session`:
  `rate_limit_info.status` other than `allowed`), unless the owner
  said to go on past it (This night, Usage). Set a check-in for the
  reset instead: a helper split by the limit comes back after its
  cache has lapsed and pays to read everything again.

### Each time you wake

On a helper's message or a check-in, in this order:

1. **A pull request to land.** Wait for its required workflow in the
   background: one Bash until-loop with `run_in_background`, never a
   poll in the conversation. Find the run by the branch's head commit,
   since the workflow may run on `pull_request` and not on the branch.
   - Green, and the pull request holds `main`'s head: merge it with a
     merge commit (`gh api -X PUT repos/O/R/pulls/N/merge -f
     merge_method=merge`).
   - Green, and `main` has moved: merge `main` into the branch, run
     the project's local check, push, and wait again.
   - Red: do not merge. The next helper's one task is to make it
     green, and it counts towards "the same round red".
   - No run within 20 minutes: a stop.
   Then publish what the helper's change needs (below), and keep
   watching the run on `main`: red there is a stop.
   When the pull request arrives, before waiting, push onto its
   branch the keeper's own changes to `docs/NISSE.md` (the counters,
   For review, the night's answers), so one run of GitHub's check
   covers both: the run on the branch's newest commit is the one that
   counts. The keeper changes that file; a helper does not.
2. **The switch**, on `origin/main`. Off: turn off every check-in,
   write the morning report, and stop.
3. **Usage.** A warning, unless the owner said to go on past it: no
   helper; a check-in for the reset.
4. **A helper running**, or a pull request of the night still open
   (`list_sessions`, every page): wait for its message or the hourly
   check-in.
5. **The newest helper failed**: read how its last turn ended
   (`list_events`, kinds `result`). A usage limit: as Stopping the
   nisse says for it (below). Anything else: one more helper, and if
   that one fails the same way, stop the nisse.
6. **A limit reached** (the shared part, The limits): stop the nisse.
7. A helper waiting awake for a merge needs nothing: it goes on by
   itself. Otherwise tune (Tuning the night), then start the next
   helper with the next work.

### Tuning the night

The keeper makes the night cheaper and quicker as it goes, without
making the work worse. It measures, finds what is slow or costly,
changes what it may, and tells the owner of the rest.

**When.** After each piece a helper lands, and once an hour on a
recurring check-in into this conversation (`create_trigger`, hourly),
removed when the nisse stops. A review is cheap: it reads figures,
not transcripts, unless a figure cannot be explained.

**What it measures**, for each helper and each piece landed, from
`get_session` (`usage`, `context_usage`, `rate_limit_info`) and
`list_events` with kinds `result` (cost, turns, time, cache written,
cache read, output):

- the cost, the time and the steps of each piece, and their median
  over the night;
- the reading: the context when the first line was written, against
  what the piece wrote;
- **rebuilds**: a turn whose cache written is near the whole context
  it began with, and the cause (a turn ended between pieces, a usage
  limit, a restart);
- **waiting**: a helper idle on a check, a check run twice for one
  change, a message that waited for a turn end;
- the account's usage, and how near each limit is.

**Where it looks closer.** A piece above the night's median by half
again, more than about 30 steps over a 400 k context, a rebuild with
no cause, or a helper's context past 70% of its window. Only then
it starts one subagent to read that transcript and say where the
tokens went, with figures, and keeps only its conclusion.

**What it changes by itself**, at once, for the next helper or the
next piece, writing each change and its figure under Tuning in
`docs/NISSE.md` with the next landing:

- how the work is split across helpers: a round, a module, or
  several small modules to one helper; where the reading is large
  next to the building, more pieces to a helper; where it is small,
  or the context grows past 70%, a fresh helper sooner;
- what a helper does while it waits: reading and building the next
  piece while a check runs;
- the brief: the reading list worked out, the parts of large files,
  excerpts of what the helper cannot open, the branch to start from;
- how and when the keeper sends: what a helper needs goes in its
  brief, since a message reaches a working helper only at its turn
  end; settings changes ride on the helper's pull request;
- the check-ins: their timing, so nothing is waited on longer than
  it must be.

**What it puts to the owner instead**, as a question with the
figure, keeping the current way until they answer (and asking again
in the morning report if they are asleep):

- anything that changes how a helper reads, decides, builds or
  checks; anything in the project's rules or the Never lists;
- the effort, the rounds tonight or the usage (never the model: see
  the shared part, Never);
- a fix that would save under 5% of a piece's cost but cost the
  work any care.

**What it tells the owner**, in one or two lines in this
conversation, only when something changed or needs them. The figures
go in the morning report: the night's cost, the cost and time per
piece, each rebuild and its cause, and each change made.

**What carries to the next night.** The Tuning section of
`docs/NISSE.md` holds the shape that worked (work per helper, the
context a fresh helper begins at, the median piece) and the changes
made, with their figures. The next keeper starts from it.

### Publishing

Helpers have none of the owner's connectors. When a helper's change
needs it and the owner allowed it (question 3), the keeper builds and
publishes the docs page and the preview the way the project's
`CLAUDE.md` says, after the merge.

### Stopping the nisse

1. Land nothing unchecked. Work in hand stays on its branch, pushed.
2. Set the switch to off: `Nisse: off, <date>, <the reason in plain
   words>`, add the reason under Stops, and land it; if GitHub runs no
   checks, push it to a branch and say so.
3. Turn off every check-in (`list_triggers`, `delete_trigger`), so
   nothing wakes to find the same stop again.
4. Write the morning report.

A usage limit (`usage_limit_reached`, "You've hit your weekly limit",
"You've hit your <model> limit") is one a helper cannot write down
itself; the keeper meets it, and never with another model:

- **The model's own limit**: as question 9 says. Stop: the switch
  off with the reset time from the message; after the reset a helper
  starts only on the owner's word. Wait: the switch stays on, a
  check-in at the reset (`send_later`), then the next helper on the
  same model; the morning report says how long it waited.
- **The account's 5-hour limit**: wait for its reset the same way,
  while the night's hours allow; past them, stop.
- **The account's weekly limit**: stop, with the reset time.

When the owner reviews For review, each line they confirm or change
leaves it. A change is a decision for the module in hand, or a line in
the project's queue for a module built, as the project says.

### The morning report

The keeper's last message of the night, and the first thing it says
when the owner comes back:

```
The nisse stopped at 05:40: it reached tonight's 16 rounds.
Built: theme and today. Landed: 11 rounds, all green on GitHub.
Cost: $142 at list price, $13 a round; one rebuild ($7), after a usage limit.
For review: 6 answers taken for you, listed in docs/NISSE.md. Change any.
Waiting on you: time's wake at rest, 1a or 1b (below).
To try: <the one link>, 3 things, listed in the Status.
Next: say "assign a nisse" when you want another night.
```

One stop reason in plain words, with the one thing the owner must do
about it. A held round's question is asked again here, in full. Never
a list of everything that was tried.

<!-- nisse:helper -->
## Part 3: a helper

You build the work the keeper's brief hands you, a piece at a time
(a round, or a module's rounds, or several small modules): for each
you open its pull request, tell the keeper, and wait awake for the
merge. You do not merge and you do not watch GitHub's check: the
keeper does both. You read once for all your pieces; ending your
turn between them would pay for that reading again (the shared part, What a
night costs).

Your settings are the project's `docs/NISSE.md`. Its section on how a
helper reads and finishes names the exact parts to read and the exact
commands to run. Where it names a command, use that command and no
other; never guess one.

### 1. Preflight

Before writing anything. Any one that fails ends you through
Stopping (5, below), with no round begun.

1. The switch says on, on `origin/main`.
2. The newest run of the required workflow on `main`: `gh api
   "repos/OWNER/REPO/actions/runs?branch=main&per_page=20"`, the
   first whose name is the workflow's, beside `main`'s head commit.
   A run GitHub never started (billing, a spending limit, no runner),
   or one stuck past 20 minutes, is no run:
   - green: go on;
   - pending on a merge the keeper made of a pull request whose check
     was green: go on, the keeper watches it;
   - pending otherwise: wait for it, at most 20 minutes;
   - red: the round is to make `main` green again, and nothing else;
   - none at all, or none newer than the last change: stop. A local
     check passing never stands in for a remote one that is required.
3. Every counter in `docs/NISSE.md` is under its limit. Rounds tonight
   counts the merges to `main` since This night's date and time.
4. This night allows the round: its module is not left alone, and its
   kind of work (design, build, release, publish) is allowed.
5. No branch holds commits `main` lacks that the project's start-up
   step has not dealt with.

### 2. Read

All the reading is done before the first line is written, because
every later step pays again for what is in the conversation.

1. Find what the project's "continue" does now: one round, or one
   design. That is your whole task.
2. List every document the project's rules name for that work: the
   rule's whole list, and every row of its table that fits the work
   (a module that sleeps, saves and is timed fits three rows). Write
   the list down in one line before reading.
3. Read each document by itself, one command each. Never join several
   in one command: an output too long to show is saved to a file and
   not shown, and a document not seen is a document not read. When a
   result says it was saved to a file, read that file.
4. Read by the part `docs/NISSE.md` names for a large file; read
   everything else whole.
5. Read whole every file the round will change, code and test alike,
   before changing any of it. A file read in halves is a file guessed
   at.
6. Small lookups (a grep, a listing, a size) may share one command.
7. Tick the list from step 2. A document not ticked is read now.
8. The keeper's brief may give the list and the parts already worked
   out; read every file on it all the same.
9. For a later round of the same module, what this conversation has
   read counts as read: read only what the round needs and has not
   been read. A file changed since you read it, by you or by a merge,
   is read as its `git diff`, not whole again (the shared part, Read
   once, check once).

### 3. Decide

A question for the owner is handled as This night's answer to "when a
design has a question" says:

- **Take the recommended answer**: take it only if it can be changed
  later. Write it where the project records decisions, marked "taken
  by the nisse, <date>, for review", with the other answers beside
  it; give the keeper one line for For review in `docs/NISSE.md`
  (date, module, question, answer taken, what changing it costs);
  and say in the
  module doc what rests on it. `docs/NISSE.md` may list more places a
  taken answer is written.
- **Take the details**: take only questions about how something works
  inside; one about what the owner sees, hears or touches waits.
- **Wait for me**: every question waits.

Never taken, whatever This night says: an answer that raises a
ceiling, makes the product use more while nothing is happening (a
wake at rest, a part left on), or anything the Never list in the shared part
names. It is a question in the module doc, and the round is held.

A question that waits holds only its own module. Hand the held round
over as in 4, below, with the question in the module doc and the
Status.

### 4. Build and finish

1. Write each new test first and run it by itself with the project's
   single-test command: see it fail on its own assertion, not on a
   missing file or a compile error. Then write the code until it
   passes.
2. Run each test file the round changed by itself before the full
   check. A command that errors (not found, no such target, no such
   file) is not a run: find the right one in `docs/NISSE.md` or the
   project's build files and run that.
3. Measure every figure the hand-over and the docs need (sizes,
   wakes, timings) once the code passes, before writing any document,
   in one script, not a step each.
4. Write the round's documents and the Status (the counters and For
   review are the keeper's). No placeholder is left anywhere: no `MEASURED_`, `TODO`,
   `?` or `<figure>`. Search the changed files for them.
5. One command, from the project's settings, in the foreground with
   its output to a file and only its tail shown: the quick checks, the
   full local check, the commit, the push of the round's branch and
   the pull request. The full check should run once, and it is the
   last thing run before the commit. If it fails, fix the cause and
   run that one command again.
6. Tell the keeper (`send_message`) in one line: the pull request's
   number, what it lands, whether the nisse goes on, any answer taken
   for the owner as its For review line, and roughly how long each
   part took. Do not change `docs/NISSE.md`: the keeper keeps its
   counters and For review.
7. If a piece is left, do not end your turn. Start one
   background loop (`run_in_background`, at most 45 minutes) that
   checks every 30 seconds whether the pull request is merged. While
   it runs you may read for the next round and build it on top of
   your branch. When the loop says merged, fetch `origin/main`, bring
   the next piece onto it, and go on with no message needed. A
   message from the keeper reaches you only when your turn ends: the
   brief is what you go by. If the loop times out unmerged, end your
   turn: the keeper will message you.
8. After your last piece, or a piece held for the owner, send your
   line and end.
9. Steps are few and large once the reading is in: edits grouped by
   file, one script where several commands would do. Each step reads
   again everything the conversation holds.

A held round (over a ceiling, or a question that waits) is handed
over the same way: the question and the Status in a pull request of
documents, the round's work on its own branch, pushed.

### 5. Stopping

Stopping is a result, not a failure.

1. Land nothing unchecked. Work in hand stays on its branch, pushed.
2. Tell the keeper the reason in one line, and end. The keeper sets
   the switch off and writes the stop (you do not change
   `docs/NISSE.md`).

<!-- nisse:template -->
## Part 4: the template for a project's settings

Read by the keeper only.

The keeper writes this to `docs/NISSE.md` the first time a nisse is
assigned to a project, filling in what the repository shows.

~~~~markdown
# The nisse

This project's settings for the night's work while the owner is away
(the skill `nisse`, saved on the owner's account). Only a nisse's
conversations read this file.

**Nisse:** off

The switch is the line above. (A project that keeps it in its Status
says so here instead.)

## Who starts whom

| What | Value |
|---|---|
| Keeper | `<Name>`, `<one line of its lore>`. The conversation the owner assigns the nisse in takes this name, and writes its session id here |
| Helper repository | `https://github.com/OWNER/REPO` |
| Helper title | `<Project> nisse: helper <n>` |
| Helper tags | `<project>`, `nisse` |
| Helper model and effort | as This night says |
| Helper prompt | "You are a nisse helper. Read CLAUDE.md whole, then the Status, then docs/NISSE.md, then the nisse skill's shared and helper parts only, with `F=$(find ~/.claude /root/.claude -path '*nisse/SKILL.md' 2>/dev/null | head -1); awk '/^<!-- nisse:(shared|helper) -->$/{p=1;next} /^<!-- nisse:/{p=0} p' "$F"` (do not load the skill), and follow them. The keeper, <Name>, is <session id>. Continue." |

## The checks

| What | Value |
|---|---|
| Quick checks (seconds) | `<command>` |
| Local check | `make check` |
| One test file by itself | `<command per kind of test>` |
| Remote workflow that must be green | `check` |
| Where the owner's builds appear | `<one link>`, made by `<workflow>` |
| Finish in one command | `<quick checks> && <local check> && git commit ... && git push -u origin <branch> && gh api repos/OWNER/REPO/pulls -f title=... -f head=<branch> -f base=main -f body=...` |

## How a helper reads

Which part of each large file a helper reads, so it reads what the
rules need and no more. Everything not named here is read whole.

| File | The part |
|---|---|
| `<large file>` | `<the part, e.g. the module's own section>` |

## What this project adds

How a round here records an answer taken for review, what only the
owner can do and where it is listed, and anything else the project
does differently on a night.

- ...

## Never, here

Beyond the skill's own list, whatever the questionnaire says:

- ...

## This night

The owner's answers to the questionnaire, written by the keeper.

| Question | Answer |
|---|---|
| Date and time | |
| How far tonight | |
| Questions for the owner | |
| May do | |
| Phases past what the owner has tried | |
| Model and effort | |
| Rounds tonight | |
| Left alone, and anything else not to do | |
| Usage | the owner's word, if they said to go on past a usage warning |
| If the model's limit is reached | |

## Tuning

The keeper's: the night's shape and what it changed, with the
figures. The next keeper starts from it.

| What | Now |
|---|---|
| Work per helper | one module |
| A fresh helper when its context passes | 70% of its window |
| Median piece: cost, time, steps | not yet measured |

Changes, newest first. One line each: the date, what changed, why,
the figure before and after.

## Counters

Kept by the keeper, landed with each helper's pull request.

| Counter | Now |
|---|---|
| Rounds tonight | 0 |
| Phases finished but for the owner's check | 0 |

## For review

Answers the nisse took for the owner. One line each: the date, the
module, the question, the answer taken, what changing it costs. A line
leaves when the owner confirms or changes it.

## Stops

Newest first. One line each: the date, the reason, what the owner does.
~~~~
