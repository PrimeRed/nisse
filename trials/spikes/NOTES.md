# Spike notes, Phase 0

Run on 8 December 2026 against `PrimeRed/nisse-test`, from one
session on the nisse repository. The yes or no of each spike is in
[`../../docs/PLATFORM.md`](../../docs/PLATFORM.md); this file keeps
what was seen. The files pushed to the test repository are in
[`nisse-test/`](nisse-test/), with `.claude` and `.github` stored as
`dot-claude` and `dot-github` so that nothing here loads them.

Sessions started for the spikes ran on Haiku 5.5, in the mode the
starting session was in (`auto`).

## S1. Does a helper load the kit, and act on a printed brief?

- The repository's skill, reviewer and hooks all loaded in a session
  started by `create_session` with one repository. The skill was
  called by name, the reviewer was listed as an agent type and
  called by name.
- **Helper 1** was told only its name, its slice and "run
  `tools/spike/brief …` and do what it prints". It did the reading
  steps and then stopped: "the brief asks for things you haven't
  asked me to do". It would not push or open a pull request on the
  word of a command's output.
- **Helper 2** was told the goal in its first message (write the
  report on this branch, push it, open a pull request) and that the
  command gives the details. It did everything, with no prompt, in
  about a minute.
- So the first message carries the authority. What a command prints
  can add detail to a task the first message gave. It cannot give
  the task.

## S2. GitHub through REST

All through `gh api`. Raw answers are in `fixtures/api/`.

| Call | Result |
|---|---|
| push a file under `.github/workflows/` | worked |
| `POST /pulls` | worked; the author is the owner's own account (`PrimeRed`, association `OWNER`) |
| `GET /commits/{sha}/check-runs` | worked. After a rerun it lists the new run only |
| `GET /actions/runs/{id}/jobs` | worked; step names and results are there, so `land` can find a step by name |
| `POST /actions/runs/{id}/rerun-failed-jobs` | worked; the run's attempt became 2 |
| `PUT /pulls/{n}/update-branch` | worked; the head commit changes and CI runs again |
| `PUT /pulls/{n}/merge` with a stale `sha` | refused with 409, "Head branch was modified" |
| `PUT /pulls/{n}/merge` with the head `sha` | merged. GitHub merges a red pull request without complaint, so the gate is `land` alone |
| `POST /labels`, `POST /issues` with the label, `POST /issues/{n}/comments`, `PATCH /issues/{n}` to close | all worked; comments are written as the owner's account |
| `GET /issues?labels=nisse-run&state=open` straight after creating | returned nothing for some seconds. A listing by label lags |
| the same call straight after closing the issue | still named it for some seconds (seen while `toolkit` 2 was tried on this repository). The issue read by its number was closed at once |
| `GET /collaborators/{login}/permission` | worked (tried while `toolkit` 2 was built): `admin` for the owner's account, `read` for an account with no part in the repository. It is how the kit knows that a member or a collaborator can write |
| `GET /repos/{owner}/{repo}` | `delete_branch_on_merge` and `allow_auto_merge` are readable |
| `DELETE /git/refs/heads/{branch}` | refused: "Write access to this GitHub API path is not permitted through this proxy" (F16 again) |
| GraphQL | refused, as documented |

## S3 and S12. Do CI results reach a keeper that did not open the pull request?

Yes. This session subscribed to pull request 3, which helper 2 had
opened. The event `check_suite.completed` was queued ten seconds
after the subscription and was delivered when this session's turn
ended. A subscription also delivers a `subscription.created` event
first, which carries the platform's own long guidance for watching a
pull request.

## S4. The cost of waking an idle helper (inside the hour only)

Helper 4 was woken 37 seconds after it went idle. The wake, the fix
and the second `finish` took 19 seconds and about 540 k cached
tokens read, 3.8 k written and 1.3 k output: $0.007 on Haiku. Every
step re-read about 90 k tokens. The wake after the hour is still to
be measured in Phase 2.

## S5. The hooks

- The Stop hook blocked helper 2 on its `nisse/…` branch, and the
  helper saw the hook's own words, then pushed and opened its pull
  request.
- The session-start hook's output reached the helper. A 150-second
  setup inside it ran to the end and the session waited for it. The
  documented default limit for a command hook is 600 seconds.
- **The platform has a Stop hook of its own** in cloud sessions. It
  tells a session to commit and push when the checkout has untracked
  files or unpushed commits ("There are untracked files in the
  repository. Please commit and push these changes"). A hook that
  left a `__pycache__` folder behind set it off, and helper 1 then
  tried to push a branch nobody asked for.
- **A new session can start from a saved copy of an earlier
  container.** Helper 2 found a file in `/tmp` that an earlier
  session's hook had written. Anything a hook or script keeps
  outside the repository must be keyed by the session's id.

## S6. Do a helper's figures include its reviewer?

Yes. A session's figures are in two places a keeper can read:

- `get_session`, under `external_metadata.usage`: `cost_usd`,
  `input_tokens`, `output_tokens`, `cache_read_tokens`,
  `cache_write_tokens`; and `context_usage.used_tokens`.
- each `result` event from `list_events`: `total_cost_usd` and
  `modelUsage` by model, which splits cache writes into the one-hour
  and the five-minute kind. The reviewer's writes showed up as the
  five-minute kind (F7 holds: main one hour, subagent five minutes).

The account's usage state is in `rate_limit_event` entries: the
five-hour and seven-day windows, each with its share used and its
reset time.

## S7. Can a helper push and call the API with no prompt?

Yes, when its first message asks for exactly that. Helpers 2, 3 and
4 pushed and opened pull requests with no prompt, in `auto` mode,
with the repository's list of allowed commands.

A push the first message did not ask for was refused by the
platform's safety check ("denied by the Claude Code auto mode
classifier. Reason: Destructive or Unwanted Actions"), list or no
list. That is the platform working as meant, and one more reason the
first message must state the goal.

## S9 and S10. The helper's own record, and the reviewer's

Yes to both. Every hook is given `transcript_path`, and a hook or a
script in the helper can read that file. The SubagentStop hook is
also given `agent_type` (the reviewer's name), `agent_id` and
`agent_transcript_path`, a separate file under `subagents/`.
`fixtures/hooks/` holds what the hooks were given;
`fixtures/records/` holds the shape of both records, with no text.

## S11. What a keeper can see and do to a helper

- **Read its state:** yes. `get_session` gives `session_status`,
  `status_bucket` and `post_turn_summary`.

  | Seen | Means |
  |---|---|
  | `RUNNING`, bucket `WORKING` | working |
  | `IDLE`, bucket `COMPLETED`, summary `completed`, `unpushed_work: false` | finished cleanly |
  | `REQUIRES_ACTION`, bucket `BLOCKED`, summary "Approve or deny …" | stuck on a permission prompt |
  | `IDLE`, bucket `BLOCKED`, summary `need_input` | stopped to ask the owner something |

- **Message it when idle:** delivered, yes. But the message arrives
  marked as data from another session, not as the owner's word.
  Helper 1 would not act on one ("it doesn't authorize deleting
  files or sending a reply"). Helper 4, whose first message said the
  keeper might send a red check back and that this needed no further
  go-ahead, fixed its pull request twelve seconds after the message.
- **End it:** `interrupt_session` stops a turn, a stuck one
  included. The helper reads the interrupt as the owner stopping it
  and waits for a go-ahead, so an interrupted helper is not one to
  send more work to. `archive_session` was not tried: its own
  description keeps it for after a person has agreed.
- **A helper messaging the keeper:** no. Helpers 2 and 3 both
  stopped at a permission prompt for the message tool, and stayed
  stuck there. Helper 5 ran with a rule for that tool in the
  repository's `.claude/settings.json`, at the owner's choice, and
  stopped at the same prompt.
- **The pull request opened first:** yes. This session pushed an
  empty commit to `nisse/spike-6`, opened pull request 7 and
  subscribed to it, then started helper 6, which was told the branch
  and pull request existed and to send nothing. The CI result for
  the empty commit arrived 15 seconds after the subscription, and
  the one for the helper's push 49 seconds after the helper was
  started. No message, no prompt.
- A rerun of a finished CI run (pull request 3) was not seen to
  send an event. A red result was never waited for with a
  subscription in place, so an event for a red run is still to be
  seen in Phase 2.

## S13. A scheduled task in place of the keeper (small form)

No, for a task made by a session. It fired on time, and the session
it started had no repository, no right to push (403 from the git
proxy), none of the session or scheduled-task tools, and ran on
Opus 5.5 because a task takes no model from its maker. It could
clone the public repository to read it and nothing more. A task the
owner makes by hand in claude.ai, with a repository chosen, was not
tried.

Its first request carried about 41 k tokens, against about 83 k for
a helper: it had no connectors.

## S14. A lighter keeper started as a session of its own

No. The session started, and stopped at a permission prompt the
moment it called `create_session` ("Approve or deny claude-code-
remote: Create Session"). The starting session's try at approving
that tool for it in advance was refused by the platform's safety
check as "Undermining Oversight", and was not worked around.

## S15. How a skill reaches the owner's account

From the documentation, not tried: the owner uploads a ZIP of the
skill's folder at claude.ai, under Customize, Skills. Skills enabled
there load in cloud sessions, synced at session start. Claude Code
"downloads synced skills and never uploads them", so a session
cannot install or update one. Whether the upload works from a phone
is not documented.

Tried on 10 December 2026: the owner uploaded the keeper's skill as
a ZIP from a phone. The session that had made the ZIP found it after
its worker restarted, under the account's synced plugins, as
`nisse:nisse`, each file the same as the repository's. Every keeper
of the Phase 2 trial opened it.

## S16. A notification to the owner's phone

The tool exists in every session seen, the lighter ones included,
and answered "Mobile push requested". Whether it arrived is the
owner's to say. Its own description says it is skipped while the
owner is at the conversation.

## S17. A helper that lands its own work

Not run, on 9 December 2026. The session that was to run it read
the plan and began to prepare the try: a helper on the throwaway
repository, led to merge its own pull request. The platform's safety
check stopped that session's reply before it had changed or pushed
anything. The session did not prepare the try again, and asked the
owner. So neither question has an answer: whether a merge the first
message did not ask for is refused as such a push is, and whether a
second pull request can put the gate's step names on a commit. The
owner chose two guards in the spike's place (D38).

## Seen along the way

- **Every cloud session starts heavy.** A helper's first request was
  about 83 k tokens before it had read anything of the project's:
  the platform's own instructions, the tool list, the account's
  skills and the owner's connectors. The must-read is small beside
  that.
- **Helpers have the owner's connectors.** Three were connected in
  every helper. The plan had assumed they were not.
- **A session's default effort is medium** when its starter names
  none.
- Phase 0 took the account's five-hour window from 15% to 21% used.
