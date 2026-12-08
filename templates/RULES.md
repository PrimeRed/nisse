# Rules

Each rule names the check that enforces it, or says "prose only". A
rule with a check need not be remembered: the check's message says
how to put things right.

| Rule | Enforced by |
|---|---|
| The docs keep their format: front matter, sections, states, sizes, links and the generated index | `tools/nisse/nisse check` |
| One home per fact. A decision lives in one table, and other docs point to it | prose only |
| A module doc says what and why, never how to build it | prose only |
| No logs. A fact that changes is edited where it lives, and a module's history is its own Built section | prose only |
| TODO: the project's own rules, one row each | TODO: its check, or "prose only" |
