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
                      "may_do": ["build", "fix"], "queue": ["store: a count written as 3.0 is refused"],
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
              "may_do": ["build", "fix"], "queue": ["store: a count written as 3.0 is refused"],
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

## `nisse manifest --json`

```json
{"file": "tools/nisse/MANIFEST", "written": false, "files": 9}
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
| `queue` | the defect lines of `docs/QUEUE.md` the run takes in, each whole | none |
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
| `opened` | `nisse run open`, and nothing else | `keeper` |
| `started` | the keeper, with `nisse log` | `slice`, `session`, `title` |
| `pr` | `nisse finish` | `slice`, `pr`, `commit` |
| `flagged` | fixed when it is built | |
| `sent_back` | fixed when it is built | |
| `rerun` | fixed when it is built | |
| `landed` | `nisse log` | `slice`, and what is known of `pr`, `commit` and `cost` |
| `deferred` | fixed when it is built | |
| `parked` | fixed when it is built | |
| `blocked` | fixed when it is built | |
| `recovered` | fixed when it is built | |
| `taken` | `nisse run take`, and nothing else | fixed when it is built |
| `stop` | any of the owner's conversations, with `nisse log stop` | nothing |
| `closed` | `nisse run close`, and nothing else | `reason` |
