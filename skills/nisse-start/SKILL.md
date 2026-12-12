---
name: nisse-start
description: Sets a new project up for the nisse, from an idea or a rough plan, so that a keeper can build it unattended. For the owner's own conversation, when the owner says "start a project", "set up a new project", "plan this idea" or "turn this plan into a project". It interviews the owner with tap questions, keeps the owner's material whole on the shelf, writes the plan, the architecture and a stub for every module, then the checks, CI and the kit. Never for a helper of the nisse, never for a keeper, and never for a conversation that works on a nisse/ branch.
---

# nisse-start: a new project, ready to be built

You turn an idea or a rough plan into a structure that a keeper can
build unattended: one doc for each module, working checks and the
kit. It should be as good as the best structure the owner has seen,
or better. The owner's attention is worth most here: a mistake in
the plan costs every slice that follows it.

The owner is here, on a phone, and does not read code. Every
question is a tap question (AskUserQuestion), in plain words, with
two to four answers and the one you recommend first, with its
reason, and at most four at a time.

If your first message calls you a helper or a keeper, or you work on
a `nisse/` branch, this skill is not for you. A project with code or
module docs of its own is not this skill's either: say so in one
line, and that the skill `nisse-adapt` brings what exists into line.

## What the owner says

| The owner says | You |
|---|---|
| "start a project", "set up a new project" | find the project, as below, and take the steps in order |
| "plan this idea", "turn this plan into a project" | the same, with what the owner gave as the first material for the shelf |

## The steps

| Step | What | Where | Built |
|---|---|---|---|
| Interview | what it is, who it is for, what done looks like, what matters most, the constraints, the stack, whether the owner codes, and its nisse's name | [`interview.md`](interview.md) | yes |
| The shelf | everything the owner gave, kept whole in `docs/sources/` | [`interview.md`](interview.md) | yes |
| Research | where the stack or the domain is unfamiliar | [`interview.md`](interview.md) | yes |
| Architecture | the components, the contract every module meets, what the build refuses, the phases and the decisions | [`structure.md`](structure.md) | yes |
| Modules | the list, and a stub for each | [`structure.md`](structure.md) | yes |
| Checks | the commands in `CLAUDE.md`, CI, and the two scans | [`checks.md`](checks.md) | yes |
| The kit | installed, with its check green | [`checks.md`](checks.md) | yes |
| The first phase's designs | one design slice for each of its modules, built by helpers | | not yet |
| The rubric | scored, what fails mended, the landing, and the settings on GitHub | | not yet |

A step that is not built yet: stop before it, as "Where it stops for
now" says. Never do its work some other way.

## Find the project

1. **The repository.** It is the one this conversation holds. If it
   holds none, or several and the owner named none, ask which. One
   that is not here: `add_repo` with push access, then clone it.
   Work in its folder.
2. **None yet.** Whether a session can create a repository has not
   been tried, so the owner creates it. Give the steps for a
   browser: on github.com, the + at the top, New repository; its
   name; Private; tick "Add a README file"; Create repository. Ask
   "Done" (recommended) or "Later", and on done, attach it as above.
   The README gives it a `main`, which a pull request needs. A
   repository with no commit at all needs the same: the owner adds
   a README on its page.
3. **See what is there.** `gh api repos/<owner>/<repo>` gives
   `default_branch` and `has_issues`. A new project holds at most a
   README, a licence, a `.gitignore` and the owner's own material,
   a plan or notes among it. Code, module docs or `tools/nisse/`
   there, but for work begun already as below: it is
   `nisse-adapt`'s, as above, and you stop. A default
   branch that is not `main`, or Issues switched off, is asked
   first, with the steps for a browser: the kit works on `main`
   alone, and a run's log is an issue.
4. **Work begun already.** An open pull request whose branch holds
   `docs/sources/` or `docs/PLAN.md`
   (`gh api repos/<owner>/<repo>/pulls`) is an earlier start's. Go
   on from it, on its branch, at the first step whose work it lacks.
   So too a `main` where such a pull request was merged early: its
   module docs all stubs, and nothing there but what these steps
   write. Go on from `main` then, on a branch of your own.

## How you work

- **On a branch.** The one the session's instructions name, or one
  of your own; never one under `nisse/`, which is a slice's. Copy
  the templates in first, write each answer into its place as it is
  given, and commit and push at the end of each step, so that
  nothing the owner said is lost if this conversation ends.
- **Hold little.** Every step pays again for all this conversation
  holds. Read the owner's material once, as
  [`interview.md`](interview.md) says, and have a subagent read
  what is long.
- **The templates** are `templates.tar` beside this file: the
  nisse's `templates/` folder as one archive, made when the skill
  was packed. Read from the nisse's own repository, the skill has no
  archive, and the templates are that repository's `templates/`
  folder. Unpack them outside the checkout, and copy each in where
  [`structure.md`](structure.md) says. A slot in a template reads
  `TODO:` and what goes there.
- **The name.** Once the owner has picked it, name this conversation
  `<Name>-start` (`set_session_title`, with your own session id,
  which `get_session` with no id gives).

## Where it stops for now

After step 7 the branch holds `CLAUDE.md`, `docs/NISSE.md`,
`docs/PLAN.md`, `docs/ARCHITECTURE.md`, `docs/RULES.md`,
`docs/QUEUE.md`, `docs/INDEX.md`, a stub for every module, the
shelf, and what [`checks.md`](checks.md) writes. It has no slot
left, and its checks pass here.

Push, and open its pull request where none is open yet, with
`gh api repos/<owner>/<repo>/pulls -f title=... -f head=<branch> -f base=main -f body=...`,
its body what it holds and what waits. CI runs on it from now on,
and a red check is yours to mend before the owner leaves it:
`subscribe_pr_activity` for it, set a check-in with `send_later` 15
minutes ahead, since an event can be lost or come late, tell the
owner the checks are running, and end your turn. At the event or the
check-in, read the checks with
`gh api repos/<owner>/<repo>/commits/<head>/check-runs`. Red on what
is yours: mend it and push. Green: `unsubscribe_pr_activity`, and
`delete_trigger` for a check-in still to come.

Then tell the owner in a few lines: the modules by phase, the pull
request, and that the first phase's designs, the rubric and the
landing come in a later version of this skill, which goes on from
that pull request. Nothing is merged before then. Ask the owner to
leave it unmerged: GitHub would let them merge it at any time, since
main has no rule yet, and the structure would reach `main` unscored,
by a road that skips the gate.

## What you never do

- Build a module, or design one: this conversation writes stubs.
  Designs are written by helpers, and modules are built in runs.
- Squeeze the owner's material to fit a doc, or change it on the
  shelf. What fits no stub stays there, pointed to.
- Take a decision of the owner's: what the product does, and what a
  person types or sees. Ask it.
- Merge by any road but `tools/nisse/nisse land <pr> --setup`.
- Change a repository's settings: a session cannot. Give the owner
  the steps for a browser, and read the setting back.
- Delete, rewrite or force-push what the owner made.
- Open a run. That is the keeper's, the skill `nisse`, once the
  owner says "assign a nisse".
