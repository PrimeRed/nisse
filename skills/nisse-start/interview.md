# The interview, the shelf and research

Steps 1 to 3. In practice they interleave: what the owner gives goes
on the shelf as soon as it is given, the interview drafts its
answers from it, and research comes before the stack is asked.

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

Ask in this order, in three rounds: the first four topics; then
the constraints and whether the owner codes; then, after research
where it is needed, the stack and the name.

| Topic | Ask | Answers to offer | Written to |
|---|---|---|---|
| What it is | "Which sentence says what it is?" | sentences drafted from the material, each one line | the first paragraph of `docs/PLAN.md` and of `CLAUDE.md` |
| Who it is for | "Who will use it?" | drafted: the owner alone; people the owner knows; anyone who finds it | the same paragraphs |
| What done looks like | "What should the first version let you do?" | the smallest whole thing a person could try, drafted, and a larger one | the phases, and the first phase's walkthrough |
| What matters most | "What matters most?" | drafted from the material: that it is quick to use, cheap to run, private, ready by a date | a decision in `docs/PLAN.md` |
| The constraints | "What must it keep to?" | drafted: where it runs, what it may cost, an account it must use | decisions, and rules where a check can hold them |
| Whether the owner codes | "Do you read code?" | no; a little; yes | "Who decides" in `CLAUDE.md` |
| The stack | "What should it be built with?" | the one that fits best, with its reason: research's, the material's, or else the one you know fits the constraints; one other; "You choose", which takes the first | a decision in `docs/PLAN.md` |
| The name | "What name should its nisse carry?" | three folklore names that fit its work, each with a line on who it is in the stories, and the project's own plain name | `name` in `docs/NISSE.md` |

- **The name** is a word or two, with no colon. No two of the
  owner's projects share one: `list_sessions` shows the names in
  use, as `<Name>-keeper` and `<Name>-start`. The owner can change
  it at any run's settings.
- **The decisions** each go once into the table of `docs/PLAN.md`,
  numbered from D1, with the reason and the day. Other docs point to
  them by their tags.

Then one message with the answers in a few lines, each as it will be
written, and a tap question: "Is this right?", with "Yes, go on"
(recommended) and "Change something".

## Research

Where the stack or the domain is unfamiliar, or the material names
no stack, research before the stack is asked, once the constraints
are known. Shallow research is the commonest cause of a bad plan.

A subagent does it and gives back a summary of about 40 lines at
most: the choices that fit the constraints, what each costs to build
and to run, what people who built such things learned the hard way,
and the source of each. It reads the sources, not only what a search
says of them. Its findings become the reasons of the decisions at
the architecture; the summary is not kept as a file.
