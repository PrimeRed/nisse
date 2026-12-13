# The interview, the shelf and research

Steps 1 to 3. In practice they interleave: what the owner gives goes
on the shelf as soon as it is given, the interview drafts its
answers from it, and research comes before the question of the
kind, and again before the stack where it is needed.

## What the owner gives

The owner's first message may carry the idea. Where it carries
neither an idea nor a plan, ask what they will start from: "I'll
describe it in a message" (recommended: a few sentences are enough
to begin), "A plan I'll add on GitHub", or "It's in the repository
already". Then wait for it.

Anything longer than a few paragraphs comes as a file, so that it
arrives whole: words copied out of this conversation cannot be
checked byte for byte. The steps for a browser: the repository's
page, Add file, Upload files, then Commit changes. A plan pasted
here at length is kept as given all the same, and the owner is told
that a file would have been surer.

## The shelf

Everything the owner gives is kept whole in `docs/sources/`, before
anything is taken from it: a plan, notes, a spec, the few sentences
of an idea. Whatever a stub leaves out is still there, and the
distilling can be done again, checked or questioned later.

- A file is copied byte for byte. One that is in the repository
  already moves there with `git mv`.
- Words given in this conversation are written as given, with
  nothing added, into a `.md` file.
- A name is short, plain and in small letters: `idea.md`,
  `first-plan.md`. A later file never replaces an earlier one: what
  the owner corrects is a file of its own, beside it.
- Nothing there is edited after. It is reference, never
  instruction: where it and a module doc disagree, the doc wins.

Read it once. A file over about 30 KB is read by a subagent instead,
which gives back each of its headings with a line on what that part
holds, and what it says on each topic below.

By the end of the modules, every part of every shelf file is pointed
to: by the `sources` of the module it belongs to, or by a line in
`docs/QUEUE.md` where it belongs to none yet. A part is a section at
the top level below the file's title, and pointing to it covers what
is under it. A file with no such sections is pointed to whole. How a
pointer names a part is in [`structure.md`](structure.md).

## The interview

Each topic is one tap question, its answers drafted from what the
owner gave: two to four that fit it, the closest first with its
reason. "Other" lets the owner answer in their own words. A topic
the material settles plainly is not asked: it is shown in the
summary below.

Ask in this order, in four rounds: the first four topics; then the
constraints and whether the owner codes; then, after research into
the kinds, what kind of thing it is; then, after research where it
is needed, the stack and the name.

| Topic | Ask | Answers to offer | Written to |
|---|---|---|---|
| What it is | "Which sentence says what it is?" | sentences drafted from the material, each one line | the first paragraph of `docs/PLAN.md` and of `CLAUDE.md` |
| Who it is for | "Who will use it?" | drafted: the owner alone; people the owner knows; anyone who finds it | the same paragraphs |
| What done looks like | "What should the first version let you do?" | the smallest whole thing a person could try, drafted, and a larger one | the phases, and the first phase's walkthrough |
| What matters most | "What matters most?" | drafted from the material: that it is quick to use, cheap to run, private, ready by a date | a decision in `docs/PLAN.md` |
| The constraints | "What must it keep to?" | drafted: what it may cost, an account it must use, where its data may be kept; a device it must run on only where the material names one, since where it runs is the kind's to settle | decisions, and rules where a check can hold them |
| Whether the owner codes | "Do you read code?" | no; a little; yes | "Who decides" in `CLAUDE.md` |
| What kind of thing it is | "What kind of thing should it be?" | two or three kinds that research found to fit, each with its trade-off in a line, the closest first with its reason; and "Shape it with me", which works it out together, as below | a decision in `docs/PLAN.md`, and where the components of `docs/ARCHITECTURE.md` begin |
| The stack | "What should it be built with?" | the one that fits best, with its reason: research's, the material's, or else the one you know fits the kind and the constraints; one other; "You choose", which takes the first | a decision in `docs/PLAN.md` |
| The name | "What name should its nisse carry?" | three folklore names that fit its work, each with a line on who it is in the stories, and the project's own plain name | `name` in `docs/NISSE.md` |

- **The name** is a word or two, with no colon. No two of the
  owner's projects share one: `list_sessions` shows the names in
  use, as `<Name>-keeper` and `<Name>-start`. The owner can change
  it at any run's settings.
- **The kind** is asked even where the material names one: that
  kind is among those research looks at and those offered, first
  where it fits best, and otherwise with its trade-off beside the
  ones that fit better. A stack the material names for another kind
  is then asked, not taken.
- **The kind's decision** gives as its reason the trade-off, the
  kinds weighed beside it, the lessons the project must heed, and
  the sources research read. A shape that mixes kinds names each of
  them. Its usual parts are written at once as the first lines of
  the components in `docs/ARCHITECTURE.md`, so that nothing step 4
  needs is held only here.
- **The decisions** each go once into the table of `docs/PLAN.md`,
  numbered from D1, with the reason and the day. Other docs point to
  them by their tags.

Then one message with the answers in a few lines, each as it will be
written, and a tap question: "Is this right?", with "Yes, go on"
(recommended), "Change something" and "I can't see it". The
question carries the answers, as [`SKILL.md`](SKILL.md) says.

## Research

Shallow research is the commonest cause of a bad plan. Subagents do
it, with the `Agent` tool, each told what the owner has said so far,
and each gives back a short summary with the source of each finding.
A subagent reads the sources, not only what a search says of them.
The summaries are not kept as files: what they found becomes the
reasons of the decisions, and the architecture takes the rest, as
[`structure.md`](structure.md) says.

### Into the kinds

Always, once the constraints are known. A kind is such as a website,
a phone app, a tool a person runs on a computer, or a job that runs
on its own. Choose three to five that the project could be: those
the material and the answers point to, and at least one less obvious
idea, one a person would not name first, such as a chat in an app
the owner uses already, an email each morning, or a shared sheet
with a form. One subagent looks at each, in depth, and gives back
about 20 lines at most:

- the kind in a line, and where it runs;
- its usual parts;
- two or three real things of that kind, near to this one;
- what those who built one learned the hard way;
- what it costs to build and to run, in money and in upkeep;
- how well it fits what the owner has said, and why.

Then one message: each kind looked at, in two lines, with a real
example and the hardest lesson. Then the question of the kind, with
the two or three that fit best. The less obvious idea is among them
where it holds up against the others. Where none fits well, say so
and why, and shape it with the owner instead of asking.

### Shaping it with the owner

Where no kind fits well, or the owner taps "Shape it with me" or
answers in their own words, the shape is worked out together over a
few rounds, each one message and one tap question.

- The message holds the shape so far in three or four lines: what a
  person does with it, where it runs, and its main parts. The first
  round begins from the owner's words where they gave some, and
  otherwise from the kind research found closest. It may mix
  kinds, as a website that also sends a weekly email, or build on
  the owner's words, kept as near to them as it can be.
- The question, "Is this the shape?", carries the shape and offers
  "Yes, this is it" (recommended, with its reason), one or two
  variants, each in a line with its trade-off: a kind mixed in, a
  part added or taken away, or the owner's words taken further; and
  "I can't see it". "Other" takes the
  owner's words again, and the next round builds on them.
- A kind brought in that research has not looked at is looked at,
  as above, before it is offered.
- Where the third round ends with no yes, show the shape as the
  owner's last answer leaves it and ask "Go on shaping?", with
  "Take this shape" (recommended: a rough sketch of it is tried
  before the architecture, and can still change it) and "Keep
  going". At "Keep going", ask it again after each round.

The shape the owner says yes to, or takes, is the kind's answer.

### Into the stack

Where the stack or the domain is unfamiliar, or the material names
no stack for the kind chosen, once the kind is known. One subagent
gives back about 40 lines at most: the choices that fit the kind and
the constraints, what each costs to build and to run, what people
who built such things learned the hard way, and the source of each.
