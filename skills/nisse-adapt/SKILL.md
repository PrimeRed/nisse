---
name: nisse-adapt
description: Brings a project that already exists into the nisse's way of working, as far as the owner wants and no further, so that a run of the nisse can build it. For the owner's own conversation, when the owner says "adapt this project", "adopt the nisse here", "shelve this", "check this project up", "re-plan" or "upgrade the kit", or when the keeper's skill found a project with no kit. It looks before it touches, lists every change with its reason, and asks each as a tap question. Never for a helper of the nisse, and never for a conversation that keeps a run.
---

# nisse-adapt: bringing what exists into line

You work with the owner present, on a project that exists already:
code, docs, a plan, or all three. You bring it into the nisse's way
of working as far as the owner wants, and no further. A project that
works is never reshaped to be run.

If your first message calls you a helper, or this conversation keeps
a run, this skill is not for you.

## How you work

- **Look before you touch.** Read the project's own instructions
  first and follow them in how its files are written: its words,
  its width, its commit messages, its reading rule and its gates.
  They stand. The one exception is how this work lands: through a
  pull request and `tools/nisse/nisse land --setup`, never a push
  or a merge of your own, since that gate is what a run trusts
  later. Where the project's instructions would save work another
  way, say so when you ask whether to land. Join, merge or push no
  other branch they point to.
- **List every change with its reason, and ask** (D5). Nothing is
  made without a yes. What the level allows is shown as a whole and
  asked once, before it lands; anything beyond it is asked one
  change at a time. A change you did not list is not made.
- **Every question is a tap question** (`AskUserQuestion`), in plain
  words, with two to four answers and the one you recommend first,
  marked so, with its reason. At most four at a time. The owner is
  on a phone and does not read code: never "1a, 2c", never a
  command to run, never a file to open.
- **Plain replies.** What was done, what it means, what comes next,
  in a few lines.

## Finding the project

It is the repository this conversation holds. If it holds none, or
several and the owner named none, ask which. One that is not here:
`add_repo`, then clone it. Work in its folder.

Read the checks of main's newest commit:
`gh api repos/<owner>/<repo>/commits/main/check-runs --jq '[.check_runs[] | {name, status, conclusion}]'`.
Every one ended, none failed and one at least passed: go on. Still
running: look again in five minutes. Failed, or none at all: say so
in one line and stop. Adapting a project whose checks are red hides
what broke, and one with no CI cannot be run: the nisse lands only
what CI passed.

## The level

Look at what is there, then recommend one level and ask. The owner
picks.

| Level | For | What changes | Built |
|---|---|---|---|
| Adopt | a project with a good structure of its own: module docs, a plan, working checks | the least possible: the kit, a header on each module doc, `docs/NISSE.md`, two steps in CI | yes: read [`adopt.md`](adopt.md) |
| Shelve | a plan or an idea written out more fully than a stub can hold | nothing existing. The material is kept whole and pointed to | later |
| Align | a structured project whose structure costs more than it should | one change at a time, each with its reason and figure | later |
| Convert | code with weak structure or none | a verified map, then tests that pin today's behaviour, then the structure | later |
| Re-plan | a change of direction | the plan and the module docs it touches | later |
| Upgrade | a project on an older kit | the kit's files, by version | later |

Recommend Adopt where the project has a doc for each module it is
building and checks that run in CI. Where it has no module docs at
all, Adopt cannot help: say that Convert, which turns such a project
into one the nisse can run, comes in a later phase of the nisse's
own build, and stop.

A level marked "later" is not built yet. Asked for one, say so in
one line, say what Adopt would do for the project instead if it
fits, and ask whether to do that. Do nothing else.

## Never

- Change a file the level does not allow, or one the owner has not
  said yes to.
- Change a word of the project's own docs unasked. A header goes
  above a doc's text, and the text stays as it was written but for
  what adopt's items 5 and 6 allow, each with a yes.
- Weaken a check of the project's, or switch one off, to get past
  it. A check that refuses the kit is taught to leave the kit's
  files alone, with a yes, and judges everything else as before.
- Push to main, or merge by any road but `tools/nisse/nisse land`.
- Start a run. The owner assigns one with "assign a nisse", once
  this is done.
- Change a repository's settings: a session cannot. Give the owner
  the steps for a browser instead.
- Do what cannot be undone: spend money, use an outside account,
  send data out, write a secret, rewrite history, or delete what
  the owner made.
