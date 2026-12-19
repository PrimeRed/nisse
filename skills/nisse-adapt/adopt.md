# Adopt: the kit and headers, nothing else changed

The smallest step that lets a keeper run a project that already has
a structure of its own. The project keeps its rules, its gates, its
reading order and its way of handing work over. A gate changes only
where it refuses the nisse's own files, and only so far as to leave
them alone (D43). If its instructions say "read these four documents
first", its helpers do, and what that costs shows in the figures of
its runs. What it builds from its docs changes only where the
headers or the nisse's files show in it, and only so far as to leave
them out.

## Done

- Main holds the kit, a header on each module doc, `docs/NISSE.md`,
  `docs/INDEX.md` and two steps in CI, landed with
  `tools/nisse/nisse land <pr> --setup`, and its checks are green.
- `tools/nisse/nisse status` names what comes next.
- Every other file is as it was, but the old nisse's settings, which
  are on the shelf byte for byte, a check of the project's that now
  leaves the nisse's files alone, and a build of its docs that now
  leaves the headers and the nisse's files out. Each module doc is
  its old self, byte for byte, with a header above its first line.
- The owner has the GitHub settings below, and has said done or
  later to each.

## What changes, and why

| Change | Why |
|---|---|
| the kit: `tools/nisse/`, and in `.claude/` the helper's skill, the reviewer, and the hooks and permissions of `settings.json` | the command that decides, gates and measures; and what a helper's session loads from the clone |
| a header on each module doc | the scripts choose the next slice from it, and read nothing else |
| `docs/NISSE.md` | the project's name, its commands and publish steps, and its own format, which the docs check then holds it to in place of the nisse's |
| the old nisse's settings, where `docs/NISSE.md` holds them, moved whole to `docs/sources/old-nisse-settings.md` | the kit needs the name. The old skill is gone from the owner's account, and its rules, left where the settings are read, would contradict the kit's. On the shelf nothing of them is lost |
| `docs/INDEX.md` | the table of modules, written by `tools/nisse/nisse index` and never by hand |
| two steps in CI | the gate lands only a commit on which both passed |
| the smallest change to a check of the project's that refuses the nisse's files | some of a project's rules are made for its own code and docs, and nothing in the kit can meet them: a list of the places a file may be, a rule against repeated lines. The check leaves the kit, the headers, `docs/NISSE.md`, the index and the shelf alone, and judges everything else as before (D43) |
| the smallest change to what the project builds from its docs, where the headers or the nisse's files show in it | no check refuses what only shows: a page built from the docs may print each header as text while every check passes, and a site built from a folder takes in every file there. The build leaves them out and makes everything else as before |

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
  `.claude/agents/nisse-reviewer.md`, and
  `docs/sources/old-nisse-settings.md`. The old nisse's settings in
  `docs/NISSE.md` are no such stop: they go to the shelf, as below.
- A module doc has a header of its own: its first line is `---`.
- The module docs' folder holds a `.md` file that is no module doc.
  Every one there but `README.md` is read as one.
- The module docs share no headings in one order. The check needs
  them as `sections`, below; without them it holds every doc to the
  nisse's own eight.
- Main's checks are red, as
  `gh api repos/<owner>/<repo>/commits/main/check-runs` gives them,
  or, once the kit is there, `tools/nisse/nisse main`. The
  adoption's would be too.

## The project's own checks

Before asking anything, put the whole adoption over a scratch copy
of the project, outside its checkout: the kit, the headers, the
settings, the shelf, and the index that `tools/nisse/nisse index`
writes there. Run its full check, what its CI runs, as far as it
runs without a device. Its quick check is not enough: a project's
gate on where its files sit, or on repeated lines, may run only in
the full one. Note each check that refuses a file of the nisse's,
and why.

- Where the nisse can meet the rule, it does. A width is met by
  writing the headers and the settings to it, as below.
- Where it cannot, propose the smallest change to that check that
  has it leave the nisse's files alone and judge everything else as
  before: the kit's folders and the shelf added to a list of
  places, the kit's folder left out of a rule on repeated code.
  Where the project's rules say such a change is recorded, in a
  decision or a doc of its own, the record goes with it, in the
  same commit.
- Never change a check so that anything but the nisse's files
  passes it.

Each such change is its own question, with what the check refuses
and the change, and a no ends the adoption, as a no to the kit does.

## What the project builds from its docs

A header that only shows fails no check. So build what the project
makes from its docs: a site or a page, a PDF, a help text, a list of
contents. Its CI, its publish steps and its build files say what
there is. Build it twice: in the scratch copy, and in a second copy
of main as it is, never in the checkout, since a build may write
into the folder it reads. Build only: never publish, deploy or
upload, and leave out what needs a device or a secret. A build that
fails with the adoption, where main's passes, is a check that
refuses the nisse's files, as above.

Compare the two. Leave aside what differs between any two builds: a
date, a commit id, the copy's own path. Where they still differ, the
adoption shows there: a header printed as text, or read as something
of the build's own, or a page for a file the adoption adds or moves.
Open the output and see which. Each build where it shows is one
question, with what shows and where:

- the smallest change to the build that has it leave the headers and
  the nisse's files out (recommended). Built again, it shows nothing
  of the nisse's, and the rest as main builds it, but for the page
  of a file the adoption moves. A test and a record go with it where
  the project's rules ask for them, as with a check;
- leave it showing: the kit works the same;
- stop the adoption.

What could not be built here is a question too, since a project
that publishes on each push to main would publish it at the
landing: land, and look at it once it is out (recommended), or stop.

## The header

Above the doc's first line, between two lines of `---`. The values
come from the project's own docs: its index, its plan, its status.
What they do not make plain is a guess, and is asked.

```yaml
module: alarm            # the file's name, without .md
state: building  # stub, designed, approved, building, built, parked
approved: 2026-12-11     # for approved, building and built
kind: app                # the project's own word for this kind of part
phase: 2                 # its phase in the project's plan
order: 3                 # its place within the phase
depends: [time, sound]   # the modules it builds on
files:
  - src/alarm/**
  - tests/alarm/**
sources: []
connectors: []
done_check: make test-alarm
review: false
slices:
  - {id: 1, kind: build, title: "before", size: M, state: landed}
  - id: 2
    kind: build
    title: "snooze and the hourly chime"
    size: S
    state: todo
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
- **Width.** Where the project's rules or its checks hold a line of
  its docs to a width, every line the adoption writes keeps to it,
  comments too. A list may take one `- item` to a line, a slice one
  field to a line, and `limits` one cap to a line, as `files` and
  slice 2 above: the kit reads them so, and keeps a slice's shape
  when it lands. A line that holds a state leaves room for the
  longest the kit may write there, `deferred` for a slice and
  `designed` for a module, with its comment two spaces after it;
  where a slice on one line has no such room, write it a field to a
  line. What the kit writes later, the index among it, is wrapped at
  72 characters.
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
- **The old nisse's settings**, where `docs/NISSE.md` holds them:
  the settings of the skill this one replaces, with no front matter,
  naming a keeper and its helpers. Take from them what they say of
  the project, its commands, its checks and where its builds are
  published. Then `git mv` them whole to
  `docs/sources/old-nisse-settings.md`, making the folder where there
  is none, and the new settings take the name. Their rules for
  keepers and helpers stay on the shelf. A link into one of their
  sections would lead nowhere, and a relative link inside them now
  starts from the shelf: find any of either, and ask the owner.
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
  "None.". A project in a format of its own, which `sections` makes
  it, may keep above them its own record of questions as it wrote
  them, and the check leaves that alone. A question there still open
  is one no script sees: ask it now, as a design that waits on the
  owner is asked.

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
fetches, and a change to a check or a build that the owner said yes
to. Where it has none, add one workflow, with those two steps and
then the full check. Note the job's name: it is the check the rule
on main asks for.

## Asking

Before any change, one message: what you saw, in a few lines; each
change above with its reason and how many files it touches; the
headers as a short table (module, state, phase, done-check, slices
to do); and each value that was a guess. Then ask, four questions at
a time: the name; the kit; the headers; `docs/NISSE.md` with its
caps, and the old nisse's settings to the shelf where there are
some; the steps in CI; each change to a check of the project's; each
build the adoption shows in, and what could not be built; then the
guesses. A no to the kit,
the headers, the settings, the steps or a change to a check ends the
adoption, since a keeper needs them all: say so, and that everything
is left as it was. A no to a build's change leaves what shows there
showing, and nothing else.

Say too what the project's own instructions, `CLAUDE.md` above all,
still say of the old nisse. The adoption changes none of it, and
every helper reads it: it is the owner's to change, by hand or with
Align.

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
2. The old nisse's settings to the shelf, where there are some; the
   headers, `docs/NISSE.md`, the steps in CI, and each change to a
   check or a build of the project's that the owner said yes to.
3. `tools/nisse/nisse index`, then `tools/nisse/nisse check` until
   it passes. Mend only what is yours: the headers and the settings.
   Where it refuses a change to a check or a build, since a module
   not yet approved owns that file, ask the owner.
4. Prove that nothing else changed. With every file added
   (`git add -A`), `git diff --cached --stat origin/main` names only
   the paths above, and `git diff --cached -U0 origin/main` gives
   each module doc one hunk, `@@ -0,0 +1,<n> @@`: lines added above
   its first, none taken away. Where the old nisse's settings moved,
   `git diff --cached -C --name-status origin/main` gives
   `C100 docs/NISSE.md docs/sources/old-nisse-settings.md`: the old
   file whole, on the shelf. A build changed for the nisse's files
   is built again, and shows nothing of them.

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
lack, a cap over the nisse's, the size of the must-read, and what
the project's own instructions still say of the old nisse. Remind
the owner of what could not be built here, to look at once it is
out. A run
begins when the owner says "assign a nisse" in a conversation with
the project.
