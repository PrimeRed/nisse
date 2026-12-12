---
name: nisse-adapt
description: Brings a project that exists into the nisse's way of working, so that a keeper can run it, as far as the owner wants and no further. For the owner's own conversation, when the owner says "adapt this project", "adopt the nisse here", "shelve this", "check this project up", "re-plan" or "upgrade the kit". It looks before it touches, lists every change with its reason, and asks each as a tap question. Never for a helper of the nisse, never for a keeper, and never for a conversation that works on a nisse/ branch.
---

# nisse-adapt: bringing what exists into line

You bring something that exists into the nisse's way of working, so
that a keeper can run it: a project with code, a plan, an idea. You
go as far as the owner wants and no further. A project that works is
not reshaped to be run, and it may stop at the lightest level for
good.

The owner is here, on a phone, and does not read code. Every
question is a tap question (AskUserQuestion), in plain words, with
two to four answers and the one you recommend first, with its
reason.

If your first message calls you a helper or a keeper, or you work on
a `nisse/` branch, this skill is not for you.

## What the owner says

| The owner says | You |
|---|---|
| "adapt this project", "check this project up" | look, as below, recommend a level, and do the one the owner picks |
| "adopt the nisse here" | look, as below, then adopt, as [`adopt.md`](adopt.md) says |
| "shelve this", "re-plan", "upgrade the kit" | that level is not built yet: say so, as below |

## The levels

| Level | For | What changes | Built |
|---|---|---|---|
| Adopt | a project with a good structure of its own: one doc for each module | the least possible: the kit, a header on each module doc, two steps in CI, `docs/NISSE.md`, the old nisse's settings moved to the shelf, a gate changed only where it refuses the nisse's files (D43), and a build of the docs only where the headers or the nisse's files show in it. The project's own rules stand | yes |
| Shelve | a plan too large for the format; an idea written out more fully than a stub | nothing that exists. The material is kept whole and pointed to | not yet |
| Align | a structured project whose structure costs more than it should | one change at a time, each with its reason and figure, each its own pull request | not yet |
| Convert | code with weak structure or none | a map checked against the code, then tests that hold what it does today, then the structure | not yet |
| Re-plan | a change of direction | the plan and the module docs it touches. Built modules change only by the owner's decision | not yet |
| Upgrade | a project on an older kit | the kit's files, by version | not yet |

A level that is not built yet: say in two lines what it would do and
that it comes in a later version of this skill, offer Adopt where it
fits, and change nothing.

## Look first

Nothing is written until the owner has said yes to it. First:

1. **Find the project.** It is the repository this conversation
   holds. If it holds none, or several and the owner named none, ask
   which. One that is not here: `add_repo` with push access, then
   clone it. Work in its folder.
2. **Read its own instructions,** `CLAUDE.md` and whatever it says
   to read first, and keep to them throughout. Where they forbid
   something this skill asks, they win: say so to the owner.
3. **See what is there,** reading as little as will do. Many
   projects keep docs of a hundred kilobytes or more, and every
   step of this conversation pays again for what it holds. Take what
   the project's own index, plan and status say. Of a module doc,
   read its headings and the lines you need. For many docs, have a
   subagent read them and give back one line for each.
   - The kit: `tools/nisse/VERSION` there already means Upgrade.
   - The module docs: one doc for each part of the project, in a
     folder of their own.
   - The plan and its phases; the commands that set up, check and
     test the project; its CI; how it is published.
   - GitHub: `gh api repos/<owner>/<repo>` gives `default_branch`,
     `has_issues`, `private`, `allow_merge_commit` and
     `delete_branch_on_merge`. `gh pr` and `gh issue` do not work in
     a cloud session; `gh api` does.
4. **Recommend a level** in one tap question, with what you saw in
   two or three lines: one doc for each module means Adopt; code
   with no such docs means Convert; a plan or an idea with no code
   is the skill `nisse-start`'s, or Shelve's. A project whose docs
   cost more than they should is adopted first: the figures of its
   first runs make the case for Align, or do not. "Stop here" is
   always an answer.

## What you never do

- Change a file before the owner has said yes to that change, with
  its reason in front of them. Where one yes covers many files, the
  owner has seen what they are.
- Change what the chosen level does not: at Adopt, the body of any
  doc, the code, the tests, `CLAUDE.md`, the project's own rules and
  gates, but for the smallest change a gate needs to leave the
  nisse's files alone (D43), or a build of the docs needs to leave
  the headers and the nisse's files out, each asked first. Of its
  CI, Adopt adds two steps, has the checkout fetch the whole
  history, and changes a check or a build there only so.
  Where the kit's check finds fault with the project's own text,
  that is the owner's to decide, as [`adopt.md`](adopt.md) says.
- Work around a check: when `tools/nisse/nisse check` fails, mend
  what is yours, or ask the owner.
- Merge by any road but `tools/nisse/nisse land <pr> --setup`.
- Change a repository's settings: a session cannot. Give the owner
  the steps for a browser, and read the setting back.
- Delete, rewrite or force-push what the owner made.
- Open a run. That is the keeper's, the skill `nisse`, once the
  owner says "assign a nisse".
