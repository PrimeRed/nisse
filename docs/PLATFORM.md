# Platform facts the design rests on

What Claude Code's cloud sessions can and cannot do, as of 7 December
2026. The module docs cite these by tag (F1, F2 …).

Each fact says how it is known:

- **documented**: read in the official docs (code.claude.com/docs,
  platform.claude.com/docs).
- **observed**: seen in the session that wrote this plan.
- **to try**: a spike in [`modules/trials.md`](modules/trials.md)
  will confirm it before anything is built on it.
- **tried**: a spike confirmed it. What was seen is in
  [`../trials/spikes/NOTES.md`](../trials/spikes/NOTES.md).

When a spike is run, its yes or no is recorded here with the date.

| # | Fact | Known by | Spike |
|---|---|---|---|
| F1 | A cloud session loads from its clone: `CLAUDE.md`, `.claude/skills/`, `.claude/agents/`, `.claude/commands/`, and (in a session with one repository) the hooks and permissions in `.claude/settings.json`. Skills enabled on the owner's claude.ai account also load. A repository cannot make a session install a plugin. Because account skills load in helpers too, the keeper's skill must say it is not for them. A skill in a `.claude/skills/` folder further down the clone loads once the session reads or changes a file under the folder that holds that `.claude/`: on 9 Dec 2026 the kit's own skill, under `kit/`, loaded in the session that wrote it. The same day a session that held two repositories was given the skills and the reviewer of the second within minutes of their files being written into its clone, and lost the ones those files replaced | documented; tried 8 Dec 2026; the folder further down observed 9 Dec 2026 | S1 |
| F2 | Hooks run in cloud sessions. A Stop hook can block the end of a turn, up to eight times in a row. A SessionStart hook's output is added to the conversation, up to 10,000 characters, and runs again on resume. The session waits for it: a 150-second hook ran to its end. A command hook is cancelled after 600 seconds unless it sets its own limit | documented; tried 8 Dec 2026 | S5, S10 |
| F3 | A subagent starts with a fresh context, can be given a model, tools and skills in its definition, and returns only its summary. With no model named it runs on its conversation's model, and with no list of tools it has them all. It is given the project's `CLAUDE.md` and its conversation's permission rules, and none of the skills that conversation opened (read 9 Dec 2026). Its usage counts against the same limits, and its figures are inside its session's own | documented; tried 8 Dec 2026 | S6 |
| F4 | A session's figures can be read from outside it. `get_session` gives cost, tokens (fresh input, output, cache read, cache write), context in use and how its last turn ended. Each `result` event gives cost and tokens by model, with cache writes split into the one-hour and the five-minute kind. `rate_limit_event` entries give the account's five-hour and seven-day windows, each with the share used and the reset time. `get_session` also gives `rate_limit_info`: a status, the kind of limit, and when it resets, in seconds since 1970. A session read its own as `allowed_warning` on 9 Dec 2026, with usage past a warning and under its limit. What it reads at a limit has not been seen | tried 8 Dec 2026; `rate_limit_info` read 9 Dec 2026 | S6, S8, S11 |
| F5 | A scheduled task starts a whole new cloud session each time it fires, with the repository cloned. The shortest interval is one hour. A message can also be scheduled into an existing session, and that survives a restart. A scheduled task that starts fresh sessions can ask for a notification to the owner's phone when its run finishes A task made by a session, though, starts sessions that have no repository, no right to push and no session tools, on the account's default model; one the owner makes by hand in claude.ai was not tried | documented; the session-made task tried 8 Dec 2026 | S13, S16 |
| F6 | Current models have a 1M-token window at the same price per token throughout. Claude Code compacts a conversation at about 367k tokens by default | documented; observed | none |
| F7 | On a subscription, a main conversation's context is cached for one hour; a subagent's for five minutes. A request after the cache has lapsed pays to store the whole context again. Both cache lengths were seen in a helper's figures. A wake 37 seconds after a helper went idle cost only cached reads | documented; inside the hour tried 8 Dec 2026 | S4 |
| F8 | A session's container can be paused and reclaimed when idle. Background commands and subagents are not restored; the conversation is. Pull-request events (CI results, review comments) can be delivered into a session. A worker restart happened several times in the session that wrote this plan. A session that subscribes to a pull request gets its CI results whoever opened it, queued within seconds and delivered when the session's turn ends. A delivery can be lost: in the first run, on 9 Dec 2026, the result of one finished push of four never came, and the other three came 10 to 12 seconds after CI ended. The keeper's worker restarted in the hour of the lost one, and whether that lost it is not known. The merge of a pull request sends an event too, and unsubscribes the session by itself. A delivery can also be late: on 10 Dec 2026 one check suite's result was queued five and a half minutes after its checks ended | documented; tried 8 Dec 2026; the lost delivery observed 9 Dec 2026, the late one 10 Dec 2026 | S3, S12 |
| F9 | The GitHub proxy refuses GraphQL, so `gh pr …` and `gh issue …` fail; REST calls through `gh api` work. It also refuses changes to a repository's settings, whoever approves them. So a session cannot turn on auto-merge for a repository, protect a branch or change the default branch. A session's instructions (8 Dec 2026) add three things, none tried: REST stand-ins exist for some pull-request actions that need GraphQL, auto-merge on one pull request among them, which the design does not use; every write to check runs and check suites is refused; failed jobs are rerun through the Actions API | documented; the settings refusal observed | S2 |
| F10 | A subscription has a five-hour limit and a weekly limit, plus a separate weekly limit for some models. How cached reads count toward them is not documented and cannot be measured from inside a session, so the design does not depend on it | documented | S8 |
| F11 | Workflows (scripts that run subagents in a fixed order) work in cloud sessions and pause at a usage limit. Their agents are subagents, with the five-minute cache | documented | none |
| F12 | A message sent to a working session reaches it only when its turn ends | observed by the old nisse, 5 Dec 2026 | S11 |
| F13 | One session can create another (with a repository, model, effort and title), message it, interrupt it, rename it, read its state and its events, and schedule a message to itself. It cannot see inside another session's container. From the tools' own descriptions (8 Dec 2026): a new session takes a permission mode no wider than its starter's and a list of commands approved in advance; its state from outside reads working, blocked, ready for review, completed or failed; one that ends cleanly may not report back; a pull request's events go to one session at a time. Tried: creating, reading state, messaging an idle session and interrupting all work from the session the owner is in. A session that was itself started by a session is stopped by a permission prompt when it creates a session or messages one. Its starter may not approve those tools for it in advance, and a permission rule in the repository's settings does not lift the prompt. Read again on 9 Dec 2026, not tried: a new session's model is a family name or an exact id, and an id that cannot be used may be taken and fail the session at its first turn; a session can list the sessions it started; a scheduled message is cancelled by the id its scheduling gave. Read on 9 Dec 2026, from the first run's check-ins: the account's scheduled messages are listed with the session each fires into (`persistent_session_id`) and when it is due (`run_once_at`) | tried 8 Dec 2026 | S7, S11, S12, S14 |
| F14 | A hook receives the path of its conversation's record on the local disk. It holds in a cloud session, and the file can be read. A subagent's stop names the subagent's type and id, and gives its last message and the path of its own record. A subagent can answer its caller with a tool call, `SubagentHandback`, whose input holds the answer. Its last message then has no text, and only its record holds the answer: on 10 Dec 2026 the kit's reviewer, in a helper, and a page-reading subagent both answered so | tried 8 Dec 2026; the handback observed 10 Dec 2026 | S9, S10 |
| F15 | Whether a session can create a repository is not known. It was expected to be refused like F9's settings. A session's instructions (8 Dec 2026) say it can create a private one on the owner's account when the owner asks. Not tried, so the owner creates repositories until it is, and trying it needs the owner's word | stated in a session's instructions; not tried | none |
| F16 | A session cannot delete a branch on GitHub: both `git push --delete` and the REST call were refused with 403 | observed, 7 Dec 2026 | S2 |
| F17 | A session can attach another repository the owner's account lets it reach, to read or to push. `PrimeRed/nisse-test` is listed as reachable with push | tried 8 Dec 2026 | S2 |
| F18 | Only a session's first message counts as the owner's word. A message another session sends later arrives marked as data, and a session will not act on it unless its first message said in advance that it should. What a command prints can add detail to a task the first message gave; it cannot give the task. In `auto` mode the platform's safety check also refuses a push the first message did not ask for | tried 8 Dec 2026 | S1, S7, S11 |
| F19 | A cloud session has a Stop hook of the platform's own. It tells the session to commit and push while the checkout has untracked files or unpushed commits. So nothing the kit runs may leave a file in the checkout | observed 8 Dec 2026 | S5 |
| F20 | A new session can start from a saved copy of an earlier container in the same environment, with that container's files outside the repository still there. Anything kept outside the repository must be keyed by the session's id | observed 8 Dec 2026 | S5 |
| F21 | A helper's first request is about 83 k tokens before it has read anything of the project's: the platform's instructions, the tool list, the account's skills and the owner's connectors. A session with no connectors started at about 41 k. In the first run, on 9 Dec 2026, three helpers of four began at about 51 k and held about 87 k by their second request, once the session tools' descriptions had arrived. A helper has every connector the owner's account has, and its starter cannot give or withhold one | observed 8 Dec 2026 | none |
| F22 | A session can ask for a notification to the owner's phone, and the tool answers that it was requested. None arrived when it was tried with the owner in the app, where the tool's own description says it holds back. One arrived on 9 Dec 2026: the keeper, which was the owner's own conversation, asked for it some minutes after the first run closed, with the owner away from the conversation. The tool is `PushNotification`: one line of under 200 characters, sent as `proactive`. By its own description, read 9 Dec 2026, it is skipped when the owner is at the conversation, and says so | tried 8 Dec 2026; seen to arrive 9 Dec 2026 | S16 |
| F23 | A tap question may be shown on the owner's phone without the message sent before it. The tool's own description, read 13 Dec 2026, says the owner may see only the question while it is open. In the Phase 4 trial a start conversation asked three times whether a summary or a plan was right, pointing each time to a message "above" that it never sent, and the owner tapped yes each time. Whether an answer's preview shows on the phone is not known: the owner could not say | documented; observed 13 Dec 2026 | none |
| F24 | A session just created reads from outside as idle until its first turn begins. On 13 Dec 2026 a helper read ten seconds after `create_session` as `SESSION_STATUS_IDLE`, in the bucket `REVIEW_READY`, and seven seconds later as running, in `WORKING`. Its `updated_at` stayed at its creation while it worked, so it does not tell the two apart | observed 13 Dec 2026 | none |
| F25 | GitHub starts no Actions workflow for a push, or for a pull request's opening or new push, whose newest commit's message holds `[skip ci]` (or `[ci skip]`, `[no ci]`, `[skip actions]`, `[actions skip]`, or a line `skip-checks: true`). No run is made, so none is counted or billed, and the commit has no check runs. Only the newest commit of a push counts: one whose earlier commit holds it and whose newest does not is checked. A merge through the REST API whose `commit_message` holds it starts nothing on main. A private repository's minutes are billed past the account's monthly allowance, and on 19 Dec 2026 GitHub stopped starting the checks of two of the owner's projects, about 3,600 minutes into December | documented; tried 19 Dec 2026 on `PrimeRed/nisse-test` | none |

## What these facts decided

- **F1** makes the kit possible: a helper's instructions arrive with
  the clone.
- **F25** is why a commit that nothing lands says so (D48): the
  empty first commit, work kept by `park` and `blocked`, and each
  answer. So does a landing, whose files passed on its pull
  request's head.
- **F7** is why a helper may end its turn after opening its pull
  request: waking it inside the hour is cheap (seen: a wake and a
  fix for about 540 k cached tokens and little else). It is also why the
  helper is a conversation of its own and not a subagent: a build
  with a long test run would outlive a five-minute cache. And it
  keeps the keeper's check-ins at 50 minutes or less.
- **F8** is why nothing important waits in a background command,
  and why a check-in sits under every event.
- **F9** removed auto-merge and every `gh pr` command from the
  design.
- **F11** was considered for the keeper and set aside: a session per
  helper survives a restart of the keeper, and gets the one-hour
  cache.
- **F13** is why the keeper, and not a script, starts and wakes
  helpers, and why it passes what it sees into `nisse next`.
- **F4** is where it sees that: a helper's state, and whether usage
  is at a limit, are both in one answer about the helper's session.
- **F14** decides how much `nisse measure` can count. A helper can
  read its own record and its reviewer's, so the full table stands.
- **F18** is why a helper's first message states its goal, gives
  leave to push and open the pull request, and gives leave in
  advance to act on the keeper's red-check message.
- **F13** and **F18** are why the keeper is the conversation the
  owner assigns the run in, and never a session that one started.
- **F13** and **F8** are why the keeper's script opens a slice's
  pull request before the helper starts: a helper cannot message the
  keeper, and CI's result on its push can wake it.
- **F19** and **F20** are why the kit's hooks and scripts leave
  nothing in the checkout, and key what they keep elsewhere by the
  session's id.
- **F21** is why a helper is told never to use a connected account
  unless its module's design names one, and why the must-read is not
  the largest thing a helper holds.
- **F23** is why a question to the owner stands on its own: it
  carries what it asks the owner to agree, and "I can't see it" is
  among its answers.
- **F24** is why the keeper reads a helper that looks idle, and was
  created under ten minutes ago, as at work: read as stopped, it
  would be given a second helper on the same slice.

## Spike results

Filled in as each spike in [`modules/trials.md`](modules/trials.md)
is run. A fact above whose spike says yes changes from "to try" to
"tried".

| Spike | Result | Date | What it changed |
|---|---|---|---|
| S1 | yes, and no | 8 Dec 2026 | The kit loads. A helper does not take its task from a printed brief, so its first message now states the goal (F18) |
| S2 | yes | 8 Dec 2026 | Nothing. Every call the scripts need works; a listing by label lags by seconds, after an issue is opened and after it is closed, so the scripts read an issue by its number before they trust it |
| S3 | yes | 8 Dec 2026 | Nothing. The event was queued ten seconds after the subscription |
| S4 | inside the hour: cheap. After the hour: not run (Phase 2) | 8 Dec 2026 | Nothing yet |
| S5 | yes | 8 Dec 2026 | The hooks stay as designed. The kit leaves no file in the checkout (F19, F20) |
| S6 | yes | 8 Dec 2026 | Nothing. The reviewer's share can be read from the five-minute cache writes |
| S7 | yes | 8 Dec 2026 | Yes when the first message asks for the push; a push it did not ask for is refused (F18) |
| S8 | seen once, at the weekly limit | 15 Dec 2026 | Nothing yet. A helper started at the limit ended its turn with "You've hit your weekly limit" and read as failed. The keeper's check-in fired inside the limit, its turn failed at once with error 429, and it set no other, so the run stood still. Nine minutes after the reset the claude.ai client sent the keeper "Please continue from where you left off", by the owner's tap or by itself, not known, and the keeper recovered the slice. The fallback's wake after the reset cannot be set by a keeper whose turn fails, so finding 9 of `trials/phase-4.md` asks a check-in a limit cannot lose |
| S9 | yes | 8 Dec 2026 | `nisse measure` reads the record as designed. A sample is in `fixtures/records/` |
| S10 | yes | 8 Dec 2026 | The review record is written by the hook, as designed |
| S11 | yes, with limits | 8 Dec 2026 | State can be read and a stuck helper told apart. A message is acted on only with leave given in the first message. An interrupted helper waits for the owner, so it is replaced, not reused. A helper cannot message the keeper, so the pull request is opened first and CI wakes the keeper (D34) |
| S12 | yes | 8 Dec 2026 | Nothing |
| S13 | no, in the form tried | 8 Dec 2026 | The keeper stays, as designed. Only a task made by a session was tried; one the owner makes by hand in claude.ai was not, so the full form in Phase 2 is not run unless the owner asks for that try |
| S14 | no | 8 Dec 2026 | The fallback: the conversation the owner assigns the run in is the keeper, on the model it was opened with |
| S15 | yes | 10 Dec 2026 | The owner uploads a ZIP in claude.ai, and a phone will do. It reaches a session at that session's next start, as `nisse:nisse`. A session cannot install or update a skill, so each change to the keeper's skill is a new upload by the owner |
| S16 | yes | 9 Dec 2026 | Not confirmed on 8 Dec 2026, with the owner in the app. Tried once more at the first run's close, with the owner away: it arrived. The one notification at a run's close is built (D29) |
| S17 | not run, and not to be | 9 Dec 2026 | The platform's safety check stopped the session that was preparing it, before anything was changed, and the try was not repeated. So neither question has an answer. The owner chose two guards in its place, in before antikron: a rule on main, and the keeper's check that main changed only by its landings (D38) |
