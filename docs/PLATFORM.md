# Platform facts the design rests on

What Claude Code's cloud sessions can and cannot do, as of 7 December
2026. The module docs cite these by tag (F1, F2 …).

Each fact says how it is known:

- **documented**: read in the official docs (code.claude.com/docs,
  platform.claude.com/docs).
- **observed**: seen in the session that wrote this plan.
- **to try**: a spike in [`modules/trials.md`](modules/trials.md)
  will confirm it before anything is built on it.

When a spike is run, its yes or no is recorded here with the date.

| # | Fact | Known by | Spike |
|---|---|---|---|
| F1 | A cloud session loads from its clone: `CLAUDE.md`, `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, and (in a session with one repository) the hooks and permissions in `.claude/settings.json`. Skills enabled on the owner's claude.ai account also load. A repository cannot make a session install a plugin. Because account skills load in helpers too, the keeper's skill must say it is not for them | documented; the account skills also observed | S1 |
| F2 | Hooks run in cloud sessions. A Stop hook can block the end of a turn, up to eight times in a row. A SessionStart hook's output is added to the conversation, up to 10,000 characters, and runs again on resume | documented | S5, S10 |
| F3 | A subagent starts with a fresh context, can be given a model, tools and skills in its definition, and returns only its summary. Its usage counts against the same limits | documented | S6 |
| F4 | A session's figures can be read from outside it: cost, tokens by kind (fresh input, cache read, cache write, output), context in use, and the account's usage state with its reset time. Seen again on 8 December 2026: a session's details give its context in use and the usage state with its reset time. Where cost and tokens by kind were read was not written down, so S6 finds it again | observed | S6, S11 |
| F5 | A scheduled task starts a whole new cloud session each time it fires, with the repository cloned. The shortest interval is one hour. A message can also be scheduled into an existing session, and that survives a restart. A scheduled task that starts fresh sessions can ask for a notification to the owner's phone when its run finishes | documented; the notification from the tool's own description, 8 Dec 2026 | S13, S16 |
| F6 | Current models have a 1M-token window at the same price per token throughout. Claude Code compacts a conversation at about 367k tokens by default | documented; observed | none |
| F7 | On a subscription, a main conversation's context is cached for one hour; a subagent's for five minutes. A request after the cache has lapsed pays to store the whole context again | documented | S4 |
| F8 | A session's container can be paused and reclaimed when idle. Background commands and subagents are not restored; the conversation is. Pull-request events (CI results, review comments) can be delivered into a session. A worker restart happened several times in the session that wrote this plan | documented; observed | S3, S12 |
| F9 | The GitHub proxy refuses GraphQL, so `gh pr …` and `gh issue …` fail; REST calls through `gh api` work. It also refuses changes to a repository's settings, whoever approves them. So a session cannot turn on auto-merge for a repository, protect a branch or change the default branch. A session's instructions (8 Dec 2026) add three things, none tried: REST stand-ins exist for some pull-request actions that need GraphQL, auto-merge on one pull request among them, which the design does not use; every write to check runs and check suites is refused; failed jobs are rerun through the Actions API | documented; the settings refusal observed | S2 |
| F10 | A subscription has a five-hour limit and a weekly limit, plus a separate weekly limit for some models. How cached reads count toward them is not documented and cannot be measured from inside a session, so the design does not depend on it | documented | S8 |
| F11 | Workflows (scripts that run subagents in a fixed order) work in cloud sessions and pause at a usage limit. Their agents are subagents, with the five-minute cache | documented | none |
| F12 | A message sent to a working session reaches it only when its turn ends | observed by the old nisse, 5 Dec 2026 | S11 |
| F13 | One session can create another (with a repository, model, effort and title), message it, interrupt it, rename it, read its state and its events, and schedule a message to itself. It cannot see inside another session's container. From the tools' own descriptions (8 Dec 2026): a new session takes a permission mode no wider than its starter's and a list of commands approved in advance; its state from outside reads working, blocked, ready for review, completed or failed; one that ends cleanly may not report back; a pull request's events go to one session at a time | observed (the tools exist in this session); behaviour to try | S7, S11, S12, S14 |
| F14 | A hook receives the path of its conversation's record on the local disk. Whether that holds in a cloud session, and whether a subagent's stop names the subagent, is not confirmed | documented for local sessions | S9, S10 |
| F15 | Whether a session can create a repository is not known. It was expected to be refused like F9's settings. A session's instructions (8 Dec 2026) say it can create a private one on the owner's account when the owner asks. Not tried, so the owner creates repositories until it is, and trying it needs the owner's word | stated in a session's instructions; not tried | none |
| F16 | A session cannot delete a branch on GitHub: both `git push --delete` and the REST call were refused with 403 | observed, 7 Dec 2026 | S2 |
| F17 | A session can attach another repository the owner's account lets it reach, to read or to push. `PrimeRed/nisse-test` is listed as reachable with push | the listing observed, 8 Dec 2026; attaching to try | S2 |

## What these facts decided

- **F1** makes the kit possible: a helper's instructions arrive with
  the clone.
- **F7** is why a helper may end its turn after opening its pull
  request: waking it inside the hour is cheap. It is also why the
  helper is a conversation of its own and not a subagent: a build
  with a long test run would outlive a five-minute cache. And it
  sets the keeper's check-in at 50 minutes.
- **F8** is why nothing important waits in a background command,
  and why a check-in sits under every event.
- **F9** removed auto-merge and every `gh pr` command from the
  design.
- **F11** was considered for the keeper and set aside: a session per
  helper survives a restart of the keeper, and gets the one-hour
  cache.
- **F13** is why the keeper, and not a script, starts and wakes
  helpers, and why it passes what it sees into `nisse next`.
- **F14** decides how much `nisse measure` can count. If a helper
  cannot read its own record, the figures fall back to what is
  visible from outside.

## Spike results

Filled in as each spike in [`modules/trials.md`](modules/trials.md)
is run. A fact above whose spike says yes changes from "to try" to
"tried".

| Spike | Result | Date | What it changed |
|---|---|---|---|
| S1 | not run | | |
| S2 | not run | | |
| S3 | not run | | |
| S4 | not run (Phase 2) | | |
| S5 | not run | | |
| S6 | not run | | |
| S7 | not run | | |
| S8 | not run (at the first real limit) | | |
| S9 | not run | | |
| S10 | not run | | |
| S11 | not run | | |
| S12 | not run | | |
| S13 | not run (small form now, full form in Phase 2) | | |
| S14 | not run | | |
| S15 | not run | | |
| S16 | not run | | |
