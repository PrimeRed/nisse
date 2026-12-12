# The owner's ideas

Every idea the owner has put forward for the nisse, in one place. Each
idea has a status:

- **kept**: in the plan as stated
- **changed**: in the plan, in a changed form (the change is given)
- **dropped**: not in the plan (the reason is given)

This is a list, not a log. When an idea changes, its line is edited in
place. New ideas go at the end. The last column names the doc that
carries the idea: `PLAN.md`, or a module doc under `docs/modules/`.

Last reviewed: 8 December 2026, after the fresh-eyes review of the
approved plan.

---

## Purpose

| # | Idea | Status | Where |
|---|---|---|---|
| I1 | The nisse is unattended coding that can run at any time. The "night" framing is dropped. | kept: "a run" replaces "a night" | PLAN |
| I2 | It is for coding projects of every kind, from those with no real structure to those with an excellent one. | kept | start |
| I3 | Efficiency is a goal in its own right, not just staying inside the limits. Long run times and waits across limit resets are fine. Usage spent unwisely is the thing to cut. | kept | PLAN §2, §3 |
| I4 | Quality must not drop to buy efficiency. Every check stays in place at the end of every component. | kept | PLAN §3, toolkit, helper |
| I5 | The owner is not attached to any of these ideas. The aim is for projects to go smoothly and efficiently. | kept: it is why several ideas below are "changed" | none |

## Roles and conversations

| # | Idea | Status | Where |
|---|---|---|---|
| I6 | A keeper holds the whole-project view and hands work to helpers. | changed: the keeper holds almost nothing. Scripts read the project's state from the repository and GitHub and tell the keeper what to do, so every wake is cheap and any conversation can take over | keeper, toolkit |
| I7 | Helpers run one after another, each given only the context it needs. | kept: one helper per slice, started with a brief copied from the module doc | helper, toolkit |
| I8 | The helper does its job and reports to the keeper. The keeper manages documents, GitHub waits, analysts and the next helpers. | changed: the helper writes its own module doc once, at the end (D1). The keeper manages GitHub and the next helper, and trusts GitHub, not the helper's report | helper, keeper |
| I9 | Different nisses for different tasks. | kept: six nisse. Four are conversations (start, adapt, keeper, helper); the reviewer is a subagent; the analyst is a script with a thinking pass | PLAN §5 |
| I10 | A project-start nisse that makes sure every project has the right doc structure, optimised for building. | kept | start |
| I11 | The start nisse runs with the owner, asking design questions as it goes. | kept (D4) | start |
| I12 | It turns a rough plan into something as good as or better than the plan the owner's brother made for antikron. | kept: scored against a rubric | start, doc-model |
| I13 | It converts existing projects to one owned doc per module, if they are not converted already. | kept (D5): it is now adapt's job, at the level the owner picks | adapt |

## Documents

| # | Idea | Status | Where |
|---|---|---|---|
| I14 | One owned doc per module that grows from design plan into the module's readme. (From the owner's brother.) | kept | doc-model |
| I15 | Stateless: any AI, at any time, with no other context, can pick up a module from its doc. | kept, and extended to the keeper | doc-model, keeper |
| I16 | No running logs or throwaway docs. | kept: a module's history lives in its own doc | doc-model |
| I17 | Stop the reading loops: two thirds of the usage went on re-reading one huge plan that kept changing. | kept: small owned docs, written once per slice, and a small must-read | doc-model, helper |
| I18 | Module docs are updated for accuracy at the end of each session. | kept: at the end of each slice, by its helper | doc-model, helper |

## The analyst

| # | Idea | Status | Where |
|---|---|---|---|
| I19 | A third conversation checking in hourly, reading the last helper's transcript and planning token savings. | changed: a script measures every slice, at no cost, and posts a table on its pull request (D14). A reader of transcripts costs a fifth to a third of the slice it reads | toolkit |
| I20 | The keeper estimates how long each piece should take, and an overrun triggers an analyst. | changed: the yardstick is measured, not estimated: fixed ceilings on a few counters, and twice the project's median once five slices exist. Passing one flags the slice, and the helper itself says why in five lines while its context is still warm (D14) | toolkit, helper |
| I21 | The analyst's fixes go into the next helper during the same run. | changed: a fix reaches the next helper only through the repository: a corrected Map, a queue line, or a rule the owner approves. Notes passed on the side were live tuning by another name (D14) | helper, keeper |
| I22 | A combined analyst: a daily report, plus a look whenever a problem is detected. | changed: figures on every pull request and on demand from `nisse report`. The analyst's thinking pass runs at the close of each run, and at once when two slices in a row are flagged, and gives at most three proposals as tap questions. No daily report, since nobody acts on one mid-run (D14) | toolkit, keeper |

## Checks and GitHub

| # | Idea | Status | Where |
|---|---|---|---|
| I23 | All checks run and pass at the end of each component. | kept: `nisse finish` and `nisse land` enforce it | toolkit |
| I24 | Check loops get fixed as they are found: re-running tests, waiting on CI, red checks it could not fix, flaky CI. | kept: each has a rule built into the scripts | toolkit, keeper |
| I25 | Would it be more efficient for the keeper to wait on GitHub's checks? | kept: the keeper waits, never the helper, and CI results come to it as events, so the wait costs nothing. Auto-merge turned out not to be available to cloud sessions | keeper, PLATFORM F8, F9 |

## Usage and limits

| # | Idea | Status | Where |
|---|---|---|---|
| I26 | When the model hits a usage limit, wait for the reset and go on with the same model. | kept (D3) | keeper |
| I27 | Never change the helpers' model from the one the owner chose. | kept for all work that needs judgment, and no model changes during a run. The keeper and tidy-up slices may run on a lighter model, by the owner's choice (D25) | keeper |

## Talking to the owner

| # | Idea | Status | Where |
|---|---|---|---|
| I28 | Every question to the owner is tap-to-answer. | kept | start, keeper |
| I29 | Starting a run: show the last run's settings, one tap to go. | kept (D6) | keeper |
| I30 | A report the owner reads when they come back. | kept: the return report | keeper |
| I31 | Each project has a name from Scandinavian folklore that fits its work. | changed: it is the owner's choice, see I44 | keeper |

## Decisions of 7 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I32 | Plain skill names, plus folklore: conversations are `<folklore name>-<role>`. | changed: the name is the owner's choice, see I44 | keeper |
| I33 | Every design is written up front. A questionnaire at the start of a run can revisit designs. Existing up-front designs are analysed, then adjusted or converted. | changed (D15): every module gets a stub up front; full designs are written one phase ahead, at the end of each run. Designing everything now stays on offer. Existing designs are left as they are and treated as the shelf | start, adapt, keeper |
| I34 | Designing just in time is a mode, for stubs and for adjusting an existing design. | kept: one phase ahead is the default, and a module marked for review is redesigned just before it is built | doc-model, toolkit |
| I35 | A fresh reviewer checks every piece before its pull request. | kept (D9): one review of the finished slice against the module's written criteria | helper |
| I36 | A run's budget is a number of modules. | kept (D11) | keeper |
| I37 | For antikron: identify the issues and ask the owner before changing anything, giving the reasons. | kept (D5) | adapt |
| I38 | The run log is per project, in the project's own repository, as an issue. | kept (D7) | keeper, toolkit |
| I39 | Helpers read a small must-read and use a map for the rest. | kept (D12) | doc-model, helper |
| I40 | The nisse installs a small kit inside each project's repository. | kept (D13) | helper, toolkit, start, adapt |

## Decisions after the independent review, 7 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I41 | Adopt antikron early. | kept (D16): Phase 3, straight after the first end-to-end version works. The kit and a header on its docs; nothing else changes | PLAN §7, adapt |
| I42 | An "adapt" nisse, like start, that brings an existing plan into line with this way of working. | kept (D17): the skill `nisse-adapt`, with levels the owner picks: adopt, shelve, align, convert, re-plan, upgrade | adapt |
| I43 | Ideas more fleshed out than a stub, and plans too extensive for the format, are kept somewhere for reference. | kept (D18): the shelf, `docs/sources/`. Kept whole, pointed to from module docs, read when a module is designed, never squeezed to fit | doc-model, adapt, start |
| I44 | The owner is given a choice between a folklore name and a plain, correct name. | kept (D19): asked at setup as a tap question, three folklore names offered beside the project's own name; changeable at any run's settings | keeper, start, adapt |
| I45 | A script can be a nisse too. Something should still think about what went wrong for efficiency and suggest solutions as the run goes. | kept (D14): the analyst is a script plus a thinking pass. It thinks at the close of every run, and mid-run when two slices in a row are flagged, when it can also stop the run. It reads small tables, not whole records | keeper, toolkit |
| I46 | Where the nisse cannot change a setting itself, it reminds the owner to: first of all, to turn on automatic deletion of merged branches. | kept: start and adapt ask at setup; the script reads the setting and the keeper reminds at every run until it is on | toolkit, keeper, start, adapt |

## Suggested by Claude and accepted by the owner, 7 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I47 | Screenshots of finished work in the return report, so the owner judges by looking. | kept (D20) | helper, keeper |
| I48 | A whole-product check at the end of each phase. | kept (D21): a walkthrough module closes every phase | doc-model, start, adapt |
| I49 | Undo a run. | kept (D22): `nisse revert`, on the owner's word | toolkit, keeper |
| I50 | Security basics: scans for committed secrets and risky dependencies; new dependencies listed. | kept (D23) | start, adapt, toolkit |
| I51 | A coder's-eyes flag on risky changes, with a summary to forward. | kept (D24): advice, never a block | toolkit, keeper |
| I52 | A lighter model for the roles that only follow a script. | kept (D25): the keeper and tidy-up slices | keeper, toolkit |
| I53 | Checks that are quiet when they pass; screenshots taken by one command, not improvised. | kept | toolkit, start, helper |
| I54 | Test one skill against three before choosing how to package. | kept (D27): the owner's call, made on the test's figures at packaging | PLAN §5, trials |

## From the fresh-eyes review, accepted by the owner, 8 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I55 | Close three holes in the merge gate: a build changing its own done-check, a helper changing the settings file, a stranger writing into the run's log. | kept (D28) | toolkit, helper, doc-model |
| I56 | A notification to the owner's phone when a run closes. | kept (D29): one, at the close; checked first by S16 | keeper, trials |
| I57 | Prove one unattended landing before building the measuring and the rarer commands. | kept (D30) | PLAN §7, toolkit, trials |
| I58 | Check in Phase 0 that a lighter keeper started as its own session can do the job, and how a skill reaches the account; install once before antikron. | kept (D31): S14, S15, and a first install at the end of Phase 2 | trials, PLAN §7 |

## From the Phase 0 spikes, chosen by the owner, 8 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I59 | A helper's first message states its goal and gives its leave, since a helper will not take a task from a script's output or from a later message. | kept (D32) | helper, toolkit |
| I60 | Let a helper use a connected account only where the module's design names it. | kept (D33) | helper, doc-model |
| I61 | Let helpers message the keeper without asking. | changed (D34): a rule in the kit did not lift the prompt, so the keeper's script opens the pull request first and CI's result on the helper's push wakes the keeper | toolkit, keeper, helper |

A usage brake per slice was also suggested and not taken up. The
analyst's pass on two flagged slices in a row is the nearest thing
(D14).

## From doubts a reader raised, chosen by the owner, 12 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I62 | Ask what kind of thing a project is, from thorough research, with creative thinking, and worked out with the owner where none fits. | kept (D44) | PLAN, start |
| I63 | Let the owner try the shape before the plan is agreed, and scrap it if it is wrong. | kept (D45): a rough, throwaway version first | PLAN, start |
| I64 | Prove that the nisse can build enterprise software, judged by a coder. | kept (D46): once, after roll-out, and nothing built in for it | PLAN, trials |
| I65 | Tell the owner, before anything is built, that any last checks by hand on the design are best made now. | kept (D47) | start |
