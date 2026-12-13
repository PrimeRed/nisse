# The sketch

The opening of step 4, once the owner has said yes to the
interview's summary. A rough version of the main thing is made for
the owner to try, so that a wrong shape is found and scrapped before
anything is designed. It is thrown away whatever the answer: nothing
of it reaches the project, and no module starts from it. What the
try showed is kept, in words.

## Done

- The owner has tried a sketch of the shape that the kind's decision
  names, and found it right, or, from the third sketch on, chose to
  go on without one.
- The kind's decision in `docs/PLAN.md` ends with "Tried as a rough
  sketch on" or "Not tried as a sketch, on the owner's word, on",
  and the day. A later conversation that finds it with neither
  makes the sketch before anything else of step 4.
- Nothing of the sketch is in the checkout, and nothing in the
  project links to it.

## Making it

One subagent makes it, with the `Agent` tool, so that this
conversation holds only what it gives back. Tell the owner it is
being made and takes a few minutes. Its brief:

- what to read: `docs/PLAN.md` for what it is, who it is for, what
  the first version lets a person do, what matters most and the
  kind's decision, and the first lines of the components in
  `docs/ARCHITECTURE.md`, the kind's usual parts;
- one page that does the main thing a person does with the first
  version, as it would look and answer where it runs. For a screen,
  as a website or a phone app has: its main screens, which the owner
  can tap through. For a tool typed at a computer: the exchange,
  which the owner can type into, answered from a few prepared
  replies. For a job that runs on its own: what it delivers, the
  message or the file, and when. For a chat: the conversation, which
  the owner can type into, answered from a script. A shape that
  mixes kinds shows each part as its kind would;
- sized for the phone the owner tries it on, saying so where it
  would run on something larger;
- rough on purpose: the main thing and nothing round it, in plain
  looks, so that the owner judges what it does and where, not its
  colours;
- made-up data, said once to be made up; nothing saved, nothing
  sent, no sign-in;
- the folder to write it in, given in full: outside the checkout,
  with this session's id in its name;
- published as a private page on claude.ai with the
  `claude-artifacts` tools, as that server's own guide says;
- what it gives back, in ten lines at most: the page's link, what
  the page shows, two or three things to try, and what it fakes.

Where no page can be published, it gives back the page's path
instead, and you send the file to the owner with `SendUserFile`, to
render. Where that fails too, show the main thing in words: what a
person does and sees, step by step, as a short example, and say
that it stands in for a sketch. Neither road has been tried from
the owner's phone yet: the Phase 4 trial is the first.

## The try

One message: the link, the things to try, what it fakes, and that
it is thrown away whatever the answer, so that only whether it is
the right thing matters, not how it looks. Then "Is this the right
shape?", with none recommended, since only the owner can judge it.
The question carries the link, as [`SKILL.md`](SKILL.md) says:

| Answer | Then |
|---|---|
| "Yes, this is it" | what the try leaves, below, then the architecture |
| "Wrong shape" | shape it again, below |
| "Not tried yet" | say that the link keeps, and that "tried it" brings you back here. End your turn, and ask again then |

"Other" takes the owner's words. A change within the shape counts
as "Yes, this is it", with the change in the sentence that the try
leaves, where the architecture and the stubs take it up as they
take the kind's lessons. Where it changes another answer of the
interview, that answer is changed where it was written, and the
owner is told. Words that say the shape is wrong are "Wrong shape",
and its shaping begins from them.

A later conversation knows no link from an earlier one: it makes a
new sketch.

## Shaping again

Ask "What should it be instead?", with two or three answers drafted
from the sketch and the kinds weighed: a kind that came close in
research, the closest first with its reason, or a main thing other
than the one sketched. "Other" takes the owner's words. At a kind,
that kind is the answer. At anything else, the shaping rounds of
[`interview.md`](interview.md) begin from it.

The kind's decision is marked superseded, as the plan's rule for a
replaced decision says, with what the try showed, and a new one is
written for the new shape, naming the scrapped one among the kinds
weighed. Its usual parts replace the old ones as the first lines of
the components. Where the stack was chosen for the old kind, the
stack is asked again, after research where it is needed. Commit and
push.

The new shape is sketched and tried in its turn. The sketches made
so far are counted by the superseded kinds' decisions that a try
scrapped. From the third sketch on, ask first: "Sketch this one
too?", with "Yes" (recommended: an untried shape is what the sketch
is for) and "Go on without".

## What the try leaves

After each try, the sketch's folder is deleted. The page stays
private on the owner's account, and nothing in the project links to
it: the owner may delete it.

At "Yes, this is it", one sentence ends the kind's decision: "Tried
as a rough sketch on" the day, then what the owner found, in their
words where they gave some. At "Go on without": "Not tried as a
sketch, on the owner's word, on" the day. Commit and push.
