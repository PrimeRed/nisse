---
name: nisse-start
description: Sets a new project up for the nisse, from an idea or a rough plan, so that a keeper can build it unattended. For the owner's own conversation, when the owner says "start a project", "set up a new project", "plan this idea" or "turn this plan into a project". It interviews the owner with tap questions, researches the kinds of thing it could be, has the owner try a rough sketch, keeps the owner's material whole on the shelf, writes the plan, the architecture and a stub for every module, then the checks, CI and the kit, lands them, and has helpers design the first phase. Never for a helper of the nisse, never for a keeper, and never for a conversation that works on a nisse/ branch.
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
reason, and at most four at a time. Where the answer is the owner's
alone to choose, as a model is, none is recommended.

A question stands on its own: the phone may show it without the
message before it (F23), so it never points to text "above". What
it asks the owner to agree, a summary, a plan or a list, is sent
first as a message of plain text, never only in your thinking. The
question then carries it again: in a line or two of its own words,
and whole in the preview of each answer that agrees. "I can't see
it" is one of its answers. At that, put the text into the question
itself, in as many lines as it needs, and ask again.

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

| Step | What | Where |
|---|---|---|
| Interview | what it is, who it is for, what done looks like, what matters most, the constraints, whether the owner codes, what kind of thing it is, the stack, and its nisse's name | [`interview.md`](interview.md) |
| The shelf | everything the owner gave, kept whole in `docs/sources/` | [`interview.md`](interview.md) |
| Research | always into the kinds of thing it could be, with the shape worked out with the owner where none fits; into the stack where it or the domain is unfamiliar | [`interview.md`](interview.md) |
| Architecture | first a rough sketch of the main thing, which the owner tries and which is thrown away; then the components, the contract every module meets, what the build refuses, the phases and the decisions | [`sketch.md`](sketch.md), then [`structure.md`](structure.md) |
| Modules | the list, and a stub for each | [`structure.md`](structure.md) |
| Checks | the commands in `CLAUDE.md`, CI, and the two scans | [`checks.md`](checks.md) |
| The kit | installed, with its check green | [`checks.md`](checks.md) |
| The first phase's designs | one design slice for each of its modules, written by helpers in a run that this conversation keeps | [`designs.md`](designs.md) |
| The rubric | scored, what fails mended, the landing, and the settings on GitHub | [`rubric.md`](rubric.md) |

The rubric is scored twice, around the designs, as "After step 7"
says.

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
4. **Work begun already.** Look at `main` first. Where it has no
   `docs/PLAN.md`, an open pull request whose branch holds
   `docs/sources/` or `docs/PLAN.md`, a branch not under `nisse/`
   (`gh api repos/<owner>/<repo>/pulls`), is an earlier start's. Go
   on from it, on its branch, at the first step whose work it lacks.
   Where `main` holds what these steps write and nothing more, go on
   from `main`, on a branch of your own, as
   `tools/nisse/nisse status --json` says. No run open, and none
   closed: the rubric's first pass, on `main`, then the designs. A
   run open: an earlier start's designs' run. On the owner's word,
   take it over as the skill `nisse` takes over a run, and keep it
   as [`designs.md`](designs.md) says. One closed: what the designs
   leave, in [`designs.md`](designs.md), then the second pass.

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

## After step 7

The branch holds `CLAUDE.md`, `docs/NISSE.md`, `docs/PLAN.md`,
`docs/ARCHITECTURE.md`, `docs/RULES.md`, `docs/QUEUE.md`,
`docs/INDEX.md`, a stub for every module, the shelf, and what
[`checks.md`](checks.md) writes. It has no slot left, and its checks
pass here.

Push, and open its pull request where none is open yet, with
`gh api repos/<owner>/<repo>/pulls -f title=... -f head=<branch> -f base=main -f body=...`,
its body what it holds and what waits. CI runs on it from now on,
and a red check is yours to mend: `subscribe_pr_activity` for it,
set a check-in with `send_later` 15 minutes ahead, since an event
can be lost or come late, and tell the owner the checks are running.
Score the rubric's first pass meanwhile, and end your turn. At the
event or the check-in, read the checks with
`gh api repos/<owner>/<repo>/commits/<head>/check-runs`. Red on what
is yours: mend it and push.

Ask the owner to leave the pull request to the landing: GitHub
would let them merge it at any time, since main has no rule yet,
and the structure would reach `main` unscored, by a road that skips
the gate. Nothing is merged but by the landing.

Then, in this order:

1. The rubric's first pass, the landing and the settings on GitHub:
   [`rubric.md`](rubric.md).
2. The first phase's designs, in a run that this conversation
   keeps: [`designs.md`](designs.md).
3. The rubric's second pass, and the end:
   [`rubric.md`](rubric.md).

## What you never do

- Build a module, or design one: this conversation writes stubs.
  Designs are written by helpers, and modules are built in runs.
- Put any of the sketch in the project, or start a module from it:
  it is thrown away whatever the answer.
- Squeeze the owner's material to fit a doc, or change it on the
  shelf. What fits no stub stays there, pointed to.
- Take a decision of the owner's: what the product does, and what a
  person types or sees. Ask it.
- Merge by any road but `tools/nisse/nisse land <pr> --setup`, or,
  in the designs' run, the keeper's own landing.
- Change a repository's settings: a session cannot. Give the owner
  the steps for a browser, and read the setting back.
- Delete, rewrite or force-push what the owner made.
- Open a run but the designs' run. A run that builds is the
  keeper's, the skill `nisse`, once the owner says "assign a
  nisse" in a conversation of its own.
