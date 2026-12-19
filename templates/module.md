---
module: "TODO: its short name, the same as this file's"
state: stub
kind: "TODO: one of the project's own kinds"
phase: "TODO: the number of its phase in docs/PLAN.md"
order: "TODO: its place within the phase, a number"
depends: ["TODO: the modules it builds on, or leave the list empty"]
files: ["TODO: globs for the files it owns"]
sources: ["TODO: its part of the shelf, or leave the list empty"]
connectors: []
done_check: "TODO: the one command that proves it, run by CI"
review: false
slices:
  - {id: 1, kind: build, title: "TODO: what this slice lands", size: S, state: todo}
---

# TODO: the module's name, a colon, then what it is in a few words

## 1. Purpose

TODO: what it is for, in the owner's words where they gave them, and
what it deliberately does not do.

## 2. Behaviour

Not designed yet. This section will say what the module does, as
someone outside would see it: a state table for anything
interactive, operations as input and output for a service or
library.

## 3. Interface

Not designed yet. This section will give its public surface in prose
and signatures, the narrowest each user needs; the interfaces it
depends on, never another module's insides; and where it grows
without being edited. It links to the source and does not copy it.

## 4. Acceptance

Draft. The design makes each line observable and says how it is
proved: a test, a trial, or by hand.

1. TODO: a first draft line: something the module can be seen to do.

## 5. Decisions

Not designed yet. This section will be a table: the decision, why,
and what else was considered. A decision that is replaced is marked
superseded, never rewritten.

## 6. Map

Not designed yet. This section will say where to look when the need
arises, and what each place is good for: a document and section, a
shelf file, a source file, the built module to take the pattern
from. Paths are relative to this doc.

## 7. Open questions

Not designed yet. Each question here will be ready to tap: two to
four answers with the recommended one first and its reason, whether
it blocks the build, whether it can be undone later, and who
answers.

## 8. Built

Nothing yet. Each slice will leave one short entry: what landed,
what the build settled that the design had not, the measured
figures, and `affects:` any other module whose ground it changed.
