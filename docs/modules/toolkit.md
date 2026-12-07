---
module: toolkit
state: designed
kind: tool
depends: [doc-model]
done_check: python3 -m unittest discover tests
slices:
  - {id: 1, title: "check, index, status, measure", size: M, state: todo}
  - {id: 2, title: "next and brief", size: M, state: todo}
  - {id: 3, title: "finish and land, on GitHub's REST API", size: M, state: todo}
  - {id: 4, title: "run and log: the run issue", size: S, state: todo}
---

# toolkit: the `nisse` command

## 1. Purpose

One command, `nisse`, that does everything in a run that needs no
judgment: checking the docs, choosing the next slice, writing the
brief, finishing a slice, landing a pull request and keeping the run's
log. The keeper and the helper run it and act on what it prints
(principle 1).

Not its purpose: building, reviewing or deciding anything about the
product. It also cannot start or message conversations: only a
conversation's own tools can, so the keeper does that on its word.

## 2. Behaviour

It is Python 3 with no dependencies, in `tools/nisse/` of each
project. It reads the module docs' front matter, git, and GitHub
through `gh api` (REST only: GraphQL is blocked in cloud sessions,
F9). Every subcommand can be run twice safely. Output is short:
at most about 40 lines, with detail written to a file whose path is
printed. Every failure says what went wrong and what to do next.

| Subcommand | Used by | Does |
|---|---|---|
| `nisse check` | helper, CI | the docs check (see [`doc-model`](doc-model.md)), then the project's quick checks |
| `nisse index` | `finish` | regenerates `docs/INDEX.md` from the module docs |
| `nisse status` | everyone; the session-start hook | one screen: the run, what is now and next, what is parked, the last landing |
| `nisse next` | keeper | decides the keeper's next action and prints it as JSON |
| `nisse brief <slice>` | keeper | writes a helper's first message from the module doc |
| `nisse finish` | helper | quick checks, the full check, the done-check, the docs check, the index, the commit, the push and the pull request |
| `nisse land <pr>` | keeper | proves the pull request is safe to merge and merges it |
| `nisse run open` / `close` | keeper | opens or closes the run issue |
| `nisse log <event>` | keeper, helper | appends one entry to the run issue |
| `nisse blocked "<what>"` | helper | reports a broken task or environment to the run issue |
| `nisse measure` | start, analyst | sizes of the docs and the must-read; changed lines per landed slice |

### `nisse next`

It reads the run's settings and entries from the run issue, the module
docs on `origin/main`, and the open pull requests. It prints exactly
one action:

| Action | When |
|---|---|
| `land` | a slice's pull request has a green run on its head commit |
| `send_back` | a slice's pull request is red on its merits, with attempts left |
| `rerun` | a red run that passed locally and has not been rerun yet |
| `wait` | a helper is working, or a run is in progress |
| `start` | nothing is in flight and a slice is ready |
| `ask_owner` | every remaining module is parked or deferred |
| `stop` | the run's number of modules is reached, the run is switched off, or a limit in the settings is met |

A slice is ready when:

- its module is `approved` or `building`;
- the modules it depends on are `built`;
- its module is not parked, deferred, left alone by the settings, or
  marked `review: true`.

Modules are taken in the order of `docs/PLAN.md`. A module marked
`review: true` gets a design-review slice first.

### `nisse brief`

The brief is copied, never composed:

- the slice: its module, title and kind;
- its goal and what done looks like: the acceptance lines and the
  done-check;
- the branch to work on: `nisse/<module>-<slice id>`;
- the must-read, by path;
- any notes the analyst added to the run for this project (see
  [`analyst`](analyst.md)).

### `nisse finish`

In order, stopping at the first failure:

1. the quick checks;
2. the project's full check, which is exactly what CI runs;
3. the module's done-check, whose command and last lines of output
   are kept as evidence;
4. the docs check, after regenerating the index;
5. the review verdict for the current diff is present (see
   [`helper`](helper.md));
6. the commit, the push, and the pull request, whose body carries the
   evidence and the verdict.

It counts failed attempts in an untracked file. At the third failure
of the same step it prints "stop: defer this slice" with the
diagnosis to report. That limit is enforced here, not shown to the
helper in advance (R22).

### `nisse land`

1. Finds the check runs on the pull request's head commit. Not all
   green: it prints the failures, one line each, and stops.
2. No run at all after 20 minutes: it prints `not_checked`. Nothing
   merges unchecked.
3. `main` has moved: it updates the branch through the API and
   prints `wait`.
4. Merges with the head commit's hash as a guard, so a commit pushed
   after the checks ran cannot be merged. Deletes the branch.
5. Logs the landing.

## 3. Interface

`nisse <subcommand> [args] [--json]`. Exit codes: 0 done, 1 a check
failed, 2 stop and report, 3 the environment is broken (GitHub not
reachable, no CI). The JSON forms are fixed in `tools/nisse/SCHEMA.md`
when slice 2 lands.

## 4. Acceptance

1. WHEN two slices are ready, `nisse next` SHALL choose by plan order
   and SHALL give the same answer every time for the same state.
2. WHEN a helper is in flight, `nisse next` SHALL never print `start`.
3. WHEN the head commit of a pull request has changed since its
   checks ran, `nisse land` SHALL refuse to merge.
4. WHEN no check run exists for the head commit, `nisse land` SHALL
   print `not_checked` and SHALL NOT merge.
5. WHEN the full check fails, `nisse finish` SHALL NOT commit, push or
   open a pull request.
6. WHEN run twice with nothing changed, `nisse finish` and
   `nisse land` SHALL do nothing more the second time.
7. Every failure message SHALL name the file or step, the rule, and
   the fix.
8. No subcommand SHALL call GitHub's GraphQL API or change a
   repository's settings.

Each is proved by unit tests against a fixture repository and
recorded API responses. No model is needed to test the toolkit.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| The control decisions are code | The same state always gives the same action. The keeper's wakes shrink to one command. The best-performing loops keep no model in the control path (B1) | A keeper skill that reasons through an ordered list on every wake |
| Vendored into each project, not installed on the machine | A helper's clone always has the version the project was set up with (F1, I40) | A package installed by a setup script |
| REST through `gh api` only | `gh pr` and `gh issue` use GraphQL, which the cloud proxy refuses (F9) | `gh pr checks --watch`, `gh pr merge --auto` |
| The keeper merges; no auto-merge | Auto-merge needs a repository setting and GraphQL, and a cloud session can change neither (F9) | Auto-merge on GitHub Pro |
| The retry limit sits in `finish` | Limits a model is shown do not change what it does; limits enforced outside it do (R22) | "Stop after three failures" in the helper's instructions |
| Python standard library only | Runs in any cloud container with no install step | Node; a compiled binary |

## 6. Map

- Blocked and allowed GitHub calls in cloud sessions: `PLATFORM.md`
  F9.
- Flaky-test handling behind `rerun`: `RESEARCH.md` R12.
- The merge calls the old nisse used successfully: the old skill's
  "Each time you wake" (REST `PUT …/pulls/N/merge`).

## 7. Open questions

None.

## 8. Built

Nothing yet.
