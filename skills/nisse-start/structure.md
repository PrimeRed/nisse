# The architecture and the modules

Steps 4 and 5. They write the project's first docs from the
templates, out of what the interview settled and what the shelf
holds. Step 4 opens with the sketch, as [`sketch.md`](sketch.md)
says: the owner tries a rough version of the main thing before the
architecture is written. The owner agrees the architecture and the
list of modules, each shown whole in one message, before a stub is
written.

## What is written

| File | From the template | Holds | Its slots left |
|---|---|---|---|
| `docs/PLAN.md` | `PLAN.md` | what it is for and what done looks like; the phases, each with what ends it; the decisions, each once | none |
| `docs/ARCHITECTURE.md` | `ARCHITECTURE.md` | the components and how they talk; the contract every module meets; the seams; what the build refuses | none |
| `docs/RULES.md` | `RULES.md` | the template's rules, the five principles among them, then the project's own, each with its check or "prose only". The slot's row is taken out where it has none | none |
| `docs/QUEUE.md` | `QUEUE.md` | a line for each part of the shelf that belongs to no module yet | none |
| `CLAUDE.md` | `CLAUDE.md` | what it is and who it is for, who decides, where things are, the boundaries | the four commands, which the checks fill |
| `docs/NISSE.md` | `NISSE.md` | the name, `sensitive`, `extra_sections`; under "Risky changes", "Nobody yet."; under "Publishing", "None." where nothing is published | `setup`, `quick_check`, `full_check`, `screenshot`, and the publishing where something is published, which the checks fill |
| `docs/modules/<module>.md` | `module.md` | a stub, as below | none |

- **The heading** of `CLAUDE.md` is the project's own plain name,
  which the name question offered.
- **Who decides,** in `CLAUDE.md`: the owner decides what the
  product does. An owner who does not read code is asked in plain
  words, as a question with two to four answers to tap, the
  recommended one first. A conversation may settle on its own
  whatever stays inside one module and can be undone later.
- **Where things are,** in `CLAUDE.md`: the template's lines, and
  one line for each source folder of the contract.
- **The boundaries,** in `CLAUDE.md`: the constraints the interview
  settled, each named by its decision's tag in `docs/PLAN.md`, and
  that a change to what a person types or sees waits for the owner.

## The architecture

- **The components:** the parts and how they talk, as a table or a
  small diagram. A part has a job of its own, and data crosses a
  boundary to reach it. They begin from the usual parts of the kind
  of thing it is, or of each kind its shape mixes, which the
  interview wrote there, and take in what the try of the sketch
  showed.
- **What others learned the hard way,** the lessons in the kind's
  decision: each that a check can hold becomes a line of what the
  build refuses, naming that decision. The rest wait for the stubs,
  below.
- **The contract every module meets,** whatever it does: where its
  code and its tests live, so that its `files` are a glob or two;
  what its done-check is, its own tests run alone; how it reports a
  failure; what it may use.
- **The seams,** so that the five principles in `docs/RULES.md`
  hold from the first module: the interfaces higher-level code
  depends on, each defined beside the code that uses it; where new
  behaviour is added without editing what is there; and the one
  place, where the program starts, that passes the concrete parts
  in. A seam a test needs, to put a fake in a real part's place, is
  one of them.
- **What the build refuses:** each line a check that the checks step
  will write, or the kit's docs check. A rule of the project's own
  goes into `docs/RULES.md` with its check, or "prose only" where no
  check can hold it.
- **The phases:** each ends with something that can be seen to
  work, and its walkthrough module closes it. The first lays the
  foundations, sets the pattern in one module, and gives the owner
  something to try soon.
- **The decisions** the interview settled, and those the
  architecture takes, each once in `docs/PLAN.md`. One that changes
  what a person types or sees is the owner's: ask it. One that stays
  inside one module and can be undone is left to that module's
  design.

Show the owner the architecture in a few lines, the parts, the
phases and each decision with its reason, and ask "Is this right?",
with "Yes, go on" (recommended), "Change something" and "I can't see
it". The question carries the architecture, as
[`SKILL.md`](SKILL.md) says. A change
that alters the shape goes back to [`sketch.md`](sketch.md), and
the new shape is tried before the architecture is shown again.

## What makes a good breakdown

- **One sentence, no "and".** A module that needs "and" is two
  modules: each has one reason to change.
- **Calls go one way.** A module uses what it builds on through
  that module's Interface, the narrowest it needs, and never its
  insides.
- **Each module can be proved by a command.** If no done-check can
  be written, the module is not understood yet.
- **A slice is about half a day of an expert's work**, to begin
  with: S or M, rarely L. S is up to about 150 changed lines, M
  about 400, L more. Split an L where it can be split. The
  project's own medians replace the guess once slices land.
- **Foundations first:** the build, the test harness, the core
  types.
- **An exemplar early:** one module that sets the pattern the others
  follow.
- **Something the owner can try, soon.**
- **A walkthrough module closes every phase:** one test that uses
  the product as a person would, across the phase's modules.
- **No "misc".**

## The owner agrees the list

One message: a table of the modules, each with its sentence, its
phase and its slices, the walkthroughs among them. Then two tap
questions. "Is this the breakdown?", with "Yes" (recommended),
"Change something", a smaller first phase where one would let the
owner try it sooner, and "I can't see it"; the question carries the
table, as [`SKILL.md`](SKILL.md) says. And for the first phase's
walkthrough, "What would you do first, to try it?", with answers
drafted from what done looks like: its Purpose is written in the
words the owner chose.

## A stub for each

From `module.md`, as `docs/modules/<module>.md`:

- **module:** the file's name without `.md`, in small letters, a
  hyphen between words.
- **state:** `stub`, with no `approved` line.
- **kind:** the project's own word for the kind of part: library,
  command, screen, service. A walkthrough's is `walkthrough`.
- **phase** and **order:** its phase in `docs/PLAN.md`, and its
  place within it. A keeper takes slices by phase, then order, then
  name, so what others build on comes first.
- **depends:** the modules it builds on. A walkthrough depends on
  every other module of its phase.
- **files:** globs for its code and its tests, where the contract
  puts them. Never its doc, and never what the checks step writes
  for the whole project, the build file, the test runner and CI:
  those belong to no module, since no branch may change a file that
  a stub owns. Where two modules' globs match one file, the glob
  with the longer fixed part owns it.
- **sources:** its parts of the shelf, each as
  `docs/sources/<file>#<heading>`, or `[]` where it has none. The
  heading is written as GitHub makes its link: in small letters,
  punctuation dropped, a hyphen for each space, and `-1` after a
  heading used a second time. `## 2. Reminders` is `#2-reminders`.
- **connectors:** `[]`. A connected account is the owner's leave,
  given with a design.
- **done_check:** the one command CI runs to prove it, as the
  contract says. A walkthrough's is its one test.
- **review:** `false`.
- **slices:** the first a design slice,
  `{id: 1, kind: design, title: "the design of <module>", size: S, state: todo}`,
  then its build slices in their order, each `todo`.

The body is the template's. Write its heading,
`# <module>: <what it is, in a few words>`; its Purpose, in the
owner's words where they gave them, with what it does not do; and
two to four draft lines of Acceptance, each something the module can
be seen to do, with a line for each lesson of the kind's decision,
or finding of its sketch, that no check holds and that falls to
this module. Leave the other sections as the template has them:
each says what its design will write there. Where the owner's words
hold `TODO`, `TBD`, `FIXME` or `XXX`, that word goes in backticks:
the docs check reads it bare as a slot left open.

Then, in `docs/NISSE.md`: `sensitive` takes the `files` of each
module that handles sign-in, payments, stored personal data or
deletion; `extra_sections` the sections its designs will need beyond
the eight: `Data and state` where data is kept, `Presentation` where
there is a screen, `Budget` where there are hard limits, `Platform`
where there is a device.

Last, every part of the shelf is pointed to, as
[`interview.md`](interview.md) says. Commit and push.
