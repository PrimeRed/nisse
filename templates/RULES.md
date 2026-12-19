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
| The code keeps the five SOLID principles: each module, file and function has one reason to change; new behaviour is added at a seam, not by editing what others rely on; a stand-in keeps the whole contract; each user depends on the narrowest interface it needs; higher-level code depends on interfaces, never on a lower part's insides. `docs/ARCHITECTURE.md` names the seams | the review of each slice, by `.claude/agents/nisse-reviewer.md` |
| TODO: the project's own rules, one row each | TODO: its check, or "prose only" |
