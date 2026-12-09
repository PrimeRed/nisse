# What `nisse` prints

`nisse <subcommand> [arguments] [--json]`. Without `--json` a
subcommand prints lines for a person, at most about 40. With it, it
prints one JSON object in the form given here. This file grows with
the kit: it is complete when the last subcommand is built.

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
                    "at": "2026-12-09T10:04:00Z"}},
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
has added it. `others` numbers any further run issue that is
open: the oldest is the run.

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

`nisse run close --me <session> "<reason>"`, for the run's keeper.
The reason is the one `nisse next` gave with `close`.

```json
{"issue": 14, "url": "https://github.com/owner/tally/issues/14",
 "closed": true, "reason": "the phase has ended"}
```

`closed` is false when the run was closed already with its reason
written. Then `reason` is the one written the first time.

## `nisse log --json`

`nisse log <event> [name=value ...]`. The events and their fields
are under "The run issue" below.

```json
{"issue": 14, "written": true,
 "entry": {"event": "landed", "slice": "commands-1", "pr": 12,
           "commit": "0123abc", "cost": 4.2}}
```

`written` is false when the same entry is the newest one already,
and for a `stop` when the run has been told to stop before. A `pr`
entry is `nisse finish`'s to write: `nisse log pr` is refused.

## `nisse next --json`

`nisse next --me <session> --helper <none|working|idle|stuck|failed|limit>
--usage <ok|limit:<when it lifts>>`, for the run's keeper. It prints
one JSON object with or without `--json`, when it stops too, and it
changes nothing. `--helper` is what the keeper sees of the helper's
session: `none` when there is none, `stuck` when it waits on a
question nobody will answer, `limit` when a usage limit cut it off.
The time a limit lifts is given as the session's figures have it:
ISO 8601, or seconds since 1970.

The answer is one action, of eight.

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

```json
{"action": "land", "slice": "commands-1", "pr": 12,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a"}
```

`commit` is the head of the pull request. It is the commit `finish`
or `park` logged, and its checks are green: every one has ended,
none failed, and one at least passed. The gate of `nisse land` has
been asked about it too, apart from whether main has moved on: a
green pull request that `land` would refuse is never answered with
`land`. A parking adds `parks`, as `"parks": "commands"`, with the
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

Checks failed on work that passed them where it was built, so the
failed jobs are run again, once for a commit, a parking's too. `rerun` holds a call
for `gh api -X POST` for each workflow run of the repository's that
holds a failed job. It is never answered for a commit that `land`
made in bringing a branch up to date with main. For up to 10
minutes after the `rerun` entry, while each failure seen ended
before it, the answer is `wait`.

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
{"action": "wait", "why": "the checks of pull request 12 are running",
 "wake": "2026-12-09T10:14:00Z", "minutes": 10,
 "slice": "commands-1", "pr": 12}
```

`wake` is when the keeper runs `nisse next` again, and `minutes` is
how far off that is, rounded up: 50 under a working helper, 10 while
checks run or have yet to start, 5 while a helper with no slice in
flight ends its turn. Two waits are for GitHub to catch up: up to 5
while its listing does not name a pull request opened a moment ago,
and 1 while it has not said whether a green pull request can be
merged. While usage is at a limit the wake is when it lifts. `slice`
is given when a slice is in flight, and `pr` once its pull request
is found.

```json
{"action": "close", "reason": "the helper of commands-1 reports that the task or the environment is broken: CI will not start",
 "slice": "commands-1", "pr": 12}
```

`reason` is one line, for `nisse run close` to write. `slice` and
`pr` are given when the run closes over a slice in flight.
`instead_of` is given, as `"instead_of": "review"`, where a complete
kit would have the analyst look, after two flagged landings in a
row: until that is built the run closes there. A close for nothing
being ready adds `held`, as `[{"module": "history", "why": "it is
parked"}]`, with every module that waits. A close for a run whose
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
that is not `finish` giving up.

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
 "opened": true}
```

`opened` is false when the pull request was open already. `commit`
is the head of the pull request. A branch that an earlier pull
request left behind starts again from main when main holds all of
it, and is kept, with a new pull request, when it holds work main
lacks.

## `nisse begin --json`

`nisse begin <slice>`, for a helper, as its first step. It puts the
helper's checkout on the slice's branch and gives the slice's
details, copied from its module doc.

```json
{"slice": "history-1", "module": "history", "kind": "design",
 "title": "the design of history", "size": "S",
 "branch": "nisse/history-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "commits": 0,
 "done_check": "python3 -m unittest tests.test_history",
 "choices": "park",
 "must_read": ["CLAUDE.md", "docs/modules/history.md", "docs/RULES.md"],
 "sources": ["docs/sources/first-plan.md#looking-back"],
 "acceptance": ["1. WHEN a count changes, ..."]}
```

`commits` counts the commits of work on the branch, beyond its first
one, and is null where the clone's history is too short to tell.
`choices` is the run's setting, `park` or `decide`, and empty where
no run's settings can be read. The lines for a person say what it
means for a choice about what the user sees, and give a design
slice no done-check: it builds nothing for one to prove yet.
`must_read` names the files that are there. `sources` is the
module's, for a design slice, and empty for any other. `acceptance`
is every line under the module doc's Acceptance heading, as written:
the lines for a person leave them out, and say where they are, when
there are more than 30.

## `nisse finish --json`

`nisse finish`, for a helper on its slice's branch, once the slice
is built. In turn, and stopping at the first that fails: what
`nisse land` would refuse in the slice's diff, the project's quick
check, its full check, the module's done-check, and the docs. For
the docs it writes the slice as `landed` and the module's new state,
sets `review: true` on each module that the slice's entry under
Built names on an `affects:` line, writes the index and runs the
docs check. Then it commits everything, pushes the branch, writes
what it found into the pull request's body, and writes the `pr`
entry.

```json
{"slice": "commands-1", "branch": "nisse/commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "pushed": true, "logged": true, "state": "building",
 "review": ["first-count"],
 "checks": [{"step": "quick check",
             "command": "python3 -m unittest discover -s tests -t .",
             "exit": 0, "seconds": 0.4, "output": ""}]}
```

`state` is the module's, as the docs now say. `review` names the
modules this call marked to be looked over. `checks` holds the quick
check, the full check and the done-check, in that order. `exit` is
null for one that was not run: the project names none, the
done-check is a trial's (`trial:<name>`), or the slice is a design
slice, which builds nothing for a done-check to prove. `pushed` is
false when GitHub had the commit already, and `logged` is false when
its `pr` entry was written before. Run again with nothing changed,
it runs no check: both are false and `checks` is empty. With no run
open the work is pushed all the same; then the exit code is 2,
`logged` is false, and `stopped` and `fix` are added.

```json
{"slice": "commands-1", "branch": "nisse/commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "failed": "full check", "times": 2, "deferred": false,
 "checks": [{"step": "full check",
             "command": "python3 -m unittest discover", "exit": 1,
             "seconds": 0.4,
             "output": "/tmp/nisse-session_02/full-check.txt"}]}
```

A step that fails gives this, with exit code 1, and nothing is
committed or pushed. Docs that fail their check are put back as they
were. `failed` is `rules`, `quick check`, `full check`, `done-check`
or `docs`. `checks` holds the checks that
were run, the failed one last. `times` counts that step's failures
in a row, for this slice in this session: a pass sets it back. At
the third the exit code is 2, `deferred` is true, and `stopped` and
`fix` say to report it with `nisse blocked`, which defers the slice. From then on `finish` runs nothing in
that session and gives `slice`, `branch`, `failed`, `deferred`,
`stopped` and `fix`.

The pull request's body keeps what `nisse open` wrote. Under the
line `<!-- nisse finish -->` stands what the newest `finish` found:
the commit, each check with its command, the last lines the
done-check printed, and what the docs now say.

An `affects:` line stands in the slice's entry under Built, as
`affects: history, look-back`. It names the other modules whose
ground the slice changed, each by the name of its doc. A name that
is no other module is a failure of the docs step.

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
green checks, the two steps and a branch up to date with main.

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
| `updated` | 0 | main had moved on, so GitHub was asked to bring the branch up to date. `commit` is its new head, there is no `merge`, and nothing is merged: the checks run again, and `nisse next` says when to look |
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
own state. `nisse finish` asks these of a helper's work before it
is pushed, as its `rules` step, apart from the mark, which it sets
itself.

The head that GitHub makes when it
brings a branch up to date is taken for the finished commit when it
is a merge of that commit with main that holds just what git's own
merge of the two gives.

Where GitHub will not merge though nothing has moved, as with merge
commits switched off or a rule on main, `land` stops with exit code
3, and `stopped` and `fix`: asked again it would get the same
answer.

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
`## Parked by nisse park`, and writes the `parked` entry.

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
while it changes nothing but module docs and the index.
The checkout is not touched. It is landed with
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
              "tidy_model": "<id>", "effort": "high", "leave_alone": []}}
```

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
no other way: `commands-01` is refused. `pr` is
a pull request's number and `cost` is in dollars; both are kept as
numbers. Any other field is text on one line. `at` and `by` are not
fields: they are when GitHub got the entry, and who wrote it.

| Event | Written by | Names |
|---|---|---|
| `opened` | `nisse run open`, and nothing else | `keeper`, and `main`: the commit main was at |
| `started` | the keeper, with `nisse log`, once the helper's session is started | `slice`, `session`, `title` |
| `pr` | `nisse finish`, for each finished push. `nisse land` too, for the head GitHub made when it brought a branch up to date with main | `slice`, `pr`, `commit`: the commit pushed, whole. From `land`, `main` as well: the commit of main that was merged in |
| `flagged` | fixed when it is built | |
| `sent_back` | the keeper, with `nisse log`, once the helper is told | `slice`, `commit`: the head it was told about |
| `rerun` | the keeper, with `nisse log`, once the failed jobs are asked to run again | `slice`, `commit` |
| `landed` | `nisse land`, once for a slice. The keeper adds the cost in an entry of its own, with `nisse log landed` | `slice`. From `land`: `pr`, `commit`, the head that was checked, and `merge`, the commit main has for it. From the keeper: `cost` |
| `deferred` | the keeper, with `nisse log`, when `next` says `defer` | `slice`, `why` |
| `parked` | `nisse park`, for the helper's parking. `nisse land` too, once it has merged it | `slice`, `pr`, `commit`, the parking, and `question`; `kept` where work was in hand. From `land`: `pr`, `commit` and `merge` |
| `blocked` | `nisse blocked`, and nothing else | `slice`, `what`, `commit`, the work in hand; `pr` where one is open; `step` where `finish` gave up there |
| `recovered` | the keeper, with `nisse log`, once the fresh helper is started | `slice`, `session`, `title` |
| `taken` | `nisse run take`, and nothing else | `keeper`, the new one, and `from`, the one before |
| `stop` | any of the owner's conversations, with `nisse log stop` | nothing |
| `closed` | `nisse run close`, and nothing else | `reason` |
