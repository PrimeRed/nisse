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
newest `landed` entry with the time GitHub gave it, and null before
the first landing. `others` numbers any further run issue that is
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
and for a `stop` when the run has been told to stop before.

## `nisse next --json`

`nisse next --me <session> --helper <none|working|idle|stuck|failed|limit>
--usage <ok|limit:<when it lifts>>`, for the run's keeper. It prints
one JSON object with or without `--json`, when it stops too, and it
changes nothing. `--helper` is what the keeper sees of the helper's
session: `none` when there is none, `stuck` when it waits on a
question nobody will answer, `limit` when a usage limit cut it off.
The time a limit lifts is given as the session's figures have it:
ISO 8601, or seconds since 1970.

The answer is one action. This kit knows four.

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
helper may use: those the module's `connectors` name, or none.

```json
{"action": "land", "slice": "commands-1", "pr": 12,
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a"}
```

`commit` is the head of the pull request. It is the commit `finish`
logged, and its checks are green: every one has ended, none failed,
and one at least passed.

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
{"action": "close", "reason": "the helper of commands-1 has stopped and left no finished push, and recovering a slice is not built into this kit yet",
 "instead_of": "recover", "slice": "commands-1", "pr": 12}
```

`reason` is one line, for `nisse run close` to write. `slice` and
`pr` are given when the run closes over a slice in flight.
`instead_of` is given where a complete kit would have answered
`send_back`, `rerun`, `recover` or `review`, and names which: until
those are built the run closes there. A close for nothing being
ready adds `held`, as `[{"module": "history", "why": "it is
parked"}]`, with every module that waits. A close for a run whose
issue is closed already adds `closed`: true when its reason was
written, and false when the issue was closed by hand and
`nisse run close` has still to write it.

A pull request whose finished push got no check in 20 minutes closes
the run as unchecked. The 20 minutes count from the `pr` entry. The
run closes too when its log says a slice is in flight and the docs
on main no longer name that slice as one to build, and when its log
holds a `closed` entry while its issue is still open.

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
is the head of the pull request.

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
 "must_read": ["CLAUDE.md", "docs/modules/history.md", "docs/RULES.md"],
 "sources": ["docs/sources/first-plan.md#looking-back"],
 "acceptance": ["1. WHEN a count changes, ..."]}
```

`commits` counts the commits of work on the branch, beyond its first
one, and is null where the clone's history is too short to tell.
`must_read` names the files that are there. `sources` is the
module's, for a design slice, and empty for any other. `acceptance`
is every line under the module doc's Acceptance heading, as written:
the lines for a person leave them out, and say where they are, when
there are more than 30.

## `nisse finish --json`

`nisse finish`, for a helper, as its last step, on the branch of its
slice. In order, and stopping at the first that fails: the quick
check and the full check that `docs/NISSE.md` names; the done-check
of the slice's module, for a build, fix, pin or release slice, and
of every other module whose files the diff touches; the doc updates,
and then the docs check and the kit's checksums on what they leave.
Then it commits what the checkout holds, pushes the branch, writes
the evidence into the pull request's text and a `pr` entry into the
run issue.

```json
{"finished": false, "slice": "commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "branch": "nisse/commands-1", "step": "full check"}
```

Exit code 1. `step` is the one that failed: `quick check`,
`full check`, `done-check` or `docs check`. Nothing was committed or
pushed. A step that fails for the third time in one session defers
the slice. That is exit code 2, with `stopped` and `fix` as for any
stop, the `step`, and `diagnosis`: the lines to report. The count is
kept outside the checkout, and it ends when a finish goes through.

```json
{"finished": true, "slice": "commands-1", "pr": 12,
 "url": "https://github.com/owner/tally/pull/12",
 "branch": "nisse/commands-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a", "again": false,
 "logged": true, "state": "building", "review": ["store"],
 "committed": true}
```

`commit` is the head it pushed. `state` is the module's state as the
doc updates left it: `building` once a build slice has landed,
`built` with the last slice, and after a design slice `approved`, or
`designed` while an open question blocks the build. `review` names
the modules it marked `review: true`: those that the lines the
branch added to the module's doc name after `affects:`. `committed`
is false when all the work was committed already. `again` is true
when nothing was left to do: the commit was pushed and logged
before. `logged` is false when no run is open: the work is pushed,
and no entry names it. A slice that has landed on main meanwhile
gives `{"finished": true, "slice": "commands-1", "landed": true}`.

## `nisse land --json`

`nisse land <pr> --me <session>`, for the run's keeper, once
`nisse next` has said `land`. It merges the pull request of a slice
only when all of this holds:

- its head is the commit `finish` logged;
- every check on that commit has ended, none failed, and one at
  least passed;
- a run of GitHub Actions behind those checks passed a step named
  `nisse done-checks`;
- the diff touches no protected path, and changes no module's
  `done_check` but that of a design slice's own module;
- the head leaves the slice as `landed` in its module's doc;
- the branch holds all of main.

The merge is a merge commit, guarded by the head commit. The
keeper's checkout is not touched, and the branch is left for GitHub
to delete.

```json
{"landed": true, "pr": 12, "slice": "commands-1",
 "commit": "0123abc0123abc0123abc0123abc0123abc0123a",
 "merged": "abc01230123abc0123abc0123abc0123abc0123a",
 "already": false, "tests_removed": 0}
```

`commit` is the head that was checked, and `merged` the commit main
got. `tests_removed` counts the lines the diff takes out of files
that hold tests. `already` is true when the pull request was merged
before: then nothing is merged, and the `landed` entry is written
where the log lacks it.

```json
{"landed": false, "action": "wait", "why": "main has moved on since its checks ran, so its branch was brought up to date with main and its checks run again",
 "wake": "2026-12-09T10:14:00Z", "minutes": 10, "pr": 12,
 "slice": "commands-1",
 "commit": "abc01230123abc0123abc0123abc0123abc0123a"}
```

Exit code 0. Main moved on and nothing conflicts, so GitHub merged
main into the branch. `commit` is the new head. A `pr` entry now
names it, so `nisse next` waits for its checks and then says `land`
again.

```json
{"landed": false, "action": "next", "why": "its checks on 0123abc are still running",
 "pr": 12, "slice": "commands-1"}
```

Exit code 1. Nothing was merged. The keeper runs `nisse next` again
and does what it prints. This is the answer when the head is not the
commit `finish` logged, when a check failed, still runs or is
missing, when a commit was pushed while the gate looked, and when
the pull request was closed without merging.

```json
{"landed": false, "action": "close", "reason": "pull request 12 of commands-1 changes CLAUDE.md, which only the owner's own conversations change, and sending a slice back is not built into this kit yet",
 "instead_of": "send_back", "pr": 12, "slice": "commands-1"}
```

Exit code 1. Nothing was merged, and the run closes over it:
`reason` is for `nisse run close` to write. `instead_of` is as for
`nisse next`. It is `send_back` for a protected path, a changed
`done_check`, a head that does not leave its slice `landed`, and a
conflict with main. Two closes have no `instead_of`: no check ran
the step `nisse done-checks`, which is a broken environment, and the
diff has more files than GitHub lists.

The protected paths are the folders `tools/nisse/`, `.claude/`,
`.github/workflows/` and `docs/sources/`, and the files `CLAUDE.md`
and `docs/NISSE.md`, each from the project's own folder and
whatever the case of its letters.

`nisse land <pr> --setup` is for start and adapt, with the owner
present. It lands a change from any branch of the repository,
protected paths too, through the same checks and the same guarded
merge, and only while no run is open. It writes no entry, and gives
no `slice`. Where the other form answers `next` it answers `retry`:
put right what `why` names, and run it again.

## `nisse done-checks --json`

For CI, as a step of this name. It runs the done-check of every
module whose `files` the diff against `origin/main` touches, each
command once.

```json
{"ok": false, "every": false,
 "ran": [{"module": "commands",
          "command": "python3 -m unittest tests.test_commands",
          "exit": 1, "seconds": 0.4,
          "output": "/tmp/nisse-session_02/done-check-commands.txt"}],
 "trials": []}
```

`ran` has one entry for each module checked. `output` is the file
that holds all a failed command printed, and is empty for one that
passed. `trials` names the modules whose `done_check` is
`trial: <name>`, as `[{"module": "first-count", "trial": "a week of
counting"}]`: a trial's write-up proves those, and nothing is run
for them. `every` is true when the diff cannot be read, as in a
clone with no `origin/main`: then every module that has files is
checked. A touched module that names no `done_check` fails.

## `nisse manifest --json`

```json
{"file": "tools/nisse/MANIFEST", "written": false, "files": 17}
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
a pull request's number, `cost` is in dollars and `tests_removed`
counts lines; all three are kept as numbers. Any other field is text
on one line. `at` and `by` are not fields: they are when GitHub got
the entry, and who wrote it.

| Event | Written by | Names |
|---|---|---|
| `opened` | `nisse run open`, and nothing else | `keeper` |
| `started` | the keeper, with `nisse log`, once the helper's session is started | `slice`, `session`, `title` |
| `pr` | `nisse finish`, for each finished push. `nisse land` too, when it has GitHub bring the branch up to date with main | `slice`, `pr`, `commit`: the commit pushed, whole or its first seven characters at least. From `land`, `commit` is the head GitHub made, and `was` the head before it |
| `flagged` | fixed when it is built | |
| `sent_back` | fixed when it is built | |
| `rerun` | fixed when it is built | |
| `landed` | `nisse land`, for each merge. The keeper too, with `nisse log`, for what the helper cost | from `land`: `slice`, `pr`, `commit` (the head that was merged), `merged` (the commit main got) and `tests_removed`. From the keeper: `slice`, and what is known of `pr`, `commit` and `cost` |
| `deferred` | fixed when it is built | |
| `parked` | fixed when it is built | |
| `blocked` | fixed when it is built | |
| `recovered` | fixed when it is built | |
| `taken` | `nisse run take`, and nothing else | fixed when it is built |
| `stop` | any of the owner's conversations, with `nisse log stop` | nothing |
| `closed` | `nisse run close`, and nothing else | `reason` |
