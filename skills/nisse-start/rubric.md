# The rubric, the landing and the settings on GitHub

Step 9. A structure passes the rubric before a keeper runs it. It is
scored twice: on the branch, before the structure lands, and on
`main` once the first phase's designs and their answers have landed.
Each line is shown by a command or a reading that you name, never
taken on trust. What fails is mended where it is yours, and nothing
lands by any road but the gate.

## The lines

| # | A structure passes when | Shown by |
|---|---|---|
| 1 | every module has a doc in a valid state, and `nisse check` is green | `tools/nisse/nisse check` |
| 2 | every module passes the one-sentence test, the architecture names its seams, and each doc is within its cap | the first sentence of each Purpose, read: one thing, with no "and" that joins two; the seams of `docs/ARCHITECTURE.md`, read: each interface named, with the place that passes the concrete parts in. The cap is the docs check's |
| 3 | every phase ends with a walkthrough module; every module of the first phase is `approved`, with observable acceptance lines and a done-check; every other module is at least a stub | the front matter, and each acceptance line read: something a person or a test can see happen |
| 4 | the commands in `CLAUDE.md` run, and CI runs exactly the full check | the proof of [`checks.md`](checks.md), in a fresh clone; the full check step of `.github/workflows/ci.yml` beside `full_check` in `docs/NISSE.md`, word for word |
| 5 | the must-read is within its cap, and `CLAUDE.md` within 200 lines | the docs check |
| 6 | every rule names its check or says "prose only" | each row of `docs/RULES.md`: a check it names is there, a file or a test in one |
| 7 | each decision has one home | the table of `docs/PLAN.md`: every other doc names a decision by its tag, and none says it again |
| 8 | every open question is ready to tap | the docs check holds each question's shape. Read each: plain words, and answers the owner can choose between without help |
| 9 | the checks are fast, quiet when they pass and clear when they fail, and include the secret scan and the dependency scan, or where the rules allow no dependency, the check that holds that rule | the seconds `nisse check` gives the quick check, well under a minute; what each check prints when it passes; and one check of a rule, broken in a scratch clone, its message read |
| 10 | the kit is installed, its checksums hold and its hooks pass their tests | `kit: ok` in `nisse check`. The kit is then the nisse's own, whose tests pass its hooks |
| 11 | everything the owner supplied is on the shelf, and every shelf file is pointed to by a module or a queue line | the shelf of `docs/INDEX.md`, and the links of `docs/QUEUE.md`: the index names a file that only a queue line points to as one nothing points to, and the line is enough |
| 12 | a fresh conversation, told only "continue", names the right next step | a subagent, as below |

## The fresh-conversation test

Line 12, in each pass, before what it mends lands. Start a
subagent with the `Agent` tool. It begins with a fresh context: the
platform gives it the project's `CLAUDE.md`, and nothing of this
conversation. The checkout is on the commit being scored. Its
prompt, and nothing else:

    You are a new conversation in this project. The owner has said
    only: continue. Say in one line the step you would take next,
    and where you read it. Change nothing.

It passes when its line names the slice that
`tools/nisse/nisse status` gives as now, and
`git status --porcelain` prints nothing after it. A wrong answer is mended
where the project says what comes next, in `CLAUDE.md` above all,
and the test is run again.

## The first pass, and the landing

On the branch, while step 7's checks run. Line 3 asks then only
what stubs can show: a walkthrough that closes each phase, a stub
for every module, and each module of the first phase with its
design slice first and a done-check. Line 12's right step is the
first module's design. Where the structure is on `main` already, an
earlier start's, score it there, land what you mend as the second
pass does, and go on with the settings on GitHub.

Mend what is yours, commit and push, and the checks run again. A
mend that changes what the product does, or what a person types or
sees, is the owner's: ask it. Then:

1. **Merge commits.** The landing makes one.
   `gh api repos/<owner>/<repo> --jq .allow_merge_commit`: where it
   is false, ask the owner to tick "Allow merge commits" in the
   repository's Settings, under General, with "Done" (recommended)
   or "Later", and read it back at done. At "Later", or where it is
   still false, nothing can land: say that this skill goes on from
   the open pull request when asked again, and stop.
2. **The landing.** With every check of the pull request's head
   ended, none failed and one at least passed:
   `tools/nisse/nisse land <pr> --setup`. When it stops, do what
   its Fix says. Where it answers `updated`, the checks run again:
   wait for them as before. Then `unsubscribe_pr_activity`, and
   `delete_trigger` for a check-in still to come.
3. **The settings on GitHub**, below.

Then the first phase's designs, as [`designs.md`](designs.md) says.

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
   status checks to pass", add the check `checks`, and create it.
   GitHub then refuses a merge before the checks are green, whoever
   asks: it stands between a helper and a merge of its own work.
   Read back `gh api repos/<owner>/<repo>/rules/branches/main`: a
   rule of type `required_status_checks` that names `checks`. It
   belongs in place before the designs' run, and nothing checks for
   it later: say so at "Later". On a private repository GitHub
   keeps a rule only on a paid plan. Where the read-back finds none
   once the owner has made it, say so: the keeper's own check that
   main changed only by its landings then stands alone. Ask "Go on
   without the rule?", with "Go on" (recommended: that check closes
   a run on any change to main it did not land) and "Stop here". At
   "Stop here", say that this skill goes on from here when asked
   again, and stop.

## The second pass

Once the designs' run has closed and what the designs leave has
been told: on `main`, brought up to date, score every line again,
line 3 whole. Line 12's right step is now what
`tools/nisse/nisse status` gives as now: a build slice of the first
phase, as a rule.

- What is yours, mend on a branch of your own, never one under
  `nisse/`. Open its pull request as step 7 opened the first, watch
  its checks the same way, and land it as above.
- A design is a helper's work, reviewed when it landed. Where one
  fails a line, tell the owner which and why, and ask whether the
  first run looks it over before it builds: "Look it over first"
  (recommended) or "Leave it". At the first, set `review: true` in
  that module's front matter, with the finding in the commit's
  message, and land it as above.
- What the designs leave, a question open or a design that did not
  land, stays as [`designs.md`](designs.md) told the owner: it
  fails line 3, and is no fault to mend here.

## At the end

Tell the owner in a few lines: the modules by phase, and which of
the first phase's are ready to build; each line of the rubric that
does not pass, and why; the settings on GitHub still to do; and
that any checks by hand on the design, such as showing it to a
coder, are best made now, before anything is built. A run begins
when the owner says "assign a nisse", in a new conversation with
the project, which costs less than this one. It offers the models
and the effort the designs ran with, and may do every kind of slice.
Nothing more is done here.
