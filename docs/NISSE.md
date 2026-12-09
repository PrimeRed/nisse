---
name: nisse
setup: ""
quick_check: ""
full_check: python3 -m unittest discover tests
screenshot: ""
sensitive: []
extra_sections: []
limits: {docs/PLAN.md: 30 KB, docs/modules/toolkit.md: 36 KB}
---

# The nisse's settings

What stays the same from run to run. This file is the owner's: it
changes only with the owner present.

This repository is not run by the nisse. It is built by hand, one
slice at a time (see [`PLAN.md`](PLAN.md) §7), so no run reads these
settings. They are here for the docs check, which CI runs on these
docs.

- `full_check` is what CI runs. There is no quick check: the docs
  check itself is the quick one here.
- `limits`: the plan is kept larger than a project's would be, since
  it holds the decisions of the whole build. Its cap was set at
  30 KB when Phase 1 closed. The toolkit's doc has 36 KB, raised by
  the owner on 8 December 2026.

## Publishing

None. The skills reach the owner's account as a ZIP the owner
uploads (see [`PLAN.md`](PLAN.md) §5).

## Risky changes

Nobody yet.
