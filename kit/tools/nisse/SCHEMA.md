# What `nisse` prints

`nisse <subcommand> [arguments] [--json]`. Without `--json` a
subcommand prints lines for a person, at most about 40. With it, it
prints one JSON object in the form given here, for every subcommand
of this version. A subcommand that a later version adds brings its
section with it.

A subcommand that stops with exit code 2 or 3 before it has its
answer gives `{"stopped": "<what went wrong>", "fix": "<what to
do>"}` instead.

## Exit codes

| Code | Means |
|---|---|
| 0 | done |
| 1 | a check failed. The lines say which file or step, the rule and the fix |
| 2 | stop and report: the command cannot go on, and trying again will not help |
| 3 | the environment is broken: GitHub cannot be reached or refuses, the project's origin is not on GitHub, or there is no CI |

## `nisse check --json`

```json
{"ok": false,
 "docs": [{"file": "docs/modules/commands.md",
           "rule": "its `state` is `done`",
           "fix": "`state` is one of stub, designed, approved, building, built, parked",
           "warning": false}],
 "kit": [{"file": "tools/nisse/plan.py",
          "rule": "it differs from its checksum in tools/nisse/MANIFEST",
          "fix": "Put the kit back as it is on origin/main"}],
 "quick_check": {"command": "python3 -m unittest discover -s tests -t .",
                 "exit": 1, "seconds": 0.2,
                 "output": "/tmp/nisse-session_01/quick-check.txt"}}
```

`docs` and `kit` hold every finding, however many were printed.
`docs` holds warnings too; only a finding with `warning` false fails.
On a slice's branch an index that is not what `nisse index` would
write is a warning: `nisse finish` writes it there, with the slice's
states.
`exit` is null when `docs/NISSE.md` names no quick check. `output` is
the file that keeps all a failed quick check printed, outside the
checkout, and is empty when it passed.

## `nisse index --json`

```json
{"file": "docs/INDEX.md", "written": true}
```

`written` is false when the file already said what the module docs
say.

## `nisse status --json`

```json
{"run": {"issue": 14, "url": "https://github.com/owner/tally/issues/14",
         "keeper": "session_01",
         "settings": {"modules": 2, "stop_at_phase_end": true,
                      "may_do": ["build", "fix"], "queue": ["store: a count written as `3.0` is refused, though it is a whole number."],
                      "choices": "park", "model": "<id>",
                      "tidy_model": "<id>", "effort": "high",
                      "leave_alone": ["look-back"]},
         "stop": false, "others": [],
         "landed": {"slice": "commands-1", "pr": 12,
                    "commit": "0123abc", "cost": 4.2,
                    "at": "2026-12-09T10:04:00Z"},
         "flight": {"slice": "commands-2", "session": "session_02",
                    "title": "Tally-helper 2"}},
 "last_run": null,
 "reminder": {"setting": "delete_branch_on_merge", "left": 3,
              "say": "Reminder for the owner: ..."},
 "github": "",
 "project": "Tally", "phase": 1, "modules": 5, "built": 1,
 "now": {"module": "commands", "slice": 1, "kind": "build",
         "title": "add and show", "size": "S", "phase": 1},
 "next": {"module": "commands", "slice": 2, "kind": "build",
          "title": "remove and reset", "size": "S", "phase": 1},
 "parked": [{"module": "history",
             "why": ["Should a day start at midnight?"],
             "holds": ["look-back"]}],
 "waiting": [{"module": "first-count",
              "why": "commands is built first"}],
 "unread": ["look-back"]}
```

`phase` is the phase being built, and null once every slice has
landed. `now` is the slice a run would start first and `next` the one
after it has landed; each is null when there is none. `parked` lists
a module that is parked, with its open questions, or that has a
deferred slice. `waiting` gives every module whose next slice cannot
start yet, those under `parked` among them, each with its reason.
`unread` names each module whose doc cannot be read in full. Nothing
is planned from such a doc, and `nisse check` says how to put it
right.

`run` is the open run, and null when none is open. Its `settings`
are null when the issue's body is not what `nisse run open` wrote.
`stop` is true once the run has been told to stop. `landed` is the
newest landing with the time GitHub gave it, and null before the
first: what `nisse land` wrote of it, and the cost once the keeper
has added it. `flight` is the slice in flight, read as `nisse next`
reads it but from the docs of this checkout, with the session and
the title of its newest helper, and null when none is. `others`
numbers any further run issue that is open: the oldest is the run.

`last_run` is null while a run is open. With none open it is the
newest closed run, as `{"issue": 9, "closed": "2026-12-08T17:20:57Z",
"settings": {}}`, and its settings are what "as last time" means.
It is null when there has been no run.

`reminder` is null unless the owner has a setting to change. `left`
counts the merged branches left behind, among the newest hundred
closed pull requests. `github` says why GitHub could not be read,
and is empty when it was. Then the exit code is 3, `run` is null,
and the rest is still given.

## `nisse run open --json`

`nisse run open --me <session> [setting=value ...]`, for the keeper.
`--me` is the keeper's own session id. Each setting is one of those
under "The run issue" below. One left out is as the last closed run
had it, and on a first run it has its starting value.

```json
{"issue": 14, "url": "https://github.com/owner/tally/issues/14",
 "opened": true, "keeper": "session_01",
 "settings": {"modules": 2, "stop_at_phase_end": true,
              "may_do": ["build", "fix"], "queue": ["store: a count written as `3.0` is refused, though it is a whole number."],
              "choices": "park", "model": "<id>", "tidy_model": "<id>",
              "effort": "high", "leave_alone": ["look-back"]},
 "reminder": {"setting": "delete_branch_on_merge", "left": 3,
              "say": "Reminder for the owner: ..."}}
```

`opened` is false when this keeper's run was open already. Then the
settings are the ones it was opened with, whatever was given now.
While another keeper's run is open it stops with exit code 2.

## `nisse run close --json`

`nisse run close --me <session> "<reason>" [queue="<line>" ...]
[ask="<change>" ...] [published="<link>"]`, for the run's keeper. The
reason is the one `nisse next` gave with `close`. A `queue` is a
missing fact the analyst's look at the close found, as a defect line
that names its module first: `store: <the fact, with its figure>`. An
`ask` is a change to the process it proposes, for the owner to answer.
The two are its proposals, at most three in all. `published` is what
the publish steps gave: a link, or what went wrong.

```json
{"issue": 14, "url": "https://github.com/owner/tally/issues/14",
 "closed": true, "reason": "the phase has ended", "pr": 31,
 "medians": {"S": {"per_line": 4200, "slices": 7}},
 "proposals": {"queue": ["store: its doc does not say ..."],
               "ask": ["Give the reviewer the module's tests ..."]},
 "published": "https://example.com/tally"}
```

`closed` is false when the run was closed already with its reason
written. Then `reason`, `proposals` and `published` are the ones
written the first time, whatever was given now.

`medians` gives, by size, the median cost per changed line of the
project's newest landings, this run's among them, and how many it stands
on. For slices that design it gives the median of their whole cost,
under `look` and `design`, as `{"cost": 1300000, "slices": 6}`. The
closing entry keeps them, with the figures under them, and the next
`nisse run open` copies those into its body, for the flag (see `nisse
measure`).

`pr` is the pull request that writes what the run leaves behind it:
the states of the slices it deferred, each one's row in its module's
doc saying `deferred` and the index written again, and each `queue`
line that docs/QUEUE.md lacks, last under Defects. It is opened once,
on the branch `nisse/close-<the run's issue>`, from main, and lands
with `nisse land <pr> --setup` once its checks are green: the run is
closed by then. A fix or a look has no row, so its deferral writes
nothing. `pr` is null where there is nothing to write, or main has
it already.

## `nisse log --json`

`nisse log <event> [name=value ...]`. The events and their fields
are under "The run issue" below.

```json
{"issue": 14, "written": true,
 "entry": {"event": "landed", "slice": "commands-1", "pr": 12,
           "commit": "0123abc", "cost": 4.2}}
```

`written` is false when the same entry is the newest one already,
for a `stop` when the run has been told to stop before, and for a
`priced` when every helper of its slice has its cost logged already,
on whichever entry. A `priced` for a slice whose helper the log does
not name stops it. `nisse log publishing` takes no field. An entry
that a subcommand writes is that subcommand's alone: `nisse log pr`
is refused, and so are `opened`, `flagged`, `parked`, `blocked`,
`taken` and `closed`.

## `nisse next --json`

`nisse next --me <session> --helper <none|working|idle|stuck|failed|limit>
--usage <ok|limit:<when it lifts>>`, for the run's keeper. It prints
one JSON object with or without `--json`, when it stops too, and it
changes nothing. `--helper` is what the keeper sees of the helper's
session: `none` when there is none, `stuck` when it waits on a
question nobody will answer, `limit` when a usage limit cut it off.
The time a limit lifts is given as the session's figures have it:
ISO 8601, or seconds since 1970.

The answer is one action, of nine.

```json
{"action": "start", "slice": "commands-1", "module": "commands",
 "kind": "build", "title": "Tally-helper 1", "model": "<id>",
 "effort": "high",
 "message": "You are Tally-helper 1, a helper of the nisse on Tally. ..."}
```

`title`, `model` and `effort` are for the helper's session. `model`
is the run's `tidy_model` for a garden slice and its `model` for any
other. `message` is the helper's first message, whole, to pass on
unchanged. It says which of the owner's connected accounts the
helper may use: those the module's `connectors` name once the
module is approved, or none.

Two kinds of slice have no row in a module doc, and are named by
rule:

- **A fix**, `<module>-fix-<mark>`, of `fix` kind, puts right one
  open defect line of `docs/QUEUE.md`: the line its `<mark>` is the
  first six hex digits of the SHA-1 of, as `queue` holds it, whole
  and on one line. The run's `queue` lines come before any other
  slice, each once its module is `building` or `built` and the run
  may do `fix` slices. One this run deferred is left for the next.
  It has landed once its line has left the queue, which `nisse
  finish` takes out.
- **A look**, `<module>-look`, of `design` kind, is the look over the
  design of a module marked `review: true` that has no design slice
  left, once it is `designed` or further on, or `parked`.
  It is ready as a design slice is. It has landed once the mark is
  off, which `nisse finish` takes off. It may add build slices to its
  module's list, for work that another module's design needs of it
  (see `nisse land`).

A look whose module a later landing marks again, or a fix whose line
comes back to the queue, is due again: a landing in the log counts
for it only while it is the newest.

```json
{"action": "land", "slice": "commands-1", "pr": 12,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a"}
```

`commit` is the head of the pull request. It is the commit `finish`
or `park` logged, and its checks are green: every one has ended,
none failed, and one at least passed. The gate of `nisse land` has
been asked about it too, apart from whether main has moved on: a
green pull request that `land` would refuse is never answered with
`land`. While `--helper` is `working` the answer is `wait`, for up to
an hour after the commit was logged: a helper may still be mending
what a review found, and a push after the landing would be lost. After
that hour `land` is given all the same, with `interrupt`, as
`"interrupt": "session_02"`, the helper's session: it is interrupted
first. A parking adds `parks`, as `"parks": "commands"`, with the
module it parks: what lands is the question, and the slice has not
landed.

```json
{"action": "send_back", "slice": "commands-1", "pr": 12,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "session": "session_02",
 "why": "pull request 12 of commands-1 failed its checks (checks)",
 "message": "From the keeper of this run, about your slice commands-1: ..."}
```

The work cannot land as it is: its checks failed, it conflicts with
main, or it is green and the gate of `nisse land` would refuse it.
`session` is the helper's, which has ended its turn. `message` says
what is wrong and is passed to it unchanged. It is answered once for
a commit: a helper told, that has pushed nothing since, is waited
for while it works and replaced once it has stopped.

```json
{"action": "rerun", "slice": "commands-1", "pr": 12,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "rerun": ["repos/owner/tally/actions/runs/77/rerun-failed-jobs"]}
```

Checks failed on work that passed them where it was built, so the failed
jobs are run again, once for a commit, a parking's too. `rerun` holds a
call for `gh api -X POST` for each workflow run of the repository's that
holds a failed job. It is never answered for a commit that `land` made
in bringing a branch up to date with main. For up to 10 minutes after
the `rerun` entry, while each failure seen ended before it, the answer
is `wait`.

```json
{"action": "recover", "slice": "commands-1", "pr": 12,
 "module": "commands", "kind": "build", "title": "Tally-helper 2",
 "model": "<id>", "effort": "high",
 "why": "the helper of commands-1 has stopped and left no finished push",
 "message": "You are Tally-helper 2, a helper of the nisse on Tally. ..."}
```

The slice's helper will not finish it: it has stopped or failed with
no finished push, is stuck, is gone, or was told and stopped. A
fresh helper takes it up from what was pushed to the branch, which
its `message` says. The fields are as for `start`. A slice has two
more tries after its first, each a `send_back` or a `recover`; after
them it is answered with `defer`. A helper cut off by a usage limit
is waited for until the limit lifts, and then recovered.

```json
{"action": "defer", "slice": "commands-1", "pr": 12,
 "why": "finish gave up on commands-1 at the quick check: test_add fails"}
```

The slice is set aside for this run: its tries are spent, or
`finish` gave up on it three times. Its pull request stays open with
its work. `recover` and `defer` add `interrupt`, as
`"interrupt": "session_02"`, with the helper's session where it is
`stuck`: it is interrupted first.

```json
{"action": "review", "slices": ["commands-1", "commands-2"],
 "flagged": [{"slice": "commands-1", "pr": 12, "over": ["steps"],
              "why": "I read the store's tests three times. ...",
              "figures": {"steps": 96, "cost": 812400}}],
 "ceilings": [{"counter": "steps", "ceiling": 80, "median": 91,
               "over": 4, "of": 4},
              {"counter": "per_line", "size": "S", "ceiling": 8400,
               "median": 3900, "over": 1, "of": 4}],
 "why": "two slices in a row were flagged: commands-1 and commands-2"}
```

The last two slices that landed were both flagged since the analyst
last looked. `flagged` has one item for each, in their order: the
pull request, the counters over their ceilings, the helper's own
lines on why, and its figures as its newest `pr` entry gives them,
or null. `ceilings` sets each ceiling beside the run's median (D42):
see `nisse report`. It waits out a usage limit, as a start does.
Nothing starts until the analyst's look is logged as `reviewed`. Its
`answer=close` closes the run, with the analyst's `why` in the
reason; `answer=carry_on` goes on, and a flag before the look does
not count again.

```json
{"action": "wait", "why": "the checks of pull request 12 are running",
 "wake": "2026-12-09T10:14:00Z", "minutes": 10,
 "slice": "commands-1", "pr": 12}
```

`wake` is when the keeper runs `nisse next` again, and `minutes` is how
far off that is, rounded up. Under a working helper it is 15 minutes
after the helper's `started` or `recovered` entry, the keeper's first
check-in (D41), and 50 once that is 5 minutes off or less, or the helper
has been sent back since. It is 10 while checks run or have yet to
start, and 5 while a helper with no slice in flight ends its turn. While
a green push is held for its helper to end its turn it is 5 for the
first 10 minutes after the push was logged, then 10, and never past the
hour. A usage limit moves that wake as it does any other: nothing could
start sooner. Two waits are for GitHub to catch up: up to 5 while its
listing does not name a pull request opened a moment ago, and 1 while it
has not said whether a green pull request can be merged. While usage is
at a limit the wake is 5 minutes after it lifts, so that it falls
outside the limit. `slice` is given when a slice is in flight, and `pr`
once its pull request is found.

```json
{"action": "close", "reason": "the helper of commands-1 reports that the task or the environment is broken: CI will not start",
 "slice": "commands-1", "pr": 12}
```

`reason` is one line, for `nisse run close` to write. `slice` and
`pr` are given when the run closes over a slice in flight, whose
helper the keeper prices, as `priced`, before it closes. A run
closed by hand names none: its log takes no more entries. A close
because main has changed by something that is no landing of the run
(D38) adds `stray`: true. A close
for nothing being ready adds `held`, as `[{"module": "history",
"why": "it is parked"}]`, with every module that waits, a fix the
run may not do among them. A close for a run whose
issue is closed already adds `closed`: true when its reason was
written, and false when the issue was closed by hand and
`nisse run close` has still to write it.

Main that has moved on since the run opened, by a commit no landing
of the run's made, closes the run: what landed by another road was
not checked by this gate. The `opened` entry names main as it was.

A pull request whose finished push got no check in 20 minutes closes
the run as unchecked. The 20 minutes count from the `pr` entry. The
run closes too when its log says a slice is in flight and the docs
on main no longer name that slice as one to build, and when its log
holds a `closed` entry while its issue is still open. A parking
that cannot land closes it too, as does a helper's `blocked` report
that is not `finish` giving up, and an analyst's look that answers
`close`.

## `nisse open --json`

`nisse open <slice>`, for the run's keeper, once `nisse next` has
said `start`. It makes the slice's branch on GitHub, with one first
commit that changes nothing, and opens its pull request into main.
That commit is signed where the keeper's clone signs its commits.
The keeper's own checkout is not touched.

```json
{"slice": "commands-1", "branch": "nisse/commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "opened": true, "taken_up": false}
```

`opened` is false when the pull request was open already. `commit`
is the head of the pull request. A branch that an earlier pull
request left behind starts again from main when main holds all of
it, and is kept, with a new pull request, when it holds work main
lacks.

`taken_up` is true where the open pull request held a parking that
an earlier run closed on, before it landed. A commit on top then
puts back the work in hand the parking kept, its first parent's
tree, so that the slice's next helper goes on from it, and the pull
request's body is as `open` first wrote it. The question that
parking asked is in the commit before. A parking that the open run
logged is left for its keeper to land.

## `nisse begin --json`

`nisse begin <slice>`, for a helper, as its first step. It puts the
helper's checkout on the slice's branch and gives the slice's
details, copied from its module doc.

Before the details it asks whether the helper is guarded: that
`.claude/settings.json` names the kit's three hooks and their
scripts are there, that the session-start hook ran in this session,
and that the project's quick check can start, which a command the
shell ends with 126 or 127 cannot. A check still running after a
minute has started, and is stopped there. Where one is not so, it
stops with exit code 2, and `fix` says to report it with `nisse
blocked`: the environment is broken, and only the owner can put it
right.

```json
{"slice": "history-1", "module": "history", "kind": "design",
 "title": "the design of history", "size": "S",
 "branch": "nisse/history-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "commits": 0,
 "done_check": "python3 -m unittest tests.test_history",
 "choices": "park",
 "must_read": ["CLAUDE.md", "docs/modules/history.md", "docs/RULES.md"],
 "sources": ["docs/sources/first-plan.md#looking-back"], "set_by": [],
 "changed": [], "parked": {},
 "design": {
  "room": {"doc": {"used": 2349, "most": 24000, "unit": "bytes"},
           "must_read": {"used": 5517, "most": 40000, "unit": "bytes"}},
  "pattern": "docs/modules/store.md",
  "linked": ["store", "commands", "look-back"], "told": [],
  "said": [
   {"file": "docs/modules/commands.md", "line": 27,
    "text": "Not its purpose: reading or writing the file, which is `store`'s, or remembering when a change happened, which is `history`'s in phase 2."},
   {"file": "docs/modules/look-back.md", "line": 26,
    "text": "Not its purpose: trying the corners of `history`."}]},
 "acceptance": ["1. WHEN a count changes, ..."]}
```

`commits` counts the commits of work on the branch, beyond its first
one, and is null where the clone's history is too short to tell.
`choices` is the run's setting, `park` or `decide`, and empty where no
run's settings can be read. The lines for a person say what it means for
a choice about what the user sees, and give a design slice no
done-check: it builds nothing for one to prove yet. `must_read` names
the files that are there. `sources` is the module's, for a design slice,
and empty for any other. `acceptance` is every line under the module
doc's Acceptance heading, as written: the lines for a person leave them
out, and say where they are, when there are more than 30, or fewer where
the brief would pass 42 lines. For a fix the lines for a person give the
defect line, and that its test fails without the fix; for a look, why
the module is marked, by which landings, and what a look may change.
`set_by` names those landings for a look, oldest first, and is empty for
any other slice: the slice whose landing set the mark that main's module
doc has now, and each since that named the module under `affects:` too.
Each is found in main's own line of commits, the newest 30 that changed
a module doc or the queue: a slice its module's list says landed there,
a fix whose line left the queue, or else a look whose mark came off. A
mark that no landing set, as start or adapt sets one, names none. Where
those 30 do not reach back to where the mark was set, the lines for a
person say so.

`changed` says, for a look, what each of those landings changed of
the module's own files, as the docs had them then, oldest first:

```json
[{"slice": "commands-2",
  "commit": "4567def4567def4567def4567def4567def4567d", "all": 3,
  "files": [{"path": "tally/store.py", "added": 12, "removed": 3}]}]
```

`commit` is the commit of main's own line that landed it, so the
change is the one from its first parent. `all` counts every path it
changed, and `added` and `removed` are null for a file that is not
text. The lines for a person name five files of each at the most,
and say "none of them" for a landing that changed none.

`design` is for a slice that designs, a look among them, and `{}` for
any other. It is where the helper starts to read, and forbids it to
read nothing:

- `room`: what the module doc, and the must-read as a whole, hold now
  and may hold at most, in the unit of the cap. The doc's open
  questions are not counted, as the docs check does not count them.
- `pattern`: the doc of one finished design to take the shape from,
  for a whole design: of the same kind of part and still to be built
  where there is one, and of those the middle one by size. Empty for a
  look, and where no design is finished.
- `linked`: the modules it depends on, then those that depend on it.
- `said`: the sentences and table rows that name the module in the
  other docs, those of the linked modules' first. The docs read are
  those straight under `docs/`, but for the index and the settings, and
  the other module docs. A doc in any other folder is not read.
- `told`, for a look: for each landing in `set_by`, as `slice` and
  `commit`, the lines naming the module that it put into the docs
  (`new`) and took out of them (`gone`), each as in `said`. A request
  that a landing dropped shows under `gone`.

The lines for a person quote at most ten of each kind, each cut at 300
characters. Where any are left out, all of them are in a file whose
path is printed.

`parked` is the newest parking of the slice that landed on main and
kept work in hand out of main, and empty where none did. A parking
made before anything was built keeps none, and is passed over for
an older one. It is empty too on a branch with work of its own: that
work goes on from what an earlier helper was told.

```json
{"parking": "89abcde89abcde89abcde89abcde89abcde89abc",
 "landed": "cdef012cdef012cdef012cdef012cdef012cdef0",
 "kept": "3456789345678934567893456789345678934567",
 "from": "0123abc0123abc0123abc0123abc0123abc0123a", "files": 3}
```

`parking` is the commit `nisse park` made, `landed` the commit of
main's own line that landed it, `kept` the work in hand, its first
parent, `from` where that work left main, and `files` how many files
it changed since. For a look only a parking that landed while its
mark was on counts, as far back as `set_by`'s commits are read. A
clone too short to reach the parking finds none.

## `nisse finish --json`

`nisse finish`, for a helper on its slice's branch, once the slice is
built. In turn, and stopping at the first that fails: what `nisse land`
would refuse in the slice's diff, the size of each doc as the slice
would leave it (a doc over its cap fails as `docs`, before any check has
run), the project's quick check, its full check, the module's
done-check, the docs and the review. For the docs it writes the slice as
`landed` and the module's new state, sets `review: true` on each module
that the slice's entry under Built names on an `affects:` line, writes
the index and runs the docs check. A fix's line leaves `docs/QUEUE.md`
and a look's mark comes off: that is how each says it has landed. For
the review it asks for a record of the kit's reviewer, which the
SubagentStop hook keeps: one that answered in this session, on a diff of
this slice that had every file the helper's work now changes. Fixes to
those files after it need no other. A garden slice is not reviewed. Then
it measures the helper's work, commits everything, pushes the branch,
writes what it found, the review and the figures into the pull request's
body, and writes the `pr` entry.

```json
{"slice": "commands-1", "branch": "nisse/commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "pushed": true, "logged": true, "state": "building",
 "review": ["first-count"], "reviewed": {"runs": 1, "findings": 0},
 "checks": [{"step": "quick check",
             "command": "python3 -m unittest discover -s tests -t .",
             "exit": 0, "seconds": 0.4, "output": ""}],
 "figures": {"steps": 22,
             "tokens": {"fresh": 40, "cached": 1500000, "written": 120000,
                        "output": 21000},
             "cost": 495040, "peak": 112000,
             "rereads": 1, "reread": ["tally/store.py"],
             "full_checks": {"runs": 1, "failed": 0},
             "finishes": {"runs": 1, "failed": 0},
             "largest": [{"tool": "Read", "what": "tally/store.py",
                          "chars": 9000}],
             "cold": 0, "review": {"runs": 1, "cost": 61000},
             "subagents": 1, "lines": 210, "per_line": 2357},
 "flagged": []}
```

`state` is the module's, as the docs now say. `review` names the
modules this call marked to be looked over. `reviewed` counts the
reviews of this slice in this session, and gives the findings the
newest of them counted; it is null for a garden slice. `checks`
holds the quick check, the full check and the done-check, in that
order. `exit` is
null for one that was not run: the project names none, the
done-check is a trial's (`trial:<name>`), or the slice is a design
slice, which builds nothing for a done-check to prove. `pushed` is
false when GitHub had the commit already, and `logged` is false when
its `pr` entry was written before. Run again with nothing changed,
it runs no check: both are false and `checks` is empty. With no run
open the work is pushed all the same; then the exit code is 2,
`logged` is false, and `stopped` and `fix` are added.

`figures` is what `nisse measure` gives as its own `figures`, taken
before the commit, and null where no record of the session was found.
`flagged` names each figure past its ceiling, as `nisse measure`
gives them. A slice with any is finished only when its helper says
why, with `nisse finish --why "<at most five lines>"`: what cost
most, and which missing fact would have prevented it. Until then
`finish` stops with exit code 1, `failed` set to `flag`, and
`flagged` and `figures`, after putting the docs back as the helper
had them. That stop is no failure: it does not count towards the
three. With the helper's words it goes on, and writes a `flagged`
entry before the `pr` entry.

```json
{"slice": "commands-1", "branch": "nisse/commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "failed": "full check", "times": 2, "deferred": false,
 "checks": [{"step": "full check",
             "command": "python3 -m unittest discover", "exit": 1,
             "seconds": 0.4,
             "output": "/tmp/nisse-session_02/full-check.txt"}]}
```

A step that fails gives this, with exit code 1, and nothing is committed
or pushed. Docs that fail their check are put back as they were, and so
are the docs `finish` wrote when the review is wanting. `failed` is
`rules`, `quick check`, `full check`, `done-check`, `docs` or `review`.
`checks` holds the checks that were run, the failed one last. `times`
counts that step's failures in a row, for this slice in this session: a
pass sets it back. At the third the exit code is 2, `deferred` is true,
and `stopped` and `fix` say to report it with `nisse blocked`, which
defers the slice. From then on `finish` runs nothing in that session and
gives `slice`, `branch`, `failed`, `deferred`, `stopped` and `fix`.

The pull request's body keeps what `nisse open` wrote. Under the
line `<!-- nisse finish -->` stands what the newest `finish` found:
the commit, each check with its command, the last lines the
done-check printed, and what the docs now say. Under `## The review`
follow how often the kit's reviewer was called on the slice, and its
last answer.

An `affects:` line stands in the slice's entry under Built, as
`affects: history, look-back`. It names the other modules whose
ground the slice changed, each by the name of its doc. A name that
is no other module is a failure of the docs step.

The pull request's body ends, under `## What it cost`, with the
figures as a table, what was flagged, and the helper's words on why,
or with the line that nothing was measured.

## `nisse measure --json`

`nisse measure [--record <path>]`, for a helper, and for the Stop
hook, which is given the record's path. Without `--record` the
record is the session's own: the file named for its id
(`CLAUDE_CODE_SESSION_ID`) under Claude Code's folder (`~/.claude`,
or what `CLAUDE_CONFIG_DIR` names), in `projects/`. The records of
the subagents it called lie beside it, under `subagents/`.

```json
{"slice": "commands-1", "record": "/root/.claude/projects/-home-user-tally/0b5e4c1a.jsonl",
 "figures": {"steps": 95,
             "tokens": {"fresh": 40, "cached": 1500000, "written": 120000,
                        "output": 21000},
             "cost": 495040, "peak": 112000,
             "rereads": 1, "reread": ["tally/store.py"],
             "full_checks": {"runs": 1, "failed": 0},
             "finishes": {"runs": 1, "failed": 0},
             "largest": [{"tool": "Read", "what": "tally/store.py",
                          "chars": 9000}],
             "cold": 0, "review": {"runs": 1, "cost": 61000},
             "subagents": 1, "lines": 210, "per_line": 2357},
 "flagged": [{"counter": "steps", "value": 95, "ceiling": 80}],
 "written": true, "github": "", "pr": 12}
```

| Figure | Holds |
|---|---|
| `steps` | the requests the helper's own conversation made, each once |
| `tokens` | the tokens of the whole session, its subagents' too, by kind: `fresh` input, `cached` reads, `written` to the cache, and `output` |
| `cost` | those tokens' cost counted in fresh input tokens: a cached read is a tenth of one, a write to the cache one and a quarter for five minutes or two for an hour, an output token five. Those are the ratios of the API's prices, the same for every model, so slices built on different models compare |
| `peak` | the tokens of context of the helper's fullest request |
| `rereads`, `reread` | how many files the helper read with its Read tool more than once, and the three read most |
| `full_checks` | the helper's own runs of the full check that `docs/NISSE.md` names, outside `finish`, and how many failed |
| `finishes` | its runs of `nisse finish`, and how many failed |
| `largest` | the three largest tool outputs that came into its context: the tool, what it was given, and the characters |
| `cold` | how often its whole context was cached anew: a request that read from the cache less than half of what the one before held. A cache that lapsed, or a context compacted |
| `review` | the runs of the kit's reviewer, `nisse-reviewer`, and their cost, inside `cost` |
| `subagents` | the subagents it called, the reviewer among them |
| `lines`, `per_line` | the lines the branch changed since it left main, added and taken out, work in hand and new files counted; and `cost` for each. `lines` is null where the diff cannot be read, and `per_line` wherever no line is known to have changed: it is then held to no ceiling |

`flagged` names each figure past its ceiling. The kit's starting
ceilings are guesses: `review` and `report` set each beside the
run's median, for the analyst to weigh (D42):

| Counter | Ceiling |
|---|---|
| `steps` | 80 |
| `peak` | 300,000 |
| `rereads` | 6 |
| `full_checks` | 8 runs |
| `cold` | 1 |
| `largest` | 50,000 characters, or a whole read of the largest module doc |
| `per_line`, for a slice that does not design | 10,000, or twice the median |
| `cost`, for a look | 2,500,000, or twice the median |
| `cost`, for a whole design | 3,500,000, or twice the median |

A slice that designs reads much and changes little, so it is held to
its whole cost and not to its cost per changed line.
`per_line` is held to twice the median of the project's slices of
the same size, and `cost` to twice that of its looks or of its whole
designs, once five of them are in the figures the run's body
carries (see "The run issue"), and to the kit's ceiling until then.
`largest` is held to no less than what a whole read of the
project's largest module doc gives: its characters, and seven for
each line, a read's number and tab before it. A project whose rules
have a module doc read whole would otherwise pass it on every slice.
`finish`, `measure` and the Stop hook take the larger of the
branch's docs and main's, so a slice that cuts the largest doc down
is held to the read it began with; `review` and `report` take
main's.

The figures are kept in the session's scratch folder as
`measure.json`. `slice` is empty off a slice's branch, and `pr` is
given where the slice's pull request is open. `written` is true when
the table was written into that pull request's body, which is done
only before any `finish` has written there: from then on the body
holds `finish`'s own. `github` says why GitHub could not be asked,
and is empty when it could: the figures are given all the same.
Without a record it stops with exit code 2.

## `nisse report --json`

`nisse report [--run <issue> | --all]`, for anyone. It adds up what
runs cost from their logs: the open run, or the last one closed when
none is open; the run whose issue is given; or every run, the open
one and the newest hundred closed. It changes nothing.

```json
{"runs": [14],
 "slices": {"landed": 3, "deferred": 1, "parked": 0, "blocked": 0,
            "open": 1},
 "dollars": {"all": 12.4, "not_landed": 3.1, "per_module": 6.2},
 "tokens": {"all": 2100000, "not_landed": 400000},
 "unmeasured": 1, "unpriced": 0,
 "modules": [{"module": "store", "dollars": 4.2, "tokens": 1100000,
              "slices": 2}],
 "first_pass": {"slices": 2, "of": 3},
 "cold": 1, "review": {"runs": 3, "cost": 200000},
 "flags": {"steps": 2},
 "medians": {"S": {"per_line": 4200, "slices": 7}},
 "ceilings": [{"counter": "steps", "ceiling": 80, "median": 52,
               "over": 1, "of": 5}],
 "looks": [{"answer": "carry_on", "why": "...",
            "proposals": "queue: store: ..."}],
 "publishing": false,
 "rows": [{"slice": "store-1", "run": 14, "module": "store",
           "size": "S", "held": "S", "kind": "build", "pr": 12,
           "end": "landed",
           "dollars": 2.1, "tokens": 600000, "lines": 140,
           "per_line": 4286, "measured": 1, "helpers": 1,
           "unpriced": 0, "first_pass": true, "cold": 0,
           "review": {"runs": 1, "cost": 61000}, "flagged": [],
           "why": ""}]}
```

Each slice a log names is a row, in the order the log first names
it. `kind` is the slice's kind, as its module's doc gives it, and
empty for a slice the docs no longer name. `held` is what its cost is
held to: `look` or `design`, or its size. `pr` is the newest pull
request its log names. `end` is what became of it: `landed`,
`deferred`, `parked` or `blocked`, by the newest such entry, and
`open` while it is in flight. A slice that did not land is one that
ended in any but `landed`. `flagged` names the counters each of its
`flagged` entries was over. `why` is its helper's newest words: why
it was flagged, the question it parked on, or what it reported
broken.

`dollars` adds up the `cost` the keeper gave on any entry: when a
slice lands, is deferred, or its helper is replaced, and when it
prices a helper that ended with no cost, as a parking does. `tokens`
adds up each helper's newest figures, from the `pr`, `parked` and
`blocked` entries: a helper begins at each `started` or `recovered`
entry of a new session. Both are in the units their entries hold:
dollars, and fresh input tokens. `unmeasured` counts the helpers of
slices that ended, and left no figures: a record not found, or a
helper that stopped before it pushed. `unpriced` counts the helpers
whose cost no entry gives, past the one still at work in an open run:
the keeper priced none of them.

`modules` gives each module that main has built and a row is of, over
every helper of every slice of it, and `dollars.per_module` is all the
dollars over how many those are, or null where there are none. Slices
are read as main has them too. `first_pass` counts the slices that
landed with no `sent_back` and no `rerun`: their full check, as CI ran
it, was green at the first try. `cold`, `review` and `flags` add up
the figures and the `flagged` entries. `medians` are the newest run's,
as its close would carry them (see `nisse run close`). `ceilings`
sets each ceiling beside the median of the figures of the runs it
reports, one helper's newest to each (D42): the counter, its `size`
for `per_line`, which has a ceiling to each size, or its `kind`,
`look` or `design`, for `cost`, the ceiling, as
the newest run holds a helper to it, the median, and how many `over`
it `of` how many gave the counter. A counter none gave is left out.
`looks` gives each `reviewed` entry: what the analyst's look at a
review answered, and the proposals it gave, as one line.
`publishing` is true where the newest run's log has a `publishing`
entry: its keeper began to publish.

## `nisse land --json`

`nisse land <pr> --me <session>`, for the run's keeper, once
`nisse next` has said `land`. It asks, in turn: that the pull
request's head is the commit `finish` logged; that its checks are
green; that its diff touches no protected path, and changes no
front matter that is not the slice's to change; that the docs of
its head say the slice has landed; that the run which checked it
holds the steps `nisse check` and `nisse done-checks`, both passed;
and that main has not moved on. Then it merges, with the head commit
as the guard, and writes the `landed` entry. The keeper's own
checkout is not touched.

`nisse land <pr> --setup` lands what start or adapt wrote, with the
owner present. It stops while a run is open. It asks only for the
green checks, the two steps and a branch up to date with main. The
branches `nisse/answers` and `nisse/close-<run>`, which `nisse
answer` and `nisse run close` write, may change only module docs,
the index and the queue.

```json
{"pr": 12, "slice": "commands-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "result": "landed",
 "merge": "abc0123abc0123abc0123abc0123abc0123abc01"}
```

`commit` is the head that was checked, and `merge` the commit main
has for it. `slice` is null with `--setup`.

A parking lands as one: the head is the commit `park` logged, and
its diff changes the module's doc and the index alone, of the doc's
front matter only the state, to `parked`. It writes a `parked` entry
with the `merge`, in place of `landed`: the slice has not landed.

| `result` | Exit code | Means |
|---|---|---|
| `landed` | 0 | merged now |
| `landed already` | 0 | merged before. The `landed` entry is written where the log lacks it, and only for the commit the log names with green checks: any other merge stops `land` with exit code 2, as no landing of the run's |
| `parked` | 0 | a parking merged now |
| `parked already` | 0 | a parking merged before. Its entry is written where the log lacks it |
| `updated` | 0 | main had moved on, so GitHub was asked to bring the branch up to date; or, with `--setup`, the head asked GitHub to start no check, as `nisse answer` leaves it, so a commit that changes nothing was put on top. `commit` is the new head, there is no `merge`, and nothing is merged: the checks run, and `nisse next` says when to look |
| `refused` | 1 | the gate said no, or something moved under the merge, and nothing is merged |

```json
{"pr": 12, "slice": "commands-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "result": "refused",
 "refused": ["its check `checks` failed"],
 "fix": "Do not merge it by hand. Run `tools/nisse/nisse next` again, and do what it prints"}
```

`refused` holds each rule that said no. The protected paths are
`tools/nisse/`, `.github/workflows/`, `docs/sources/` and
`docs/NISSE.md` in the project's own folder, and `.claude/`,
`CLAUDE.md`, `CLAUDE.local.md` and `.mcp.json` in every folder.

Of the module docs' front matter, as the scripts read it: a module's
`done_check` and `connectors` change only in a design slice of that
module; of another module's a slice sets only `review: true`, and
takes no such mark off that main still has; and a slice adds no
module doc. A design slice that names an account its module did not
have must leave the module `designed`, with a question that blocks
the build open for the owner, and no slice takes its module out of
`designed`. Of its own module's `slices` a slice changes only its
own state, and a look adds build slices at the end of the list, each
`todo` with an id above every one before it (D40): a `built`
module is `building` once it lands. `nisse finish` asks these of a
helper's work before it is pushed, as its `rules` step, apart from
the mark, which it sets itself.

The head that GitHub makes when it
brings a branch up to date is taken for the finished commit when it
is a merge of that commit with main that holds just what git's own
merge of the two gives.

Where GitHub will not merge though nothing has moved, as with merge
commits switched off or a rule on main, `land` stops with exit code
3, and `stopped` and `fix`: asked again it would get the same
answer.

A merge asks GitHub to start no check on main (D48): its message
ends with `[skip ci]`, as its head, up to date with main, holds the
same files and was checked. A release slice's does not, nor any
where docs/NISSE.md says `main_push: runs`.

## `nisse run take --json`

`nisse run take --me <session>`, for a keeper that takes over an
open run whose keeper has gone, on the owner's word. It writes the
new keeper into the run's body, and nothing else of it, then writes
the `taken` entry. From then on the old keeper's `next` and `land`
are refused.

```json
{"issue": 14, "url": "https://github.com/owner/tally/issues/14",
 "keeper": "session_03", "taken": true, "from": "session_01",
 "settings": {"modules": 2, "stop_at_phase_end": true,
              "may_do": ["build", "fix"], "queue": [], "choices": "park",
              "model": "<id>", "tidy_model": "<id>", "effort": "high",
              "leave_alone": []}}
```

`taken` is false when the run was this session's already; `from` is
then empty, unless a call cut short before its entry left the entry
to write.

## `nisse park --json`

`nisse park "<question>" "<the answer you recommend>: <why>"
"<another answer>: <why>" undo=<yes|no>`, for a helper on its
slice's branch, for a choice that is the owner's. Two to four
answers, each in its own quotes: the first is marked as the one
recommended. `undo` says whether the choice can be undone later.

It commits the work in hand as it stands, then makes the parking:
main with the module doc's state set to `parked`, the question last
under its Open questions, and the index. The work stays in the
branch's history, as the parking's first parent, and none of it is
in what lands. It pushes the parking to the slice's pull request,
adds the question to the pull request's body under
`## Parked by nisse park`, with the helper's figures after it under
`## What it cost`, and writes the `parked` entry.

```json
{"slice": "commands-1", "branch": "nisse/commands-1",
 "module": "commands", "question": "Should `add` print the new count?",
 "pr": 12, "url": "https://github.com/owner/tally/pull/12",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "pushed": true,
 "kept": "abc0123abc0123abc0123abc0123abc0123abc01", "logged": true}
```

`commit` is the parking. `kept` is the commit of the work in hand,
and is empty where there was none. `pushed` and `logged` are false
when GitHub had the commit, or the log the entry, already. Run again
after it was cut short, it goes on from the parking on the branch.
It stops with exit code 2 off a slice's branch, with no run open,
and on a slice whose module main has parked already. Where the docs
check refuses what the parking would land, the exit code is 1,
`failed` is `docs`, and nothing is pushed.

## `nisse blocked --json`

`nisse blocked "<what is broken>"`, for a helper on its slice's
branch, when its task or its environment is broken. It commits the
work in hand, pushes it to the slice's branch where it can, and
writes the `blocked` entry.

```json
{"slice": "commands-1", "branch": "nisse/commands-1",
 "what": "CI will not start: the runner is gone",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "pushed": true,
 "step": "", "logged": true, "pr": 12}
```

`pushed` is false where the push failed: the report is what counts,
and it is made too where git could not commit the work.
`step` names the step that `finish` gave up on in this session, as
`quick check`, and is empty where it gave up on none. `pr` is absent
where no pull request is open for the branch. `logged` is false
when the entry was the slice's newest already. With no run open it
stops with exit code 2, with the work committed.

## `nisse answer --json`

`nisse answer <module> "<question>" <choice>`, between runs, with
the owner present. The question is found by its heading in the
module's doc, whole or by words of it. The choice is the number of
the answer the owner tapped, from 1, or the owner's own words.

It writes `Decided: <answer>, by the owner, <date>.` under the
question. Where this question blocked the build and none blocks it
now, the module is taken on: `designed` goes to `approved`, and
`parked` to the state it had before. A question that asks for a
connected account, named in backticks in its heading and in the
module's `connectors`, takes a yes or a no: a no takes the account
out of `connectors`. The index is written and the docs checked.

The answer is committed on the branch `nisse/answers`, from main or
from that branch where it holds answers main lacks, and waits there
in one pull request with any other answer since the last landing.
That branch is built on only while its pull request is open, and
while it changes nothing but module docs, the index and
`docs/QUEUE.md`. The checkout is not touched. It is landed with
`nisse land <pr> --setup`.

```json
{"module": "commands", "file": "docs/modules/commands.md",
 "question": "Should `add` print the new count?",
 "answer": "Yes, as `apples: 3`", "state": "approved", "written": true,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "connectors_removed": [], "pr": 15,
 "url": "https://github.com/owner/tally/pull/15", "opened": true}
```

`state` is the module's after the answer. `written` is false when
the answer was written before; then `pr` is null where main has it
already. `opened` is false when the pull request was open already.
It stops with exit code 2 while a run is open, where the branch
holds what it may not build on, for a question the doc does not hold
once, for one decided otherwise already, for a number that is none
of the answers, and for an account question answered with neither
yes nor no. It stops with exit code 1, `failed` set to
`docs`, where the docs check refuses what the answer would leave.

**A choice taken for review** is a row of the module's Decisions
table that a helper marked `Taken, for review`. Where no question
has the words given, the choice whose first cell has them is
answered, the same way. Its answers are `1`, keep it, and `2`, what
its Considered cell holds; or the owner's own words for what it
should be. Its mark becomes `Taken, and kept, as the owner answered
on <date>`, or `Taken, and to be changed, as the owner answered on
<date>`. A change adds a defect line for its module to the queue:
`<module>: the owner would change a choice taken for review,
"<the choice>", to: <the answer>`, which a fix puts right once a run
takes it in.

```json
{"module": "store", "file": "docs/modules/store.md",
 "choice": "Write beside the file, then swap. Taken, for review",
 "kept": false, "answer": "writing over the file in place",
 "written": true, "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "queued": "store: the owner would change a choice taken for review, ...",
 "pr": 15, "url": "https://github.com/owner/tally/pull/15",
 "opened": true}
```

`answer` is empty and `queued` too where the choice is kept. A
choice answered once is not answered otherwise.

**A proposal the owner said yes to.** `nisse answer --process
"<proposal>"` finds the proposal by its words among the `ask`
proposals of the last closed run's `closed` entry. It adds a line
under Ideas and discoveries in the queue: the proposal, the run, the
day, and that adapt makes it. A no needs nothing written.

```json
{"proposal": "Give the reviewer the module's tests to read: ...",
 "run": 14, "written": true,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "pr": 15,
 "url": "https://github.com/owner/tally/pull/15", "opened": true}
```

**What waits on the owner.** `nisse answer` alone lists, from where
the next answer would be written, each open question with no
`Decided:` line, those that block a build first, and each choice
taken for review not yet answered. It changes nothing.

```json
{"questions": [{"module": "commands",
                "question": "Should `add` print the new count?",
                "answers": ["Yes, as `apples: 3` (recommended): ...",
                            "No, it prints nothing: ..."],
                "blocks": true, "undo": "yes"}],
 "choices": [{"module": "store",
              "choice": "Write beside the file, then swap. Taken, for review",
              "why": "a failure halfway leaves the old counts whole",
              "considered": "writing over the file in place"}]}
```

Each answer is as its doc writes it, on one line: its words, then
after `: ` its reason. `undo` is `yes` or `no`, as its doc says.

## `nisse done-checks --json`

`nisse done-checks`, for CI, as the step of that name. It runs the
done-check of every module that owns a path the branch has changed
since it left `origin/main`. A path counts for the module that owns
it as the branch's docs say, and for the one that owned it where the
branch left main. It needs the history back to there: in CI, a
checkout with `fetch-depth: 0`.

```json
{"ok": true, "changed": 4,
 "ran": [{"command": "python3 -m unittest tests.test_commands",
          "exit": 0, "seconds": 0.2, "output": "",
          "modules": ["commands"]}],
 "not_run": [{"modules": ["first-count"],
              "command": "trial:first-run"}],
 "gone": []}
```

`changed` counts the paths the branch changed. A command that
several modules share is run once. `not_run` holds a done-check that
is a trial's or is not named. `gone` names a module that owned a
changed path and whose doc the branch no longer has. That fails it,
as a done-check that fails does, with exit code 1.

## `nisse main --json`

`nisse main`: what main's checks say, as a run reads them before it
starts. It writes nothing, and its exit code is 0 whatever they say.

```json
{"commit": "4567def4567def4567def4567def4567def4567d",
 "checked": "0123abc0123abc0123abc0123abc0123abc0123a",
 "verdict": "green", "failed": [], "landed": true}
```

`commit` is main's newest. `checked` is the commit whose checks
stand for it: itself, or, where it is a landing that asked GitHub to
start no check and holds just the files of the head it landed, that
head, and then `landed` is true. `verdict` is `green`, `red`,
`running` or `none`, as `nisse next` reads a slice's checks, and
`failed` names the checks that failed.

## `nisse manifest --json`

```json
{"file": "tools/nisse/MANIFEST", "written": false, "files": 14}
```

## `tools/nisse/MANIFEST`

One line for each kit file: its SHA-256, two spaces, and its path
from the project's folder. `sha256sum -c tools/nisse/MANIFEST` reads
it. The list does not list itself.

## The run issue

The run is the open issue labelled `nisse-run` in the project's
repository. An issue or a comment counts only when its author can
write to the repository: GitHub gives the author's
`author_association` as `OWNER`, or as `MEMBER` or `COLLABORATOR`
with a permission of `admin` or `write` for that account. Every body
the kit writes ends with a line saying a session wrote it. A run's
settings and an entry are each held to 20,000 characters, well under
what GitHub takes in one body.

GitHub's listing of issues by label lags by some seconds behind an
issue that was just opened or closed. So an issue counts as GitHub
gives it by its number, and a session keeps the number of the run it
opened or closed in its own scratch folder until the listing has it.

**The body** opens with a sentence for a person. Then comes one
fenced JSON block, the first in the body:

```json
{"keeper": "session_01",
 "settings": {"modules": 2, "stop_at_phase_end": true,
              "may_do": ["design", "build", "fix", "pin", "garden", "release"],
              "queue": [], "choices": "park", "model": "<id>",
              "tidy_model": "<id>", "effort": "high", "leave_alone": []},
 "per_line": {"S": [3900, 4200, 5100], "M": [6100]},
 "medians": {"M": {"per_line": 6100, "slices": 1},
             "S": {"per_line": 4200, "slices": 3}}}
```

`per_line` holds, by size, the cost per changed line of the project's
newest landings, at most 25 of each, the newest last. `cost` holds,
under `look` and `design`, the whole cost of its newest slices that
design, as many, and is left out where there are none, as in a run
opened by the kit's 0.1.0. `medians` gives the median of each. `nisse
run open` copies them from the newest closed run: from its `closed`
entry, or, for a run closed by hand, from its own body and its landings.
They are left out where no run has landed a measured slice.

| Setting | Holds | A first run gets |
|---|---|---|
| `modules` | how many modules the run builds, from 1 up | 2 |
| `stop_at_phase_end` | whether the run stops once the phase is built. On the command line: `yes` or `no` | yes |
| `may_do` | the kinds of slice the run may do, of design, build, fix, pin, garden, release | all six |
| `queue` | the open defect lines of `docs/QUEUE.md` the run takes in, each whole and on one line. A line the queue no longer has is refused, and one kept from the last run is dropped | none |
| `choices` | what becomes of a choice about what the user sees: `park` or `decide` | `park` |
| `model` | the model that builds and reviews, by its id | nothing: it must be given |
| `tidy_model` | the model for tidy-up slices, by its id | the same as `model` |
| `effort` | one of medium, high, xhigh | high |
| `leave_alone` | the modules the run leaves alone | none |

A new `model` given without a `tidy_model` is the tidy-up model
too, where the last run's two were the same.

On the command line a list is given with commas, as
`may_do=design,build`, or in parts, as `queue="<one line>"` once for
each line. A list given empty, as `leave_alone=`, is empty.

**An entry** is a comment: one line a person can read, then one
fenced line of JSON, the first fenced block in the comment.

````
started: commands-1, session session_02, title Tally-helper 1
```json
{"event": "started", "slice": "commands-1", "session": "session_02", "title": "Tally-helper 1"}
```
````

A slice is named by its module and its id, as `commands-1`, and in
no other way: `commands-01` is refused. A fix and a look are named
as `nisse next` gives them. `pr` is a pull request's number and
`cost` is in dollars; both are kept as numbers. Any other field the
keeper gives is text on one line. `at` and `by` are not fields:
they are when GitHub got the entry, and who wrote it. In the line
for a person a list is given with commas, and figures and medians
are left to the JSON.

| Event | Written by | Names |
|---|---|---|
| `opened` | `nisse run open`, and nothing else | `keeper`, and `main`: the commit main was at |
| `started` | the keeper, with `nisse log`, once the helper's session is started | `slice`, `session`, `title` |
| `pr` | `nisse finish`, for each finished push. `nisse land` too, for the head GitHub made when it brought a branch up to date with main | `slice`, `pr`, `commit`: the commit pushed, whole; `figures`, as `nisse measure` gives them, where the helper's record was found. From `land`, `main` as well: the commit of main that was merged in |
| `flagged` | `nisse finish`, before the `pr` entry, for a slice past a ceiling | `slice`, `pr`, `commit`, `over`: the counters past their ceilings, and `why`: the helper's own words |
| `reviewed` | the keeper, with `nisse log`, once the analyst has looked, when `next` says `review` | `answer`: `carry_on` or `close`, and `why`; `proposals`, the analyst's proposals as one line, where it gave any, for its look at the close to read |
| `sent_back` | the keeper, with `nisse log`, once the helper is told | `slice`, `commit`: the head it was told about |
| `rerun` | the keeper, with `nisse log`, once the failed jobs are asked to run again | `slice`, `commit` |
| `landed` | `nisse land`, once for a slice. The keeper adds the cost in an entry of its own, with `nisse log landed` | `slice`. From `land`: `pr`, `commit`, the head that was checked, and `merge`, the commit main has for it. From the keeper: `cost` |
| `deferred` | the keeper, with `nisse log`, when `next` says `defer` | `slice`, `why`; from the keeper, the helper's `cost` too, and the analyst's `diagnosis` where the helper could not say why |
| `parked` | `nisse park`, for the helper's parking. `nisse land` too, once it has merged it | `slice`, `pr`, `commit`, the parking, and `question`; `kept` where work was in hand; `figures` where the record was found. From `land`: `pr`, `commit` and `merge` |
| `blocked` | `nisse blocked`, and nothing else | `slice`, `what`, `commit`, the work in hand; `pr` where one is open; `step` where `finish` gave up there; `figures` where the record was found |
| `recovered` | the keeper, with `nisse log`, once the fresh helper is started | `slice`, `session`, `title`; from the keeper, the `cost` of the helper it replaced too |
| `priced` | the keeper, with `nisse log`, for a helper whose end carries no cost: a parking, once `land` has merged it, and the slice a `close` names | `slice` and the helper's `cost` |
| `taken` | `nisse run take`, and nothing else | `keeper`, the new one, and `from`, the one before |
| `stop` | any of the owner's conversations, with `nisse log stop` | nothing |
| `publishing` | the keeper, with `nisse log`, as it starts to publish at the close, so that a keeper that wakes again never publishes twice | nothing |
| `closed` | `nisse run close`, and nothing else | `reason`, `per_line`, `cost` and `medians` (see `nisse run close`); `proposals`, as `{"queue": [], "ask": []}`, where the analyst gave any; `published` where the keeper published; and `pr` where it opened one for what the run leaves behind it |
