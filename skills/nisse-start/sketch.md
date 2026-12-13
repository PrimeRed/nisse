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
- The kind's decision in `docs/PLAN.md` ends with what the try
  showed, and the day. A later conversation that finds it without
  that sentence makes the sketch before anything else of step 4.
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
- written outside the checkout, in a folder named for this
  session's id, and published as a private page on claude.ai with
  the `claude-artifacts` tools, as that server's own guide says;
- what it gives back, in ten lines at most: the page's link, what
  the page shows, two or three things to try, and what it fakes.

Where no page can be published, it gives back the page's path
instead, and you send the file to the owner with `SendUserFile`, to
render.

## The try

One message: the link, the things to try, what it fakes, and that
it is thrown away whatever the answer, so that only whether it is
the right thing matters, not how it looks. Then "Is this the right
shape?", with none recommended, since only the owner can judge it:

| Answer | Then |
|---|---|
| "Yes, this is it" | what the try leaves, below, then the architecture |
| "Wrong shape" | ask "What felt wrong?", then shape it again, below |
| "Not tried yet" | say that the link keeps, and that "tried it" brings you back here. End your turn, and ask again then |

"Other" takes the owner's words. A change within the shape is
written into the kind's decision, where the architecture and the
stubs take it up as they take its lessons. Where it changes another
answer of the interview, that answer is rewritten where it was
written, and the owner is told. Words that say the shape is wrong
are "Wrong shape", and its shaping begins from them.

## Shaping again

"What felt wrong?" offers two or three answers drafted from the
sketch and the kinds weighed: a kind that came close in research,
with its trade-off, or a main thing other than the one sketched.
"Other" takes the owner's words. At a kind, that kind is the answer.
At anything else, the shaping rounds of
[`interview.md`](interview.md) begin from it.

The kind's decision is rewritten in place for the new shape, with
the shape the try scrapped among the kinds weighed, and why. Where
the stack was chosen for the old kind, the stack is asked again,
after research where it is needed.

The new shape is sketched and tried in its turn. From the third
sketch on, ask first: "Sketch this one too?", with "Yes"
(recommended: an untried shape is what the sketch is for) and "Go
on without", which writes into the kind's decision that its shape
was not tried.

## What the try leaves

One sentence at the end of the kind's decision: "Tried as a rough
sketch on" the day, then what the owner found, in their words where
they gave some. Commit and push. The page stays private on the
owner's account, and nothing in the project links to it: the owner
may delete it. Its files outside the checkout are deleted.
