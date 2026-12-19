# The checks and the kit

Steps 6 and 7. They make the four commands in `CLAUDE.md` run, give
the project a CI that runs exactly the full check, and install the
kit with its check green. Fast, clear checks are what let a helper
mend its own work cheaply. What these steps write is the whole
project's and no module's: the build file, the test runner, the
checks of the rules, `.gitignore`, CI and the kit. No stub owns any
of it.

## Done

- The four commands in `CLAUDE.md` run on a fresh clone of the
  branch: the setup readies it, the quick check and the full check
  pass, and the one test runs a test that exists. The front matter
  of `docs/NISSE.md` holds the same setup and checks, word for word,
  and the screenshot.
- Its Publishing section holds the steps, or "None.".
- CI runs on every pull request and every push to main, as below.
- The kit is in, `tools/nisse/nisse check` passes, and
  `tools/nisse/nisse status` names the first module's design.
- The checks leave the checkout as they found it:
  `git status --porcelain` prints nothing after them.

## The commands

| Command | Runs | In `docs/NISSE.md` |
|---|---|---|
| Setup | what readies a fresh clone: the stack's tools and the scans', at the versions it pins. Empty where nothing is needed | `setup` |
| Quick check | the tests and the checks that are fast, then the secret scan, in well under a minute, since a helper runs it after each change | `quick_check` |
| One test | one test, named in full, as a helper runs the one it is mending: a check of a rule, below, since no module is built yet | none |
| Full check | every test, every check of a rule, then the two scans. CI runs exactly this | `full_check` |

- **Each is one line** that `sh` runs from the project's folder,
  its parts joined by `&&`: the kit runs them with `sh`, and CI with
  `bash`, so nothing in them is `bash`'s alone. One that needs more
  is a script in the build file's place, such as a target of a
  `Makefile` or a script of `package.json`.
- **Quiet when it passes:** its failures and a short summary, and
  nothing else. No progress dots, no names of what passed, no
  banner. A helper reads every line a check prints, and pays for it
  again at every later step.
- **Clear when it fails:** what failed, where, and how to put it
  right where the check can know it.
- **Nothing left in the checkout.** A session that leaves a file
  git sees untracked is told to commit it, so what the setup and the
  checks write goes outside the checkout or into `.gitignore`.
- **The setup runs in every conversation** in the project, once, at
  its start, and in CI before the checks. It needs no key and no
  answer from anyone, and finishes in a few minutes.

## The checks of the rules

Every line of "What the build refuses" in `docs/ARCHITECTURE.md`,
and every rule in `docs/RULES.md` that names a check of the
project's own, gets that check now: in the quick check where it is
fast, in the full check where it is not. Each teaches: its failure
names the file, the rule and the fix. Try each once in a scratch
copy, outside the checkout, against a file that breaks its rule, and
see it fail. A rule no check can hold says "prose only" in
`docs/RULES.md`, and is no line of "What the build refuses".

## The two scans

The full check ends with two scans, free and standard, chosen for
the stack:

- **Secrets committed by mistake:** keys, tokens and passwords, in
  the files and in the history. Gitleaks fits any stack.
- **Dependencies with known flaws:** the stack's own audit where it
  has one, such as `npm audit` or `pip-audit`, or else OSV-Scanner
  over the lock file. A project whose rules allow no dependency at
  all gives it nothing to read: the check that holds that rule
  stands in its place.

Each is pinned to a version that the setup installs, and is quiet
when it passes. A scan that needs an account, a key or a paid plan
is not one of these. The secret scan, which is fast, ends the quick
check too, so that a pull request of docs alone, where a pasted key
is likeliest, runs it.

A helper runs the full check before every push, so the scans run in
cloud sessions as well as in CI, and a session's network may be
narrower than GitHub's. The proof below shows whether each reaches
what it needs from here. A host it cannot reach is a question for
the owner: allow the host, with the steps for a browser, or a scan
that needs none.

A secret found in the owner's material is the owner's to settle,
since the shelf never changes: a real key is revoked, as it is in the
history already, and a sample is listed in the scan's own file of
exceptions.

## The quick path

A pull request whose every change lies under `docs/` takes the
quick path: `tools/nisse/nisse check` runs the docs check and the
quick check, the secret scan with it, and the full check is
skipped. A push to main always runs it, where it runs at all: a
landing asks GitHub to start no check on main, as the head it lands
was checked with the same files, unless `docs/NISSE.md` says
`main_push: runs`. Where the product is built from what lies under
`docs/`, a site or a help text, there is no quick path: CI has no
`docs only` step, and its full check no condition.

## The screenshot

Where the product has a screen, `screenshot` in `docs/NISSE.md`
names the one command that shows it, written now with the test
runner. A helper runs it when a module's last slice lands.
Given a module's name as its last word, it starts the product and
saves a picture of each of that module's screens as a PNG file in
`docs/shots/<module>/`, in place of what was there. While the module
has no screen built, it saves nothing and passes. Where the product
has no screen, `screenshot` is empty.

## Publishing

Where the plan publishes something, a site, a package or an app,
the Publishing section of `docs/NISSE.md` holds the steps that
publish what a run landed, in order: each a command a session can
run as written, where it sends the result, and the connected
account it uses. A keeper's session follows them when a run closes,
and stops at the first that asks for what they do not give. Build
what they build here, once, outside the checkout, and never send
anything out.

Show the owner the steps in plain words and ask "Is this how it is
published?", with "Yes" (recommended), "Change something" and "Not
yet". At "Not yet" the section says "None." until the owner adds
them, with this skill or by hand.

## CI

One workflow, `.github/workflows/ci.yml`:

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  checks:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v5
        with:
          fetch-depth: 0
      - name: setup
        run: |
          <setup>
      - name: nisse check
        run: tools/nisse/nisse check
      - name: nisse done-checks
        run: tools/nisse/nisse done-checks
      - name: docs only
        id: docs
        if: github.event_name == 'pull_request'
        run: |
          changed=$(git diff --name-only --no-renames origin/main...HEAD)
          if echo "$changed" | grep -qv '^docs/'
          then echo only=false >> "$GITHUB_OUTPUT"
          else echo only=true >> "$GITHUB_OUTPUT"
          fi
      - name: full check
        if: steps.docs.outputs.only != 'true'
        run: |
          <full check>
```

- `<setup>` and `<full check>` are the commands of `docs/NISSE.md`,
  word for word, each on a line of its own below `run: |`, where
  YAML takes it as it is. Where the setup is empty, its step goes.
  Where the stack needs a runtime GitHub's runner lacks, or a version
  of one, its setup action comes before the setup.
- The two steps keep their names: the gate finds them by name in a
  green run. Both read the diff against main, which
  `fetch-depth: 0` gives.
- The job's name, `checks`, is the check a rule on main asks for.
- The owner pays for each minute a private repository's checks run.
  A newer push to a pull request cancels the run it makes old, since
  only the head's checks count, and a check that hangs stops at 30
  minutes, not GitHub's six hours. Where the full check takes longer,
  `timeout-minutes` is twice what it takes.

## The kit

The kit is `kit.tar` beside this file: the nisse's `kit/` folder as
one archive, made when the skill was packed. Read from the nisse's
own repository, the skill has no archive, and the kit is that
repository's `kit/` folder. Unpack it outside the checkout and copy
it in whole: a new project holds none of its paths.

Then `tools/nisse/nisse index`, which writes `docs/INDEX.md`, and
`tools/nisse/nisse check` until it passes. Mend only what is yours.
Where it finds a file of this step's owned by a module, move the
file or narrow the module's `files`, as the contract allows.

Commit. Last, the proof: in a fresh clone of that commit, outside
the checkout, run the four commands as `CLAUDE.md` gives them, each
with `sh -c`, then `git status --porcelain`, which prints nothing.
`tools/nisse/nisse status` in the checkout names the first module's
design. Mend what fails, commit, and push.

Tell the owner in a few lines what the kit changes for every
conversation in the project: each begins with the nisse's status and
runs the setup once; `tools/nisse/nisse`, `git` and `gh api` run
there without a prompt; and while a run is open, a change to main
that its keeper did not land closes the run.
