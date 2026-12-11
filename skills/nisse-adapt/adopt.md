# Adopt: the kit, a header on each module doc, nothing else

The smallest step that lets a keeper run a project that has a good
structure of its own. The project's own rules stand: its reading
rule, its gates, its way of handing work over. What they cost shows
up in the figures of its runs, and becomes a question for Align
later.

## What done looks like

- The kit is in the project: `tools/nisse/` and its files in
  `.claude/`, and `tools/nisse/nisse check` says `kit: ok`.
- Each module doc has a header, its front matter, above its text,
  and the text is as it was written.
- `docs/NISSE.md` holds the project's settings and its own format,
  and `docs/INDEX.md` is what `tools/nisse/nisse index` writes.
- CI runs two more steps, `nisse check` and `nisse done-checks`.
- The project's own checks pass as they did before, and the docs
  check passes on the project's own format.
- It landed through `tools/nisse/nisse land <pr> --setup`, and
  `tools/nisse/nisse status` names a slice that a run would start.
- The owner has the steps for the two settings on GitHub.

## What adopt may change

Only these, and the last two only with a yes for each:

1. the kit's own paths: `tools/nisse/` and the kit's files in
   `.claude/`;
2. the header at the top of each module doc;
3. `docs/NISSE.md`, and `docs/INDEX.md`, which is generated;
4. the project's CI: the two steps, and a checkout of the whole
   history;
5. the smallest change to a check of the project's that refuses the
   nisse's files: the kit, the headers, `docs/NISSE.md`, the index,
   and a file kept on the shelf. It leaves them alone and judges
   everything else as before (D43). Where the project's rules say
   such a change is recorded, as a decision or a log entry, the
   record goes with it;
6. what the project has already, where adopt would change it: a
   file at a path the kit or adopt writes, or a line of a doc's text
   that the docs check cannot pass. It is the project's: say what it
   holds, and ask before anything is written over it. A file that is
   replaced is kept whole on the shelf, `docs/sources/`, unless the
   owner says otherwise.

## 1. Look

Read the project's own instructions, and what they say to read
first. Then its module docs, its plan, its CI workflow and its
checks. Find out, from the project and not from memory:

- where its module docs live, the sections each one has, in order,
  and the sizes they run to;
- for each module: where it stands, the pieces of work it lists
  (rounds, steps, parts) and which have landed, the files it owns,
  what it depends on, and the command that proves it;
- the commands it uses: to ready a fresh clone, its quick check,
  its full check (what CI runs), a screenshot command if it has
  one, and what it publishes, and how;
- what its instructions tell a conversation to do that a helper of
  the nisse must not: save to main, ask before a push, wait for an
  answer. A helper saves only through `nisse finish`, to its
  slice's pull request, and nobody answers it.

A module the project names but has no doc for gets no header and no
stub: adopt writes no doc. Leave it out of `depends`, and tell the
owner which modules a run cannot reach for that reason.

## 2. Build it on a branch

Work on a branch of your own, never `main`, and not a name under
`nisse/`, which the kit keeps for runs. Nothing is pushed before the
owner has answered (step 3).

**The kit** is `kit.tar`, in the folder this skill was loaded from.
`tar -tf` it first: a path it holds that the project has already is
item 6, and is left out with `--exclude`, so that the kit is never
written over a file of the project's. Then
`tar -xf <that folder>/kit.tar -C <the project>`. Where the project
keeps a `.claude/settings.json` of its own, the kit's permissions
and hooks are added to it, and nothing of the project's is taken
out; then `tools/nisse/nisse manifest` lists the merged file. A
file of the project's under `tools/nisse/` stops adopt: the kit
needs that folder whole. Git must ignore none of the kit's files.
No `kit.tar` in that folder: the account's copy of the skill is
incomplete. Say so, and stop.

**A header** on each module doc: front matter, above the doc's
first line, in this shape. The scripts read it with no library, so
it holds to it: a list in square brackets or one item a line under
its name, a slice on one line in braces, its title in quotes.

```yaml
---
module: alarm
state: building
approved: 2026-12-09
kind: app
phase: 2
order: 3
depends: [time, sound]
files: [src/alarm/**, tests/alarm/**]
sources: []
connectors: []
done_check: make test-alarm
review: false
slices:
  - {id: 1, kind: build, title: "set and ring", size: M, state: landed}
  - {id: 2, kind: build, title: "snooze", size: S, state: todo}
---
```

Read each field from the project's own docs:

| Field | From |
|---|---|
| `module` | the doc's file name, without `.md` |
| `state` | where the doc says the module stands: `stub` before its design is written; `designed` while a question holds the build; `approved` until its first piece lands; `building`; `built` when every piece has landed; `parked` while it waits on the owner |
| `approved` | the day the project gives for its approval, as `2026-12-01`; none before it is approved |
| `kind`, `phase`, `order` | the project's own word for its kind, its phase number and its place in that phase, from the project's plan |
| `depends` | the modules with a doc that it builds on |
| `files` | globs of the files it owns, as its doc or the tree shows them |
| `sources`, `connectors` | `[]`. Adopt gives no module a connected account (D33) |
| `done_check` | the narrowest command of the project's that proves the module and runs in CI, since CI runs it again for each module a change touches; its full check where it has no narrower one |
| `review` | `false` |
| `slices` | its pieces of work in order: `landed` for each that has, `todo` for each still to do. A built module that lists none has one, landed. Kind `build`, or `design` where its design is not written yet; size S, M or L by the project's own estimate, M where it gives none |

The state must fit the slices: `built` when all have landed,
`building` once a build slice has. Keep each line within the
project's own width where it has one: a list may go one item a line
under its name, and a slice's title stays short.

**`docs/NISSE.md`**, with these settings as front matter:

- `name`: the name the owner picks (step 3);
- `setup`, `quick_check`, `full_check`, `screenshot`: the project's
  own commands, each one line, or `""` where it has none;
- `sensitive`: the paths where a change is worth a coder's look, or
  `[]`;
- `sections`: its module docs' section titles, in order, without
  their numbers, and `extra_sections` for any it uses only where
  they apply;
- `module_docs`: its folder of module docs, where that is not
  `docs/modules`;
- `limits`: a cap for each doc the check would hold to a smaller
  one, as `{module: 110 KB, CLAUDE.md: 520 lines}`. Raising a cap
  is the owner's.

Below them, in prose: "Publishing", its publish steps, or "None";
"Risky changes", who the owner shows a change marked worth a
coder's look, or "Nobody yet"; and, where the project's
instructions clash with a run, "For a helper of the nisse": what a
helper does in their place. Where the project's instructions do not
send a nisse's conversations to `docs/NISSE.md`, say so to the owner
in step 3: a helper reads `CLAUDE.md`, and only the owner changes
it.

**The index:** `tools/nisse/nisse index`.

**CI:** in the project's workflow that runs on each pull request and
each push to main, in the job that runs its checks, two steps after
its own, named exactly so, for `land` finds them by name:

```yaml
      - name: nisse check
        run: tools/nisse/nisse check
      - name: nisse done-checks
        run: tools/nisse/nisse done-checks
```

Its checkout fetches the whole history (`fetch-depth: 0`): the docs
check reads what a branch changed. `nisse check` runs the project's
quick check too.

**Then run the checks:** `tools/nisse/nisse check`, and every check
of the project's that can run here. What the docs check finds in a
header, put right. What it finds in a doc's text is mostly the
project's format, not a mistake: a cap in `limits`, a section in
`sections`. What no setting covers, such as a link to a file that
is gone, is item 6.

What one of the project's checks refuses in the nisse's files is
item 5: find the smallest change that has it leave them alone, such
as a list of places that gains the kit's folders and the shelf, or
a rule on a doc's lines that skips the nisse's files and front
matter. Make it as the project's own rules say such a change is
made. A check that cannot run here runs in CI on the pull request,
and a refusal there is met the same way, before anything lands.

## 3. Ask

What is the project's to say, settle yourself: the commands, from
its own docs and by running them, and each field of each header. A
question about how the code does something is not the owner's.
Then show the owner, in plain words, what a run would see, and ask
what is theirs, four at a time:

- the name its nisse carries: three folklore names that fit, or the
  project's own plain one (D19);
- what is published, and where, after a run: right?
- the modules: how many are built, which a run would build first,
  and those a run cannot reach, and why;
- each cap raised: which documents may stay as large as they are;
- each item 5: what the check would stop looking at, why, and that
  it looks at everything else as before;
- each item 6: what it is, and what becomes of it. Where it is an
  old nisse's settings, recommend keeping it whole on the shelf,
  with a line in the new file that points to it;
- each clash between the project's instructions and a run, and
  what a helper does in its place.

An answer that changes something: change it, run the checks again,
and ask again what changed. Last, ask once whether to land it all
as one change, through a pull request and the nisse's gate, and say
so where the project's own instructions would save work another
way.

## 4. Land

Commit, as the project's own rules say a commit is written, and push
the branch. Open the pull request:
`gh api repos/<owner>/<repo>/pulls -f head=<branch> -f base=main -f title="<title>" -f body="<what it adds, and that it lands with nisse land --setup>"`.
Read its checks every five minutes, with `send_later` between: a
wait is not a reason to stay. Green: run
`tools/nisse/nisse land <pr> --setup` in the project's folder, on
the branch, since main has no kit yet, and do what it prints. Red:
read why. What is adopt's to put right, put right and push. Anything
else: tell the owner, and stop. Once it has landed, bring the
checkout to main and run `tools/nisse/nisse status`.

## 5. Tell the owner

In a few plain lines: what the project gained, what changed besides
the kit (each item 5 and 6), and what a first run would build. Then
ask, each as a tap question with the steps for a browser and the
answers "Done" and "Later":

- **Automatically delete head branches**: the repository's Settings,
  General, Pull Requests. The nisse cannot delete a merged branch
  itself, and the keeper reminds the owner at each run until it is
  on.
- **A rule on main** that refuses a merge without green checks
  (D38): Settings, Rules, Rulesets, New branch ruleset: named
  `main`, active, nobody exempt, the default branch as its target,
  and "Require status checks to pass" with the job CI runs. Needed
  before the first run.

Last: the owner says "assign a nisse" when they want a run.
