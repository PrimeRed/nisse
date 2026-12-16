# The Phase 4 trial

Run from 13 to 16 December 2026, as slice 6 of
[`trials`](../docs/modules/trials.md), with `nisse-start` and the
keeper's skill on the owner's account. Start was run twice, each in a
new, empty repository the owner made: on the idea fixture in
`PrimeRed/nisse-idea`, which start named the Freezer List, and on the
rough-plan fixture in `PrimeRed/nisse-plan`, which it named Hob. The
owner played the author of each. Phase 4's line asks that the rubric
passes, that the rough plan is on the shelf whole, and that the
fresh-conversation test passes; the next step asks that every
acceptance line of `start` is proved. All three were met. Of start's
seven acceptance lines, one fell short on Hob: three of its 38 stubs
point to no part of the plan, though the plan has one. And on Hob,
whether the owner tried the sketch is not known. The second half of the line, a first real small
project of the owner's, is still to run. This file keeps what was
seen. What each finding asks of a later slice is at the end.

## Start on the idea: the Freezer List

The owner typed the fixture's three sentences into a new conversation
from the phone at 06:36 on 13 December, on Opus 5.5 at extra-high
effort. Start asked 28 questions in 15 calls, every one a tap
question. Research looked at four kinds in depth, by subagents of
18 to 36 searches each, and the owner chose a web app with a weekly
email at 06:45. The owner tried the rough sketch, an artifact, from
the phone for about seven minutes, and nothing of it went into the
project. The architecture was shown at 07:28. The structure had 10
modules over two phases. The rubric's first pass mended two Purposes
that joined two things, `deploy`'s and `weekly`'s, and the
fresh-conversation test named `store` 1, as `nisse status` gave it.
The owner set the two settings on GitHub from the steps given, and
the structure landed through `nisse land --setup`. The same
conversation then kept the designs run, which landed seven designs.
It cost $29.35 in all, the designs run's keeping among it.

Two things in it did not go as designed, and both were mended before
the next start (findings 1 and 2). Three times, a question asked the
owner to agree a summary or a plan that start had written only in
its thinking and never sent, and pointed to it as "above". And the
keeper read a helper it had just started as stopped, and came near
to starting a second for the same slice.

## Start on the rough plan: Hob

The owner said "Turn this plan into a project" from the phone at
08:21 on 14 December, in a repository that held the fixture's plan
at its root. Start moved it to `docs/sources/plan.md` unchanged,
read its headings itself, and had a subagent read all 793 lines. It
asked 31 questions in 19 calls, every one a tap question. Four
subagents researched four kinds in 153 searches and 36 page reads: a
phone website that works offline, ready-made library software, a
no-code app over a spreadsheet, and chat or texts. A fifth looked at
the stack. The owner chose the phone website at 08:43. The sketch,
an artifact with a tab for the shed and one for what is in, was sent
at 14:46, and the owner answered "Yes, this is it" 43 seconds later;
whether it was opened is not known. The architecture was shown at
14:51. The structure had 38 modules over five phases, 14 of them in
the first, and landed at 15:17. Its stubs and four queue lines point
to the plan, and between them reach all 28 of its parts.

The rubric's first pass found decisions said again without their
tags, and mended them. It missed that `docs/RULES.md` gave decision
D5 a Christmas pause on messages that came from the plan's notes.
The second pass, on 15 December, found that, more decisions said
again, and an `open-days` Purpose that joined two jobs, and all were
mended in pull request 28. The fresh-conversation test passed both
times, naming `records` 1 and then `records` 2.

The designs left 36 questions and 129 choices taken for review. At
19:46 on 14 December the owner answered with "take all
recommendeds", and a script wrote 165 answers. Twenty would not fit
under the 24 KB cap, and the owner raised the cap to 32 KB. The
conversation kept three designs runs, and cost $49.79, beside
$105.78 for their helpers.

## The runs

Every run had the owner's settings. The designs runs were kept by
start's own conversation, and the others by conversations of the
owner's on Opus 5.5 at extra-high effort, but for three. On the
Freezer List, a conversation of the owner's titled "autopilot" kept
run 36 and started the keepers of runs 41 and 45 itself, on Sonnet
5.5. On Hob, the owner opened run 51's keeper on Sonnet 5.5 at
medium effort.

The Freezer List:

| Run | Dates | Landed | Parked | Helpers | Keeper | Closed |
|---|---|---|---|---|---|---|
| [2](https://github.com/PrimeRed/nisse-idea/issues/2) | 13 Dec 07:59–09:57 | 7 designs | | $35.79 | start's | nothing ready: the designs wait on the owner's answers |
| [11](https://github.com/PrimeRed/nisse-idea/issues/11) | 14 Dec 08:34–09:41 | 3 | `store` 3, `lock` 2 | $19.74 | $6.72 | two answers awaited |
| [18](https://github.com/PrimeRed/nisse-idea/issues/18) | 14 Dec 15:16–16:13 | 2 | `lock` 3 | $11.79 | $8.63 | blocked: the `deploy` look could not park (finding 4) |
| [27](https://github.com/PrimeRed/nisse-idea/issues/27) | 14 Dec 19:51–15 Dec 18:23 | 6 | `lock` 3, `deploy` look | $29.38 | $12.42 | `lock` and `deploy` parked |
| [36](https://github.com/PrimeRed/nisse-idea/issues/36) | 16 Dec 02:50–03:20 | 1 | `lock` 3 | $7.06 | $8.75 | `lock` parked |
| [41](https://github.com/PrimeRed/nisse-idea/issues/41) | 16 Dec 06:56–07:24 | 1 | `api` 2 | $8.06 | $1.21 | `api` parked |
| [45](https://github.com/PrimeRed/nisse-idea/issues/45) | 16 Dec 08:15–11:03 | 11 | | $46.43 | $4.56 | its seven modules built |

Over seven runs, 31 slices landed and seven were parked, and one
helper reported the task broken. Every module was built by 11:03 on
16 December: 9,731 lines of code, tests and scripts, with 36 test
files, and 14,809 lines changed by the 47 pull requests the nisse
landed. `lock` 3 was parked three times, each time on the words of
another line of the key screen, before it landed (finding 3).

Hob:

| Run | Dates | Landed | Parked | Helpers | Closed |
|---|---|---|---|---|---|
| [2](https://github.com/PrimeRed/nisse-plan/issues/2) | 14 Dec 15:23–19:43 | 12 designs, 2 looks | | $85.27 | by its own second look's landing (finding 5) |
| [20](https://github.com/PrimeRed/nisse-plan/issues/20) | 14 Dec 20:16–15 Dec 17:22 | | `shell` look | $4.62 | the `shell` look parked |
| [23](https://github.com/PrimeRed/nisse-plan/issues/23) | 15 Dec 17:25–18:27 | 2 designs, 1 look | | $15.89 | every first-phase design landed |
| [30](https://github.com/PrimeRed/nisse-plan/issues/30) | 16 Dec 02:49–04:54 | 4 designs | `records` 2, `deploy` look | $42.14 | both parked |
| [38](https://github.com/PrimeRed/nisse-plan/issues/38) | 16 Dec 13:29–16:03 | 2 builds, 1 design, 6 looks | `shell` look, `try-data` look | $46.89 | by its own second look's landing (finding 5) |
| [51](https://github.com/PrimeRed/nisse-plan/issues/51) | 16 Dec 17:23– | | | | open, for two modules |

Runs 2 to 23 were kept by start's own conversation, 30 and 38 by
the owner's "Hob-keeper", $12.12 for the two. Run 30 began with
`records` 2, the first build: its helper parked it on the words a
volunteer reads when a record is refused, having written nothing but
the question (finding 3). The owner answered, and run 38 built
`records` and `open-days`. Eight of its eleven slices were looks,
and each of the six that landed passed the ceiling on cost a line
(finding 7).

## Against start's acceptance lines

| Line | The Freezer List | Hob |
|---|---|---|
| 1. the structures pass the rubric | yes, after its first pass mended two Purposes | yes, after each pass mended decisions said again, and a Purpose |
| 2. the whole plan on the shelf, and every stub pointing to its part | no plan: the owner's three sentences | the plan whole, byte for byte; 3 of the 33 stubs that are not walkthroughs point to no part (finding 6) |
| 3. every question a tap question | yes, 28 | yes, 31 |
| 4. the fresh-conversation test | passed, naming `store` 1 | passed twice |
| 5. a run straight after start begins building with no further setup | yes: run 11 began with `store` 2 | yes: run 30 began with `records` 2, which parked before any code |
| 6. the kind chosen from kinds researched, before the architecture | yes, at 06:45; the architecture at 07:28 | yes, at 08:43; the architecture at 14:51 |
| 7. a sketch tried from a phone, and nothing of it in the project | yes, for about seven minutes | answered in 43 seconds, whether opened not known; nothing of it in the project |

Line 2 fell short on Hob, and line 7 is not shown there. The
trial's own line, the rubric, the plan on the shelf whole and the
fresh-conversation test, was met on both.

## Its cost

Each conversation's cost is what its session reports, at list
price. The helpers ran on Opus 5.5 at high effort.

| | Freezer List | Hob, to run 51's start |
|---|---|---|
| Start's conversation, with the designs runs it kept | $29.35 | $49.79 |
| Helpers | $158.25 | $194.81 |
| Other keepers | $42.29 | $12.12 |
| Pull requests landed by the nisse | 47 | 41 |
| Lines changed by them | 14,809 | 9,749, mostly docs |
| Modules built | 10 of 10 | 2 of 38 |

The Freezer List cost $229.89 from its first message to its last
module, $23 a module. Its helpers cost $10.69 a thousand changed
lines, against the old nisse's $11.53 and $13.12 on antikron, on
another model (see [`phase-3.md`](phase-3.md)); with every keeper
and start, $15.52. Hob's figures are mostly designs, and say nothing
yet about a module's cost.

## What held

- **Every question was a tap question,** on both: none in prose.
- **The kind came first.** On each, research looked at kinds in depth
  and the owner chose one before the architecture was shown, and was
  given a rough sketch to try from the phone, of which nothing went
  into the project.
- **The rough plan stayed whole.** `docs/sources/plan.md` on Hob is
  byte for byte the fixture, and every link to it from a module doc
  reaches a heading that is there, its repeated heading among them.
- **The fresh-conversation test passed,** on each structure, naming
  the slice `nisse status` gave as now.
- **Runs began building with no further setup.** On each, the first
  run after the designs began with a build slice, and nothing was
  asked of the owner but the answers its designs held.
- **Parking before building held** once the owner agreed it on 14
  December. On Hob, `records` 2 parked with nothing but its question,
  for $6.21, and was then built for $3.57. On the Freezer List,
  `store` 3 had built 362 lines first.
- **A small project was built whole.** The Freezer List's ten
  modules, from three sentences, in seven runs over four days: 31
  landings, every one through the gate, each green in CI.
- **The lighter keeper kept a run.** Runs 41 and 45 on the Freezer
  List and run 51 on Hob were kept on Sonnet 5.5, for $1.21 and
  $4.56 on the Freezer List, beside $6.72 to $12.42 for the keepers
  on Opus. Run 45 landed eleven slices.
- **The analyst's proposals hit their causes.** Of the three the
  owner agreed on 14 December, two were met in the runs after: the
  `deploy` look parked on a doc at its cap in run 27, and `records`
  2 parked before any code. `lock` 3, designed before them, parked
  once more, on where a line goes.

## What did not go as designed

1. **A question asked the owner to agree what it never sent.** In
   the Freezer List's start, a summary once and a plan twice were
   written only in start's thinking, and the question pointed to
   them as "above". The owner tapped yes to text never seen. Start's
   questions now carry what they ask, in a line and whole in the
   previews of the answers that agree, with "I can't see it" among
   the answers (F23).
   On Hob, no question pointed above, and each that asked agreement
   said what it asked in its own words. But none used the previews,
   a message came first for only three of the six, and "I can't see
   it" was missing from the kind and the shape.
2. **The keeper read a helper just started as stopped.** A session
   reads as idle until its first turn begins, so the keeper's first
   wake took the Freezer List's first helper for one that had
   stopped, and came near to starting a second. The keeper now reads
   one created under ten minutes ago as at work (F24).
3. **Parkings came late, and a line at a time.** `store` 3 built 362
   lines, ran its checks and its review, and only then parked on the
   words of a fault line. `lock` 3 parked three times, each on
   another line of the key screen: its words, then three moments
   still unworded, then where a line goes. The owner agreed on 14
   December that a design lists every line its module shows a
   person, with its words asked, and that a build looks for a line
   without its words before any code.
4. **A doc at its cap could not take a question.** In the Freezer
   List's run 18, the `deploy` look had to park, and `park` could not
   write the question into `deploy.md`, 23,993 bytes of its 24 KB
   cap. The helper reported the task broken, and the run closed. The
   owner agreed on 14 December that no cap counts a module doc's
   open questions.
5. **A slice that landed twice in a run was logged once.** A look
   lands a second time in a run when another landing marks its module
   again. `land` took the first landing's entry, or the keeper's line
   of its cost, for the second's, and wrote nothing. The next `next`
   then found main changed by a commit that was no landing of the
   run, and closed it (D38). So Hob's runs 2 and 38 closed early. No
   work was lost: the owner opened the next. Mended in this slice:
   `land` knows a landing by its pull request and its merge, with a
   test.
6. **Three stubs point to no part of the plan.** On Hob,
   `join-online`, `replies` and `whats-in` have no `sources`, though
   the plan has a part for each: joining online in the list of its
   part 4, replies to the reminders in parts 8 and 23, and seeing
   what is in, the second goal of part 1. The rubric's line 11 asks
   only that every shelf file is pointed to, so it passed.
7. **Looks were most of a run, and the dearest a line.** On Hob, the
   designs written one phase ahead, `sign-in`, `backup` and `roles`,
   named first-phase modules in their `affects:` lines, and each of
   those had a look before it was built. In run 38, eight of eleven
   slices were looks, and each that landed passed the ceiling on cost
   a line. The helpers said why: each read the whole doc of the
   module that set its look, 32 KB for `sign-in`, to find what it
   asks of theirs, then condensed to stay under the cap. Phase 3's
   finding 5 has the brief name what that slice changed; it does not
   say what it asks.
8. **Design docs grew to their caps.** The Freezer List's four
   largest module docs are 24.6 to 28.8 KB, open questions counted,
   for a list of what is in a freezer. Hob's three largest are 32 to
   33 KB. Its `local-store` look in run 2 took five passes of
   condensing to fit, with 43 bytes to spare.
9. **A usage limit stopped both projects for 21 hours.** At 20:19 on 14
   December the account met its weekly limit. Hob's first helper of
   run 20 ended at once with "You've hit your weekly limit", and
   read as failed. The keeper's check-in fired at 20:34, and its turn
   failed in half a second with error 429, before any step, so it
   set no other. Hob's run 20 and the Freezer List's run 27 stood
   still. Nine minutes after the weekly window reset, at 17:00 on 15
   December, the claude.ai client sent Hob's keeper "Something went
   wrong while you were working. Please continue from where you left
   off.", and it recovered the slice at 17:09; the Freezer List's
   keeper went on at 17:10. Whether the owner tapped to continue, or
   the client sent it by itself, is not known. Nothing in the nisse
   would have woken them. This is the first real limit S8 waited
   for, and its row in [`../docs/PLATFORM.md`](../docs/PLATFORM.md)
   now says what was seen.
10. **The owner was asked a great deal.** On 15 December, the
    Freezer List's keeper put to the owner, in one sitting, eight
    questions, 21 choices its helpers had taken for review, and two
    proposals. To one the owner answered: keep it, and "unless it has
    to do with changing the nisse, accept the recommended going
    forward". On Hob the owner said the same twice, on 14 and 15
    December, to 36 questions and 129 choices.
11. **Research was refused some hosts.** The Freezer List's kind
    research could not read developers.cloudflare.com, resend.com,
    vercel.com, neon.com or webkit.org, which the environment's
    network does not allow, and went on from other sources. Hob's
    was refused 18 more, among them supabase.com, twilio.com,
    firebase.google.com, docs.github.com and web.dev.

## The state it leaves

On the Freezer List, every module is built and no run is open. It
is not online yet: the deploy's workflow file waits for the owner's
own conversation, as the owner chose, and then the owner's setup of
about twenty minutes from the phone, in `deploy.md`: two free
accounts, five keys saved on GitHub, and a first deploy started by
hand. No run can do that part.

On Hob, `records` and `open-days` are built, `loans` 2 has landed,
and run 51 is building `lending-rules` 2, for two modules. The owner
chose on 16 December to stop Hob when that run closes: it has done
its work as a test, and building all 38 modules would cost several
hundred dollars to no end.

The kit in this repository has the fix of finding 5. Neither project
has it: Hob's last run goes on without it, and it reaches a project
with the next upload of `nisse-start` and `nisse-adapt`.

## For the slices that follow

Findings 1 to 5 are mended. Of the rest, none changes what the
plan says, and each waits for its slice.

| Finding | Asks | Of |
|---|---|---|
| 1 | mended on 13 December (F23); whether start uses the previews and "I can't see it" on every question that asks agreement is watched in the first real project | `start` |
| 2 | mended on 13 December (F24) | `keeper` |
| 3 | mended on 14 December, at the owner's word | `helper` |
| 4 | mended on 14 December, at the owner's word | `doc-model` |
| 5 | mended in this slice | `toolkit` |
| 6 | the rubric reads each stub that is not a walkthrough against the owner's material, and one with no part says why | `start` |
| 7 | an `affects:` line says, in a line, what the landing asks of the module it names, and the look's brief gives that line | `toolkit` |
| 8 | the size of a small project's docs is watched in the first real project, beside its code | `trials` |
| 9 | a check-in that a limit cannot lose: one whose turn fails inside a limit is followed by another past the reset | `keeper` |
| 10 | a run setting under which the keeper takes the recommended answer to a choice for review, asked of the owner first | `keeper` |
| 11 | start names the hosts its research was refused, so the owner can allow them | `start` |
