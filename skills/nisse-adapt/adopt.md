# Adopt: the kit and headers, nothing else changed

The smallest step that lets a keeper run a project that already has
a structure of its own. The project keeps its rules, its gates, its
reading order and its way of handing work over. If its instructions
say "read these four documents first", its helpers do, and what that
costs shows in the figures of its runs.

## Done

- Main holds the kit, a header on each module doc, `docs/NISSE.md`,
  `docs/INDEX.md` and two steps in CI, landed with
  `tools/nisse/nisse land <pr> --setup`, and its checks are green.
- `tools/nisse/nisse status` names what comes next.
- Every other file is as it was. Each module doc is its old self,
  byte for byte, with a header above its first line.
- The owner has the GitHub settings below, and has said done or
  later to each.

## What changes, and why

| Change | Why |
|---|---|
| the kit: `tools/nisse/`, and in `.claude/` the helper's skill, the reviewer, and the hooks and permissions of `settings.json` | the command that decides, gates and measures; and what a helper's session loads from the clone |
| a header on each module doc | the scripts choose the next slice from it, and read nothing else |
| `docs/NISSE.md` | the project's name, its commands and publish steps, and its own format, which the docs check then holds it to in place of the nisse's |
| `docs/INDEX.md` | the table of modules, written by `tools/nisse/nisse index` and never by hand |
| two steps in CI | the gate lands only a commit on which both passed |

Tell the owner too what the kit changes for every conversation in
the project: each begins with the nisse's status, and runs the
`setup` of `docs/NISSE.md` once; `tools/nisse/nisse`, `git` and
`gh api` run there without a prompt; and while a run is open, a
change to main that its keeper did not land closes the run.

## Stop and ask first

Before anything, when you find one of these. What it calls for is no
change of the adoption's: a setting the owner changes on GitHub, a
pull request of its own that the owner merges there, or the end of
the adoption.

- The default branch is not `main`. The kit works on `main` alone.
- Issues are switched off (`has_issues` is false). A run's log is an
  issue, so no run could open.
- A path the adoption writes is the project's own already:
  `docs/NISSE.md`, `docs/INDEX.md`, `.claude/skills/nisse-helper/`,
  `.claude/agents/nisse-reviewer.md`.
- A module doc has a header of its own: its first line is `---`.
- The module docs' folder holds a `.md` file that is no module doc.
  Every one there but `README.md` is read as one.
- The module docs share no headings in one order. The check needs
  them as `sections`, below; without them it holds every doc to the
  nisse's own eight.
- Main's checks are red, as
  `gh api repos/<owner>/<repo>/commits/main/check-runs` gives them.
  The adoption's would be too.

## The header

Above the doc's first line, between two lines of `---`. The values
come from the project's own docs: its index, its plan, its status.
What they do not make plain is a guess, and is asked.

```yaml
module: alarm            # the file's name, without .md
state: building          # stub, designed, approved, building, built, parked
approved: 2026-12-11     # for approved, building and built
kind: app                # the project's own word for this kind of part
phase: 2                 # its phase in the project's plan
order: 3                 # its place within the phase
depends: [time, sound]   # the modules it builds on, by their docs' names
files: [src/alarm/**, tests/alarm/**]
sources: []
connectors: []
done_check: make test-alarm
review: false
slices:
  - {id: 1, kind: build, title: "built before the nisse", size: M, state: landed}
  - {id: 2, kind: build, title: "snooze and the hourly chime", size: S, state: todo}
```

- **state** is where the part stands by the project's own record:
  `stub` not designed; `designed` written, with a question that
  still blocks building; `approved` ready to build; `building` built
  in part; `built` done, its checks passing. Never `designed` at
  adoption: it waits for `nisse answer`, which reads a question in
  the kit's own shape. A design that waits on the owner is asked
  now, and is `approved` once answered, or stays a `stub` whose
  design slice writes its questions. **approved** is the day the
  project's record gives, or else the day of the adoption.
- **phase** and **order** follow the project's plan. A project with
  no phases is phase 1. A keeper takes slices by phase, then order,
  then name.
- **files** are the module's code and tests, so that CI runs its
  done-check when they change. Never its doc: a branch that changes
  a file of a module not yet approved fails the check, and the
  adoption changes every module doc.
- **sources** and **connectors** stay empty. A connected account is
  the owner's leave, given with a design, never at adoption.
- **done_check** is one command CI can run that proves the module:
  its own tests where it has them. Where it has none, ask,
  recommending the project's quick check. `trial:<name>` only where
  nothing a machine runs can prove it. Later only a design slice of
  the module may change it, so ask where it is not plain.
- **slices** are what one helper lands, one pull request each, ids
  counting up from 1. The work done before the adoption is one
  `landed` build slice, as above. The work still to do is the
  project's own, as its docs list it, in its order, each `todo`: a
  part not yet designed starts with a `design` slice. Size S is up
  to about 150 changed lines, M about 400, L more.

## `docs/NISSE.md`

```markdown
---
name: Alarm
setup: ""
quick_check: make quick
full_check: make test
screenshot: ""
sensitive: []
module_docs: design
sections: [Purpose, Design, Status]
extra_sections: [Budget]
limits: {module: 60 KB, must-read: 80 KB, CLAUDE.md: 300 lines}
---

# The nisse's settings

What stays the same from run to run. This file is the owner's: it
changes only with the owner present.

## Publishing

The project's own publish steps, in order, or "None."

## Risky changes

Who the owner shows a change worth a coder's look, or "Nobody yet."
```

- **name** is the one the owner picks: a folklore name that fits,
  three offered, or the project's own plain name. The keeper's
  conversations carry it.
- **setup** readies a fresh clone; the session-start hook runs it in
  every conversation. Empty where the checks need none. **quick_check**
  runs inside `nisse check`, and **full_check** is exactly what CI
  runs. **screenshot** stays empty. **sensitive** names the paths
  the project's own rules call sensitive, if any.
- **module_docs** is the folder of the module docs, where it is not
  `docs/modules`.
- **sections** are the `## ` headings every module doc has, in their
  order: a number before the title, as `## 4. Acceptance`, is no
  part of it. **extra_sections** are those only some docs have. Any
  other heading fails.
- **limits** set a cap where a doc is over the nisse's own: a module
  doc 24 KB, `CLAUDE.md` 200 lines, the must-read 40 KB, which is
  `CLAUDE.md`, `docs/RULES.md` and the largest module doc together,
  read before every slice; and where the project has them,
  `docs/PLAN.md` 12 KB, `docs/ARCHITECTURE.md` 16 KB and
  `docs/RULES.md` 8 KB. A KB is 1000 bytes. Take the project's
  own budget where it has one, or else a cap the largest now sits
  under nine tenths of, where the check begins to warn. Tell the
  owner what each costs.

## What the check asks of the docs' text

At the adoption every module doc counts as changed, so the docs
check holds each one's text to these, and no header can meet them:

- no `TODO`, `TBD`, `FIXME` or `XXX` outside backticks, and every
  link to a file or a heading leads somewhere;
- a `built` module's `Acceptance` section, where the project has
  one by that name: numbered lines, each naming its check after
  `Proved by`, or ending with the sentence "By hand.";
- an `Open questions` section: questions in the kit's tap shape, or
  "None.".

Mend none of it inside the adoption. Put each to the owner: a small
pull request of its own, before the adoption, which the owner merges
on GitHub (recommended for a slip such as a broken link), or stop.

The kit uses three sections by their names: `Built`, where each
helper writes what its slice landed; `Open questions`, where a
helper parks a question for the owner; `Acceptance`, which it is
shown as what to meet. Where the docs lack `Built` or `Open
questions`, list it under `extra_sections`, so that a helper may
add it: a heading the settings do not name fails the check, and a
helper cannot change the settings. A module whose doc on main has
no `Open questions` still cannot be parked: its helper can only
report itself blocked, which closes the run. Tell the owner what
that costs, and leave the sections themselves to Align.

## CI

Two steps, named exactly `nisse check` and `nisse done-checks`, that
run `tools/nisse/nisse check` and `tools/nisse/nisse done-checks`.
The gate finds them by those names in a green run. They go in a job
that runs on every pull request and every push to main, after a
checkout of the whole history (`fetch-depth: 0`): both read the diff
against main. They come after whatever setup the project's checks
need, and want Python 3, which GitHub's own runners have. The rest
of the project's CI stays as it is, but for the history its checkout
fetches. Where it has none, add one
workflow, with those two steps and then the full check. Note the
job's name: it is the check the rule on main asks for.

## Asking

Before any change, one message: what you saw, in a few lines; each
change above with its reason and how many files it touches; the
headers as a short table (module, state, phase, done-check, slices
to do); and each value that was a guess. Then ask, four questions at
a time: the name; the kit; the headers; `docs/NISSE.md` with its
caps; the steps in CI; then the guesses. A no to the kit, the
headers, the settings or the steps ends the adoption, since a keeper
needs all four: say so, and that everything is left as it was.

## Making the changes

Work on the branch the session's instructions name, or on one of
your own; never on one under `nisse/`, which is a slice's.

1. **The kit** is `kit.tar` beside this file: the nisse's `kit/`
   folder as one archive, made when the skill was packed. Read from
   the nisse's own repository, the skill has no archive, and the kit
   is that repository's `kit/` folder. Unpack it outside the
   checkout and copy it in. Where the project has a file at the same
   path, `.claude/settings.json` as a rule, merge: every entry of the
   project's stays, and the kit's hooks and permissions are added.
   Then `tools/nisse/nisse manifest` writes the kit's checksums again,
   the merged file among them.
2. The headers, `docs/NISSE.md` and the steps in CI.
3. `tools/nisse/nisse index`, then `tools/nisse/nisse check` until
   it passes. Mend only what is yours: the headers and the settings.
4. Prove that nothing else changed. With every file added
   (`git add -A`), `git diff --cached --stat origin/main` names only
   the paths above, and `git diff --cached -U0 origin/main` gives
   each module doc one hunk, `@@ -0,0 +1,<n> @@`: lines added above
   its first, none taken away.

## Landing

1. Commit, push, and open the pull request with
   `gh api repos/<owner>/<repo>/pulls -f title=... -f head=<branch> -f base=main -f body=...`,
   its body the changes and their reasons.
2. The landing makes a merge commit. Where `allow_merge_commit` is
   false, ask the owner to tick "Allow merge commits" in the
   repository's Settings, under General, and read it back.
3. `subscribe_pr_activity` for it, and set a check-in with
   `send_later` 15 minutes ahead, since an event can be lost or come
   late. Tell the owner the checks are running, and end your turn.
   At the event or the check-in, read the checks with
   `gh api repos/<owner>/<repo>/commits/<head>/check-runs`. Red on
   what is yours: mend it and push.
4. Green: `tools/nisse/nisse land <pr> --setup`. When it stops, do
   what its Fix says.

## The settings on GitHub

A session cannot change them. Ask each as a tap question with the
steps for a browser, "Done" recommended, or "Later", and read it
back when the owner says done.

1. **"Automatically delete head branches":** Settings, General,
   tick it. A session cannot delete a merged branch, so without it
   each slice leaves one behind. Read back `delete_branch_on_merge`.
   The keeper reminds the owner at each run until it is on.
2. **A rule on main:** Settings, Rules, Rulesets, New ruleset, New
   branch ruleset. Name it `main`, set Enforcement status to Active,
   under Target branches add the default branch, tick "Require
   status checks to pass", add the CI job's check, and create it.
   GitHub then refuses a merge before the checks are green, whoever
   asks: it stands between a helper and a merge of its own work.
   Read back `gh api repos/<owner>/<repo>/rules/branches/main`: a
   rule of type `required_status_checks` that names the check. It
   belongs in place before the first run, and nothing checks for it
   later: say so at "Later". On a private repository GitHub keeps a
   rule only on a paid plan. Where the read-back finds none once the
   owner has made it, say so: the keeper's own check that main
   changed only by its landings then stands alone, which is the
   owner's to accept or not, as a tap question.

## At the end

Tell the owner in a few lines: what changed, that nothing else did,
and what the adoption leaves for later, each a question for Align
once runs have given figures: a section the kit needs and the docs
lack, a cap over the nisse's, the size of the must-read. A run
begins when the owner says "assign a nisse" in a conversation with
the project.
