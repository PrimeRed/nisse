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
| F1 | A cloud session loads from its clone: `CLAUDE.md`, `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, and (in a session with one repository) the hooks and permissions in `.claude/settings.json`. Skills enabled on the owner's claude.ai account also load. A repository cannot make a session install a plugin | documented; the account skills also observed | S1 |
| F2 | Hooks run in cloud sessions. A Stop hook can block the end of a turn, up to eight times in a row. A SessionStart hook's output is added to the conversation, up to 10,000 characters, and runs again on resume | documented | S5 |
| F3 | A subagent starts with a fresh context, can be given a model, tools and skills in its definition, and returns only its summary. Its usage counts against the same limits | documented | S6 |
| F4 | A session's figures can be read from outside it: cost, tokens by kind (fresh input, cache read, cache write, output), context in use, and the account's usage state with its reset time | observed | S6 |
| F5 | A scheduled task starts a whole new cloud session each time it fires, with the repository cloned. The shortest interval is one hour. A message can also be scheduled into an existing session, and that survives a restart | documented | — |
| F6 | Current models have a 1M-token window at the same price per token throughout. Claude Code compacts a conversation at about 367k tokens by default | documented; observed | — |
| F7 | On a subscription, a main conversation's context is cached for one hour; a subagent's for five minutes. A request after the cache has lapsed pays to store the whole context again | documented | S4 |
| F8 | A session's container can be paused and reclaimed when idle. Background commands and subagents are not restored; the conversation is. Pull-request events (CI results, review comments) can be delivered into a session. A worker restart happened twice in the session that wrote this plan | documented; observed | S3 |
| F9 | The GitHub proxy refuses GraphQL, so `gh pr …` and `gh issue …` fail; REST calls through `gh api` work. It also refuses changes to a repository's settings, whoever approves them. So a session cannot turn on auto-merge, protect a branch or change the default branch | documented; the settings refusal observed | S2 |
| F10 | A subscription has a five-hour limit and a weekly limit, plus a separate weekly limit for some models. How cached reads count toward them is not documented | documented | S8 |
| F11 | Workflows (scripts that run subagents in a fixed order) work in cloud sessions and pause at a usage limit. Their agents are subagents, with the five-minute cache | documented | — |
| F12 | A message sent to a working session reaches it only when its turn ends | observed by the old nisse, 5 Dec 2026 | — |

## What these facts decided

- **F1** makes the kit possible: a helper's instructions arrive with
  the clone.
- **F7** is why a helper may end its turn after opening its pull
  request: waking it inside the hour is cheap. It is also why the
  helper is a conversation of its own and not a subagent: a build
  with a long test run would outlive a five-minute cache.
- **F8** is why nothing important waits in a background command.
- **F9** removed auto-merge and every `gh pr` command from the
  design.
- **F11** was considered for the keeper and set aside: a session per
  helper survives a restart of the keeper, and gets the one-hour
  cache.
