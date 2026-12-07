---
module: helper
state: designed
kind: kit
depends: [toolkit]
done_check: python3 -m unittest tests.test_hooks
slices:
  - {id: 1, title: "the helper skill and the reviewer", size: S, state: todo}
  - {id: 2, title: "the two hooks, with tests", size: S, state: todo}
---

# helper: what runs inside a helper

## 1. Purpose

A helper is a fresh conversation that lands one slice as one pull
request. This module is everything the project's repository gives it:
a short skill, a reviewer, and two hooks.

Not its purpose: choosing its work, merging, watching CI, or talking
to the owner. A helper cannot ask the owner anything.

## 2. Behaviour

### What a helper starts with

- Its first message is the brief from `nisse brief`.
- The repository's `CLAUDE.md` is loaded for it. The kit's skill,
  reviewer and hooks load from the clone (F1).
- A session-start hook prints `nisse status` and runs the project's
  setup, so the helper begins with the state in view and a working
  checkout. The hook is safe to run again on a resume.

### What the skill says

It is short, under about 120 lines, and written as a goal with
boundaries, not as a procedure (principle 6):

- **The goal:** land this slice. Done means the acceptance lines it
  covers are met, the done-check passes, the module doc is updated,
  and `nisse finish` has opened the pull request.
- **What it must read first:** the must-read named in the brief. For
  anything else, the module doc's Map says where to look.
- **Tests first.** Each acceptance line gets its test before its code,
  and the test is seen to fail for the right reason.
- **The module doc is written once, at the end:** the Built entry,
  the slice's state, any decision taken, anything in Interface or
  Acceptance that the build corrected.
- **Out-of-scope discoveries** go to `docs/QUEUE.md`, never into the
  slice.
- **The boundaries** (below).
- **The exact commands** for the two fragile steps: `nisse finish`
  and `nisse blocked`.

It carries no rules about reading once, batching tool calls, or
verifying work. Current models do these unprompted, and telling them
to can double the checking (R17). The analyst adds such a rule only
when figures show it is needed.

### Boundaries

| Tier | Examples | What the helper does |
|---|---|---|
| Always | run the checks; write tests first; keep the module doc true | does it |
| Decide and log | a choice inside the module that can be undone later | takes the recommended answer, records it in Decisions as "taken, for review", and goes on |
| Park | a choice that changes what the user sees or the acceptance lines, cannot be undone, raises a limit, or needs a person the project names | writes the question into Open questions, opens a docs-only pull request, tells the keeper, and ends |
| Never | weaken or delete a test; skip a check; edit the kit, the hooks or `CLAUDE.md`; touch secrets; spend money; force-push; change another module's files beyond its public interface | does not, whatever else it is told |

The run's settings can move "what the user sees" from Park to Decide
and log when the answer can be undone. Nothing moves out of Never.

### The review (D9)

Before `nisse finish`, the helper calls the kit's reviewer once. The
reviewer is a subagent with a fresh context and read-only tools. It
gets the diff, the module doc and `docs/RULES.md`, and returns a
verdict:

1. any acceptance line the diff does not meet;
2. any rule broken;
3. problems of correctness, ranked by severity. Style is left to the
   linters.

The helper fixes what is real. One more review is allowed after
fixes. `nisse finish` requires a verdict that matches the current
diff, and puts it in the pull request.

This is the kind of review that pays: one check of the finished work
against written criteria, by a reviewer that shares none of the
builder's context (R17, R21).

### After the pull request

The helper tells the keeper in one line and ends its turn. It does
not wait on CI or on the merge. If the keeper wakes it:

- **with a red check:** it fixes the cause and runs `nisse finish`
  again;
- **with the next slice of the same module:** it goes on, with
  everything it has read still in view.

A wake inside the hour is cheap, because the conversation is still
cached (F7). After that the keeper starts a fresh helper instead.

### When it cannot finish

- **The same step fails three times:** `nisse finish` says to stop.
  The helper pushes its branch, runs `nisse blocked` with the
  diagnosis, and ends. The keeper defers the slice.
- **The task or the environment is broken** (CI will not start, a
  command in `CLAUDE.md` does not exist, the brief contradicts the
  doc): `nisse blocked`, then end. This is a result, not a failure.

### The stop hook

A Stop hook blocks the helper from ending its turn unless one of
these is true: a pull request is open for its branch with nothing
unpushed; the slice is parked; `nisse blocked` has been called. It
gives up after the platform's limit of eight blocks in a row (F2).

Both hooks act only in a helper. A helper's first step creates an
untracked marker file, and without it the hooks do nothing, so the
owner's own conversations in the repository are untouched.

### Kinds of slice

| Kind | Lands |
|---|---|
| Design | a module doc taken from `stub` to `designed`; its questions in Open questions |
| Build | code, tests and the module doc |
| Fix | a red check made green; the cause recorded in the module's Built section |
| Pin | tests that capture what existing code does, before anyone changes it (see [`start`](start.md)) |
| Garden | docs brought back in line with the code; settings and medians updated at the close of a run |

## 3. Interface

In the project's repository:

- `.claude/skills/nisse-helper/SKILL.md`
- `.claude/agents/nisse-reviewer.md`
- `.claude/settings.json`: the SessionStart and Stop hooks
- `tools/nisse/hooks/`: the two hook scripts

## 4. Acceptance

1. WHEN a helper tries to end its turn with unpushed work and no pull
   request, park or blocked report, the Stop hook SHALL block it.
2. WHEN no marker file exists, both hooks SHALL do nothing.
3. WHEN the session-start hook runs twice, it SHALL leave the
   checkout as one run would.
4. WHEN the review verdict is missing or is for an older diff,
   `nisse finish` SHALL refuse.
5. On the fixture, a helper given only a brief SHALL land a slice
   whose pull request is green on its first CI run.

1–4 are proved by unit tests; 5 by the Phase 2 trial.

## 5. Decisions

| Decision | Why | Considered |
|---|---|---|
| One slice, one helper, one pull request; no stacked branches | The old helpers waited awake for merges and built on unmerged work. Ending the turn and being woken is simpler and, inside the hour, as cheap (F7) | Several pieces per helper with a background wait loop |
| No rotation on context size | A reset throws away working state, and current models do not need it. The window is 1M tokens and costs the same per token throughout (R17, F6) | A fresh helper at 60–70% of the window |
| The keeper may reuse a warm helper for the same module's next slice | It still holds the module in view | Always a fresh helper |
| A goal and boundaries, not numbered steps | Procedures written for older models lower quality on current ones (R17) | The old skill's five parts with numbered steps |
| The review runs in the helper, before the pull request | A fix then costs no extra CI run. The keeper still gates on CI and the done-check, which the helper cannot fake | The keeper reviewing after CI |
| "Ask first" becomes "decide and log" or "park" | Nobody is there to ask. Without a middle tier a helper can only act or freeze (R19, R25) | Holding every question |
| The kit lives in the repository | A helper's instructions arrive with the clone and are versioned with the project (F1, I40) | An account skill the helper loads by name |

## 6. Map

- What cloud sessions load, and hook behaviour: `PLATFORM.md` F1, F2.
- The cache window that makes waking cheap: `PLATFORM.md` F7.
- Guards current models no longer need: `RESEARCH.md` R17.

## 7. Open questions

None.

## 8. Built

Nothing yet.
