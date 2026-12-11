# The Phase 3 trial

Run on 11 December 2026 on `PrimeRed/antikron`, as slice 5 of
[`trials`](../docs/modules/trials.md), with `nisse-adapt` and the
keeper's skill on the owner's account. Phase 3's line in the plan
asks for three things: antikron gains the kit and nothing else
changes but what its own checks need to leave the nisse's files
alone (D43); a run builds one module; its cost per module is set
beside the old figures. All three were met. One change outside the
line followed the adoption, asked for by the owner: antikron's docs
page showed the new headers. This file keeps what was seen, over one
adoption and two runs. What each finding asks of a later slice is at
the end.

## The adoption

The first try, at 15:36, stopped before any change on three of
antikron's own rules: its docs gate's width, its own record of
questions, and the old nisse's settings in `docs/NISSE.md`. The
owner chose that the nisse fit them, and `adapt` 6 did so, with D43
for two of antikron's gates that refused the kit's files. The owner
uploaded `nisse-adapt` again, packed with the kit.

The second try ran from 16:29 in the owner's conversation "Adopt the
nisse", on Opus 5.5 at extra-high effort. It asked each change first
(D5) and landed them as one pull request,
[#43](https://github.com/PrimeRed/antikron/pull/43), at 17:33:

- the kit, 0.1.0: `tools/nisse/` and, in `.claude/`, the helper's
  skill, the reviewer, the hooks and the permissions;
- a header above the first line of each of the sixteen module docs,
  each slice written one field to a line to keep antikron's width.
  Every module doc gained its header and nothing else, but for
  `gates.md`, below;
- `docs/NISSE.md` with antikron's sixteen sections, its caps and its
  checks, `make gate-docs gate-style` and `make check`; the old
  nisse's settings moved whole to
  `docs/sources/old-nisse-settings.md`; `docs/INDEX.md`;
- two steps in CI, and the checkout fetching the whole history;
- D43, as the owner agreed it: the `tree` gate takes the nisse's
  places and the `dup` gate's `twice` rule leaves `tools/nisse/`
  alone, each with a test of antikron's own, and the two lines of
  `gates.md` and the two of `ARCHITECTURE.md` that antikron's rules
  have record them.

`make check` passed on it, and so did the kit's two steps. The
conversation cost $3.09, as its session reports it.

Then the owner opened antikron's docs page and saw each module doc's
header on it, with "--- module:" for every entry of its contents.
At the owner's word the same conversation made the page leave the
header out, with a test,
[#44](https://github.com/PrimeRed/antikron/pull/44), landed at 18:05.
No check refused the header, so the dry run that `adapt` 6 asks for
did not find it (finding 1).

## The runs

| Run | Keeper | Slices begun | Landed | Closed |
|---|---|---|---|---|
| [45](https://github.com/PrimeRed/antikron/issues/45) | Opus 5.5, extra-high | 1 | a parking | after 47 minutes: nothing ready, `power` parked and `example` deferred |
| [49](https://github.com/PrimeRed/antikron/issues/49) | Sonnet 5.5, medium | 6 | 6 | after 2 hours 51 minutes: its two modules built |

Both runs had the owner's settings: two modules at the most, stop at
the phase's end, choices parked, helpers on Opus at high effort.
Between them the owner answered the parked question, which landed
with `nisse land --setup`
([#48](https://github.com/PrimeRed/antikron/pull/48)).

| Slice | Run | Pull request | Steps | Helper's cost | Lines | `finish` | Reviews | Helper started to landed | End |
|---|---|---|---|---|---|---|---|---|---|
| `power` 2 | 45 | 46 | 148 | $14.52 | 1,051 | none | 1 | | parked |
| `power` 2 | 49 | 50 | 69 | $10.69 | 1,223 | 3 runs, 2 failed | 3 | 46 min | landed, flagged |
| `tests` look | 49 | 51 | 32 | $3.18 | 91 | 2 runs, 1 failed | 1 | 17 min | landed, flagged |
| `display` look | 49 | 52 | 31 | $2.45 | 86 | 2 runs, 1 failed | 1 | 19 min | landed, flagged |
| `simulator` look | 49 | 53 | 45 | $3.58 | 98 | 3 runs, 2 failed | 1 | 27 min | landed, flagged |
| `time` look | 49 | 54 | 48 | $4.98 | 114 | 3 runs, 2 failed | 2 | 28 min | landed, flagged |
| `time` 2 | 49 | 55 | 46 | $5.50 | 234 | 2 runs, 1 failed | 3 | 28 min | landed |

`power` 2 is round D of `power`, "what listens at rest". Its first
helper built it and then parked it on a question only the owner
could answer: when the watch counts as lying still. The second
helper took up the work the parking kept, in a commit of its own,
and landed it, and `power` was built. Its `affects:` line set the
looks over `tests`, `display`, `simulator` and `time`, whose docs
the round had made stale in places. The look over `time` also found
work that `time`'s own design now needed, a wake aimed past a step
of the clock not yet made, and added `time` 2 for it (D40). The run
built that too, and closed with its two modules built. Every landing
was green on its first CI run: no run of antikron's checks failed
after the adoption.

## Against the trial's line

| The line | Seen |
|---|---|
| antikron gains the kit, and nothing else changes but what its own checks need (D43) | Yes, in #43, each change asked first. Then the docs page, #44, at the owner's word: no check refused the header, it only showed (finding 1) |
| a run builds one module | Yes. `power` was built at 20:52 by run 49, when its slice 2 landed |
| its cost per module is set beside the old figures | Yes, below |

## Its cost beside the old nisse's

The old nisse built `power`'s design and its rounds A to C on the
night of 5 December, and stopped inside round D when the account's
weekly limit was met. So the module that run 49 finished is the one
the old figures come from. Each conversation's cost below is what
its session reports, at list price. The old helpers ran on Fable 5.2
at high effort, the new ones on Opus 5.5 at high effort, so the
dollars do not compare like for like, and the tokens are given too.

| | Pull requests | Lines changed | Helpers' cost | A thousand lines | Cached tokens a line |
|---|---|---|---|---|---|
| Old, `power`: design, rounds A to C | 4 | 3,632 | $47.67 | $13.12 | 22.7 k |
| Old, `time`: rounds B to D | 3 | 4,357 | $50.25 | $11.53 | 13.8 k |
| New, `power` round D, the helper that landed it | 1 | 1,223 | $10.69 | $8.74 | 18.7 k |
| New, the same with its parked first try | 1 | 1,223 | $25.21 | $20.61 | 53.7 k |
| New, the same with the four looks it set | 5 | 1,612 | $39.40 | $24.44 | 59.3 k |

The old night's keeper cost $21.25 over the night. Run 45's keeper
cost $3.24 for a parking and the owner's answers; run 49's, on
Sonnet, $3.35 for six slices and its close.

The helper that landed round D cost less a line than either old
helper. The round as a whole cost more a line than either, $20.61
against $11.53 and $13.12, because its first try built the round
and then parked it on the owner's question (finding 2). The looks
have no counterpart in the old figures. One round, on another model,
gives no verdict on the nisse's cost: Phase 6 judges it, on three
runs.

## What held

- **Adopt asked first, and changed only what it listed.** Each of
  the sixteen module docs gained a header and nothing else, the old
  settings went to the shelf byte for byte, and the only gate
  changes were the two the owner agreed (D43).
- **The kit ran on antikron's own checks.** `finish` ran its quick
  check, its full check and each module's done-check, `make test
  MODULE=<name>`, and every landing was green on its first CI run.
- **A parking held the work.** The first helper of `power` 2 parked
  on a real question with three answers, its work kept in a commit
  of its own. The owner answered between runs, and the next helper
  took up that work and landed it.
- **The looks kept the other docs in step.** The four modules that
  round D touched were each looked over by a helper of their own,
  in 9 to 19 minutes and $2.45 to $4.98 each, and each fixed the
  sentences the round had left stale. The look over `time` added a
  build slice for the work it found, and the run built it, with no
  flag (D40).
- **The analyst named the shared cause.** Its pass came after two
  flagged slices and again after four. Each time it answered carry
  on, and named the cause the slices shared: antikron's rule that a
  module doc is read whole, against the kit's ceiling on a single
  output. Shown the ceilings beside the medians (D42), it proposed
  ceilings nearer the medians. At the close it put three proposals
  to the owner: read a module doc over 40 KB by section, give a look
  and a slice after a parking a fuller brief, and raise the ceiling
  on cost a line for size S.
- **The lighter keeper kept a run.** Run 49's keeper, on Sonnet at
  medium effort, started six helpers and landed six slices in under
  three hours, for $3.35.
- **The width held.** The slices written one field to a line were
  read, and kept their shape when they landed. The index the kit
  wrote kept to antikron's 72 characters, and antikron's docs gate
  passed on every landing.

## What did not go as designed

1. **The docs page showed the headers.** Antikron builds a page from
   its docs, and the page printed each header as text. The dry run
   that `adapt` 6 asks for runs the project's checks, and no check
   refused the header: it only showed. The fix, #44, was the
   owner's call, outside D43's words.
2. **A helper built before it parked.** The first helper of `power`
   2 built 1,051 lines in 148 steps, ran the full check and a
   review, and only then parked on a question the module's design
   left open. Its $14.52 landed nothing. The run's close proposed
   that a helper look first for a question only the owner can
   answer, and park before it builds.
3. **The brief after a parking does not name the work kept.** The
   parking's entry in the log holds the commit of the work in hand,
   and the next helper's brief does not say it. The helper found it
   by reading the whole of `power.md` and the branch's history, and
   said so when it was flagged.
4. **Most slices were flagged on their largest output.** The kit's
   starting ceiling on one tool's output is 50,000 characters. The
   module docs these helpers read ran from 59 KB to 108 KB, and
   antikron's rules have a helper read the one it works on whole. So
   four of the six slices passed the ceiling, each on such a read,
   and the analyst named it as their cause each time. Three of the
   five S-sized slices passed the ceiling on cost a line as well,
   all of them looks that changed 91 to 114 lines.
5. **A look's brief does not say what changed.** Each look read the
   whole of its module's doc to find the few sentences the round
   had left stale. Round D's own doc held a table of what it changed
   in built modules, and its entry in antikron's round notes named
   them. The Phase 2 trial's finding 7 asked that a look's brief
   name the slice that set it; it does, but not what that slice
   changed.
6. **The review was half of the landed round's cost.** The reviewer
   ran three times on `power` 2, for 2.0 million of the slice's 3.8
   million tokens counted as fresh input. On the other slices it was
   a fifth to a little over a third.

Smaller things: a parked slice goes through no `finish`, so the
first helper's 148 steps and its peak of 378 k tokens flagged
nothing. Run 45's keeper left a question about `example` open after
its close, where `example` waits with two slices deferred.

## The state it leaves

On antikron, the kit 0.1.0 is installed, `power` is built, `time`
is built with its slice 2, and `tests`, `display` and `simulator`
have been looked over. `example` is building, its slices 2 and 3
deferred, and nothing else is ready. The old nisse's settings are on
the shelf, and the docs page leaves the headers out. Run 49's keeper
waits on the owner's answers to its three proposals.

## For the slices that follow

The owner chose that `toolkit` 9, `helper` 4 and `adapt` 7 come
first in Phase 4, before `start`.

| Finding | Asks | Of |
|---|---|---|
| 1 | the dry run also builds what the project makes from its docs, and the owner is asked of anything that shows the header | `adapt` 7 |
| 2 | a helper looks first for a question only the owner can answer, and parks before it builds | `helper` 4 |
| 3 | the brief of a slice taken up after a parking names the commit of the work kept | `toolkit` 9 |
| 4 | a ceiling that a project's own rules make every slice pass is set from the project, as its largest module doc | `toolkit` 9 |
| 5 | a look's brief names what the slice that set it changed in the module looked over | `toolkit` 9 |
| 6 | the review's share of a slice is watched over the next runs | `trials` 6 |
