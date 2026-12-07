# The owner's ideas

Every idea the owner has put forward for the nisse, in one place. Each
idea has a status:

- **kept**: in the plan as stated
- **changed**: in the plan, in a changed form (the change is given)
- **open**: not decided yet
- **dropped**: not in the plan (the reason is given)

This is a list, not a log. When an idea changes, its line is edited in
place. New ideas go at the end of their group. `PLAN.md` names each
idea by its number (I1, I2 …) where it uses it.

Last reviewed: 7 December 2026.

---

## Purpose

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I1 | The nisse is unattended coding that can run at any time. The "night" framing is dropped: it is not tied to the owner sleeping. | kept | Whole plan. "A run" replaces "a night". |
| I2 | It is for coding projects of every kind, from those with no real structure to those with an excellent one. | kept | PLAN §3 (project kinds), §6 (start nisse) |
| I3 | Efficiency is a goal in its own right, not just staying inside the limits. Long run times are fine. Waiting across limit resets is fine. Time and usage spent unwisely is the thing to cut. | kept | PLAN §2 (goals), §10 (efficiency) |
| I4 | Quality must not drop to buy efficiency. Every check stays in place at the end of every component. | kept | PLAN §2, §11 (quality gates) |
| I5 | The owner is not attached to any of these ideas. The aim is for projects to go smoothly and efficiently. | kept | Guides every "changed" and "dropped" status here |

## Roles and conversations

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I6 | A keeper holds the whole-project view and hands work to helpers. | changed: the keeper holds the project's *map* (the index and its own control file), not the whole project in its conversation. It rebuilds what it needs from files and GitHub each time it wakes, so its wakes stay cheap. | PLAN §7 |
| I7 | Helpers run one after another, each given only the context it needs for its piece. | kept | PLAN §8 |
| I8 | The helper does its job and reports to the keeper. The keeper manages documents, GitHub waits, analysts and the next helpers. | changed: the helper writes its own module doc once, at the end of its piece, in the same pull request (owner, 7 Dec 2026). The keeper still owns the control file, GitHub, the analyst and the next helper. | PLAN §5, §7, §8 |
| I9 | Different nisses for different tasks. | kept: a family of skills (start, keeper, helper, analyst, return report) | PLAN §4 |
| I10 | A project-start nisse that makes sure every project has the right doc structure, and that the design plan and structure are optimised for building. | kept | PLAN §6 |
| I11 | The start nisse runs with the owner, asking design questions as it goes. | kept (owner, 7 Dec 2026) | PLAN §6 |
| I12 | The start nisse turns a rough plan into something as good as or better than the plan the owner's brother made for antikron. | kept | PLAN §6, §5 |
| I13 | The start nisse converts existing projects to one owned doc per module, if they are not converted already. | kept (owner, 7 Dec 2026) | PLAN §6.4 |

## Documents

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I14 | One owned doc per module that grows from design plan into the module's readme. It covers what was done and what is left, with no excess. (From the owner's brother.) | kept | PLAN §5 |
| I15 | Stateless: any AI, at any time, with no other context, can pick up a module from its doc. | kept | PLAN §5, §8 |
| I16 | No running logs or throwaway docs. | kept: a round's history goes into its module's own doc, not a shared log. | PLAN §5.4 |
| I17 | Stop the reading loops. About two-thirds of the usage was spent re-reading one huge plan that changed every time a note was added. | kept: fixed at the root by small owned docs written once per piece, and the read-once rule | PLAN §5, §10 |
| I18 | Module docs are updated for accuracy at the end of each session. | kept: at the end of each piece, by the helper that built it | PLAN §5.3 |

## The analyst

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I19 | A third conversation running alongside, checking in hourly, reading the last helper's transcript and planning token savings for the keeper to apply in the next helper. | changed: replaced by I20 and I21. An hourly reader costs nearly as much as it saves, and changing helpers every hour makes results hard to compare. | PLAN §9 |
| I20 | The keeper estimates how long each piece should take. A helper that goes well over its estimate triggers an analyst to see what can be tuned. | kept | PLAN §9.2 |
| I21 | The analyst's fixes go into the next helper's brief, during the same run. | kept, with limits: it may change the brief, how the work is split, or unstick a helper. It never changes what is read, what is checked, or the model. Every change is logged with figures. | PLAN §9.3 |
| I22 | A combined analyst: a daily report, plus a look whenever a problem is detected. | kept | PLAN §9.1, §9.2 |

## Checks and GitHub

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I23 | All checks run and pass at the end of each component. | kept | PLAN §11 |
| I24 | Check loops get fixed as they are found. The four kinds seen: re-running tests, waiting on CI, red checks it could not fix, flaky CI. | kept: each has a built-in rule | PLAN §11.3 |
| I25 | Would it be more efficient for the keeper to wait on GitHub's checks? | kept: the keeper waits, never the helper, in a background command that costs nothing while it runs. Where GitHub allows auto-merge, GitHub does the waiting. The plan is not known, so the start nisse tries to turn auto-merge on (§17). | PLAN §12 |

## Usage and limits

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I26 | When the model hits a usage limit, wait for the reset and go on with the same model. | kept (owner, 7 Dec 2026) | PLAN §13 |
| I27 | Never change the helpers' model from the one the owner chose. | kept (from the earlier skill) | PLAN §13, §14 |

## Talking to the owner

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I28 | Every question to the owner is tap-to-answer. No "answer like 1a 2c". | kept (owner, 7 Dec 2026) | PLAN §15 |
| I29 | Starting a run: show the last run's settings, one tap to go, or tap to change them. | kept (owner, 7 Dec 2026) | PLAN §7.1 |
| I30 | A report the owner reads when they come back: what landed, what it cost, what is waiting on them. | kept, renamed "the return report" | PLAN §7.7 |
| I31 | Each project's keeper has a name from Scandinavian folklore that fits its work. | changed by I32: the name belongs to the project, and every conversation of that project carries it | PLAN §4, §7.1 |

## Decisions of 7 December 2026

The owner's answers to the plan's questions (PLAN §17).

| # | Idea | Status | Where in the plan |
|---|---|---|---|
| I32 | Plain skill names, plus folklore: each project's conversations are named `<folklore name>-<role>` (`Urvord-keeper`, `Urvord-helper 3`) instead of "nisse-keeper". | kept | PLAN §4 |
| I33 | Every design is written up front. A questionnaire at the start of a run can revisit designs. A project that already has up-front designs gets them analysed, then adjusted, or converted completely where they fall short. | kept | PLAN §6.1, §6.2 step 7, §7.2 |
| I34 | Designing just in time is a mode: for projects that have only stubs, and for adjusting a design that already exists. | kept | PLAN §6.1 |
| I35 | A fresh reviewer checks every piece before its pull request. | kept | PLAN §8.3, §11.4 |
| I36 | A run's budget is a number of modules. | kept | PLAN §7.2 |
| I37 | For antikron: identify the issues and ask the owner before changing anything, giving the reasons. The owner decides, not their brother. | kept | PLAN §6.4 |
| I38 | The run log is per project, in the project's own repository: an issue, so it stays out of the project's files. | kept | PLAN §7.6 |
