# The owner's ideas

Every idea the owner has put forward for the nisse, in one place. Each
idea has a status:

- **kept**: in the plan as stated
- **changed**: in the plan, in a changed form (the change is given)
- **dropped**: not in the plan (the reason is given)

This is a list, not a log. When an idea changes, its line is edited in
place. New ideas go at the end. The last column names the doc that
carries the idea: `PLAN.md`, or a module doc under `docs/modules/`.

Last reviewed: 7 December 2026, against the second draft of the plan.

---

## Purpose

| # | Idea | Status | Where |
|---|---|---|---|
| I1 | The nisse is unattended coding that can run at any time. The "night" framing is dropped. | kept: "a run" replaces "a night" | PLAN |
| I2 | It is for coding projects of every kind, from those with no real structure to those with an excellent one. | kept | start |
| I3 | Efficiency is a goal in its own right, not just staying inside the limits. Long run times and waits across limit resets are fine. Usage spent unwisely is the thing to cut. | kept | PLAN §2, §3 |
| I4 | Quality must not drop to buy efficiency. Every check stays in place at the end of every component. | kept | PLAN §3, toolkit, helper |
| I5 | The owner is not attached to any of these ideas. The aim is for projects to go smoothly and efficiently. | kept: it is why several ideas below are "changed" | — |

## Roles and conversations

| # | Idea | Status | Where |
|---|---|---|---|
| I6 | A keeper holds the whole-project view and hands work to helpers. | changed: the keeper holds almost nothing. Scripts read the project's state from the repository and GitHub and tell the keeper what to do, so every wake is cheap and any conversation can take over | keeper, toolkit |
| I7 | Helpers run one after another, each given only the context it needs. | kept: one helper per slice, started with a brief copied from the module doc | helper, toolkit |
| I8 | The helper does its job and reports to the keeper. The keeper manages documents, GitHub waits, analysts and the next helpers. | changed: the helper writes its own module doc once, at the end (D1). The keeper manages GitHub, the analyst and the next helper, and trusts GitHub, not the helper's report | helper, keeper |
| I9 | Different nisses for different tasks. | kept: start, keeper, helper, analyst | PLAN §5 |
| I10 | A project-start nisse that makes sure every project has the right doc structure, optimised for building. | kept | start |
| I11 | The start nisse runs with the owner, asking design questions as it goes. | kept (D4) | start |
| I12 | It turns a rough plan into something as good as or better than the plan the owner's brother made for antikron. | kept: scored against a rubric | start, doc-model |
| I13 | It converts existing projects to one owned doc per module, if they are not converted already. | kept (D5) | start |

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
| I19 | A third conversation checking in hourly, reading the last helper's transcript and planning token savings. | changed: replaced by I20–I22. An hourly reader costs nearly what it saves | analyst |
| I20 | The keeper estimates how long each piece should take, and an overrun triggers an analyst. | changed in one detail: the yardstick is the project's measured median for that size of slice, and the trigger is twice it. Models predict their own cost poorly, and measured history does not | analyst, keeper |
| I21 | The analyst's fixes go into the next helper during the same run. | kept (D2), as notes in the run issue that the next brief carries. Changes to the process itself go to the owner | analyst |
| I22 | A combined analyst: a daily report, plus a look whenever a problem is detected. | kept (D2). It is a subagent of the keeper, not a conversation of its own | analyst |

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
| I27 | Never change the helpers' model from the one the owner chose. | kept. A switch would also break the cache | keeper |

## Talking to the owner

| # | Idea | Status | Where |
|---|---|---|---|
| I28 | Every question to the owner is tap-to-answer. | kept | start, keeper |
| I29 | Starting a run: show the last run's settings, one tap to go. | kept (D6) | keeper |
| I30 | A report the owner reads when they come back. | kept: the return report | keeper |
| I31 | Each project has a name from Scandinavian folklore that fits its work. | kept, see I32 | keeper |

## Decisions of 7 December 2026

| # | Idea | Status | Where |
|---|---|---|---|
| I32 | Plain skill names, plus folklore: conversations are `<folklore name>-<role>`. | kept (D10) | keeper |
| I33 | Every design is written up front. A questionnaire at the start of a run can revisit designs. Existing up-front designs are analysed, then adjusted or converted. | kept (D8). Designs hold what and why, not build steps, which is what keeps them true | start, keeper |
| I34 | Designing just in time is a mode, for stubs and for adjusting an existing design. | kept | start |
| I35 | A fresh reviewer checks every piece before its pull request. | kept (D9): one review of the finished slice against the module's written criteria | helper |
| I36 | A run's budget is a number of modules. | kept (D11) | keeper |
| I37 | For antikron: identify the issues and ask the owner before changing anything, giving the reasons. | kept (D5) | start |
| I38 | The run log is per project, in the project's own repository, as an issue. | kept (D7) | keeper, toolkit |
| I39 | Helpers read a small must-read and use a map for the rest. | kept (D12) | doc-model, helper |
| I40 | The nisse installs a small kit inside each project's repository. | kept (D13) | helper, toolkit, start |
