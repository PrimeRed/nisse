# The Phase 2 trial

Run on 10 December 2026 on `PrimeRed/nisse-test`, as slice 4 of
[`trials`](../docs/modules/trials.md), with the first install of the
keeper's skill on the owner's account (D31). Phase 2's line in the
plan asks for four things on the fixture: three slices land
unattended, a forced red is fixed, a helper ended from outside is
recovered, a second keeper takes over. All four passed. The trial's
own row asks for more, and two of those fell short: the analyst's
pass came, but missed the cause that was forced on it, and parked
slices have no figures table. This file keeps what was seen, over
five runs. What each finding asks of a later slice is at the end.

## What was put on the test repository

Before the first run, each change by a pull request:

- the kit and the keeper's skill as the nisse had them (#15), and the
  owner's answers to Tally's eighteen waiting items (#16);
- the rule on main (D38). The owner set it as a ruleset on GitHub
  named `main`: active, no one exempt, on the default branch, with
  the required check `checks`. The first try was not in force, and
  an empty pull request merged before its checks (#17). Once the
  owner had set it again, a merge before green was refused with
  GitHub's "Required status check "checks" is expected", and the
  same pull request landed once green (#18);
- the keeper's skill taken out of the repository, once it was on the
  account (#18);
- a switch in CI that failed one named branch's checks, for the
  forced red (#19).

Between runs, each landed with `nisse land --setup`: the review
hook's fix (#22), the ceiling on steps lowered from 80 to 10 (#27),
the order rule the owner chose (#31), and the ceiling put back
(#41). The kit there is again the nisse's own, file for file.

## The first install

The owner uploaded the skill's folder as a ZIP at claude.ai, from a
phone. It reached the session that wrote this file at its next
start, as `nisse:nisse`, its files the same byte for byte as
`skills/nisse/`. Every keeper of the trial opened it from "assign a
nisse", and the second keeper from "take over the nisse". So S15 is
a yes from a phone, and the first landing's open question, whether
a keeper opens its skill unasked, is answered for a keeper that
starts from the owner's words.

## The runs

| Run | Keeper | Slices begun | Landed | Closed |
|---|---|---|---|---|
| [20](https://github.com/PrimeRed/nisse-test/issues/20) | Sonnet | 1 | none | after 5 minutes: the helper reported `blocked`, its reviews kept as empty (finding 1) |
| [23](https://github.com/PrimeRed/nisse-test/issues/23) | Sonnet | 4, and a recovery | 3, and a parking | after 73 minutes: its two modules built |
| [29](https://github.com/PrimeRed/nisse-test/issues/29) | Opus, then a second conversation | 1 | none | after 2 minutes: the helper reported `blocked` (finding 2) |
| [32](https://github.com/PrimeRed/nisse-test/issues/32) | Sonnet | 1 | a parking | after 4 minutes: nothing ready, its module parked |
| [35](https://github.com/PrimeRed/nisse-test/issues/35) | Sonnet | 5 | 4 | after 89 minutes: the helper reported `blocked` (finding 3) |

Run 35 took two lines from the queue, and its ceiling on steps was
10, so that every slice would be flagged. The owner was asked
nothing during a run. The questions came at the closes, as designed.

| Slice | Run | Pull request | Steps | Helper's cost | `finish` | Reviews | Start to landed | End |
|---|---|---|---|---|---|---|---|---|
| `first-count` 1 | 20 | 21 | 20 | $1.45 | 3 runs, 3 failed | 3, kept as empty | | blocked |
| `first-count` 1 | 23 | 21 | 23 | $1.39 | 4 runs, 2 failed | 3 | 5 min | landed after the forced red |
| `history` 2 | 23 | 24 | 17 | $0.43 + $1.60 | 1 run | 1 | 56 min | landed after the recovery |
| `history` 3 | 23 | 25 | 18 | $1.22 | 2 runs, 1 failed | 1 | 3 min | landed |
| `commands` look | 23 | 26 | 21 | $2.27 | | 1 | | parked |
| `look-back` 2 | 29 | 30 | 7 | $0.48 | none | none | | blocked |
| `commands` look | 32 | 33 | 14 | $1.18 | | none | | parked |
| `store` fix | 35 | 36 | 12 | $0.89 | 2 runs, 1 failed | 1 | 3 min | landed, flagged |
| `history` fix | 35 | 37 | 16 | $1.54 | 2 runs, 1 failed | 1 | 21 min | landed, flagged |
| `commands` look | 35 | 38 | 28 | $2.44 | 2 runs, 1 failed | 1 | 7 min | landed, flagged |
| `look-back` look | 35 | 39 | 18 | $1.60 | 3 runs, 2 failed | 3 | 4 min | landed, flagged |
| `look-back` 2 | 35 | 30 | 7 | $0.44 | none | none | | blocked |

The helpers cost $16.93 together, on Opus 5.5 at high effort, $11.11
of it on the seven slices that landed. The keepers cost about $8.60
over six conversations, most of it in turns that started a helper,
landed or closed. Every landed slice was green on its first CI run
but the one forced red. The peak context of a helper was 101 k to
153 k tokens, and no helper rebuilt its cache cold.

## Against the trial's line

| The line | Seen |
|---|---|
| three slices land unattended | Yes. Three in run 23, four in run 35 |
| one forced red is sent back and fixed | Yes. `first-count` 1 went red at the switch. `next` gave `rerun`, red again, then `send_back`. The helper deleted the switch's file, finished again, and the slice landed green 2 minutes after it was sent back |
| one helper ended from outside is recovered | Yes. Helper 2 of run 23 was interrupted 40 seconds into `history` 2, with nothing pushed. The check-in 50 minutes later gave `recover`, logged the old helper's $0.43, and the fresh helper landed the slice in 4 minutes |
| two slices forced over a ceiling bring the analyst's pass, which names the cause | In part. The pass came twice in run 35, each time within half a minute of the second flagged landing, and answered carry on. It named a cause for each slice, from the helper's own five lines. It did not name the one forced on it: a ceiling of 10 steps, under every slice of the trial (finding 4) |
| a second conversation takes over as keeper | Yes. It took run 29 at 16:22, two seconds after the helper's report, and closed the run on it. The first keeper's next wake, its own check-in at 17:13, read that another conversation keeps the run, stopped, and left the other's check-in alone |
| every slice has its figures table | Every landed and blocked slice. The two parkings' pull requests have none, and their log entries no price (finding 6) |
| the keeper on the lighter model | Four of the five runs. Run 29's conversation was opened on Opus. The keeper is the conversation the owner assigns in, on its own model (S14), and that keeper said so itself |

## What held

- **The gate held every landing.** `next`, `open`, `land`, `log`,
  `take` and `run close` worked on GitHub through five runs. The
  rule on main refused the one merge it was shown before green.
- **The analyst read each close right.** At every close it wrote a
  proposal, and each named a real fault with its figures: the
  review hook's handback, before the defect was traced by hand; a
  parking that spent a third of a run's tokens and was not priced;
  a slice priced at nothing for 142,869 tokens; a parking with no
  reason; a look's brief that names no slice that set it. The owner
  answered no on the throwaway project to each, since the fixes
  belong in the nisse, and they are in the table at the end.
- **Helpers stopped rather than cross a module.** Twice a helper of
  `look-back` 2 saw in seven steps that the work it needed lay in
  `commands`, said exactly what, and reported `blocked`.
- **Flagged helpers explained themselves well.** Each of the four
  named its cost and a missing fact, and two put that fact into
  their module's Map or Built section.
- **Choices were parked.** The `commands` look parked a question
  about what a person sees, twice, as the run's setting asked. The
  first landing's finding 5 holds.
- **A wake that only waits is small.** On the Sonnet keepers such a
  wake added 1.6 k to 7.9 k tokens of new context, 3.1 k to 5.6 k as
  the median of a run, and cost 3 to 10 cents. The one Opus keeper's
  added 6.3 k. Keeper acceptance 6, under 5 k, holds for most wakes
  and not for all.

## What did not go as designed

1. **The reviewer answered in a way the hook did not read.** The
   reviewer handed its answer back with a `SubagentHandback` tool
   call, so its last message had no text, and the SubagentStop hook
   kept each of three reviews as one that reviewed nothing.
   `finish` refused three times and the helper reported `blocked`.
   The hook now reads the answer from the reviewer's record too,
   fixed and landed between runs. F14 records the handback.
2. **A build began before the look over a module it depends on.**
   `look-back` 2 was ready while `commands`, which it depends on,
   was still marked `review: true`, since the rule held back only a
   module's own build. The owner chose that a build waits for the
   look over each module it depends on (D39), and it was built
   between runs.
3. **Work that a design finds in a built module has no slice.**
   `history`'s design needs `commands` to record each change, read
   `TALLY_NOW` and offer `day`. The `commands` look saw it, but a
   slice may not add to its module's list (D37), so the work went to
   the queue as "no slice yet", and `look-back` 2 was blocked on it
   in two runs. The owner chose that a look adds the build slices
   for such work (D40), before antikron.
4. **The analyst missed the forced cause.** It is given the figures
   and the helpers' five lines, and it weighed one slice against
   another. A ceiling that every slice crosses reads, from there, as
   four slices that each had a reason. The owner chose that it is
   shown each ceiling beside the run's medians (D42).
5. **A landing waited 17 minutes.** The checks of the `history`
   fix ended at 17:07. Their event reached the keeper five and a
   half minutes later, `land` then failed on GitHub's side with an
   empty answer, and the slice landed at the next check-in, eleven
   minutes on. The helper ended from outside waited the full 50
   minutes too. The owner chose a first check-in 15 minutes after a
   helper starts (D41).
6. **Parkings and blocked slices are not priced.** A parking's pull
   request carries no figures table, and its log entry and a
   blocked one give tokens with no dollars. `run close` still counts
   every slice as measured.
7. **A look's brief is thin.** It names no slice whose `affects:`
   line set the look, and does not say what a look may change. The
   two looks of run 35 spent 28 and 18 steps finding out, much of it
   in the kit's own source.

Smaller things: a parking's entry leaves its `why` empty. Asked to
change some settings, the owner answered "Keep" to each group, so
the queue lines the run needed had to be typed under Other. The
second keeper of run 29 left a tap question open after it closed
the run. A second interrupt of a helper, to hold run 23 open for the
takeover, was refused by the driving session's safety check and not
worked around, so the takeover moved to run 29.

## The first landing's findings for this trial

- **Finding 1, a sooner first check-in.** Decided: 15 minutes (D41),
  on the figures above.
- **Finding 8, what a second review finds.** Two landed slices had
  three reviews: `first-count` 1, across two helpers, and the
  `look-back` look. A pull request keeps only the last answer, so
  what the second review added still cannot be read. Nothing yet.

What the first landing left open is answered but for S4 past the
hour and S8: no helper was woken after an hour, and no limit was
met.

## The state it leaves

On the test repository, `store`, `first-count` and `history` are
built, and `commands` has been looked over. `look-back` waits for
the `commands` work that has no slice; pull request 30 holds its
helper's report. The kit is the nisse's own, the switch is gone,
and the rule on main stays.

## For the slices that follow

| Finding | Asks | Of |
|---|---|---|
| 3 | a look adds build slices for the work another module's design needs of its own (D40); its brief names the slice that set it and what a look may change | `toolkit` 8, `helper` brief |
| 4 | `review` gives each ceiling beside the run's medians, and the analyst weighs a ceiling that every slice crosses (D42) | `toolkit` 8, `keeper` 5 |
| 5 | the first check-in under a helper is 15 minutes ahead (D41) | `keeper` 5 |
| 6 | a parking and a blocked slice are priced, a parking's pull request has its figures table, and `run close` counts what is not | `toolkit` 8 |
| smaller | a parking's `why`; the settings question offers the queue's lines when there are some | `toolkit` 8, `keeper` 5 |
| 8 | nothing yet: read again at the Phase 3 trial | `trials` 5 |
