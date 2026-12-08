# Research: what others do, and what the nisse borrows

What other people building unattended AI coding systems do, checked
on 7 December 2026, and what the nisse takes from each. The plan and
the module docs cite these by tag (R1, R2 …, B1, B2 …).

There were two rounds. Round one (R1–R15) surveyed the methods. Round
two (R16–R26) filled its gaps and changed several of its conclusions;
those changes are marked in the table below and listed in "What round
two changed".

A note on sources: some sites were blocked from the research session
(ghuntley.com, kiro.dev, every.to, docs.github.com, cursor.com,
ampcode.com). Where possible the same text was read from the project's
GitHub repository instead. Lines marked *(snippet)* rest on search
excerpts that quote the page, not on the page itself.

---

## The ideas worth taking, ranked

Ranked by how much each saves without costing quality.

| # | Idea | From | In the plan |
|---|---|---|---|
| B1 | The coordinator is driven by state, not opinions. What comes next, budgets, gates and "done" are decided by scripts and by state on disk or on GitHub, never by a worker's own claim that it finished. | R5 (BMad Loop), R7 (12-factor #8) | `toolkit`, `keeper` |
| B2 | One unit of work per fresh helper. A module that cannot be described in one sentence without "and" is split. *Changed by round two: the 40–60% context target is dropped (R17).* | R1, R7 | `start`, `helper` |
| B3 | The module doc is self-contained: the work can restart from that one file. It ends with an outcome that becomes the readme. | R11 (ExecPlans), R5 (story files) | `doc-model` |
| B4 | A short, operational agent file: the exact build and test commands, and a smoke test run before new work starts. | R1, R2a | `doc-model`, `helper` |
| B5 | Check output is short and easy to search. A fast sample check exists. Helpers run exactly what CI runs. | R2e (C compiler) | `toolkit` |
| B6 | Hard retry budgets: about three consecutive failures, then the piece is deferred with a diagnosis and the run moves on. Faults in the environment (CI not starting, usage limits) do not count against the piece. | R7 (#9), R5 | `toolkit`, `keeper` |
| B7 | Nobody polls CI from a conversation. *Changed by round two: CI results arrive as events, and auto-merge is not available to cloud sessions (`PLATFORM.md` F8, F9).* | R12 | `keeper`, `toolkit` |
| B8 | Flaky tests: rerun the failed jobs once. If they pass, log the test as flaky and give it a fix-by date. Tests are never edited or deleted to get green. | R12, R2a | `toolkit`, `keeper` |
| B9 | Human attention goes on plans and briefs, not on diffs. An error in a plan compounds; an error in one line does not. | R7 (ACE) | `start` |
| B10 | A "contract" for each piece, agreed before the code: observable acceptance criteria, written in EARS style ("WHEN … THE SYSTEM SHALL …"). | R2b, R4 | `doc-model` |
| B11 | A fresh, skeptical reviewer, limited to a set number of cycles and used where the risk is worth the cost. It checks the work against the spec first, then for quality. | R9, R2b | `helper` |
| B12 | Discoveries outside the piece go to a deferred-work list, with a link to where they were found. They never widen the piece. | R5, R6, R1 | `doc-model` |
| B13 | An append-only run log kept outside every conversation, so the keeper can resume after any break without re-reading everything. | R2f, R6 | `keeper` |
| B14 | The learning loop: after the work, a few curated lines go into the project's rules, pruned often. An oversized rules file costs every session that reads it. | R8, R1 | `keeper` (the analyst's pass) |
| B15 | Each part of the system rests on an assumption about what the model cannot do. Re-test the parts as models improve and remove them one at a time. | R2b | `trials` |

## What the nisse does not take

- **Many agents at once** (Gas Town R6, agent teams R2g, Cursor R13).
  Running in parallel costs far more tokens, and agents working at once
  clash over shared files. Cursor found 20 agents with flat locking
  performed like 2–3. The nisse keeps one helper at a time.
- **A loop inside one long conversation** (the Claude Code ralph-loop
  plugin, R1). Its context is not fresh between passes, so it loses
  Ralph's main gain.
- **Per-task review of very small tasks** (superpowers R9). It
  multiplies cost. The nisse reviews per piece, and only where the
  project's settings say the risk is worth it.
- **Ceremony per feature** (Spec Kit R3, Kiro R4, BMAD R5). The nisse
  keeps one doc per module. It does not keep three files per feature.
- **Throwing the plan away and regenerating it** (Ralph R1). That works
  for a disposable to-do list. The nisse's module docs are owned and
  lasting (I14), so they are corrected, not regenerated.
- **Many agents running all night with no gate** (Ralph R1). Ralph runs
  with permissions bypassed and no limit on iterations. The nisse keeps
  CI as the gate and a budget for every piece.

---

## The sources

### R1. The Ralph Wiggum loop (Geoffrey Huntley)

A shell loop that pipes the same prompt to a fresh agent, forever. Each
pass does one task. All state lives in files:

- `specs/*`: one spec per topic.
- `IMPLEMENTATION_PLAN.md`: a list in priority order.
- `AGENTS.md`: only the commands, about 60 lines. "A bloated AGENTS.md
  pollutes every future loop's context."

There are two prompts:

- **Planning:** compare the specs with the code; write no code.
- **Building:** read the plan; pick the most important task; study the
  code ("don't assume not implemented"); build it; run the tests and the
  build; update the plan; commit; exit.

Its rules forbid placeholders, have the agent fix unrelated failing
tests, and have it note bugs that are out of scope. It aims at 40–60%
of the context window.

Weaknesses: it runs with permissions bypassed, and nothing limits the
number of passes. A Claude Code plugin version exists, but it loops
inside one session.

- https://github.com/ghuntley/how-to-ralph-wiggum
- https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop

### R2. Anthropic engineering

**a.** *Effective harnesses for long-running agents* (Nov 2025).

An initializer writes:

- `init.sh`;
- a progress file;
- a JSON feature list in which each feature has `passes:false`.

Each coding session then:

1. orients itself;
2. runs the smoke test *before* new work;
3. builds one feature;
4. commits and updates the progress file.

Agents may only flip `passes`; editing tests is "unacceptable". JSON was
used because the model rewrote markdown more readily.

https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents

**b.** *Harness design for long-running apps* (Mar 2026).

Three roles: a planner, a generator, and a skeptical evaluator. Each
sprint opens with a "sprint contract": generator and evaluator agree
what done means before the work starts. The full harness cost $200 over
6 h, against $9 for a solo run, and gave a far better result. Two
lessons:

- Every part of the harness encodes an assumption about what the model
  cannot do; remove parts as models improve.
- Without the planner, the generator under-scoped the work.

https://www.anthropic.com/engineering/harness-design-long-running-apps

**c.** *Effective context engineering* (Sep 2025).

- Context rot is real: aim for the smallest possible set of
  high-signal tokens.
- Fetch information just in time.
- Keep structured notes.
- A subagent can spend tens of thousands of tokens and return a
  summary of 1–2 k.

https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

**d.** *Building effective agents* (Dec 2024).

- The orchestrator-workers and evaluator-optimizer patterns.
- Start simple.
- Get ground truth from the environment at every step.
- Set stopping conditions.

https://www.anthropic.com/engineering/building-effective-agents

**e.** *Building a C compiler with parallel Claudes* (Feb 2026).

- Test output is kept to a few lines, with details in log files.
- Errors are one-line `ERROR` entries that grep can find.
- A `--fast` option runs a fixed 1–10% sample of the tests.
- The tests that check the work must be nearly perfect.
- CI was added once the agents started breaking existing features.

https://www.anthropic.com/engineering/building-c-compiler

**f.** *Scaling Managed Agents* (Apr 2026). An append-only session log
outside the context window lets a crashed harness wake and resume.
https://www.anthropic.com/engineering/managed-agents

**g.** *Claude Code agent teams* (experimental).

- A lead and teammates share a task list and mailboxes.
- Hooks can enforce quality gates.
- The docs say they use "significantly more tokens" and suggest one
  session for work that runs in sequence.

https://code.claude.com/docs/en/agent-teams

**h.** *Skill authoring best practices.*

- Keep the SKILL.md body under 500 lines.
- Reference files sit one level deep, with a table of contents in any
  over 100 lines.
- Use scripts for deterministic steps: only their output costs tokens.
- Write evaluations before the documentation.

https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices

### R3. GitHub Spec Kit

A chain of commands: constitution → specify → plan → tasks → implement
(and, in recent versions, converge). An `analyze` step checks that the
spec, plan, tasks and constitution agree. It is heavy for small changes.
https://github.com/github/spec-kit

### R4. Kiro specs *(snippet)*

Each spec is three files: `requirements.md` (in EARS), `design.md` and
`tasks.md`. There is an approval gate between them, and tasks run in
waves by dependency. https://kiro.dev/docs/specs/concepts

### R5. BMAD Method and BMad Loop

- `shard-doc` splits large documents into one file per section.
- The scrum master writes self-contained story files. The developer
  agent "never loads the PRD or architecture" and may edit only certain
  sections of its story.
- **BMad Loop** has no LLM in the control loop. It runs: pick a story →
  fresh dev session → verify (the spec's state, a diff that is not
  empty, the project's own verify commands) → review in a fresh
  context, at most 3 cycles → commit.
  - "Done" counts only on a completion event, never on what the model
    says.
  - A story with no progress after `max_dev_attempts` is deferred.
  - A fault in the environment pauses the run without counting against
    the story.

https://github.com/bmad-code-org/BMAD-METHOD ·
https://github.com/bmad-code-org/bmad-loop

### R6. Gas Town and Beads (Steve Yegge)

The roles:

- **Mayor:** the coordinator.
- **Polecats:** workers, each in its own worktree.
- **Witness:** spots a stuck agent and recovers it by handing its work
  on.
- **Refinery:** a merge queue that tests merges in batches and bisects
  when one fails. Workers never push to `main`.

**Beads (`bd`)** is an issue tracker built as a dependency graph:

- `bd ready` lists unblocked work;
- old closed issues are compacted away;
- it tells agents not to keep markdown to-do lists.

It costs a lot and runs many agents at once. Critics call it "design
fiction".

https://github.com/steveyegge/gastown · https://github.com/steveyegge/beads

### R7. HumanLayer (Dex Horthy)

**ACE** (advanced context engineering):

- research → plan → implement;
- after each checked phase, compact the progress back into the plan;
- keep the context 40–60% full;
- people review the research and the plan (about 200 lines), not the
  code (about 2,000 lines).

One attempt failed because its research was too shallow.

**12-factor agents:**

- own your context and your control flow;
- compact errors and stop after about 3 in a row;
- keep agents small and focused;
- the agent is a stateless reducer;
- fetch context ahead of time.

https://github.com/humanlayer/advanced-context-engineering-for-coding-agents ·
https://github.com/humanlayer/12-factor-agents

### R8. Compound engineering (Every, Kieran Klaassen)

plan → work → review → compound. "Each unit of work should make
subsequent units easier." The time splits about 80% planning and review,
20% doing the work. What was learned goes into `docs/solutions/`, and
needs pruning or it bloats.

https://github.com/EveryInc/compound-engineering-plugin

### R9. obra/superpowers

brainstorm → worktree with a clean test baseline → write the plan →
execute. Each plan task takes 2–5 minutes and has exact paths and its
own check. A fresh subagent does each task, followed by a two-stage
review (does it meet the spec, then is it good code). It uses strict
TDD. Reviewing every small task multiplies the cost.

https://github.com/obra/superpowers

### R10. Task Master, Agent OS, AGENTS.md

- **Task Master:** parse the PRD, score each task's complexity, split
  the tasks over a threshold, then `next`.
- **Agent OS:** finds the codebase's standards and injects them.
- **AGENTS.md:** an open "README for agents".

https://github.com/eyaltoledano/claude-task-master ·
https://github.com/buildermethods/agent-os ·
https://github.com/agentsmd/agents.md

### R11. OpenAI ExecPlans

A plan that stands alone: written for a novice, and "always possible to
restart from only the ExecPlan". Its required sections are Progress,
Surprises & Discoveries, Decision Log, and Outcomes & Retrospective.
Acceptance is behaviour anyone can observe. Steps can be run twice
safely.

https://github.com/openai/openai-cookbook/blob/main/articles/codex_exec_plans.md

### R12. GitHub mechanics

| Feature | GitHub Free | GitHub Pro / Team |
|---|---|---|
| Auto-merge | public repositories only | public and private |
| Protected branches, required checks | public only | public and private |
| Rulesets | public only | public and private |
| Merge queue | organisation-owned public repositories | private only on Enterprise Cloud |

- **A private repository on Free:** the keeper gates the merge itself.
  It runs `gh pr checks <n> --watch --required --fail-fast` in the
  background, then merges with `--match-head-commit <sha>`, so a commit
  pushed after the checks started is never merged unchecked.
- **On Pro:** `gh pr merge --auto` lets GitHub do the waiting.
- **Flaky tests:** rerun the failed jobs once. If they pass, log the
  test as flaky and give it an owner and an expiry. Some critical tests
  are never put aside. Google found that about 84% of pass→fail
  transitions involved flaky tests.

https://github.com/github/docs (data/reusables/gated-features) ·
https://handbook.gitlab.com/handbook/engineering/infrastructure/engineering-productivity/flaky-tests-management-and-processes

### R13. Other practice in 2026 *(snippets)*

- **Amp's handoff:** replaces "lossy" compaction with a new thread built
  for the next goal.
- **Cursor:** planners → sub-planners → workers. Even so, fresh starts
  were needed now and then against drift.
- **Devin playbooks:** Procedure, Specification, Advice, Forbidden
  Actions, Required input.

### R14. Documentation patterns

- **ADR (Nygard):** context, decision, status (proposed, accepted or
  superseded) and consequences. A decision that is replaced is marked
  superseded, never rewritten.
- **Diátaxis:** four kinds of page (tutorial, how-to, reference,
  explanation), one kind per page. A module readme is reference plus
  explanation; the steps for building go in the agent file.
- **C4:** context → container → component → code. The project-wide
  docs describe context and containers; each module doc is one
  component.
- **Docs as code:** docs live in the same repository and land in the
  same pull request, with checks in CI.

https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions ·
https://diataxis.fr/ · https://c4model.com/

### R15. The antikron structure (the owner's brother)

Studied directly from the repository on 7 December 2026.

**Its strengths:**

- One doc per module, with 16 sections.
- A module index where each state is one word.
- Design and build happen in separate conversations.
- A "continue" table keyed on the Status.
- Questions with lettered answers, the recommended answer first.
- Budgets: estimated first, then measured.
- Every rule names the gate that checks it.
- A docs gate that enforces the sections, the states and the ticked
  checklists.
- Defects are closed by a named test.
- A record of pivots, and a queue for new ideas.

**Its costs:**

- Every round reads about 29 k tokens of shared documents before it
  reaches its module, and well over 100 k in total.
- `ROUNDS.md` is a shared log of 197 KB that grows with every round.
- Module docs run 30–105 KB and mix design with build history.
- Over 29 "Decisions" tables restate the same rules.
- An answer the nisse takes for the owner is written in six places.
- Instructions went stale after `ROUNDS.md` was split out.

`modules/doc-model.md` keeps the strengths and fixes the costs.

---

## Round two

A note on sources for this round: the research session could reach
only GitHub. Three kinds of source are marked:

- *(read)*: read in full, either on GitHub or in the guidance files
  Anthropic ships inside Claude Code.
- *(second-hand)*: a full write-up by someone else was read, not the
  original.
- *(unverified)*: only search excerpts were seen. Figures marked this
  way shaped defaults that the first runs will measure. None is relied
  on as fact.

### What round two changed

| # | Change | From |
|---|---|---|
| B16 | Scripts make the control decisions: the next slice, the brief, the merge gate. The keeper runs them. | R17, and B1 taken to its end |
| B17 | No rotation of conversations on context size. A helper ends at its task boundary. | R17, R26 |
| B18 | Instructions give the goal, what done looks like and the boundaries. Step-by-step procedures and "verify your work" lines are left out. | R17 |
| B19 | A small must-read and a map, not "read everything first". Rules are enforced by checks whose messages say how to fix. | R17, R16 |
| B20 | Module docs hold behaviour, interface, acceptance and decisions. No build steps, no copied code. | R18, R19 |
| B21 | Every module has one done-check command, and its output is the evidence. The keeper never relies on a helper's own account. | R20, R21 |
| B22 | One review per pull request, of the finished diff, against the module's written criteria, by a reviewer with a fresh context. | R17, R21 |
| B23 | Limits are enforced outside the helper and not shown to it. Sizes come from measured medians, not predictions. | R22 |
| B24 | Boundaries have a middle tier. With nobody to ask, it means "decide and log" for what can be undone and "park" for what cannot. | R19, R25 |
| B25 | For existing code: a verified map, zones, and tests that pin today's behaviour before any change. | R24 |
| B26 | Notes carried from run to run are reviewed and pruned. Rules are retired by test. | R23, R17 |
| B27 | A path for a helper to report that its task or environment is broken, to a place the owner already reads. | R17 |

### R16. OpenAI, "Harness engineering" (Feb 2026) *(second-hand)*

A team shipped about a million lines with no hand-written code.

- The root instruction file is a map of about 100 lines that points
  into `docs/`. One large file failed: it could not be checked for
  coverage or freshness.
- The repository is the system of record: design docs, plans that are
  checked in with their progress and decisions, a quality score.
- Linters and structural tests enforce the architecture, and their
  error messages tell the agent how to fix the problem.
- A recurring doc-gardening agent opens pull requests for stale docs.

It is a self-report, with no figures for rework or defects.

https://openai.com/index/harness-engineering/ ·
https://github.com/lopopolo/harness-engineering

### R17. Anthropic's harness audit and model migration guides *(read)*

Shipped inside Claude Code 2.1.337. The strongest source in either
round, because it describes the current models directly.

**Guards current models no longer need:**

- Context resets, session rotation, and fixed sprint loops. "Each
  reset throws away working state." Keep the plan step; remove the
  choreography.
- A required plan or to-do tool, and checklists for open-ended work.
  "State the goal and what done looks like, not a checklist."
- A reviewer on every step, for work that fits one context.
- Large context loaded before work starts. It is re-sent on every
  request. Retrieve just in time.
- "Verify your work" instructions. Current models verify unprompted,
  and the instruction doubles the checking.

**What stays:**

- Deterministic checks: tests, validators, permission gates.
- A check of whether the finished task meets its written criteria.
- Exact scripts for fragile operations.
- Any part with a current measured win.

**Problems on any model:**

- Switching the model mid-conversation breaks the cache.
- Tool output that is cut with no marker, or an error that says
  neither what failed nor what to do.
- Start-up code that is not safe to run twice.

**Worth adding for unattended runs:** a way for the agent to report a
broken task or environment.

**How to test a change:** one finding at a time, on real tasks at
full length, same model and settings on both sides, scoring cost per
completed task as well as success.

### R18. Critiques of spec-driven development *(unverified, second-hand)*

- Birgitta Böckeler (martinfowler.com) names three levels: spec-first
  (thrown away after shipping), spec-anchored (kept as the living
  doc), spec-as-source. Most tools reach only the first. The nisse's
  design-to-readme doc is spec-anchored.
- Her findings: one tool turned a small bug into 4 user stories and
  16 acceptance criteria; another produced so much repetitive
  markdown that reviewing code was easier. Agents ignore parts of a
  spec anyway.
- Others report 1,300 lines of markdown for a date-display feature,
  and "10x slower, same bugs".
- Some spec does pay: cutting a full spec to a bare user story raised
  token use by about 30% in one study.
- Implementation detail helps agents but decays fastest.

https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html

### R19. What makes a spec or instruction file work *(unverified, read)*

- Addy Osmani: the best agent files cover commands, testing, project
  structure, code style, git workflow and boundaries. Boundaries have
  three tiers: always, ask first, never. Several short specs beat one
  long one.
- Claude Code's docs *(read)*: the root file holds the exact
  commands, the places where the code misleads, and decisions
  recorded nowhere else. It leaves out what can be learned from the
  code, and stays under about 200 lines.
- One study found instruction files written by a model lowered
  success and raised cost, while hand-written ones helped.
- Anthropic *(read)*: approval rules are applied literally. Name the
  exact actions.

https://addyosmani.com/blog/good-spec/

### R20. Verification and backpressure *(second-hand, unverified)*

- Boris Cherny, who leads Claude Code: giving the model a way to
  verify its work is the top tip, by his estimate a 2–3x gain in
  quality.
- Armin Ronacher: tools must be fast and fail clearly. All commands
  in one place. One log file.
- A vendor study of 27,000 runs: about 64% of spend went to runs that
  failed, and step count was the only real driver of cost.
- Claude Code's docs *(read)*: ask for a pass/fail check and its
  printed output as evidence. A hook can trim test output to its last
  lines.

### R21. Many agents, review, and trusting reports *(unverified, read)*

- Multi-agent systems use 3–15 times the tokens of one agent.
  Claude Code's agent teams use about 7 times *(read)*.
- Cognition: many agents may read; one thread writes. Review works
  best when the reviewer shares no context with the author.
- Cursor: locking cut 20 agents to the output of 2–3.
- One study found 37% of sampled agent work reports held an
  unfaithful claim, most often overstated success.
- A post-mortem of an unattended setup: agents wrote approval files
  that later agents took for real sign-off.

### R22. Estimating size and cost *(unverified)*

- Agents predict their own cost poorly (correlation 0.05–0.39) and
  always low. The same task varied widely between runs; identical
  specs varied by about a third.
- A cheap probe run predicts far better than a guess.
- A budget shown to the model moved nothing: it was never mentioned
  in 14,000 messages. Removing a displayed budget lowered cost at
  equal performance (Anthropic).
- METR's late-2026 measure puts current models at many hours of
  expert work at 50% reliability, with very wide error bars. Half a
  day per slice is a cautious starting size.

### R23. Since mid-2026 *(read, unverified)*

- Current models have 1M-token context. Opus 5.5 is about half the
  price per token of Fable 5.2 *(read)*.
- Effort: on the newest models most of the gain arrives by `high`;
  the level above costs many more tokens for a small gain *(reported
  from Anthropic's guide; not checked line by line)*.
- Over 80% of Claude Code's own system prompt was deleted for a newer
  model, with the advice to test by deletion.
- Stale rules pile up: carried-over notes changed behaviour long
  after their reason was gone. Retire rules.
- Newer Claude Code features to watch, some in beta and some only for
  team plans: scheduled tasks triggered by GitHub events, `/goal` (a
  condition checked before a turn may end), automatic fixing of
  failed CI on a pull request.

### R24. Existing codebases *(unverified)*

- Map the code into zones. Agents change mixed-quality areas only
  after tests exist that pin current behaviour.
- Pin tests capture what the code does, bugs included. Make the
  capture repeatable first. Commit them apart from any refactor.
- An unchecked architecture summary is worse than none. Tie each
  claim to a file and line. Make the first pass read-only.

https://addyosmani.com/blog/brownfield-agentic-engineering/

### R25. Decisions with an owner who does not code *(unverified)*

- Assume, log and proceed for what can be undone. Ask only for what
  cannot, for missing access, and for costly product calls with no
  precedent.
- Send questions as one batch. Park only the unit affected.
- Write log entries in the owner's words, with context and
  consequence.
- Asking only when unsure solved more tasks than never asking, with
  fewer questions than always asking.

### R26. Context length and compaction *(unverified)*

- Reliability falls as input grows, even on easy tasks (Chroma, 2025
  models).
- The "40% of the window" rule is a practitioner's heuristic with no
  controlled measurement behind it.
- Compaction is rare but expensive when it happens, and corrections
  follow it more often.
- With 1M-token models and progress kept on disk, compaction settings
  made no measurable difference to results.

A fresh conversation per unit of work stays sound: it is a task
boundary. Splitting one unit across conversations to manage context
is what the evidence no longer supports.
