# The first phase's designs

Step 8. Helpers write the designs of the first phase, one design
slice for each of its modules, in build order, so that each design
sees the ones it builds on. They go through the machinery of any
run: this conversation keeps a run that may only design, and the
owner, who is here, answers the questions the designs raise. Later
phases stay stubs, unless the owner asks for the second phase too:
each run designs one phase ahead.

## Done

- The structure is on `main`, landed through the gate, and the
  settings on GitHub have been asked.
- The run is closed. Each module of the first phase has its design
  landed, and the owner's answers to its questions have landed too.
- `tools/nisse/nisse status` on `main` names a build slice of the
  first phase, or the owner has been told what holds each module of
  it that is not `approved`.

## The structure lands first

A helper's branch is cut from `main`, so the structure lands before
the first helper starts: the rubric's first pass, the landing and
the settings on GitHub, as [`rubric.md`](rubric.md) says. A run
lands nothing on a `main` that is red or unchecked, so then read the
checks of `main`'s newest commit:
`gh api repos/<owner>/<repo>/commits/main/check-runs --jq '[.check_runs[] | {name, status, conclusion}]'`.
Go on when every one has ended, none failed and one at least passed.
Still running: look again in five minutes, with `send_later`.

## The run's settings

Four are the owner's, asked in one call, the last three as a keeper
asks them:

| Setting | Answers, the recommended first | Give |
|---|---|---|
| How far | the first phase, with the count of its modules (recommended): each later phase is designed by the run before it, and sees what was built · where there is a second phase, the first two, with their count, offered as "Everything now" where there is no third. No more is offered: the kit writes no design more than one phase ahead of the phase being built | `leave_alone` with every module of a later phase than those |
| Model for building and review | the owner's choice, with no answer recommended. Offer the families that `create_session` takes, as its own description lists them, and this conversation's own model by its id (`get_session`). It writes and reviews the designs | `model=<family or id>` |
| Model for tidy-up | a lighter family than the one above (recommended), the nearest first · the same as above | `tidy_model=<family or id>` |
| Effort | high (recommended) · extra high · medium | `effort=high`, `xhigh` or `medium` |

`leave_alone` is given as `leave_alone=<module>,<module>`, or
`leave_alone=` where no module is left. The rest are fixed, and
none is asked: `may_do=design`, which with `leave_alone` holds the
run to those designs; `choices=park`, since the owner is here to
answer; and `queue=`. `modules=2` and `stop_at_phase_end=yes` build
nothing here: they are the keeper's recommended answers, so that
the first run shows them as last time, with the models and the
effort.

Then one message: the modules whose designs the run writes, in
their order, each with its sentence; that one helper at a time
writes each and lands it once its checks pass; that the questions
the designs raise come here when the run closes; and that nothing is
built. Ask "Start the designs?", with this in it word for word:

> Go is your word for everything this run does without you. It
> starts helpers, and it merges each pull request whose checks pass
> on GitHub. Nothing else is merged.

Answers: "Go" (recommended) and "Not now". Only "Go" opens the run:
the platform lets a session merge only on its owner's own word. At
"Not now", say that this skill goes on from here when asked again,
and stop.

## Keeping the run

`get_session` with no id gives your own session id. Run
`tools/nisse/nisse run open --me <your id>` with every setting
above. From here this conversation is the run's keeper: load the
skill `nisse`, the keeper's, with the Skill tool, and take a wake as
its "Each wake" says. Each wake after it, a check-in or an event of
a pull request, is that skill's, and so is the close. While the run
is open, do what that skill says and nothing besides. This
conversation keeps its name, `<Name>-start`.

The run closes once nothing it may do is left: the designs it may
write have landed, or one could not. Its reason then says that
nothing is ready, with why for each module. The close tells the
owner what landed, asks the designs' questions four at a time, and
lands the answers. Then come back here.

## What the designs leave

Bring `main` up to date and read `docs/INDEX.md` there, which gives
each module's state. A module of the first phase that is not
`approved`:

- `designed`: a question that blocks its build is still open.
  `tools/nisse/nisse answer --json` lists it. Ask it once more, as
  the close asked the others, and land the answer as it landed
  theirs. Left open again, it waits: say that the first run builds
  nothing that waits on it.
- a design `deferred`, or a module `parked`: the return report said
  why. Say it again in a line, and that the first run cannot build
  it, nor what depends on it, until that is put right.

Then the rubric's second pass, as [`rubric.md`](rubric.md) says.
