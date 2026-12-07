# Changes agreed for the third draft

Status: to do. Written 8 December 2026 after three independent reads
of the second draft. This file is a work order, not a log: any
conversation can apply it to `PLAN.md` and `docs/modules/` from this
file alone. Delete it when the last item is applied.

## The owner's decisions (8 December 2026)

| # | Decision |
|---|---|
| D14 | The analyst is not a nisse. A script measures every slice and flags trouble; a flagged helper explains itself briefly before it ends; fixes reach the next helper through the repository in a normal pull request. Figures come in the return report and on demand. This replaces D2 |
| D15 | Designs are written one phase ahead. Every module gets a stub up front; full designs only for the next phase. Each run ends by designing what comes next, and its questions reach the owner as tap questions in the return report. This replaces D8 |
| D16 | Antikron is adopted early, right after the first end-to-end version works: the kit plus a header on its existing module docs, nothing else changed. Each change is still listed with its reason and asked first (D5) |
| D17 | A separate "adapt" part, alongside start, brings an existing plan or project in line with this way of working |
| D18 | Material more detailed than a stub, or a plan too extensive for the format, is kept whole on a reference shelf and pointed to, never squeezed in or thrown away |

## What the review settled about the oldest assumptions

| Assumption | Verdict | Why |
|---|---|---|
| A lasting keeper conversation | holds, kept thin, one per run | only a conversation can start sessions; session chains have a depth limit; CI events need a live session; cheap steps belong in a small context |
| Helpers one at a time | holds | the binding limit is usage, not time; parallel work adds collisions only |
| A separate analyst | does not hold | it catches outliers, not waste every slice shares; reading a helper's record costs a fifth to a third of a slice; nobody acts on a daily report; notes to the next helper are live tuning by a side door |
| Pull requests with CI as the gate | holds | CI on the exact commit is the one check a helper cannot fake |
| Keeper and helper as separate conversations | holds | a subagent or workflow is lost on a restart and has a five-minute cache |
| Several kinds of nisse | four conversations: start, adapt, keeper, helper. The reviewer stays a subagent inside the helper | |

## Changes by part

### PLAN.md

1. Parts table: remove `analyst`; add `adapt`. Add a `phase` and build order that the scripts read from front matter, not from this file.
2. Phases: 0 spikes · 1 the core (doc-model and the whole toolkit, including `run`, `log`, `measure`, `report`) · 2 a thin slice end to end on a throwaway fixture repository · 3 adopt antikron, minimal, and run a real trial on one module · 4 start for new projects · 5 the rest of adapt (align, convert, kit upgrade, the shelf) · 6 roll-out.
3. Measures, replace with ones that can be computed and cannot be gamed:
   - cost per built module, over every conversation that touched it (not per slice: thinner slices would flatter it);
   - share of usage spent on slices that did not land;
   - first-attempt pass of the local full check (CI green is near 100% by construction);
   - cold rebuilds and their causes;
   - defects found later, each tied to its module in `docs/QUEUE.md`;
   - drop "share of steps that re-read context" (every step does) and "modules landed per run" (it is the setting).
4. Principle 3 becomes: one slice, one helper, one pull request, always. No warm reuse for a next slice.
5. Principle 9: a change is judged by the one low-variance counter it targets (must-read tokens, full-check runs per slice, repeated reads, cold rebuilds). Cost is compared only on repeated fixture runs, five a side. Production figures are medians with range and count, and no verdict under twenty slices a side.
6. Record D14–D18. Mark D2 and D8 superseded.
7. State one next step at the top, so a fresh conversation told "continue" knows what to do.

### doc-model.md

1. Front matter adds: `phase`, `order`, `approved` (date), `files` (globs the module owns), `sources` (shelf files), and a `kind` per slice (design, build, fix, pin, garden, release). `done_check` is a command, or `trial:<name>` for a part that only a run can prove.
2. States, defined once. Module: stub, designed, approved, building, built, parked. Slice: todo, landed, deferred. "In flight" is never written to a file: it is read from the run issue and the open pull request.
3. `designed` to `approved`: a design slice sets `approved` itself when it leaves no blocking question; otherwise the pull request that writes the owner's answers does.
4. The docs check never writes. `nisse finish` sets `review: true` on modules a slice lists under `affects:`, inside the same pull request.
5. The shelf (D18): `docs/sources/` holds the owner's original material whole: a long plan, notes more detailed than a stub, anything too extensive for a module doc. It is reference, never instruction, exempt from caps, never in the must-read, never edited by a helper. A module's Map points to the file and section. Where it and a module doc disagree, the module doc wins or a question is raised.
6. Stubs for every module; full designs one phase ahead (D15).
7. Settings: stable ones in `docs/NISSE.md` (name, the setup, quick and full commands, extra sections, publish steps). A run's answers live in the run issue.
8. Fix: Map paths relative (`../RESEARCH.md`); the placeholder rule ignores code spans and the state word `todo`; acceptance lines name their checks by the time a module is built; drop the word "profile".
9. Add the nisse repository's own `CLAUDE.md`, and the rest of its project documents in Phase 1.

### toolkit.md

1. Specify the run issue: found by its `nisse-run` label and open state; each entry is a comment with one human line and one fenced JSON line; a fixed list of events (opened, started, pr, flagged, sent_back, rerun, landed, deferred, parked, recovered, closed). It names the one keeper; `nisse next --me <session>` refuses anyone else, and `nisse run take` hands over.
2. The script cannot see sessions, so the keeper passes what it sees: `nisse next --helper <idle|working|failed|limit|none> --usage <allowed|limit:<reset>>`.
3. `next` gets an action for every state: `recover` (helper dead or stopped without a result: start fresh on the pushed branch; two tries, then defer), `conflict` (send back to rebase), `not_checked` (stop), `ask_owner` whenever nothing is ready and nothing is in flight, `design_ahead` at the end of a run (D15), `close`.
4. New subcommands: `nisse begin <slice>` (run by the helper: makes the branch, checks the hooks are live, prints the brief), `nisse park`, `nisse report` (the figures, no model), `nisse run take`.
5. The gate in `land`, beyond green check runs on the exact commit: the diff may not touch the kit, `.claude/`, `CLAUDE.md` or CI workflows unless the slice's kind allows it; the module's done-check must be part of what CI ran.
6. Kit integrity: a version stamp and checksums verified by `nisse check`.
7. Measurement (D14): `nisse finish` and the Stop hook parse the helper's own record and post a fixed table to the pull request: steps, tokens by kind, peak context, repeated reads, full-check runs and failures, largest tool outputs, cold rebuilds, reviewer cost. `nisse next` flags a slice when a counter passes its ceiling, or its cost per changed line passes twice the median once five slices exist.
8. Sizes in numbers: S up to about 150 changed lines, M up to about 400, L more (start tries to split).
9. Order and phase come from front matter. `SCHEMA.md` is fixed when the last subcommand lands.
10. Queue intake: defect lines in `docs/QUEUE.md` that name a module become fix slices when the run's settings allow.

### helper.md

1. One slice per helper, always. A helper is woken again only to fix its own red pull request or a conflict.
2. Its first message is short: its name, the slice, and "run `tools/nisse/nisse begin <slice>`". The brief reaches it from the script, unparaphrased.
3. The hooks act on the branch name (`nisse/…`), not on a marker the helper makes. `begin` confirms they are live, else `nisse blocked`.
4. The review: a hook records that the reviewer ran and on which diff. State plainly that the review is a quality aid and that the gates are CI and the protected paths. Skip it for garden and docs-only slices.
5. A flagged slice: `finish` asks the helper for five lines in the pull request: what cost most, and which missing fact would have prevented it. It fixes a wrong Map entry itself, in the same pull request.
6. Slice kinds add `release`. The keeper's "May do" uses the same list.
7. No rule about check loops is added yet. The tables will show whether one is needed (principle 9).

### keeper.md

1. One keeper per run. It hands over to a fresh conversation when the script says its context has grown past a set size.
2. It schedules a check-in before starting a helper, every 50 minutes while one is in flight (liveness, and inside the cache hour), none during a limit wait.
3. The watchdog is the script's flags, not the keeper's judgment. A model is called to diagnose only for a helper that died, on the table and the tail of its record.
4. Publishing: helpers lack the owner's connectors, so after a landing the keeper runs the project's publish steps through a subagent, and the return report's "to try" link comes from that.
5. The close of a run: design-ahead slices for the next phase; then `nisse run close` opens one pull request with the medians and any deferred states and lands it through the same gate; then the return report, with at most three proposals written by one pass over the tables, each a tap question.
6. Settings: "Designs before building" is replaced by D15. "May do" lists design, build, fix, pin, garden, release. Add "From the queue this run" (several).
7. The keeper skill's description must keep it from triggering in a helper, since account skills load there too.

### analyst.md

Delete. Its measurement moves to `toolkit`, its diagnosis to `helper` and `keeper`, its learning method to `trials`.

### start.md

1. Scope is new projects only: an idea or a rough plan. Convert and check-up move to `adapt`.
2. Stubs for every module, full designs for the first phase only (D15).
3. A long plan goes onto the shelf whole, and each stub's Map points to its part of it (D18).
4. Docs-only pull requests get a quick path in the CI it writes.
5. The owner creates the throwaway fixture repository; a session cannot.

### adapt.md (new, D17)

A skill beside start, `nisse-adapt`, for anything that already exists. Levels, each asked for by the owner and each listing its changes with reasons before making them:

1. **Adopt:** the kit, a header on existing module docs, `docs/NISSE.md`. Nothing else changes. The project keeps its own rules, including its reading rule.
2. **Align:** score against the rubric and propose each change as a tap question with its reason and figure. For antikron, the list in the second draft's `start.md`.
3. **Convert:** for code nobody has mapped: a verified map, zones, pin tests before change.
4. **Re-plan:** a change of direction.
5. **Upgrade the kit** to a newer version.
6. **Shelve:** take a plan too extensive for the format, keep it whole in `docs/sources/`, and distil stubs that point back to it.

### trials.md

1. `depends: []`. The spikes come first and depend on nothing.
2. New spikes: S9 can a hook or script read the helper's own record in a cloud session · S10 does `create_session` with a set branch put the helper on it before the session-start hook runs · S11 can a keeper read a helper's state, message it when idle, and interrupt it · S12 is a pull-request event delivered to a keeper that did not open the pull request.
3. Each spike names its fallback. S1 no: the brief carries the instructions. S3 or S12 no: the 50-minute check-in is the only wake. S6 or S9 no: measure minutes and CI attempts only. S7 no: unattended running is not possible; stop.
4. Phase 3 trial: antikron adopted, one module built, compared with the old figures per module.
5. Removal tests use repeated fixture runs, five a side.

### PLATFORM.md

Add F13: one session can create, message, interrupt, rename and read the events of another, and schedule a message to itself; messages reach a working session only at its turn end. Add the new spikes. Note that how cached reads count toward limits is undocumented and cannot be measured directly.

### IDEAS.md

I19–I22 follow D14. I33 and I34 follow D15. Add I41 (adopt early), I42 (an adapt nisse), I43 (the shelf).
