---
name: "TODO: the name this project's nisse carries"
setup: "TODO: the command that readies a fresh clone, or leave it empty"
quick_check: "TODO: the quick check, run often while building"
full_check: "TODO: the full check, exactly what CI runs"
screenshot: "TODO: the screenshot command, or leave it empty"
sensitive: ["TODO: the sensitive paths, or leave the list empty"]
extra_sections: []
---

# The nisse's settings

What stays the same from run to run. This file is the owner's: it
changes only with the owner present. What one run may do is in that
run's issue, not here.

- `screenshot`: the one command that takes the screenshots, where
  the project has something to look at. Empty where it has not.
- `sensitive`: the paths where a change is worth showing a coder,
  such as sign-in, payments, stored data and deletion.
- `extra_sections`: the extra sections this project's module docs use.
- `main_push: runs`, where it is given: a push to main runs more than
  the checks, such as a deploy, so every landing has GitHub run it.
  Left out, a landing asks GitHub to start nothing on main, whose
  files it checked on the pull request.

## Publishing

TODO: the steps that publish what a run landed, in order. "None" if
nothing is published.

## Risky changes

TODO: who the owner shows a change marked worth a coder's look.
"Nobody yet" if there is no one.
