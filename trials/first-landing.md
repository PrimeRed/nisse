# The first landing

Run on 9 December 2026 on `PrimeRed/nisse-test`, as slice 3 of
[`trials`](../docs/modules/trials.md). The line to meet was the
first half of Phase 2's: one slice lands on the fixture with no
owner input after "Go". Four did. This file keeps what was seen.
What each finding asks of a later slice is at the end.

## What was put on the test repository

The spike files were removed from its `main`. Their copies stay in
[`spikes/nisse-test/`](spikes/nisse-test/). In their place, in one
commit: `fixtures/structured/` whole, `kit/` over it, and the
`docs/INDEX.md` that `nisse index` wrote. The keeper's skill went in
too, as `.claude/skills/nisse/`, since no skill is on the owner's
account yet. `nisse check` passed there, and CI on that commit was
green before the run was assigned.

## The run

The keeper was the session the owner was in, on Fable 5.2, with the
nisse repository beside the project. It read the keeper's skill from
there and followed it. The owner answered three tap questions: the
model for building (Opus), the model for tidy-up (Sonnet), and "Go".
The other settings were the recommended ones, with one module in
place of two. After "Go" the owner was asked nothing.

The run is [issue 10](https://github.com/PrimeRed/nisse-test/issues/10).
It opened at 15:33 UTC and closed at 16:51, with the reason "the 1
module for this run is built". Once `commands` was built it went on
to the two designs of the next phase, as the plan has a run end, and
then closed.

| Slice | Kind | Pull request | Helper's turn | Cost | Its review found | `finish` | First CI run | Start to landed |
|---|---|---|---|---|---|---|---|---|
| `commands` 1 | build | 11 | 174 s, 22 steps | $1.60 | 2 | passed, once | green | 52 min |
| `commands` 2 | build | 12 | 67 s, 12 steps | $1.02 | 0 | passed, once | green | 2 min |
| `history` 1 | design | 13 | 343 s, 18 steps | $2.08 | 5, then 8 | passed, once | green | 6 min |
| `look-back` 1 | design | 14 | 189 s, 28 steps | $1.77 | 1 | passed, once | green | 4 min |

The helpers cost $6.47 together, on Opus 5.5 at high effort. The
keeper's own cost was not measured: its conversation also did the
trial's work. `commands` took two slices and $2.62 of helper cost.
Tally is tiny, so that figure says nothing yet beside the old
nisse's $13 to $14 a round.

Tally was then tried by hand: `add`, `show`, `remove` and `reset`
do what the module doc says, and its 26 tests pass.

## What held

- **Every helper opened the kit's skill unasked,** as its first
  step, before `begin`. None opened the keeper's skill, which was
  listed for it too. So S1's fallback is not needed, and the two
  descriptions keep the two apart.
- **Every helper called the reviewer** before `finish`, with the
  slice, the diff's file and "none" for connected accounts. Each
  answer opened `Findings: <n>`. Three helpers changed their work
  after it. The reviewer's share shows in the five-minute cache
  writes, as S6 found.
- **Tests came first** in both build slices, and were seen to fail.
- **No helper** used a connected account, sent a message, opened a
  pull request, merged, pushed by hand, or touched a protected
  path. No permission prompt and no refusal was met.
- **`finish` passed at the first call** in all four, and the first
  CI run on each finished push was green.
- **The gate landed all four.** `next`, `open`, `land` and `log`
  worked on GitHub as they do on the recorded answers.
- **The check-in caught a lost event** (below). The net under the
  events did its job.
- **The notification arrived** (S16). The keeper asked for one some
  minutes after the close, with the owner away from the
  conversation, and the owner saw it on the phone.

## What did not go as designed

1. **One CI result never reached the keeper.** The checks of
   helper 1's push ended at 15:37. No event came. The check-in found
   the green pull request at 16:25, so the slice landed 49 minutes
   late. The other three results came 10 to 12 seconds after CI
   ended. The keeper's worker restarted during that wait, and
   whether that lost the event is not known (F8).
2. **A fast helper is taken for a working one.** The skill counts a
   helper under five minutes old as working, in case its first turn
   has not begun. Helpers 2 and 4 had finished inside that time. The
   landing was not held up, since `next` goes by the pull request.
   The step after it was: twice the run waited five more minutes for
   a helper whose session already read as completed. A session read
   `PENDING`, in the bucket for working, at the moment it was
   created, so the case the rule guards against was not seen.
3. **Most wakes only set the check-in again.** The run took 17
   wakes for four slices, and 9 of them ended in `wait`: for each
   slice the subscription's own first event, the green check of the
   empty first commit, and the event that the pull request was
   merged. Each such wake ran `next`, deleted the check-in and set
   it again for almost the same minute. The subscription's event
   carries about a page of the platform's guidance each time. What
   a wake adds to the keeper's context was not measured.
4. **The keeper told the owner less than the run did.** Asked for
   one module, the run also wrote the designs one phase ahead. That
   is the plan's own (D15), and `next` does it. But the settings
   question and the three lines after "Go" say nothing of it, so
   the keeper promised two slices and the run did four.
5. **Choices about what a person sees were taken, not parked.** The
   run's setting was "park". Helper 1 took two such choices as
   "taken, for review" and kept them when its reviewer called that a
   broken rule. Helper 2 took one, and its reviewer passed it. The
   brief does not give the run's setting, `park` is not built, and
   the reviewer is not shown the brief, as its own answer said.
6. **A design slice's brief names a done-check that cannot run.**
   Both design helpers read the kit's own source, about 48,000
   characters in helper 3, to learn what `finish` does with a design
   slice. `finish` says it only at the end.
7. **Nothing says who may change `depends`.** Helper 3 left its
   module's `depends` alone, unsure of the gate, and queued it.
   Helper 4 changed its own, and the gate let it land. When the
   front matter changes, `nisse check` says to run `nisse index`,
   and the skill says to leave the index to `finish`.
8. **The second review found more than the first.** Helper 3's
   second review gave eight findings to the first one's five, one of
   them against the fix of an earlier finding. The rewrite that
   followed went out unreviewed, since two reviews are the limit.

Smaller things: the fixture's `CLAUDE.md` names `walkthroughs/`,
which is not there until `first-count` is built, and all four
helpers looked for it. Two helpers ran `finish` through `tail`,
which hides its exit code. A reviewer gave a line number of the
diff's file as the source's. The reviewers read well beyond the
diff, the kit's `SCHEMA.md` whole among it. Helper 3 changed a row
of `docs/ARCHITECTURE.md` in a design slice of one module.

## What a helper holds

Three helpers began at about 51 k tokens and held about 87 k by
their second request, when the session tools' descriptions had
arrived. The third began at 81 k with them already there. So F21's
83 k stands, give or take. Cached reads were 1.0 to 2.4 million
tokens a helper and are most of its cost, as the plan expected.

## What is still open

- Whether a keeper opens its skill unasked on a check-in. The skill
  was listed in the keeper's conversation minutes after its files
  reached the clone (F1), but that conversation had read it whole
  already. It waits for a keeper that starts from "assign a nisse".
- What one wake adds to the keeper's context, for the same reason:
  this keeper's conversation held the trial's work as well.
- S4 past the hour and S8: no helper was woken, and no limit was
  met.
- A red pull request, a dead helper and a second keeper: the Phase 2
  trial's.

## The state it leaves

On the test repository, `commands` is built, and `history` and
`look-back` are designed, each waiting on the owner's answers to
its open questions. `first-count` 1 is the one slice a run could
start. The Phase 2 trial needs three, so it begins by answering
those questions, which `nisse answer` is built for, or by putting
the fixture back.

## For the slices that follow

| Finding | Asks | Of |
|---|---|---|
| 2 | a helper whose session reads completed is idle, whatever its age | `keeper` 2 |
| 3 | a wake that ends in `wait` keeps a check-in that is already set near the same time | `keeper` 2 |
| 4 | the settings say that a run ends by designing the next phase | `keeper` 2 |
| 1 | whether the first check-in under a new helper should come sooner than 50 minutes. A change to the design, so the owner's to decide, on the Phase 2 trial's figures | `trials` 4 |
| 5 | the brief gives the run's setting for choices; `park` exists; the reviewer is told the setting | `toolkit` 5, `helper` 2 |
| 6 | the brief of a design slice says no done-check is run | `toolkit` 5 |
| 7 | the skill says which front matter a slice may change, and `check` on a slice's branch does not send a helper to `nisse index` | `toolkit` 5, `helper` 2 |
| 8 | nothing yet: one slice is no pattern. The Phase 2 trial's tables will show what a second review finds | `trials` 4 |
| smaller | `walkthroughs/` in the fixture's `CLAUDE.md`; `finish` run bare; the reviewer's line numbers | `trials` 4, `helper` 2 |
