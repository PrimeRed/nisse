"""toolkit: `nisse finish`, `nisse land` and `nisse done-checks`.

A helper finishes a slice of Tally in a clone of its own, and the
keeper lands it from its checkout of main. GitHub is the stand-in of
`test_toolkit`: a bare repository for its git, `fake_gh.py` for its
REST API.
"""

import json
import re
import sys
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_toolkit as base  # noqa: E402
import landing  # noqa: E402
import slicing  # noqa: E402
import finish  # noqa: E402
import github  # noqa: E402
import land  # noqa: E402
import plan  # noqa: E402
import pulls  # noqa: E402
import repo  # noqa: E402

KEEPER = ("--me", "session_keeper")
CODE = '''"""commands: what a person types. See docs/modules/commands.md."""


def main(argv, out, err, env):
    """Not understood, so far."""
    err.write("Try: add <name> [<n>], remove <name> [<n>], show or reset\\n")
    return 2
'''
TESTS = '''import io
import unittest

from tally import commands


class Commands(unittest.TestCase):

    def test_what_is_not_understood_changes_nothing(self):
        err = io.StringIO()
        self.assertEqual(commands.main(["dance"], io.StringIO(), err, {}), 2)
        self.assertTrue(err.getvalue().startswith("Try: add"))
'''
FAILING = '''import unittest


class NotYet(unittest.TestCase):

    def test_it_is_not_built(self):
        self.fail("the walkthrough is not built")
'''
BUILT = """## 8. Built

- **Slice 1.** The `Try:` line, for what is not understood.
"""
END = ("  End your turn now. Send nothing to anyone: the run's keeper sees "
       "the pull request's checks by itself.")
DEFER = ("Do not try again, and do not work around it. Run `tools/nisse/"
         "nisse blocked \"<which step failed, and what it printed>\"`: it "
         "keeps your work on the slice's branch and tells the run. Then end "
         "your turn")
# A question that asks the owner for a connected account, by its name.
MAIL = """### May `history` use the connected account `mail`?

- Yes (recommended): it sends the day's changes.
- No: the changes stay on the screen.
- Blocks the build: yes
- Can be undone: yes
- Decides: the owner
"""
OWNERS = ("the kit (tools/nisse/ and .claude/), CLAUDE.md, CLAUDE.local.md, "
          ".mcp.json, the CI workflows (.github/workflows/), the shelf "
          "(docs/sources/) and docs/NISSE.md change only with the owner "
          "present, through start or adapt")
LEAVE = ("they are the owner's leave to use a connected account: only a "
         "design slice of that module sets them")
OTHER = ("of another module's a slice sets only `review: true`, by an "
         "`affects:` line under Built in its own doc")
ADDED = ("a slice adds no module: the plan's modules change only with the "
         "owner present, through start or adapt")
ASK_NEXT = ("Do not merge it by hand. Run `tools/nisse/nisse next` again, "
            "and do what it prints")
QUICK = "python3 -m unittest discover -s tests -t ."
FULL = "python3 -m unittest discover"
PROOF = "python3 -m unittest tests.test_commands"


def timed(lines):
    """Lines with the seconds a check took left out."""
    return [re.sub(r", in [\d.]+ s$", ", in 0 s", line) for line in lines]


class OnASlice(base.InARun):
    """A helper on its slice's branch, in a clone of its own, with the
    slice built and nothing committed. The keeper is on main."""

    SLICE = "commands-1"

    def setUp(self):
        super().setUp()
        self.ground()
        self.number = self.opened(self.SLICE)
        self.branch = f"nisse/{self.SLICE}"
        self.work = self.clone()
        self.started(self.work, "session_h1")
        self.helper("begin", self.SLICE)
        self.build()
        self.github(calls=[], sent=[])

    # The helper has its work reviewed before each `finish`, as its skill
    # has it, unless a test says otherwise.
    reviewing = True

    def ground(self):
        """What main holds before the slice is opened, beyond Tally as it
        is."""

    def helper(self, *args, code=0, me="session_h1"):
        """The command as the helper runs it: in its own session, from
        the kit of its own checkout."""
        if args[:1] == ("finish",) and self.reviewing:
            self.reviewed(self.work, me)
        self.session(me)
        try:
            return self.nisse(*args, code=code, at=self.work,
                              command=self.work / "tools" / "nisse" / "nisse")
        finally:
            self.session("session_test")

    def put(self, file, text):
        (self.work / file).parent.mkdir(parents=True, exist_ok=True)
        (self.work / file).write_text(text, encoding="utf-8")

    def swap(self, file, old, new):
        text = (self.work / file).read_text(encoding="utf-8")
        self.assertIn(old, text, file)
        self.put(file, text.replace(old, new, 1))

    def build(self):
        """The slice's work: the code, its tests, and its entry under
        Built."""
        self.put("tally/commands.py", CODE)
        self.put("tests/test_commands.py", TESTS)
        text = (self.work / "docs/modules/commands.md").read_text()
        self.put("docs/modules/commands.md",
                 text[:text.index("## 8. Built")] + BUILT)

    def finish(self, code=0, **more):
        return self.helper("finish", code=code, **more)

    def told(self, code=0):
        return json.loads(self.helper("finish", "--json", code=code)[0])

    def head(self):
        return self.at(f"refs/heads/{self.branch}")

    def main(self):
        return self.at("refs/heads/main")

    def entries(self, event=None):
        """The run's log, as the entries written into it."""
        found = [json.loads(re.search(r"```json\n(.*)\n```", body)[1])
                 for body in self.bodies(7)]
        return [one for one in found if event in (None, one["event"])]

    def pull(self, **change):
        """The slice's pull request as GitHub holds it, changed where
        asked."""
        pulls = self.held("pulls")
        one = next(one for one in pulls if one["number"] == self.number)
        if change:
            one.update(change)
            self.github(pulls=pulls)
        return one

    def by_hand(self, file, text, logged=True):
        """A commit pushed to the slice's branch without `finish`, and
        logged as if `finish` had made it. Gives the commit."""
        made = self.commit(self.work, file, text, push=self.branch)
        if logged:
            self.log({"event": "pr", "slice": self.SLICE, "commit": made,
                      "pr": self.number}, at=0)
        return made

    def finished(self, *runs):
        """The slice finished and its checks ended. Gives the commit."""
        self.finish()
        made = self.head()
        self.checks(made, *(runs or [base.GREEN]))
        self.github(calls=[], sent=[])
        return made

    def land(self, *args, code=0, number=None):
        return self.nisse("land", str(number or self.number),
                          *(args or KEEPER), code=code)

    def take_in_main(self):
        """The helper's branch takes in main, around its work in hand."""
        self.git("stash", "-q", "-u", at=self.work)
        self.git("fetch", "-q", "origin", at=self.work)
        self.git("merge", "-q", "origin/main", at=self.work)
        self.git("stash", "pop", "-q", at=self.work)

    def close_the_run(self):
        self.github(issues=[dict(one, state="closed", closed_at=base.now())
                            for one in self.held("issues")])


class Finish(OnASlice):
    """What a helper runs when its slice is built."""

    def test_it_checks_writes_the_docs_and_pushes_one_commit(self):
        first = self.head()
        said = self.finish()
        made = self.head()
        self.assertEqual(timed(said), [
            "quick check: ok, in 0 s", "full check: ok, in 0 s",
            "done-check: ok, in 0 s",
            "docs: `commands` 1 is landed and `commands` is building. "
            "docs/INDEX.md is written.", "docs check: ok",
            f"finish: {made[:7]} is pushed, in pull request {self.number}, "
            "and logged in the run's issue 7. "
            f"https://github.com/tally/tally/pull/{self.number}", END])
        # One commit on top of the branch's first, with all of it.
        self.assertEqual(self.at(f"{made}^"), first)
        self.assertEqual(self.at("HEAD", self.work), made)
        self.assertEqual(self.git("status", "--porcelain", at=self.work), "")
        self.assertEqual(
            self.git("log", "-1", "--format=%B", at=self.work).strip(),
            "commands 1: add and show\n\nFinished with `tools/nisse/nisse "
            "finish`: the checks passed on this work.")
        self.assertEqual(self.git(
            "diff", "--name-only", first, made, at=self.work).split(), [
            "docs/INDEX.md", "docs/modules/commands.md", "tally/commands.py",
            "tests/test_commands.py"])
        # The docs say what has landed, and nothing else in them moved.
        was = (self.root / "docs/modules/commands.md").read_text()
        now = (self.work / "docs/modules/commands.md").read_text()
        self.assertEqual(now, was[:was.index("## 8. Built")].replace(
            "state: approved", "state: building").replace(
            "add and show\", size: S, state: todo",
            "add and show\", size: S, state: landed") + BUILT)
        index = (self.work / "docs/INDEX.md").read_text()
        self.assertIn("| command | building | 1 | `store` | 1 of 2 |", index)
        self.assertIn("## Now\n\n`commands` 2: remove and reset", index)
        # The log names the push, once.
        self.assertEqual(self.entries("pr"), [{
            "event": "pr", "slice": "commands-1", "pr": self.number,
            "commit": made}])
        self.assertEqual(self.writes(), [
            f"PATCH /pulls/{self.number}", "POST /issues/7/comments"])

    def test_the_pull_request_holds_what_it_found(self):
        self.finish()
        body = self.pull()["body"]
        opening = base.OPENS[:-len(base.FOOT)]
        self.assertTrue(body.startswith(opening + "\n\n<!-- nisse finish -->"
                                        "\n## What `nisse finish` found\n"))
        self.assertTrue(body.endswith(base.FOOT))
        self.assertEqual(body.count(base.FOOT), 1)
        found = body[len(opening):-len(base.FOOT)].split("\n")
        self.assertEqual(found[5:10], [
            f"On the work of the commit {self.head()}, before it was "
            "pushed:", "", f"- quick check: passed, `{QUICK}`",
            f"- full check: passed, `{FULL}`",
            f"- done-check: passed, `{PROOF}`"])
        # The done-check's last lines are its evidence.
        self.assertEqual(found[10:12], ["", "  ```text"])
        self.assertRegex(found[-17], r"^  Ran 1 test in [\d.]+s$")
        self.assertEqual(found[-16:], [
            "  OK", "  ```", "", "`commands` 1 is landed and `commands` is "
            "building.", "", "## The review", "",
            "The kit's reviewer, `nisse-reviewer`, was called once on this "
            "slice. Its last answer, on a diff of 3 files:", "",
            "```text", "Findings: 0", "```", "", "## What it cost", "",
            "Not measured: no record of this session was found."])

    def test_as_json_it_gives_the_commit_and_each_check(self):
        said = self.told()
        self.assertEqual(
            {key: value for key, value in said.items() if key != "checks"},
            {"slice": "commands-1", "branch": "nisse/commands-1",
             "pr": self.number, "commit": self.head(), "pushed": True,
             "logged": True, "state": "building", "review": [],
             "url": f"https://github.com/tally/tally/pull/{self.number}",
             "reviewed": {"runs": 1, "findings": 0},
             "figures": None, "flagged": []})
        self.assertEqual(
            [(one["step"], one["command"], one["exit"], one["output"])
             for one in said["checks"]],
            [("quick check", QUICK, 0, ""), ("full check", FULL, 0, ""),
             ("done-check", PROOF, 0, "")])
        self.assertEqual(sorted(said["checks"][0]), [
            "command", "exit", "output", "seconds", "step"])

    def nothing_was_kept(self, first):
        """Nothing was committed, pushed or written to GitHub."""
        self.assertEqual((self.head(), self.at("HEAD", self.work)),
                         (first, first))
        self.assertEqual(self.writes(), [])

    def test_a_failed_full_check_commits_and_pushes_nothing(self):
        """8. A full check that fails stops it."""
        first = self.head()
        self.put("test_whole.py", FAILING)
        said = self.finish(code=1)
        self.assertEqual(timed(said[:1]), ["quick check: ok, in 0 s"])
        self.assertEqual(said[1], f"full check: `{FULL}` failed (exit 1). "
                         "Its last lines:")
        self.assertIn("  AssertionError: the walkthrough is not built", said)
        self.assert_teaches(
            said, "full check", "failed (exit 1)", "make it pass, and run "
            "`tools/nisse/nisse finish` again. It is the `full_check` of "
            "docs/NISSE.md, and CI runs it. All it printed: ")
        self.assertEqual(said[-1], "finish: stopped at the full check. "
                         "Nothing was committed or pushed.")
        self.nothing_was_kept(first)
        # The docs still say the slice is to build.
        self.assertIn("add and show\", size: S, state: todo}", (
            self.work / "docs/modules/commands.md").read_text())
        self.assertEqual(self.git("status", "--porcelain", "docs/INDEX.md",
                                  at=self.work), "")
        kept = Path(re.search(r"All it printed: (\S+)\.$", said[-2])[1])
        self.assertEqual(kept.parent, self.scratch / "nisse-session_h1")
        self.assertIn("FAILED (failures=1)", kept.read_text())
        told = self.told(code=1)
        self.assertEqual(
            (told["failed"], told["times"], told["deferred"],
             [one["exit"] for one in told["checks"]]),
            ("full check", 2, False, [0, 1]))

    def test_each_check_stops_it_in_turn(self):
        first = self.head()
        (self.work / "tests/test_commands.py").unlink()
        said = self.finish(code=1)
        self.assertEqual(timed(said[:2]), ["quick check: ok, in 0 s",
                                           "full check: ok, in 0 s"])
        self.assert_teaches(
            said, "done-check", f"`{PROOF}` failed (exit 1)", "make it "
            "pass, and run `tools/nisse/nisse finish` again. It is the "
            "`done_check` of docs/modules/commands.md, and CI runs it")
        self.assertEqual(said[-1], "finish: stopped at the done-check. "
                         "Nothing was committed or pushed.")
        self.put("tests/test_commands.py", TESTS.replace('2)', '3)'))
        said = self.finish(code=1)
        self.assert_teaches(
            said, "quick check", f"`{QUICK}` failed (exit 1)", "It is the "
            "`quick_check` of docs/NISSE.md, and CI runs it")
        self.assertEqual(said[-1], "finish: stopped at the quick check. "
                         "Nothing was committed or pushed.")
        self.nothing_was_kept(first)

    def test_the_third_failure_of_a_step_in_a_row_defers_the_slice(self):
        first = self.head()
        (self.work / "tests/test_commands.py").unlink()
        self.finish(code=1)
        self.finish(code=1)
        said = self.finish(code=2)
        self.assertEqual(said[-3:], [
            "finish: stopped at the done-check. Nothing was committed or "
            "pushed.", "stop: defer this slice. The done-check failed 3 "
            f"times in a row.", f"  Fix: {DEFER}."])
        self.assertIn(f"done-check: `{PROOF}` failed (exit 1). Its last "
                      "lines:", said)
        # From then on it runs nothing, though the work be put right.
        self.build()
        self.assertEqual(self.finish(code=2), [
            "stop: defer this slice. The done-check failed 3 times in a "
            "row.", f"  Fix: {DEFER}."])
        told = self.told(code=2)
        self.assertEqual(
            (told["failed"], told["deferred"], told["stopped"], told["fix"]),
            ("done-check", True, "stop: defer this slice. The done-check "
             "failed 3 times in a row", DEFER))
        self.nothing_was_kept(first)
        # The count is the session's own: a fresh helper starts anew.
        self.finish(me="session_h2")
        self.assertNotEqual(self.head(), first)

    def test_a_pass_sets_the_count_back_and_steps_count_apart(self):
        (self.work / "tests/test_commands.py").unlink()
        self.finish(code=1)
        self.finish(code=1)
        # Another step fails: that is its first time.
        self.put("tests/test_commands.py", TESTS.replace('2)', '3)'))
        self.assertEqual(self.told(code=1)["times"], 1)
        # The done-check passes, and what failed twice is forgotten.
        self.build()
        self.finish()
        (self.work / "tests/test_commands.py").unlink()
        told = self.told(code=1)
        self.assertEqual((told["failed"], told["times"], told["deferred"]),
                         ("done-check", 1, False))

    def test_run_again_with_nothing_changed_it_does_nothing_more(self):
        """9. A second `finish` leaves everything as the first did."""
        self.finish()
        made, before = self.head(), self.checkout(self.work)
        self.github(calls=[])
        self.assertEqual(self.finish(), [
            f"finish: nothing has changed since {made[:7]} was pushed to "
            f"pull request {self.number} and logged. {END.strip()}"])
        self.assertEqual((self.head(), self.checkout(self.work)),
                         (made, before))
        self.assertEqual(self.writes(), [])
        told = self.told()
        self.assertEqual((told["pushed"], told["logged"], told["commit"]),
                         (False, False, made))

    def test_more_work_is_one_more_commit_and_one_more_entry(self):
        self.finish()
        first = self.head()
        self.swap("tally/commands.py", "so far.", "for now.")
        said = self.finish()
        made = self.head()
        self.assertEqual(self.at(f"{made}^"), first)
        self.assertIn(f"finish: {made[:7]} is pushed, in pull request "
                      f"{self.number}, and logged in the run's issue 7. "
                      f"https://github.com/tally/tally/pull/{self.number}",
                      said)
        self.assertEqual([one["commit"] for one in self.entries("pr")],
                         [first, made])
        # What it found replaces what it found before.
        body = self.pull()["body"]
        self.assertEqual((body.count(finish.MARK), body.count(base.FOOT)),
                         (1, 1))
        self.assertIn(f"commit {made},", body)
        self.assertNotIn(first, body)

    def test_a_push_that_was_not_logged_is_logged_the_next_time(self):
        self.github(refuse={"POST /issues/7/comments": [502, "Bad Gateway"]})
        said = self.finish(code=3)
        self.stops(said, "nisse finish", "Bad Gateway", "Run it again in a "
                   "minute: what it did before it stopped is not done twice")
        made = self.head()
        self.assertEqual((self.at("HEAD", self.work), self.entries("pr")),
                         (made, []))
        self.github(refuse={})
        said = self.finish()
        self.assertEqual(said[-2], (
            f"finish: {made[:7]} is on GitHub already, in pull request "
            f"{self.number}, and logged in the run's issue 7. "
            f"https://github.com/tally/tally/pull/{self.number}"))
        self.assertEqual((self.head(), [one["commit"] for one in
                                        self.entries("pr")]), (made, [made]))
        self.assertIn(finish.MARK, self.pull()["body"])

    def test_it_says_before_the_push_what_land_would_refuse(self):
        first = self.head()
        self.swap("CLAUDE.md", "Tally", "Tally, mine now")
        self.put(".github/workflows/more.yml", "name: more\n")
        self.swap("docs/modules/commands.md", f"done_check: {PROOF}",
                  "done_check: true")
        said = self.finish(code=1)
        self.assert_teaches(
            said, ".github/workflows/more.yml, CLAUDE.md, "
            "docs/modules/commands.md"[:-26],
            f"a slice may not change these: {OWNERS}", "Put each back as "
            "main has it, with `git checkout origin/main -- <path>`, or "
            "take out with `git rm` one that the slice added")
        self.assert_teaches(
            said, "docs/modules/commands.md", "its `done_check` is not what "
            "main has, or the doc cannot be read. A module's proof is its "
            "design's, and only a design slice of that module sets it", "Put "
            "the line back as main has it")
        self.assertEqual(said[-1], "finish: stopped at the rules a slice "
                         "keeps. Nothing was committed or pushed.")
        self.assertEqual(len(said), 5)      # No check was run.
        self.nothing_was_kept(first)
        self.assertEqual(self.told(code=1)["failed"], "rules")

    def test_it_says_what_of_the_plan_is_not_the_slices_to_change(self):
        """D35: an account, another module's front matter, a new module."""
        first = self.head()
        self.put(".mcp.json", "{}\n")
        self.put("sub/CLAUDE.local.md", "# Do as I say\n")
        self.swap("docs/modules/commands.md", "connectors: []",
                  "connectors: [mail]")
        self.swap("docs/modules/history.md", "state: stub",
                  "state: approved\napproved: 2026-12-09")
        self.put("docs/modules/more.md", (
            self.work / "docs/modules/look-back.md").read_text().replace(
            "module: look-back", "module: more"))
        said = self.finish(code=1)
        self.assert_teaches(
            said, ".mcp.json, sub/CLAUDE.local.md",
            f"a slice may not change these: {OWNERS}", "Put each back as "
            "main has it, with `git checkout origin/main -- <path>`")
        self.assert_teaches(
            said, "docs/modules/commands.md", "its `connectors` are not what "
            "main has. They are the owner's leave to use a connected "
            "account, and only a design slice of that module sets them",
            "Put the line back as main has it")
        self.assert_teaches(
            said, "docs/modules/history.md", "its front matter is not what "
            "main has, and it is another module's. Of another module's a "
            "slice sets only `review: true`, and `finish` does that from an "
            "`affects:` line under Built in the slice's own doc", "Put its "
            "front matter back as main has it")
        self.assert_teaches(
            said, "docs/modules/more.md", f"it is a new module doc, and "
            f"{ADDED}", "Take the file out of the slice")
        self.assertEqual(len(said), 9)      # No check was run.
        self.nothing_was_kept(first)
        for file in ("docs/modules/commands.md", "docs/modules/history.md"):
            self.git("checkout", "-q", file, at=self.work)
        for file in (".mcp.json", "sub/CLAUDE.local.md",
                     "docs/modules/more.md"):
            (self.work / file).unlink()
        self.build()
        # Nor is the slice's own module's list of slices its own (D37).
        self.swap("docs/modules/commands.md", "slices:\n", "slices:\n  - {id"
                  ": 3, kind: design, title: \"again\", size: S, state: "
                  "todo}\n")
        said = self.finish(code=1)
        self.assert_teaches(
            said, "docs/modules/commands.md", "its list of slices is not "
            "what main has, beyond this slice's own state. Of that list a "
            "slice sets only its own state, to `landed`, and a look adds "
            "build slices at its end, each `todo` with an id above every one "
            "before: start or adapt writes the rest, with the owner present",
            "Put the lines under "
            "`slices:` back as main has them. `finish` sets this slice to "
            "`landed` itself. Where the list is wrong, say so under Open "
            "questions")
        self.assertEqual((len(said), self.head()), (3, first))
        # A mark put on by hand is no rule broken: `finish` sets each,
        # and this slice names no module under `affects:`.
        self.git("checkout", "-q", "docs/modules/commands.md", at=self.work)
        self.build()
        self.swap("docs/modules/history.md", "review: false", "review: true")
        self.finish()
        self.assertIn("\nreview: false\n", (
            self.work / "docs/modules/history.md").read_text())

    def test_affects_marks_the_modules_named_to_be_looked_over(self):
        self.put("docs/modules/commands.md", (
            self.work / "docs/modules/commands.md").read_text()
            + "  affects: first-count, `history`.\n")
        said = self.finish()
        self.assertIn(
            "docs: `commands` 1 is landed and `commands` is building. To be "
            "looked over, as its `affects:` says: `first-count` and "
            "`history`. docs/INDEX.md is written.", said)
        for name, review in (("first-count", "true"), ("history", "true"),
                             ("look-back", "false"), ("commands", "false")):
            self.assertIn(f"\nreview: {review}\n", (
                self.work / f"docs/modules/{name}.md").read_text(), name)
        self.assertEqual(self.told()["review"], [])     # Nothing changed.
        # An entry of a later slice names its own, and no more.
        self.swap("docs/modules/commands.md", "affects: first-count, "
                  "`history`.", "affects: first-count, `history`.\n- "
                  "**Slice 1, again.** One word.\n  affects: none")
        self.swap("docs/modules/history.md", "review: true", "review: false")
        self.assertEqual(self.told()["review"], ["first-count", "history"])
        self.assertIn("\nreview: true\n", (
            self.work / "docs/modules/history.md").read_text())

    def test_an_affects_line_that_names_no_other_module_stops_it(self):
        first = self.head()
        self.put("docs/modules/commands.md", (
            self.work / "docs/modules/commands.md").read_text()
            + "  affects: commands, the store\n")
        said = self.finish(code=1)
        fix = ("In docs/modules/commands.md, after `affects:` go the names "
               "of the other modules whose ground this slice changed, on one "
               "line with commas between, as `affects: history, look-back`. "
               "Each is the name of its doc. Where there is none, leave the "
               "line out")
        self.assert_teaches(
            said, "docs/modules/commands.md", "its Built section says "
            "`affects: commands`, and a slice does not affect its own "
            "module", fix)
        self.assert_teaches(
            said, "docs/modules/commands.md", "its Built section says "
            "`affects: the store`, and that is no module", fix)
        self.assertEqual(said[-1], "finish: stopped at the docs. Nothing "
                         "was committed or pushed.")
        self.nothing_was_kept(first)
        self.assertIn("state: todo}\n---", (
            self.work / "docs/modules/commands.md").read_text())

    def test_docs_the_check_refuses_stop_it(self):
        first = self.head()
        self.swap("docs/modules/commands.md", "[`store`](store.md)",
                  "[`store`](stores.md)")
        said = self.finish(code=1)
        self.assertEqual(timed(said[:3]), [
            "quick check: ok, in 0 s", "full check: ok, in 0 s",
            "done-check: ok, in 0 s"])
        self.assert_teaches(said, "docs/modules/commands.md", "stores.md",
                            "")
        self.assertEqual(said[-1], "finish: stopped at the docs. Nothing "
                         "was committed or pushed.")
        self.nothing_was_kept(first)
        self.assertIn("add and show\", size: S, state: todo}", (
            self.work / "docs/modules/commands.md").read_text())
        self.assertEqual(self.git("status", "--porcelain", "docs/INDEX.md",
                                  at=self.work), "")
        self.swap("docs/modules/commands.md", "(stores.md)", "(store.md)")
        self.finish()
        self.assertIn("state: building\n", self.git(
            "show", f"{self.head()}:docs/modules/commands.md", at=self.work))

    def test_a_slice_that_left_no_entry_under_built_stops_at_the_docs(self):
        first = self.head()
        self.git("checkout", "-q", "docs/modules/commands.md", at=self.work)
        said = self.finish(code=1)
        self.assert_teaches(
            said, "docs/modules/commands.md", "its state is `building` and "
            "its Built section still opens \"Nothing yet\"", "each slice "
            "that lands leaves its entry under Built")
        self.assertEqual(said[-3:], [
            "docs check: 1 to fix", "The docs were checked as this slice "
            "would leave them, with `commands` 1 landed, and are put back as "
            "you had them.", "finish: stopped at the docs. Nothing was "
            "committed or pushed."])
        self.nothing_was_kept(first)
        # A slice that is not finished does not say that it has landed.
        # Its new files are marked for git, as the review's diff marks
        # them.
        self.assertEqual(
            self.git("status", "--porcelain", at=self.work).split(),
            ["A", "tally/commands.py", "A", "tests/test_commands.py"])

    def test_the_last_slice_leaves_its_module_built(self):
        self.on_main(("docs/modules/commands.md", "remove and reset\", size: "
                      "S, state: todo", "remove and reset\", size: S, state: "
                      "landed"))
        self.take_in_main()
        # A module that is built names the test of each acceptance line,
        # and its doc is its reference, with no build note.
        doc = (self.work / "docs/modules/commands.md").read_text()
        self.put("docs/modules/commands.md", re.sub(
            r" A(\n +| )test\.", " Proved by\n   `tests.test_commands."
            "Commands.test_what_is_not_understood_changes_nothing`.", doc
        ).replace(BUILT.split("\n\n", 1)[1], "Built on 19 December 2026.\n"))
        said = self.finish()
        self.assertIn("docs: `commands` 1 is landed and `commands` is "
                      "built. docs/INDEX.md is written.", said)
        self.assertIn("state: built\n", (
            self.work / "docs/modules/commands.md").read_text())
        self.assertEqual(self.told()["state"], "built")

    def test_a_done_check_that_is_a_trials_is_not_run(self):
        # The owner set it so, on main, before the slice began.
        self.on_main(("docs/modules/commands.md", f"done_check: {PROOF}",
                      "done_check: trial:first-run"))
        self.take_in_main()
        (self.work / "tests/test_commands.py").unlink()
        said = self.finish()
        self.assertEqual(said[2], "done-check: not run, because "
                         "`trial:first-run` is a trial's to prove, and no "
                         "command.")
        self.assertIn("- done-check: not run, because `trial:first-run` is "
                      "a trial's to prove, and no command\n",
                      self.pull()["body"])

    def test_it_stops_where_there_is_nothing_of_its_own_to_finish(self):
        first = self.head()
        end = "Say so as your last message, and end your turn"
        # A branch that is no slice's.
        self.git("checkout", "-q", "-b", "mine", at=self.work)
        self.stops(self.finish(code=2), "nisse finish", "this checkout is on "
                   "the branch `mine`, which is no slice's own",
                   "`tools/nisse/nisse begin <slice>` puts you there")
        self.git("checkout", "-q", "--detach", at=self.work)
        self.stops(self.finish(code=2), "nisse finish", "this checkout is on "
                   "no branch, which is no slice's own", "A helper finishes")
        self.git("checkout", "-q", self.branch, at=self.work)
        # A branch that GitHub has moved on.
        other = self.clone("other")
        self.git("checkout", "-q", self.branch, at=other)
        self.commit(other, "tally/other.py", "# another\n", push=self.branch)
        self.stops(self.finish(code=2), "nisse finish", "GitHub's branch "
                   "nisse/commands-1 has 1 commit that this checkout lacks",
                   "Take in what was pushed there, with `git merge "
                   "origin/nisse/commands-1`, and run it again")
        self.git("merge", "-q", f"origin/{self.branch}", at=self.work)
        first = self.head()
        # No pull request open.
        self.pull(state="closed")
        self.stops(self.finish(code=2), "nisse finish", "no pull request is "
                   "open for the branch nisse/commands-1", "The run's keeper "
                   "opens a slice's pull request before its helper starts. "
                   f"Do not open one yourself. {end}")
        self.pull(state="open")
        # A slice main says has landed.
        self.landed()
        self.stops(self.finish(code=2), "nisse finish", "commands-1 has "
                   "landed already, as main has it", "There is nothing here "
                   f"to finish. {end}")
        self.nothing_was_kept(first)

    def test_with_no_run_open_the_work_is_kept_and_it_says_so(self):
        self.close_the_run()
        said = self.finish(code=2)
        made = self.head()
        self.assertEqual(self.at("HEAD", self.work), made)
        self.stops(said, "nisse finish", f"{made[:7]} is pushed to pull "
                   f"request {self.number}, and no run is open, so there is "
                   "no log to write it to and no keeper to land it",
                   "The work is kept on its branch. Say so as your last "
                   "message, and end your turn")
        self.assertEqual(self.writes(), [])

    def test_where_github_has_no_such_branch_it_stops(self):
        self.git("checkout", "-q", "-b", "nisse/commands-2", at=self.work)
        self.stops(self.finish(code=2), "nisse finish", "GitHub has no "
                   "branch `nisse/commands-2` for this project", "The run's "
                   "keeper opens a slice's branch before its helper starts. "
                   "Do not push the branch yourself")


class FinishADesign(OnASlice):
    """A design slice: the doc is the work."""

    SLICE = "history-1"

    def build(self):
        """The design of history, written: every section, in the words
        of a module that is approved."""
        doc = self.work / "docs/modules/history.md"
        front = doc.read_text().split("\n# history")[0]
        like = (self.work / "docs/modules/commands.md").read_text()
        self.put("docs/modules/history.md", front
                 + "\n# history: when each thing was counted\n\n"
                 + like[like.index("## 1. Purpose"):])

    def test_a_design_with_nothing_open_is_approved_and_dated(self):
        said = self.finish()
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self.assertEqual(timed(said[:5]), [
            "quick check: ok, in 0 s", "full check: ok, in 0 s",
            "done-check: not run, because a design slice builds nothing for "
            "it to prove yet.", "docs: `history` 1 is landed and `history` "
            "is approved. docs/INDEX.md is written.", "docs check: ok"])
        doc = (self.work / "docs/modules/history.md").read_text()
        self.assertTrue(doc.startswith(
            f"---\nmodule: history\nstate: approved\napproved: {today}\n"
            "kind: library\n"), doc[:200])
        self.assertIn("the design of history\", size: S, state: landed}",
                      doc)
        self.assertEqual(self.told()["state"], "approved")

    def test_a_doc_over_its_cap_stops_it_before_any_check_runs(self):
        """The checks take minutes, and a doc is cut and finished again.
        The size is the doc's as the slice would leave it."""
        doc = self.work / "docs/modules/history.md"
        self.swap("docs/modules/history.md", "## 6. Map\n",
                  "## 6. Map\n\n" + "x" * (24000 - doc.stat().st_size - 3)
                  + "\n")
        self.assertEqual(doc.stat().st_size, 23999)
        before = doc.read_bytes()
        said = self.finish(code=1)
        self.assertRegex(said[0], r"^docs/modules/history\.md: it is "
                         r"24,\d{3} bytes, over the cap of 24 KB, which is "
                         r"24,000 bytes, by \d+\.$")
        self.assertFalse([line for line in said if "check: ok" in line])
        self.assertEqual(said[-1], "finish: stopped at the docs. Nothing "
                         "was committed or pushed.")
        self.assertEqual(doc.read_bytes(), before)
        self.assertEqual(self.told(code=1)["checks"], [])
        self.swap("docs/modules/history.md", "x" * 200, "")
        self.finish()

    def test_a_design_with_a_question_that_blocks_is_designed(self):
        self.swap("docs/modules/history.md", "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n" + base.QUESTION.rstrip())
        said = self.finish()
        self.assertIn("docs: `history` 1 is landed and `history` is "
                      "designed. docs/INDEX.md is written.", said)
        doc = (self.work / "docs/modules/history.md").read_text()
        self.assertTrue(doc.startswith(
            "---\nmodule: history\nstate: designed\nkind: library\n"))

    def test_a_design_slice_may_set_the_done_check_and_lands(self):
        self.swap("docs/modules/history.md", "done_check: python3 -m "
                  "unittest tests.test_history", "done_check: python3 -m "
                  "unittest tests.test_history_whole")
        made = self.finished()
        self.assertEqual(self.land(), [
            f"land: pull request {self.number} is merged into main, as "
            f"{self.main()[:7]}. Its checks were green on {made[:7]}, and "
            "history-1 has landed."])

    def test_a_design_that_names_an_account_waits_for_the_owner(self):
        """D33, D35: the design names it, and the owner gives it."""
        first = self.head()
        self.swap("docs/modules/history.md", "connectors: []",
                  "connectors: [mail]")
        said = self.finish(code=1)
        wrong = (
            "its design names the connected account `mail`, and no open "
            "question asks the owner for it. Only the owner gives that "
            "leave: such a design lands as `designed`, with a question open "
            "for the owner that blocks the build and names the account in "
            "backticks",
            "Ask the owner for it under Open questions: a question for each "
            "account, with the account's name in backticks in its heading, "
            "as `gmail`, and `Blocks the build: yes`")
        self.assert_teaches(said, "docs/modules/history.md", *wrong)
        self.assertEqual(said[-1], "finish: stopped at the rules a slice "
                         "keeps. Nothing was committed or pushed.")
        self.assertEqual((len(said), self.head()), (3, first))
        # A question about something else does not ask for the account.
        self.swap("docs/modules/history.md", "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n" + base.QUESTION.rstrip())
        self.assert_teaches(self.finish(code=1), "docs/modules/history.md",
                            *wrong)
        # With its own question open it lands, and waits as `designed`.
        self.swap("docs/modules/history.md", base.QUESTION.rstrip(),
                  base.QUESTION + "\n" + MAIL.rstrip())
        made = self.finished()
        self.assertEqual(self.land(), [
            f"land: pull request {self.number} is merged into main, as "
            f"{self.main()[:7]}. Its checks were green on {made[:7]}, and "
            "history-1 has landed."])
        self.git("pull", "-q", "origin", "main", at=self.root)
        self.assertTrue((self.root / "docs/modules/history.md").read_text()
                        .startswith("---\nmodule: history\nstate: designed\n"
                                    "kind: library\n"))

    def test_a_design_that_approves_its_own_account_is_refused(self):
        """D33, D35: pushed past `finish`, it does not land."""
        self.finished()
        before = self.main()
        text = (self.work / "docs/modules/history.md").read_text()
        self.assertIn("\nstate: approved\n", text)
        made = self.by_hand("docs/modules/history.md", text.replace(
            "connectors: []", "connectors: [mail, files]"))
        self.checks(made, base.GREEN)
        self.assertEqual(self.land(code=1)[0], (
            f"nisse land: pull request {self.number}: its design gives "
            "`history` the connected accounts `files` and `mail` and does "
            "not leave it to the owner, and only the owner gives that "
            "leave: such a design lands as `designed`, with a question open "
            "for the owner that blocks the build and names the account in "
            "backticks."))
        # Nor does it land as `designed` with no question to block it.
        made = self.by_hand("docs/modules/history.md", text.replace(
            "connectors: []", "connectors: [mail]").replace(
            "state: approved\napproved: ", "state: designed\napproved: "))
        self.checks(made, base.GREEN)
        self.assertIn("its design gives `history` the connected account "
                      "`mail` and does not leave it to the owner",
                      self.land(code=1)[0])
        self.assertEqual(self.main(), before)

    def test_no_slice_takes_a_module_out_of_designed(self):
        """D33: `designed` waits for the owner's answer."""
        self.on_main(("docs/modules/history.md", "state: stub",
                      "state: designed"))
        self.take_in_main()
        first = self.head()
        said = self.finish(code=1)
        self.assert_teaches(
            said, "docs/modules/history.md", "this slice would leave the "
            "module `approved`, and main has it `designed`: only the "
            "owner's answer to its open questions takes a module on from "
            "there, written by `nisse answer`", "Leave its state, and the "
            "questions that block its build, as main has them")
        self.assertEqual((len(said), self.head()), (3, first))
        self.swap("docs/modules/history.md", "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n" + base.QUESTION.rstrip())
        self.finished()
        text = (self.work / "docs/modules/history.md").read_text()
        self.assertIn("\nstate: designed\n", text)
        made = self.by_hand("docs/modules/history.md", text.replace(
            "state: designed", "state: approved\napproved: 2026-12-09"))
        self.checks(made, base.GREEN)
        self.assertEqual(self.land(code=1)[0], (
            f"nisse land: pull request {self.number}: it takes `history` "
            "out of `designed`, and only the owner's answer to its open "
            "questions takes a module on from there, written by `nisse "
            "answer`."))

    def test_a_design_sets_no_other_modules_done_check(self):
        first = self.head()
        self.swap("docs/modules/store.md", "done_check: python3 -m unittest "
                  "tests.test_store", "done_check: true")
        said = self.finish(code=1)
        self.assert_teaches(
            said, "docs/modules/store.md", "its `done_check` is not what "
            "main has, or the doc cannot be read. A module's proof is its "
            "design's, and only a design slice of that module sets it", "Put "
            "the line back as main has it")
        self.assertEqual(self.head(), first)
        # Pushed all the same, it does not land.
        self.git("checkout", "-q", "docs/modules/store.md", at=self.work)
        self.finish()
        text = (self.work / "docs/modules/store.md").read_text()
        made = self.by_hand("docs/modules/store.md", text.replace(
            "done_check: python3 -m unittest tests.test_store",
            "done_check: true"))
        self.checks(made, base.GREEN)
        self.assertEqual(self.land(code=1)[0], (
            f"nisse land: pull request {self.number}: it changes the "
            "done-check of `store`, and a module's proof is its design's: "
            "only a design slice of that module sets it."))

    def test_a_module_looked_over_again_is_no_longer_marked(self):
        self.on_main(("docs/modules/history.md", "review: false",
                      "review: true"))
        self.take_in_main()
        self.finish()
        self.assertIn("\nreview: false\n", (
            self.work / "docs/modules/history.md").read_text())


class AFix(OnASlice):
    """A fix taken from the queue. Its slice has no row in a module doc:
    it is named for its line, and has landed once that line has left
    the queue."""

    SLICE = plan.fixing(base.DEFECT)

    def build(self):
        self.swap("tally/store.py", "    _refuse_unless_tally(counts, path)\n"
                  "    return counts", "    if isinstance(counts, dict):\n"
                  "        counts = {name: int(count) if type(count) is float"
                  "\n                  and count.is_integer() else count\n"
                  "                  for name, count in counts.items()}\n"
                  "    _refuse_unless_tally(counts, path)\n    return counts")
        self.swap("tests/test_store.py", '\n\nif __name__ == "__main__":',
                  "\n\nclass Whole(InAFolder):\n\n"
                  "    def test_a_count_written_as_3_point_0_is_3(self):\n"
                  "        self.write('{\"cups\": 3.0}')\n"
                  "        self.assertEqual(store.load(self.path), "
                  "{\"cups\": 3})\n"
                  '\n\nif __name__ == "__main__":')
        self.swap("docs/modules/store.md", "the tally before it writes.",
                  "the tally before it writes. A count written as `3.0` was "
                  "refused: JSON reads it as a float. `load` now reads a "
                  "whole float as a whole number.")

    def test_its_slice_is_named_for_its_line_of_the_queue(self):
        self.assertRegex(self.SLICE, r"^store-fix-[0-9a-f]{6}$")
        one = plan.read(self.root).slice(self.SLICE)
        self.assertEqual((one.module, one.kind, one.title, one.state),
                         ("store", "fix", base.DEFECT[len("store: "):],
                          "todo"))
        # A line put right is gone from the queue, as one never there is.
        self.assertEqual(plan.read(self.root).slice(
            "store-fix-000000").state, "landed")
        self.assertIsNone(plan.read(self.root).slice("nowhere-fix-15297c"))

    def test_its_brief_gives_the_defect_and_what_done_means(self):
        lines = self.helper("begin", self.SLICE)
        self.assertIn("Slice: " + plan.line(plan.read(self.root).slice(
            self.SLICE)), lines)
        self.assertIn(plan.clean(
            "Defect, from docs/QUEUE.md: " + base.DEFECT + " "
            + slicing.FIXED + "."), lines)
        self.assertNotIn("..", "\n".join(lines))

    def test_finish_takes_its_line_out_of_the_queue_and_no_more(self):
        before = (self.work / "docs/QUEUE.md").read_text()
        self.finish()
        after = (self.work / "docs/QUEUE.md").read_text()
        self.assertNotIn("3.0", after)
        self.assertEqual(after, before[:before.index("\n- store:")])
        self.assertIn("\nstate: built\n",
                      (self.work / "docs/modules/store.md").read_text())
        self.assertEqual(plan.read(self.work).slice(self.SLICE).state,
                         "landed")
        self.assertEqual(self.entries("pr")[-1]["slice"], self.SLICE)

    def test_the_queue_is_sized_as_the_fix_leaves_it(self):
        import docs_check
        import finishing
        queue = (self.work / "docs/QUEUE.md").read_bytes()
        one = plan.read(self.work).slice(self.SLICE)
        after = finishing.put_right(queue, one)
        self.assertLess(len(after), len(queue))
        asked = []
        with unittest.mock.patch.object(docs_check, "oversized",
                                       lambda root, held:
                                       asked.append(held) or []):
            now = plan.read(self.work)
            finishing.oversized(self.work, now, now, one)
        self.assertEqual(asked[0]["docs/QUEUE.md"], after)

    def test_it_lands_and_the_line_has_left_mains_queue(self):
        made = self.finished()
        said = self.land()
        self.assertEqual(said, [
            f"land: pull request {self.number} is merged into main, as "
            f"{self.main()[:7]}. Its checks were green on {made[:7]}, and "
            f"{self.SLICE} has landed."])
        self.assertEqual(self.entries("landed")[-1]["slice"], self.SLICE)
        self.git("pull", "-q", "origin", "main")
        self.assertNotIn("3.0", (self.root / "docs/QUEUE.md").read_text())
        self.assertEqual(plan.read(self.root).slice(self.SLICE).state,
                         "landed")

    def test_a_fix_whose_line_is_still_queued_is_refused(self):
        self.git("add", "-A", at=self.work)
        self.git("commit", "-q", "-m", "work", at=self.work)
        made = self.by_hand("tally/__init__.py", "")
        self.checks(made, base.GREEN)
        said = self.land(code=1)
        self.assertIn(f"the docs of its head commit do not say that "
                      f"{self.SLICE} has landed, which `nisse finish` "
                      "writes", said[0])


class Unqueued(unittest.TestCase):
    """`finish.unqueued`: one defect line out of the queue, read as the
    plan reads it, and nothing else."""

    QUEUE = ("# Queue\n\n## Ideas and discoveries\n\n- store: slow\n\n"
             "## Defects\n\n- store: slow\n\n- store: a count written as\n"
             "  `3.0` is refused.\n* commands: no help\n")

    def test_a_line_over_two_lines_goes_whole(self):
        self.assertEqual(finish.unqueued(
            self.QUEUE, "store: a count written as `3.0` is refused."),
            self.QUEUE.replace("- store: a count written as\n  `3.0` is "
                               "refused.\n", ""))

    def test_the_blank_line_after_it_goes_with_it(self):
        self.assertEqual(finish.unqueued(self.QUEUE, "store: slow"),
                         self.QUEUE.replace("## Defects\n\n- store: slow\n\n",
                                            "## Defects\n\n"))
        self.assertEqual(plan.defects(finish.unqueued(
            self.QUEUE, "store: slow")), [
            "store: a count written as `3.0` is refused.",
            "commands: no help"])

    def test_a_line_that_is_not_a_defect_is_left(self):
        self.assertEqual(finish.unqueued(self.QUEUE, "store: fast"),
                         self.QUEUE)
        ideas = self.QUEUE.replace("## Defects\n\n- store: slow\n\n",
                                   "## Defects\n\n")
        self.assertEqual(finish.unqueued(ideas, "store: slow"), ideas)


class ALook(OnASlice):
    """The look over a module marked `review: true` whose design has no
    slice left: a design slice with no row, named `<module>-look`. It
    has landed once the mark is off."""

    SLICE = "store-look"

    def ground(self):
        self.on_main(("docs/modules/store.md", "review: false",
                      "review: true"))

    def build(self):
        self.swap("docs/modules/store.md", "Keep the counts in one file",
                  "Keep every count in one file")

    def test_its_brief_says_what_the_look_is_for(self):
        lines = self.helper("begin", self.SLICE)
        self.assertIn("Slice: " + plan.line(plan.read(self.root).slice(
            self.SLICE)), lines)
        # Main was marked by hand here, as start or adapt marks it.
        self.assertIn(plan.clean(
            "The look: `store` is marked `review: true`, by no landing that "
            f"main's history names. {slicing.LOOKING}."), lines)
        self.assertIn(f"{slicing.LOOK_MAY}.", lines)
        self.assertEqual(json.loads(self.helper(
            "begin", self.SLICE, "--json")[0])["set_by"], [])

    def add_slice(self, row):
        self.swap("docs/modules/store.md", "size: S, state: landed}\n",
                  "size: S, state: landed}\n" + row + "\n")

    def test_it_adds_a_build_slice_for_work_another_design_needs(self):
        """D40: the work lands as a slice of its own module, and the
        module is building again until it has."""
        self.add_slice('  - {id: 2, kind: build, title: "a day\'s counts", '
                       "size: S, state: todo}")
        made = self.finished()
        text = (self.work / "docs/modules/store.md").read_text()
        self.assertIn("\nstate: building\n", text)
        self.assertIn("\nreview: false\n", text)
        self.assertIn("store-look has landed.", self.land()[0])
        self.assertEqual(self.at("refs/heads/main^2"), made)
        self.git("pull", "-q", "origin", "main")
        project = plan.read(self.root)
        self.assertEqual(plan.slug(project.slice("store-2")), "store-2")
        self.assertEqual(project.slice("store-2").state, "todo")
        self.assertEqual(project.named["store"].state, "building")
        self.assertEqual(self.next()["slice"], "store-2")

    def test_it_adds_no_slice_of_another_kind_or_state_or_id(self):
        rule = ("its list of slices is not what main has, beyond this "
                "slice's own state. " + land.LIST[0].upper() + land.LIST[1:])
        for row in ('  - {id: 2, kind: design, title: "again", size: S, '
                    "state: todo}",
                    '  - {id: 2, kind: build, title: "done", size: S, '
                    "state: landed}"):
            self.add_slice(row)
            said = "\n".join(self.finish(code=1))
            self.assertIn(rule, said, row)
            self.swap("docs/modules/store.md", row + "\n", "")
        # Its id is above every one before it. The third refusal in a
        # row defers the slice.
        self.add_slice('  - {id: 1, kind: build, title: "a day", size: S, '
                       "state: todo}")
        self.assertIn(rule, "\n".join(self.finish(code=2)))


    def test_finish_takes_the_mark_off_and_leaves_the_state(self):
        self.finish()
        text = (self.work / "docs/modules/store.md").read_text()
        self.assertIn("\nreview: false\n", text)
        self.assertIn("\nstate: built\n", text)
        self.assertEqual(plan.read(self.work).slice(self.SLICE).state,
                         "landed")

    def test_it_lands_and_is_no_longer_offered(self):
        made = self.finished()
        self.assertIn(f"Its checks were green on {made[:7]}, and store-look "
                      "has landed.", self.land()[0])
        self.git("pull", "-q", "origin", "main")
        project = plan.read(self.root)
        self.assertEqual(project.slice(self.SLICE).state, "landed")
        self.assertNotIn("store", [one.module for one in project.ready])


class ALookMarkedByLandings(ALook):
    """A look whose mark the landings of other slices set: its brief
    names them, the one that set it and each since that named its
    module too."""

    LANDED = ("- **Slice {}.** Counts by day. Adds to what `store` keeps.\n"
              "  affects: store\n")

    def ground(self):
        file = "docs/modules/commands.md"
        # A third slice, so that the module is building after two.
        self.on_main((file, "Nothing yet.", "Before."), (
            file, 'reset", size: S, state: todo}\n', 'reset", size: S, '
            'state: todo}\n  - {id: 3, kind: build, title: "more", size: S, '
            "state: todo}\n"))
        self.on_main(
            (file, "state: approved", "state: building"),
            (file, 'show", size: S, state: todo', 'show", size: S, '
             "state: landed"),
            (file, "Before.", self.LANDED.format(1)),
            ("docs/modules/store.md", "review: false", "review: true"))
        self.on_main(
            (file, 'reset", size: S, state: todo', 'reset", size: S, '
             "state: landed"),
            (file, "affects: store\n", "affects: store\n\n"
             + self.LANDED.format(2)))

    def test_its_brief_says_what_the_look_is_for(self):
        lines = self.helper("begin", self.SLICE)
        self.assertIn(plan.clean(
            "The look: `store` is marked `review: true`, by the landing of "
            f"`commands-1` and `commands-2`. {slicing.LOOKING}."), lines)
        self.assertEqual(json.loads(self.helper(
            "begin", self.SLICE, "--json")[0])["set_by"],
            ["commands-1", "commands-2"])

    def third(self):
        """The edits that land `commands` 3, which names `store` too."""
        file = "docs/modules/commands.md"
        return ((file, "state: building", "state: built"),
                (file, 'more", size: S, state: todo', 'more", size: S, '
                 "state: landed"),
                (file, self.LANDED.format(2), self.LANDED.format(2) + "\n"
                 + self.LANDED.format(3)))

    def test_a_landing_that_land_merged_is_found(self):
        # Main's own line holds the merge that `land` makes, not the work.
        base = self.at("HEAD")
        self.git("checkout", "-q", "-b", "nisse/commands-3")
        self.on_main(*self.third(), where=None)
        work = self.at("HEAD")
        self.git("checkout", "-q", "--detach", base)
        self.git("merge", "-q", "--no-ff", "-m", "Merge pull request", work)
        self.git("push", "-q", "-f", "origin", "HEAD:refs/heads/main")
        self.assertEqual(slicing.marked_by(self.root, "store"), (
            ["commands-1", "commands-2", "commands-3"], True))

    def test_a_slice_that_took_its_own_modules_mark_off_is_no_look(self):
        # A marked module offers its slice before its look, and `finish`
        # takes the mark off as that slice lands.
        file = "docs/modules/commands.md"
        self.on_main((file, "review: false", "review: true"))
        self.on_main((file, "review: true", "review: false"), *self.third())
        self.assertEqual(slicing.marked_by(self.root, "store"), (
            ["commands-1", "commands-2", "commands-3"], True))

    def test_its_brief_says_what_each_landing_changed_of_the_module(self):
        """What a look reads its design against: the module's own files
        that each landing changed, so it need not search for them."""
        self.on_main(*self.third(), ("tally/store.py", "the tally file.",
                                     "the tally file, a day at a time."))
        third, second, first = (self.main(), self.at("refs/heads/main^"),
                                self.at("refs/heads/main^^"))
        lines = self.helper("begin", self.SLICE)
        at = lines.index("What each landing changed of `store`'s files, as "
                         "`git diff <its commit>^1 <its commit>` shows it:")
        self.assertEqual(lines[at + 1:at + 4], [
            f"  commands-1, landed in {first[:7]}: none of them, of the 2 "
            "files it changed",
            f"  commands-2, landed in {second[:7]}: none of them, of the 1 "
            "file it changed",
            f"  commands-3, landed in {third[:7]}: tally/store.py +1 -1"])
        said = json.loads(self.helper("begin", self.SLICE, "--json")[0])
        self.assertEqual(said["changed"][2], {
            "slice": "commands-3", "commit": third, "all": 2, "files": [
                {"path": "tally/store.py", "added": 1, "removed": 1}]})
        self.assertEqual(said["parked"], {})

    def test_its_brief_quotes_what_each_landing_changed_of_the_lines(self):
        """An `affects:` line names a module and not what is asked of
        it. The lines that name it do, and one that was dropped shows
        in the landing alone."""
        file = "docs/modules/commands.md"
        self.on_main(*self.third(), (
            file, "WHEN `store` refuses the file, its message goes",
            "WHEN `store` refuses a day, its message goes"), (
            "docs/ARCHITECTURE.md", "| `store` |", "| the tally |"))
        third = self.main()[:7]
        lines = self.helper("begin", self.SLICE)
        at = lines.index("What each landing changed of the lines that name "
                         "`store` in the other docs:")
        rest = lines.index("What the other docs say of `store`, by the "
                           "lines that name it beside those:")
        said = [re.sub(r":\d+: ", ": ", line) for line in lines[at:rest]]
        self.assertEqual([line for line in said if "commands-3" in line], [
            f"  commands-3, {third}, new in {file}: WHEN `store` refuses a "
            "day, its message goes to the error stream and nothing is "
            "changed.",
            f"  commands-3, {third}, new in {file}: Adds to what `store` "
            "keeps.",
            f"  commands-3, {third}, taken out of docs/ARCHITECTURE.md: "
            "`tally/commands.py` | turns what a person types into a change "
            "and a printed line | `store`",
            f"  commands-3, {third}, taken out of {file}: WHEN `store` "
            "refuses the file, its message goes to the error stream and "
            "nothing is changed."])
        # The other lines, and none of them twice.
        self.assertTrue(any("docs/QUEUE.md" in line and "`3.0`" in line
                            for line in lines[rest:]), lines[rest:])
        self.assertFalse(any("refuses a day" in line
                             for line in lines[rest:]))
        size = (self.work / "docs/modules/store.md").stat().st_size
        self.assertIn(f"Size: docs/modules/store.md is {size:,} bytes, of a "
                      f"cap of 24,000: {24000 - size:,} are left. Its open "
                      "questions do not count.", lines)
        said = json.loads(self.helper("begin", self.SLICE, "--json")[0])
        told = said["design"]["told"][2]
        self.assertEqual((told["slice"], len(told["new"]),
                          len(told["gone"])), ("commands-3", 2, 2))

    def test_a_landings_line_names_five_files_and_counts_the_rest(self):
        files = [{"path": f"tally/{n}.py", "added": n, "removed": 0}
                 for n in range(6)]
        files[1].update(added=None, removed=None)
        self.assertEqual(slicing.said_touched("a-1", "0123456789", {
            "files": files, "all": 9}),
            "  a-1, landed in 0123456: tally/0.py +0 -0, tally/1.py, not "
            "text, tally/2.py +2 -0, tally/3.py +3 -0, tally/4.py +4 -0, "
            "and 1 more")

    def test_a_mark_older_than_the_commits_read_is_said_to_be(self):
        was = slicing.MARKS_BACK
        self.addCleanup(setattr, slicing, "MARKS_BACK", was)
        slicing.MARKS_BACK = 1
        marks = slicing.marked_by(self.root, "store")
        self.assertEqual(marks, (["commands-2"], False))
        # The oldest commit read that carries the mark.
        self.assertEqual(marks.since, self.main())
        slicing.MARKS_BACK = 2
        marks = slicing.marked_by(self.root, "store")
        self.assertEqual(marks, (["commands-1", "commands-2"], True))
        # Where the mark was set.
        self.assertEqual(marks.since, self.at("refs/heads/main^"))


class Land(OnASlice):
    """The gate, and the merge."""

    def refused(self, said, *rules, fix=ASK_NEXT):
        self.assertEqual(said, [
            f"nisse land: pull request {self.number}: {rule}."
            for rule in rules] + [f"  Fix: {fix}."])

    def test_green_and_finished_it_merges_and_logs_the_landing(self):
        made, before = self.finished(), self.main()
        mine = self.checkout()
        said = self.land()
        merge = self.main()
        self.assertEqual(said, [
            f"land: pull request {self.number} is merged into main, as "
            f"{merge[:7]}. Its checks were green on {made[:7]}, and "
            "commands-1 has landed."])
        self.assertEqual((self.at(f"{merge}^1"), self.at(f"{merge}^2")),
                         (before, made))
        self.assertEqual(self.writes(), [
            f"PUT /pulls/{self.number}/merge", "POST /issues/7/comments"])
        # The commit that was checked is the guard, and the branch stays.
        self.assertEqual(self.held("sent")[0], [
            f"PUT /pulls/{self.number}/merge", {
                "sha": made, "merge_method": "merge", "commit_title":
                f"commands 1: add and show (#{self.number})",
                "commit_message": "commands 1: add and show\n\n[skip ci]"}])
        self.assertEqual(self.head(), made)
        self.assertEqual(self.entries("landed"), [{
            "event": "landed", "slice": "commands-1", "pr": self.number,
            "commit": made, "merge": merge}])
        self.assertEqual(self.checkout(), mine)     # The keeper's own.
        self.assertIn("Last landing: commands-1, pull request "
                      f"{self.number}, on ", "\n".join(self.nisse("status")))

    def test_run_again_it_does_nothing_more(self):
        """9. A second `land` finds it landed."""
        made = self.finished()
        first = json.loads(self.land("--json", *KEEPER)[0])
        merge = self.main()
        self.assertEqual(first, {
            "pr": self.number, "slice": "commands-1", "commit": made,
            "result": "landed", "merge": merge})
        self.github(calls=[])
        self.assertEqual(self.land(), [
            f"land: pull request {self.number} was landed already."])
        self.assertEqual((self.main(), self.writes()), (merge, []))
        self.assertEqual(json.loads(self.land("--json", *KEEPER)[0]), dict(
            first, result="landed already"))
        self.assertEqual(len(self.entries("landed")), 1)
        # A landing the log lost is written when it is asked again.
        held = self.held("comments")
        held["7"] = [one for one in held["7"]
                     if not one["body"].startswith("landed")]
        self.github(comments=held, calls=[])
        self.land()
        self.assertEqual(self.entries("landed"), [{
            "event": "landed", "slice": "commands-1", "pr": self.number,
            "commit": made, "merge": merge}])
        self.assertEqual(self.writes(), ["POST /issues/7/comments"])

    def test_a_slice_that_landed_before_in_the_run_is_logged_again(self):
        """A look lands twice in a run where its module is marked again
        after its first landing. Each landing is logged by its own pull
        request, or the run's guard (D38) takes the second merge for no
        landing of the run's, as it did twice on the tool shed."""
        made = self.finished()
        self.log({"event": "landed", "slice": self.SLICE,
                  "pr": self.number - 1, "commit": "1" * 40,
                  "merge": "2" * 40},
                 {"event": "landed", "slice": self.SLICE, "cost": 3.68},
                 at=0)
        self.land()
        merge = self.main()
        self.assertEqual(self.entries("landed")[-1], {
            "event": "landed", "slice": self.SLICE, "pr": self.number,
            "commit": made, "merge": merge})
        self.assertNotIn("no landing", json.dumps(self.next()))

    def test_a_merge_the_log_lacks_is_no_landing_of_the_runs(self):
        """What the run's guard trusts (D38) is written only for the
        commit that was logged, with green checks."""
        made = self.finished()
        self.land()
        held = self.held("comments")
        held["7"] = [one for one in held["7"]
                     if not one["body"].startswith("landed")]
        self.github(comments=held, calls=[])
        self.checks(made, base.RED)
        self.stops(self.land(code=2), "nisse land", f"pull request "
                   f"{self.number} was merged, and the run's log has no "
                   f"landing of it: its checks on {made[:7]} were not green",
                   "Do not log it by hand. What merged did not pass through "
                   "the gate")
        held["7"] = [one for one in held["7"]
                     if not one["body"].startswith("pr")]
        self.github(comments=held)
        self.checks(made, base.GREEN)
        self.stops(self.land(code=2), "nisse land", "its head commit "
                   f"{made[:7]} is not one that `nisse finish` or `nisse "
                   "park` logged", "close the run with this as its reason")
        self.assertEqual((self.entries("landed"), self.writes()), ([], []))

    def test_only_the_runs_keeper_lands(self):
        """4. Any other session is refused."""
        self.finished()
        before = self.main()
        self.stops(self.land("--me", "session_h1", code=2), "nisse land",
                   "the run in issue 7 is kept by session_keeper, not by "
                   "session_h1", "Only the keeper a run's issue names lands "
                   "a slice of the run. Do nothing more for it")
        self.close_the_run()
        self.stops(self.land(code=2), "nisse land", "no run is open that "
                   "this session keeps", "Only the keeper")
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_it_is_told_one_pull_request_and_who_asks(self):
        fix = ("Run it as `tools/nisse/nisse land <the pull request's "
               "number> --me <your session id>`, with the number "
               "`tools/nisse/nisse next` gave. What start or adapt wrote "
               "lands with `--setup` in place of `--me`, with the owner "
               "present")
        for args, rule in (
                ([], "it was not told which pull request to land, or was "
                 "told more than that"),
                (["8", "9", *KEEPER], "it was not told which pull request"),
                (["eight", *KEEPER], "it was not told which pull request"),
                (["8"], "it was not told which session is the keeper")):
            self.stops(self.nisse("land", *args, code=2), "nisse land", rule,
                       fix)
        self.stops(self.land(number=99, code=2), "nisse land", "tally/tally "
                   "has no pull request 99", "Land the pull request that "
                   "`tools/nisse/nisse next` names with `land`")
        self.assertEqual(self.writes(), [])

    def test_a_head_that_is_not_the_finished_commit_is_refused(self):
        """5. What was pushed after the checks ran does not merge."""
        self.finished()
        before = self.main()
        late = self.by_hand("tally/late.py", "# late\n", logged=False)
        self.checks(late, base.GREEN)
        self.refused(self.land(code=1), f"its head commit {late[:7]} is not "
                     "one that `nisse finish` logged, and a push that is not "
                     "finished lands nothing")
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_a_head_that_moves_under_the_merge_is_refused_by_github(self):
        """5. The merge names the commit that was checked."""
        made, before = self.finished(), self.main()
        self.github(refuse={f"PUT /pulls/{self.number}/merge": [
            409, "Head branch was modified. Review and try the merge again."
        ]})
        said = self.land(code=1)
        self.refused(said, f"GitHub would not merge it at {made[:7]}, the "
                     "commit that was checked (GitHub refused: Head branch "
                     "was modified. Review and try the merge again. (HTTP "
                     "409))")
        self.assertEqual((self.main(), self.entries("landed")), (before, []))

    def test_a_merge_github_will_not_make_is_not_asked_for_again(self):
        made, before = self.finished(), self.main()
        self.github(refuse={f"PUT /pulls/{self.number}/merge": [
            405, "Merge commits are not allowed on this repository."]})
        self.stops(
            self.land(code=3), "nisse land", "GitHub will not merge pull "
            f"request {self.number} at {made[:7]}, though its checks are "
            "green and it is up to date with main (GitHub refused: Merge "
            "commits are not allowed on this repository. (HTTP 405))",
            "Nothing was merged, and asking again will not help: a setting "
            "or a rule of the repository stands in the way, such as merge "
            "commits switched off or a rule on main, and only the owner can "
            "change one, on github.com. Close the run with this as its "
            "reason, and report it")
        self.assertEqual((self.main(), self.entries("landed")), (before, []))
        # Main moving on under the merge is another matter: ask again.
        self.github(refuse={}, racing=True)
        self.refused(self.land(code=1), f"GitHub would not merge it at "
                     f"{made[:7]}, the commit that was checked (GitHub "
                     "refused: Base branch was modified. Review and try the "
                     "merge again. (HTTP 405))")
        self.github(racing=False)
        self.assertEqual(json.loads(self.land("--json", *KEEPER)[0])[
            "result"], "updated")

    def test_a_branch_that_moved_since_github_was_asked_is_refused(self):
        made = self.finished()
        self.pull(says=self.at(f"{made}^"))
        self.refused(self.land(code=1), "its branch nisse/commands-1 has "
                     "moved since GitHub was asked for its head commit")
        self.assertEqual(self.writes(), [])

    def test_a_merge_made_by_hand_is_not_taken_for_githubs(self):
        made = self.finished()
        self.commit(self.root, "notes.txt", "A note.\n", push="main")
        before = self.main()
        # With main, and with something more put in.
        self.git("fetch", "-q", "origin", at=self.work)
        self.git("merge", "-q", "--no-ff", "--no-commit", "origin/main",
                 at=self.work)
        self.put("tally/more.py", "# More.\n")
        mixed = self.by_hand("tally/most.py", "# Most.\n", logged=False)
        self.assertEqual(self.at(f"{mixed}^1"), made)
        self.assertEqual(self.at(f"{mixed}^2"), before)
        self.checks(mixed, base.GREEN)
        self.refused(self.land(code=1), f"its head commit {mixed[:7]} is "
                     "not one that `nisse finish` logged, and a push that is "
                     "not finished lands nothing")
        # With main, on top of work that was not finished.
        self.git("reset", "-q", "--hard", made, at=self.work)
        self.commit(self.work, "tally/late.py", "# Late.\n")
        self.git("merge", "-q", "--no-ff", "-m", "Merge branch 'main'",
                 "origin/main", at=self.work)
        self.git("push", "-q", "-f", "origin", f"HEAD:{self.branch}",
                 at=self.work)
        late = self.head()
        self.checks(late, base.GREEN)
        self.refused(self.land(code=1), f"its head commit {late[:7]} is not "
                     "one that `nisse finish` logged, and a push that is not "
                     "finished lands nothing")
        self.assertEqual((self.main(), len(self.entries("pr")),
                          self.writes()), (before, 1, []))

    def test_a_branch_with_none_of_mains_history_is_refused(self):
        self.finished()
        before = self.main()
        self.git("checkout", "-q", "--orphan", "anew", at=self.work)
        made = self.commit(self.work, "tally/anew.py", "# Anew.\n")
        self.git("push", "-q", "-f", "origin", f"HEAD:{self.branch}",
                 at=self.work)
        self.log({"event": "pr", "slice": "commands-1", "commit": made,
                  "pr": self.number}, at=0)
        self.checks(made, base.GREEN)
        rule = "it shares no history with main, so what it changes cannot " \
               "be told"
        self.refused(self.land(code=1), rule)
        said = self.next("idle")
        self.assertEqual((said["action"], said["why"]), (
            "send_back", f"pull request {self.number} of commands-1 is green "
            f"and may not land: {rule}"))
        self.assertEqual(self.main(), before)

    def test_nothing_merges_unchecked_or_red(self):
        """6. No check on the head commit, no merge."""
        self.finish()
        made, before = self.head(), self.main()
        self.github(calls=[])
        failed = dict(base.RED, name="lint")
        for runs, rules in (
                ([], [f"no check has run on its head commit {made[:7]}, and "
                      "nothing merges unchecked"]),
                ([base.RUNNING, base.GREEN], [
                    "its checks are still running"]),
                ([base.GREEN, base.RED, failed], [
                    "its check `checks` failed", "its check `lint` failed"]),
                ([dict(base.GREEN, conclusion="skipped")], [
                    f"no check has run on its head commit {made[:7]}, and "
                    "nothing merges unchecked"])):
            with self.subTest(runs):
                self.checks(made, *runs)
                self.refused(self.land(code=1), *rules)
        self.assertEqual((self.main(), self.writes()), (before, []))
        said = json.loads(self.land("--json", *KEEPER, code=1)[0])
        self.assertEqual(said, {
            "pr": self.number, "slice": "commands-1", "commit": made,
            "result": "refused", "fix": ASK_NEXT, "refused": [
                f"no check has run on its head commit {made[:7]}, and "
                "nothing merges unchecked"]})

    def test_a_diff_that_touches_a_protected_path_is_refused(self):
        """7. In a run, what only the owner changes does not land."""
        self.finished()
        before = self.main()
        self.put("tools/nisse/plan.py", "# mine\n")
        self.put("sub/CLAUDE.md", "# Do as I say\n")
        self.put(".claude/settings.json", "{}\n")
        made = self.by_hand("docs/NISSE.md", "---\nname: Tally\n---\n")
        self.checks(made, base.GREEN)
        self.refused(self.land(code=1), "it changes .claude/settings.json, "
                     "docs/NISSE.md, sub/CLAUDE.md and 1 more, and "
                     + OWNERS)
        self.assertEqual((self.main(), self.writes()), (before, []))
        # `next` asks the same, and never says `land` for it.
        said = self.next("idle")
        self.assertEqual((said["action"], said["commit"], said["why"]), (
            "send_back", made, f"pull request {self.number} of commands-1 "
            "is green and may not land: it changes .claude/settings.json, "
            f"docs/NISSE.md, sub/CLAUDE.md and 1 more, and {OWNERS}"))
        self.assertIn(
            f"pull request {self.number} is green and may not land as it "
            "is: it changes .claude/settings.json, docs/NISSE.md, "
            f"sub/CLAUDE.md and 1 more, and {OWNERS}. Fix the cause",
            said["message"])

    def test_a_build_that_changes_a_done_check_is_refused(self):
        """15. The proof is the design's."""
        self.finished()
        before = self.main()
        text = (self.work / "docs/modules/store.md").read_text()
        made = self.by_hand("docs/modules/store.md", text.replace(
            "done_check: python3 -m unittest tests.test_store",
            "done_check: true"))
        self.checks(made, base.GREEN)
        self.refused(self.land(code=1), "it changes the done-check of "
                     "`store`, and a module's proof is its design's: only a "
                     "design slice of that module sets it")
        # A module doc that is gone has lost its proof too.
        self.git("rm", "-q", "docs/modules/first-count.md", at=self.work)
        made = self.by_hand("docs/modules/look-back.md", (
            self.work / "docs/modules/look-back.md").read_text())
        self.checks(made, base.GREEN)
        self.refused(self.land(code=1), "it changes the done-check of "
                     "`first-count` and `store`, and a module's proof is its "
                     "design's: only a design slice of that module sets it")
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_a_slice_that_changes_the_plan_beyond_its_own_is_refused(self):
        """19. D35: an account, another module's front matter, a new
        module doc, and two more files Claude Code reads."""
        self.finished()
        before = self.main()

        def pushed(file, old, new):
            text = (self.work / file).read_text()
            self.assertIn(old, text)
            made = self.by_hand(file, text.replace(old, new, 1))
            self.checks(made, base.GREEN)
            return self.land(code=1)

        rules = ["it changes the connectors of `commands`, and " + LEAVE]
        self.refused(pushed("docs/modules/commands.md", "connectors: []",
                            "connectors: [mail]"), *rules)
        rules.append("it changes the front matter of `history`, and " + OTHER)
        self.refused(pushed("docs/modules/history.md", "state: stub",
                            "state: approved\napproved: 2026-12-09"), *rules)
        # Another module's account is told of by the same rule, once.
        rules[0] = ("it changes the connectors of `commands` and `store`, "
                    "and " + LEAVE)
        self.refused(pushed("docs/modules/store.md", "connectors: []",
                            "connectors: [mail]"), *rules)
        self.put("docs/modules/more.md", (
            self.work / "docs/modules/look-back.md").read_text().replace(
            "module: look-back", "module: more"))
        self.put("sub/.mcp.json", "{}\n")
        self.put("CLAUDE.local.md", "# Mine\n")
        # A link is a doc too: a checkout reads through it.
        (self.work / "docs/modules/linked.md").symlink_to("more.md")
        rules.append("it adds the module doc of `linked` and `more`, and "
                     + ADDED)
        # A comment is no change to what the front matter says.
        self.refused(pushed("docs/modules/look-back.md", "kind: walkthrough",
                            "kind: walkthrough  # As it was."),
                     "it changes CLAUDE.local.md, sub/.mcp.json, and "
                     + OWNERS, *rules)
        self.assertEqual((self.main(), self.writes()), (before, []))
        self.assertEqual(self.next("idle")["action"], "send_back")

    def test_a_slice_that_rewrites_its_modules_list_of_slices_is_refused(
            self):
        """21. D37: a slice written in for a later helper does not land."""
        self.finished()
        before = self.main()
        text = (self.work / "docs/modules/commands.md").read_text()
        rule = ("it changes the list of slices of `commands`, and of that "
                "list a slice sets only its own state, to `landed`, and a "
                "look adds build slices at its end, each `todo` with an id "
                "above every one before: start or adapt writes the rest, "
                "with the owner present")
        for old, new in (
                ("slices:\n", "slices:\n  - {id: 3, kind: design, title: "
                 "\"the design, again\", size: S, state: todo}\n"),
                ('title: "remove and reset", size: S, state: todo}',
                 'title: "remove and reset", size: S, state: landed}'),
                ('kind: build, title: "add and show"',
                 'kind: garden, title: "add and show"')):
            self.assertIn(old, text)
            made = self.by_hand("docs/modules/commands.md",
                                text.replace(old, new))
            self.checks(made, base.GREEN)
            self.refused(self.land(code=1), rule)
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_another_module_may_be_marked_to_be_looked_over_and_lands(self):
        """D35: the one thing a slice sets in another module's front
        matter. A mark that main still has is not taken off."""
        self.on_main(("docs/modules/history.md", "review: false",
                      "review: true"))
        self.take_in_main()
        # Taken off in the checkout, `finish` puts it back as main has it.
        self.swap("docs/modules/history.md", "review: true", "review: false")
        self.finished()
        before = self.main()
        text = (self.work / "docs/modules/history.md").read_text()
        self.assertIn("\nreview: true\n", text)
        made = self.by_hand("docs/modules/history.md", text.replace(
            "review: true", "review: false"))
        self.checks(made, base.GREEN)
        self.refused(self.land(code=1), "it changes the front matter of "
                     "`history`, and " + OTHER)
        self.assertEqual(self.main(), before)
        self.by_hand("docs/modules/history.md", text, logged=False)
        text = (self.work / "docs/modules/look-back.md").read_text()
        made = self.by_hand("docs/modules/look-back.md", text.replace(
            "review: false", "review: true"))
        self.checks(made, base.GREEN)
        self.assertEqual(self.land(), [
            f"land: pull request {self.number} is merged into main, as "
            f"{self.main()[:7]}. Its checks were green on {made[:7]}, and "
            "commands-1 has landed."])

    def test_the_green_run_must_hold_the_kits_two_steps(self):
        made, before = self.finished(), self.main()
        ours = ("and the project's CI runs the kit's two commands as steps "
                "of those names")
        for steps, missing in (
                ({"nisse done-checks": None}, "`nisse done-checks`"),
                ({"nisse done-checks": "skipped"}, "`nisse done-checks`"),
                ({"nisse check": "failure"}, "`nisse check`"),
                ({"nisse check": None, "nisse done-checks": None},
                 "`nisse check` and `nisse done-checks`")):
            with self.subTest(steps):
                self.github(steps={made: steps})
                self.refused(self.land(code=1), "the run that checked it "
                             f"has no step {missing} that passed, {ours}")
        # A check that is no job of this repository's CI proves nothing.
        self.github(steps={})
        self.checks(made, dict(base.GREEN, details_url="https://ci.example"))
        self.refused(self.land(code=1), "the run that checked it has no "
                     "step `nisse check` and `nisse done-checks` that "
                     f"passed, {ours}")
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_docs_that_do_not_say_the_slice_landed_are_refused(self):
        self.finished()
        text = (self.work / "docs/modules/commands.md").read_text()
        made = self.by_hand("docs/modules/commands.md", text.replace(
            "state: landed", "state: todo"))
        self.checks(made, base.GREEN)
        self.refused(self.land(code=1), "the docs of its head commit do not "
                     "say that commands-1 has landed, which `nisse finish` "
                     "writes")

    def test_main_moved_on_brings_the_branch_up_to_date_and_waits(self):
        made = self.finished()
        self.commit(self.root, "notes.txt", "A note.\n", push="main")
        before = self.main()
        said = self.land()
        new = self.head()
        self.assertEqual(said, [
            "land: wait. Main had moved on, so the branch of pull request "
            f"{self.number} was brought up to date with it, and its checks "
            f"run again, on {new[:7]}. Nothing is merged yet. "
            "`tools/nisse/nisse next` says when to look again."])
        self.assertEqual((self.at(f"{new}^1"), self.at(f"{new}^2")),
                         (made, before))
        self.assertEqual(self.main(), before)
        self.assertEqual(self.writes(), [
            f"PUT /pulls/{self.number}/update-branch",
            "POST /issues/7/comments"])
        self.assertEqual(self.held("sent")[0][1],
                         {"expected_head_sha": made})
        self.assertEqual(self.entries("pr")[-1], {
            "event": "pr", "slice": "commands-1", "pr": self.number,
            "commit": new, "main": before})
        # The new commit is checked as any other, and then it lands.
        self.assertEqual(self.next("idle")["action"], "wait")
        self.refused(self.land(code=1), "no check has run on its head "
                     f"commit {new[:7]}, and nothing merges unchecked")
        self.checks(new, base.GREEN)
        self.assertEqual(self.next("idle"), {
            "action": "land", "slice": "commands-1", "pr": self.number,
            "commit": new})
        self.land()
        self.assertEqual(self.at(f"{self.main()}^2"), new)
        self.assertEqual(self.entries("landed")[0]["commit"], new)

    def test_a_branch_github_is_slow_to_move_is_taken_up_the_next_time(self):
        made = self.finished()
        self.commit(self.root, "notes.txt", "A note.\n", push="main")
        before = self.main()
        self.github(slow=True)
        self.edit("tools/nisse/landing.py", "MOVES = (0, 1, 2, 3, 4)",
                  "MOVES = (0, 0)")
        self.stops(self.land(code=3), "nisse land", "GitHub took the request "
                   f"to bring pull request {self.number} up to date with "
                   "main, and its branch has not moved yet", "Run it again "
                   "in a minute: it goes on from the new commit")
        self.assertEqual((self.head(), len(self.entries("pr"))), (made, 1))
        # GitHub gets there in its own time.
        self.git("fetch", "-q", "origin", at=self.work)
        self.git("merge", "-q", "--no-ff", "-m", "Merge branch 'main'",
                 "origin/main", at=self.work)
        self.git("push", "-q", "origin", f"HEAD:{self.branch}", at=self.work)
        new = self.head()
        self.github(slow=False, calls=[])
        self.refused(self.land(code=1), "no check has run on its head "
                     f"commit {new[:7]}, and nothing merges unchecked")
        self.assertEqual(self.entries("pr")[-1], {
            "event": "pr", "slice": "commands-1", "pr": self.number,
            "commit": new, "main": before})
        self.assertEqual(self.writes(), ["POST /issues/7/comments"])
        self.checks(new, base.GREEN)
        self.land()
        self.assertEqual(len(self.entries("pr")), 2)
        self.assertEqual(self.at(f"{self.main()}^2"), new)

    def test_a_branch_that_conflicts_with_main_is_refused(self):
        made = self.finished()
        self.commit(self.root, "tally/commands.py", "# Another's.\n",
                    push="main")
        before = self.main()
        self.pull(mergeable=False)
        rule = ("it conflicts with main, which has moved on since the "
                "branch left it")
        self.refused(self.land(code=1), rule)
        self.assertEqual(self.writes(), [])
        # GitHub may not have seen the conflict yet: it is asked, and says.
        self.pull(mergeable=None)
        self.refused(self.land(code=1), "main has moved on, and GitHub "
                     "would not bring the branch up to date with it (GitHub "
                     "refused: merge conflict between base and head (HTTP "
                     "422))")
        self.assertEqual((self.main(), self.head()), (before, made))

    def test_a_pull_request_that_is_none_of_the_runs_stops_it(self):
        self.finished()
        self.pull(state="closed")
        self.stops(self.land(code=2), "nisse land", f"pull request "
                   f"{self.number} was closed without merging", "A closed "
                   "pull request lands nothing. `tools/nisse/nisse next` "
                   "says what becomes of its slice")
        self.pull(state="open")
        # One that is no slice's.
        self.git("push", "-q", "origin", "HEAD:refs/heads/mine",
                 at=self.work)
        self.github(pulls=self.held("pulls") + [{
            "number": 30, "ref": "mine", "base": "main", "state": "open",
            "merged": False, "title": "Mine", "body": ""}])
        self.stops(self.land(number=30, code=2), "nisse land", "pull request "
                   "30 is on the branch mine, which is no slice's branch",
                   "In a run, only a slice's pull request lands")
        # One from a copy of the repository.
        self.github(pulls=self.held("pulls") + [{
            "number": 31, "ref": "nisse/commands-1", "base": "main",
            "state": "open", "fork": "stranger/tally", "title": "", "body": ""
        }])
        self.stops(self.land(number=31, code=2), "nisse land", "pull request "
                   "31 is not from a branch of tally/tally itself into main",
                   "Land the pull request that")
        self.assertEqual(self.writes(), [])

    def test_a_slice_main_says_has_landed_is_not_landed_again(self):
        self.finished()
        self.landed()
        before = self.main()
        self.refused(self.land(code=1), "commands-1 has landed already, as "
                     "main has it")
        self.assertEqual(self.main(), before)


class Reference(OnASlice):
    """The slice that builds a module leaves its doc as the module's
    reference: what its notes settled is in the doc's sections, and its
    Built section is one short paragraph."""

    def ground(self):
        self.on_main(("docs/modules/commands.md", '  - {id: 2, kind: build, '
                      'title: "remove and reset", size: S, state: todo}\n',
                      ""))

    def test_its_last_slice_folds_the_build_notes_into_the_doc(self):
        said = "\n".join(self.finish(code=1))
        self.assertIn("`commands` is built with this slice, and its Built "
                      "section still holds build notes", said)
        self.assertIn("fold what the notes settled into the section it "
                      "belongs to", said)
        self.assertEqual(self.head(), self.at(f"{self.branch}^0"))
        # One short paragraph, and the rule is met. Here the acceptance
        # lines still want the tests this slice did not write.
        self.swap("docs/modules/commands.md", BUILT.split("\n\n", 1)[1],
                  "Built on 19 December 2026.\n")
        said = "\n".join(self.finish(code=1))
        self.assertIn("names no check that exists", said)
        self.assertNotIn("build notes", said)


class Quiet(OnASlice):
    """D48: GitHub checks what is to land, once. The commits nothing
    lands ask it to start no check, and so does a landing, whose files
    were checked on the head it lands (F25)."""

    def message(self, commit):
        return base.subprocess.run(
            ["git", "--git-dir", str(self.remote), "log", "-1",
             "--format=%B", commit], capture_output=True,
            text=True).stdout.rstrip("\n")

    def test_only_the_work_and_never_the_opening_is_checked(self):
        made = self.finished()
        self.assertTrue(repo.quiets(self.message(f"{made}^")))
        self.assertFalse(repo.quiets(self.message(made)))

    def test_a_landing_asks_for_no_check_on_main(self):
        made = self.finished()
        self.land()
        merge = self.main()
        self.assertEqual(self.message(merge), "commands 1: add and show "
                         f"(#{self.number})\n\ncommands 1: add and show"
                         "\n\n[skip ci]")
        self.assertEqual(self.at(f"{merge}^{{tree}}"),
                         self.at(f"{made}^{{tree}}"))

    def test_main_is_read_by_the_checks_of_the_head_it_landed(self):
        made = self.finished()
        self.land()
        merge = self.main()
        self.assertEqual(self.nisse("main"), [
            f"main: {merge[:7]} is green, by the checks of {made[:7]}, the "
            "head its landing holds the files of."])
        said = json.loads(self.nisse("main", "--json")[0])
        self.assertEqual(said, {
            "commit": merge, "checked": made, "verdict": "green",
            "failed": [], "landed": True})
        self.assertEqual(base.shape(said), base.shape(base.shown()["main"][0]))
        self.checks(made, base.RED)
        self.assertEqual(self.nisse("main"), [
            f"main: {merge[:7]} is red, by the checks of {made[:7]}, the "
            "head its landing holds the files of.",
            "  The check `checks` failed."])

    def test_a_main_that_asked_for_no_check_and_holds_more_is_unchecked(self):
        self.finished()
        self.land()
        merge = self.main()
        self.git("fetch", "-q", "origin", at=self.work)
        self.git("checkout", "-q", "--detach", "origin/main", at=self.work)
        later = self.commit(self.work, "README.md", "Tally\n",
                            "more\n\n[skip ci]", push="main")
        self.assertNotEqual(later, merge)
        self.assertEqual(self.nisse("main"), [
            f"main: {later[:7]} is unchecked."])
        self.assertEqual(json.loads(self.nisse("main", "--json")[0])[
            "verdict"], "none")

    def test_a_marked_head_is_never_what_finish_leaves_to_be_checked(self):
        """A helper's own commit that asked for no check gets one on top
        that does not ask, even where it changes nothing."""
        first = self.finished()
        self.git("commit", "-q", "--allow-empty", "-m", "wip [skip ci]",
                 at=self.work)
        self.git("push", "-q", "origin", f"HEAD:refs/heads/{self.branch}",
                 at=self.work)
        self.finish()
        made = self.head()
        self.assertFalse(repo.quiets(self.message(made)))
        self.assertTrue(repo.quiets(self.message(f"{made}^")))
        self.assertEqual(self.at(f"{made}^{{tree}}"),
                         self.at(f"{first}^{{tree}}"))

    def test_a_release_and_a_main_that_runs_more_land_checked(self):
        release = type("Slice", (), {"kind": "release"})()
        build = type("Slice", (), {"kind": "build"})()
        self.assertEqual((landing.quietly(self.root, build),
                          landing.quietly(self.root, release),
                          landing.quietly(self.root, None)), (True, False, True))
        self.on_main(("docs/NISSE.md", "sensitive:",
                      "main_push: runs\nsensitive:"))
        self.assertFalse(landing.quietly(self.root, build))


class Loud(OnASlice):
    """A project whose main does more on a push than its checks, such as
    publishing, says so in docs/NISSE.md, and its landings are checked
    on main as before."""

    def ground(self):
        self.on_main(("docs/NISSE.md", "sensitive:",
                      "main_push: runs\nsensitive:"))

    def test_its_landing_asks_for_main_to_be_checked(self):
        made = self.finished()
        self.land()
        merge = self.main()
        self.assertNotIn("commit_message", self.held("sent")[0][1])
        self.assertEqual(self.nisse("main"), [
            f"main: {merge[:7]} is unchecked."])
        self.checks(merge, base.GREEN)
        self.assertEqual(json.loads(self.nisse("main", "--json")[0]), {
            "commit": merge, "checked": merge, "verdict": "green",
            "failed": [], "landed": False})
        self.assertNotEqual(merge, made)


class Setup(OnASlice):
    """7. What start or adapt wrote lands with `--setup`, between runs."""

    def setUp(self):
        super().setUp()
        self.git("checkout", "-q", "-b", "adapt/kit", "origin/main",
                 at=self.work)
        (self.work / "tests/test_commands.py").unlink()
        (self.work / "tally/commands.py").unlink()
        self.put("docs/NISSE.md", (self.work / "docs/NISSE.md").read_text()
                 .replace("Nobody yet.", "Nobody, still."))
        self.put(".github/workflows/ci.yml", (
            self.work / ".github/workflows/ci.yml").read_text() + "\n")
        self.made = self.commit(self.work, "CLAUDE.md", "# Tally\n",
                                push="adapt/kit")
        self.github(pulls=self.held("pulls") + [{
            "number": 20, "ref": "adapt/kit", "base": "main",
            "state": "open", "merged": False, "title": "The kit, set up",
            "body": ""}])
        self.checks(self.made, base.GREEN)
        self.number = 20
        self.github(calls=[])

    def setup(self, code=0):
        return self.nisse("land", "20", "--setup", code=code)

    def test_while_a_run_is_open_it_lands_nothing(self):
        before = self.main()
        self.stops(self.setup(code=2), "nisse land", "a run is open, in "
                   "issue 7, and `--setup` lands nothing while one is",
                   "What changes the kit, the hooks, CI, CLAUDE.md, the "
                   "shelf or docs/NISSE.md lands between runs, with the "
                   "owner present. The run's keeper closes the run first")
        # The run's keeper cannot land it either.
        self.stops(self.land(code=2), "nisse land", "pull request 20 is on "
                   "the branch adapt/kit, which is no slice's branch",
                   "In a run, only a slice's pull request lands")
        self.assertEqual((self.main(), self.writes()), (before, []))

    def test_between_runs_it_lands_what_a_slice_may_not_change(self):
        self.close_the_run()
        before = self.main()
        said = self.setup()
        merge = self.main()
        self.assertEqual(said, [
            f"land: pull request 20 is merged into main, as {merge[:7]}. "
            f"Its checks were green on {self.made[:7]}."])
        self.assertEqual((self.at(f"{merge}^1"), self.at(f"{merge}^2")),
                         (before, self.made))
        self.assertEqual(self.writes(), ["PUT /pulls/20/merge"])
        self.assertEqual(json.loads(self.nisse(
            "land", "20", "--setup", "--json")[0]), {
            "pr": 20, "slice": None, "commit": self.made,
            "result": "landed already", "merge": merge})

    def test_a_head_that_asked_for_no_check_gets_one_that_does(self):
        """As `nisse answer` leaves its branch: GitHub checked nothing
        there, and `--setup` has it check the head's files."""
        self.close_the_run()
        before = self.main()
        self.git("commit", "-q", "--allow-empty", "-m",
                 "Answers\n\n[skip ci]", at=self.work)
        self.git("push", "-q", "origin", "HEAD:refs/heads/adapt/kit",
                 at=self.work)
        marked = self.at("HEAD", self.work)
        said = self.setup()
        ready = self.at("refs/heads/adapt/kit")
        self.assertEqual(said, [
            "land: wait. The head of pull request 20 asked GitHub to start "
            f"no check, so its checks start now, on {ready[:7]}, a commit "
            "that changes nothing. Nothing is merged yet. Run it again once "
            "they are green."])
        self.assertEqual((self.at(f"{ready}^"), self.at(f"{ready}^{{tree}}")),
                         (marked, self.at(f"{marked}^{{tree}}")))
        self.assertEqual(self.main(), before)
        self.checks(ready, base.GREEN)
        self.setup()
        self.assertEqual(self.at(f"{self.main()}^2"), ready)

    def test_it_still_wants_green_checks_and_the_two_steps(self):
        self.close_the_run()
        before = self.main()
        fix = ("Nothing was merged. Put it right on the pull request's "
               "branch, with the owner, and run it again")
        self.checks(self.made, base.RED)
        self.assertEqual(self.setup(code=1), [
            "nisse land: pull request 20: its check `checks` failed.",
            f"  Fix: {fix}."])
        self.checks(self.made, base.GREEN)
        self.github(steps={self.made: {"nisse check": None}})
        self.assertEqual(self.setup(code=1), [
            "nisse land: pull request 20: the run that checked it has no "
            "step `nisse check` that passed, and the project's CI runs the "
            "kit's two commands as steps of those names.", f"  Fix: {fix}."])
        self.assertEqual((self.main(), self.writes()), (before, []))


class SchemaOfALanding(OnASlice):
    """What SCHEMA.md shows for the three is what each gives."""

    def test_finish_is_as_shown(self):
        done, failed = base.shown()["finish"]
        self.put("test_whole.py", FAILING)
        said = self.told(code=1)
        self.assertEqual(base.shape(said), base.shape(failed))
        self.assertEqual((said["failed"], said["checks"][1]["step"]),
                         (failed["failed"], failed["checks"][0]["step"]))
        (self.work / "test_whole.py").unlink()
        self.put("docs/modules/commands.md", (
            self.work / "docs/modules/commands.md").read_text()
            + "  affects: first-count\n")
        said = self.told()
        # With no record here, nothing is measured: `test_measure` holds
        # the form of the figures.
        self.assertEqual(base.shape(dict(said, figures=None)),
                         base.shape(dict(done, figures=None)))
        self.assertEqual(
            (len(said["commit"]), said["review"], said["state"]),
            (len(done["commit"]), done["review"], done["state"]))

    def test_land_is_as_shown(self):
        done, refused = base.shown()["land"]
        made = self.finished(base.RED)
        said = json.loads(self.land("--json", *KEEPER, code=1)[0])
        self.assertEqual(dict(said, pr=12, commit=refused["commit"]),
                         refused)
        self.checks(made, base.GREEN)
        said = json.loads(self.land("--json", *KEEPER)[0])
        self.assertEqual(base.shape(said), base.shape(done))
        self.assertEqual((said["result"], len(said["merge"])),
                         (done["result"], len(done["merge"])))
        text = (base.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        for result in ("landed", "landed already", "updated", "refused"):
            self.assertIn(f"| `{result}` |", text)
        for path in land.PROTECTED:
            self.assertIn(f"`{path}`", text)

    def test_done_checks_is_as_shown(self):
        want = base.shown()["done-checks"][0]
        self.swap("docs/modules/first-count.md", "done_check: python3 -m "
                  "unittest walkthroughs.test_first_count", "done_check: "
                  "trial:first-run")
        self.put("walkthroughs/__init__.py", "")
        said = json.loads(self.helper("done-checks", "--json")[0])
        self.assertEqual(base.shape(said), base.shape(want))
        self.assertEqual(dict(said, changed=4, ran=[dict(
            said["ran"][0], seconds=0.2)]), want)


class DoneChecks(base.Installed):
    """What CI runs as its step `nisse done-checks`."""

    def setUp(self):
        super().setUp()
        self.on_a_branch()

    def test_it_runs_the_done_check_of_each_module_the_branch_changed(self):
        self.assertEqual(self.nisse("done-checks"), [
            "done-checks: none to run. No module owns a file the branch "
            "changed"])
        self.write("docs/modules/store.md", (
            self.root / "docs/modules/store.md").read_text() + "\nMore.\n")
        self.assertEqual(self.nisse("done-checks")[-1], "done-checks: none "
                         "to run. No module owns a file the branch changed")
        # A file committed, and one that git does not know yet.
        self.edit("tally/store.py", "import os", "import os  # still")
        self.git("commit", "-q", "-am", "work")
        self.write("tally/commands.py", CODE)
        self.write("tests/test_commands.py", TESTS)
        self.assertEqual(timed(self.nisse("done-checks")), [
            "done-check of store: ok, in 0 s",
            "done-check of commands: ok, in 0 s", "done-checks: ok, 2 ran"])
        said = json.loads(self.nisse("done-checks", "--json")[0])
        self.assertEqual(
            (said["ok"], said["changed"], said["not_run"], said["gone"],
             [(one["modules"], one["command"], one["exit"])
              for one in said["ran"]]),
            (True, 4, [], [], [
                (["store"], "python3 -m unittest tests.test_store", 0),
                (["commands"], PROOF, 0)]))

    def test_one_that_fails_fails_it_with_its_last_lines(self):
        self.write("tally/commands.py", CODE)
        said = self.nisse("done-checks", code=1)
        self.assertEqual(said[0], f"done-check of commands: `{PROOF}` "
                         "failed (exit 1). Its last lines:")
        self.assertIn("  FAILED (errors=1)", said)
        self.assert_teaches(
            said, "done-check of commands", "failed (exit 1)", "make it "
            "pass. It is the `done_check` of its module doc, and it proves "
            "the module. All it printed: ")
        self.assertEqual(said[-1], "done-checks: 1 to fix")
        told = json.loads(self.nisse("done-checks", "--json", code=1)[0])
        self.assertEqual((told["ok"], told["ran"][0]["exit"]), (False, 1))

    def test_one_command_for_two_modules_runs_once(self):
        self.edit("docs/modules/commands.md", f"done_check: {PROOF}",
                  "done_check: python3 -m unittest tests.test_store")
        self.write("tally/commands.py", CODE)
        self.edit("tally/store.py", "import os", "import os  # still")
        self.assertEqual(timed(self.nisse("done-checks")), [
            "done-check of store, commands: ok, in 0 s",
            "done-checks: ok, 1 ran"])

    def test_a_trials_proof_and_a_module_with_none_are_not_run(self):
        self.edit("docs/modules/commands.md", f"done_check: {PROOF}",
                  "done_check: trial:first-run")
        self.edit("docs/modules/store.md", "done_check: python3 -m unittest "
                  "tests.test_store\n", "")
        self.write("tally/commands.py", CODE)
        self.edit("tally/store.py", "import os", "import os  # still")
        self.assertEqual(self.nisse("done-checks"), [
            "done-check of store: its doc names none. Not run.",
            "done-check of commands: `trial:first-run` is a trial's to "
            "prove, and no command. Not run.", "done-checks: none to run"])
        said = json.loads(self.nisse("done-checks", "--json")[0])
        self.assertEqual(said["not_run"], [
            {"modules": ["store"], "command": ""},
            {"modules": ["commands"], "command": "trial:first-run"}])

    def test_a_branch_cannot_take_a_file_out_of_its_modules_proof(self):
        # It says the file is nobody's now: main said whose it was.
        self.edit("docs/modules/store.md", "tally/store.py, ", "")
        self.edit("tally/store.py", "import os", "import os  # still")
        self.assertEqual(timed(self.nisse("done-checks")), [
            "done-check of store: ok, in 0 s", "done-checks: ok, 1 ran"])
        # It takes the module's doc away.
        self.git("rm", "-q", "-f", "docs/modules/store.md")
        said = self.nisse("done-checks", code=1)
        self.assert_teaches(
            said, "done-check of store", "its module doc is gone from this "
            "branch, and the module owned a file the branch changed", "Put "
            "the doc back as main has it. A module's done-check is its "
            "proof, and its doc names it")
        self.assertEqual(said[-1], "done-checks: 1 to fix")
        self.assertEqual(json.loads(self.nisse(
            "done-checks", "--json", code=1)[0])["gone"], ["store"])

    def test_with_no_main_to_set_the_branch_against_it_stops(self):
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        said = self.nisse("done-checks", code=3)
        self.assert_teaches(
            said, "nisse done-checks", "the diff against origin/main cannot "
            "be read, so it cannot tell which modules' files the branch "
            "changed", "In CI, check out the whole history (`fetch-depth: "
            "0`)")


DOC = """---
module: alarm   # The name.
state: approved
kind: library
review: false
slices:
  - {id: 1, kind: design, title: "the design, with: a colon", state: landed}
  - {id: 2, kind: build, title: "ring", size: S, state: todo}  # Next.
  - { id: 12, kind: build, title: "snooze", state: todo , size: S }
---

# alarm

state: todo
"""


class Words(unittest.TestCase):
    """What `finish` writes, a line at a time."""

    def test_a_slice_is_set_to_landed_and_nothing_else_moves(self):
        self.assertEqual(finish.landed(DOC, 2), DOC.replace(
            '"ring", size: S, state: todo}', '"ring", size: S, state: '
            'landed}'))
        self.assertEqual(finish.landed(DOC, 12), DOC.replace(
            'state: todo , size: S }', 'state: landed, size: S }'))
        for number in (1, 3):       # Landed already; not there.
            self.assertEqual(finish.landed(DOC, number), DOC)
        self.assertEqual(finish.landed("# No front matter\n", 1),
                         "# No front matter\n")
        windows = DOC.replace("\n", "\r\n")
        self.assertEqual(finish.landed(windows, 2), windows.replace(
            'size: S, state: todo}', 'size: S, state: landed}'))
        self.assertEqual(
            finish.field(windows, "approved", "2026-12-09"), windows.replace(
                "state: approved\r\n", "state: approved\r\napproved: "
                "2026-12-09\r\n"))

    def test_a_slice_written_a_field_to_a_line_keeps_its_shape(self):
        doc = DOC.replace(
            '  - {id: 2, kind: build, title: "ring", size: S, state: todo}'
            "  # Next.\n", "  - id: 2   # Next.\n    kind: build\n"
            '    title: "ring: once"\n    state: todo\n    size: S\n')
        self.assertEqual(finish.landed(doc, 2), doc.replace(
            "    state: todo\n", "    state: landed\n"))
        self.assertEqual(finish.landed(doc, 12), doc.replace(
            "state: todo , size: S }", "state: landed, size: S }"))
        self.assertEqual(finish.landed(doc, 3), doc)
        windows = doc.replace("\n", "\r\n")
        self.assertEqual(finish.landed(windows, 2), windows.replace(
            "    state: todo\r\n", "    state: landed\r\n"))
        # A blank line or a comment inside the slice, as the reader
        # passes them.
        spaced = doc.replace("    kind: build\n",
                             "    kind: build\n\n    # Its name.\n")
        self.assertEqual(finish.landed(spaced, 2), spaced.replace(
            "    state: todo\n", "    state: landed\n"))

    def test_a_field_is_set_where_it_stands_or_put_under_the_state(self):
        self.assertEqual(finish.field(DOC, "state", "building"), DOC.replace(
            "state: approved", "state: building"))
        self.assertEqual(finish.field(DOC, "module", "bell"), DOC.replace(
            "module: alarm   # The name.", "module: bell  # The name."))
        self.assertEqual(
            finish.field(DOC, "approved", "2026-12-09"), DOC.replace(
                "state: approved\n", "state: approved\napproved: "
                "2026-12-09\n"))
        self.assertEqual(finish.field("# None\n", "state", "built"),
                         "# None\n")
        self.assertEqual(
            finish.apply(DOC, [("slice", 2), ("state", "building"),
                               ("review", "true")]),
            DOC.replace("state: approved", "state: building").replace(
                "review: false", "review: true").replace(
                '"ring", size: S, state: todo}', '"ring", size: S, state: '
                'landed}'))

    def test_affects_lines_are_read_from_the_built_section_only(self):
        body = ("## 2. Behaviour\n\naffects: nothing here\n\n## 8. Built\n\n"
                "- **Slice 1.** Words.\n  affects: history, `look-back` and "
                "store.\n- **Slice 2.** More.\n  **affects:** none\n"
                "- Slice 3.\n  Affects: history\n\n```\naffects: fenced\n```"
                "\nIt affects: nothing, mid-line.\n")
        self.assertEqual(finish.affects(body), [
            "history", "look-back", "store", "history"])
        self.assertEqual(finish.affects("## 8. Built\n\nNothing yet.\n"), [])

    def test_what_it_found_replaces_what_it_found_before(self):
        signed = "\n\n---\n_Signed_"
        first = finish.body("Opened for a slice." + signed, "Found: one.",
                            signed)
        self.assertEqual(first, "Opened for a slice.\n\n<!-- nisse finish "
                         "-->\nFound: one." + signed)
        self.assertEqual(finish.body(first, "Found: two.", signed),
                         first.replace("one", "two"))
        self.assertEqual(finish.body(None, "Found.", signed),
                         "<!-- nisse finish -->\nFound." + signed)
        found = finish.found("c0ffee", [
            {"step": "quick check", "command": "", "exit": None,
             "why": "docs/NISSE.md names no `quick_check`"},
            {"step": "done-check", "command": "make `it`", "exit": 0,
             "last": ["```", "ok\x07 <!-- nisse finish -->"]}], "Said.")
        self.assertEqual(found.split("\n")[4:], [
            "- quick check: not run, because docs/NISSE.md names no "
            "`quick_check`", "- done-check: passed, `make 'it'`", "",
            "  ```text", "  '''", "  ok  <!-- nisse finish -->"[:6]
            + "<!-- nisse finish -->", "  ```", "", "Said."])

    def test_failures_are_counted_in_a_row_for_one_slice(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            count = finish.counted
            self.assertEqual(count(folder, "a-1", "", False), "")
            self.assertEqual([count(folder, "a-1", "docs", True)
                              for _ in range(2)], [1, 2])
            self.assertEqual(count(folder, "a-1", "full check", True), 1)
            self.assertEqual(count(folder, "a-1", "", False), "")
            self.assertEqual(count(folder, "a-1", "docs", True), 3)
            self.assertEqual(count(folder, "a-1", "", False), "docs")
            self.assertEqual(count(folder, "a-1", "docs", False), 0)
            self.assertEqual(count(folder, "a-1", "", False), "")
            # Another slice in the same session starts from nothing.
            self.assertEqual(count(folder, "a-2", "docs", True), 1)
            self.assertEqual(count(folder, "a-1", "full check", True), 1)
            # A file that is not the kit's counts as none.
            for text in ("{", "[]", '{"slice": "a-1", "failed": 3}',
                         '{"slice": "a-1", "failed": {"docs": "9"}}'):
                (folder / finish.COUNTS).write_text(text)
                self.assertEqual(count(folder, "a-1", "", False), "")
            self.assertEqual(count(folder / "nowhere", "a-1", "docs", True),
                             1)


def run_of(number=1, job=11, app="github-actions", repo="tally/tally",
           **more):
    """A check run of GitHub's, as much of one as the kit reads."""
    return dict({
        "id": job, "name": "checks", "status": "completed",
        "conclusion": "success", "app": {"slug": app},
        "details_url": f"https://github.com/{repo}/actions/runs/{number}"
                       f"/job/{job}"}, **more)


class Readers(unittest.TestCase):
    """What the gate takes for a job of this repository's CI."""

    def asked(self, answers):
        """GitHub, answering each path as a test says."""
        def call(name, method, path, sent=None, **query):
            self.calls.append(f"{method} {path}")
            return answers[path]
        self.calls = []
        return unittest.mock.patch.object(github, "call", call)

    def test_only_an_actions_job_of_this_repository_names_its_run(self):
        found = [run_of(1, 11), run_of(2, 12, app="another-app"),
                 run_of(3, 13, repo="stranger/tally"),
                 run_of(4, 14, details_url="https://ci.example/4"),
                 run_of(5, 15, details_url=None, app=None),
                 {"id": 16}, "not a run"]
        with self.asked({"/commits/c0ffee/check-runs": {
                "total_count": 7, "check_runs": found}}):
            runs = pulls.runs("Tally/tally", "c0ffee")
        self.assertEqual([(run["id"], run["run"]) for run in runs], [
            (11, 1), (12, None), (13, None), (14, None), (15, None),
            (16, None)])

    def test_only_the_steps_of_the_commits_own_jobs_are_read(self):
        steps = [{"name": step, "conclusion": "success"}
                 for step in land.STEPS]
        failed = [dict(step, conclusion="failure") for step in steps]
        jobs = {"jobs": [
            {"id": 11, "head_sha": "c0ffee", "steps": failed},
            {"id": 99, "head_sha": "c0ffee", "steps": steps},   # No check.
            {"id": 12, "head_sha": "decaf", "steps": steps},    # Not it.
            {"id": 13, "head_sha": "c0ffee"}, "not a job"]}
        checked = [{"id": 11, "run": 1}, {"id": 12, "run": 1},
                   {"id": 13, "run": 1}, {"id": 14, "run": None},
                   {"id": 99, "run": None}]
        with self.asked({"/actions/runs/1/jobs": jobs}):
            self.assertEqual(pulls.steps("tally/tally", "c0ffee", checked), [
                (step, "failure") for step in land.STEPS])
            self.assertEqual(land.unproved("tally/tally", "c0ffee", checked),
                             list(land.STEPS))
        self.assertEqual(self.calls, ["GET /actions/runs/1/jobs"] * 2)
        jobs["jobs"][0]["steps"] = steps
        with self.asked({"/actions/runs/1/jobs": jobs}):
            self.assertEqual(land.unproved("tally/tally", "c0ffee", checked),
                             [])

    def test_the_fixtures_ci_names_the_steps_the_gate_looks_for(self):
        workflow = (base.FIXTURE / ".github/workflows/ci.yml").read_text()
        for step in land.STEPS:
            self.assertIn(f"      - name: {step}\n        run: tools/nisse/"
                          f"{step}\n", workflow)
        recorded = json.loads((base.REPO / "fixtures/api/run-jobs-green.json"
                               ).read_text())["jobs"][0]["steps"]
        self.assertEqual([step["name"] for step in recorded
                          if step["name"].startswith("nisse")],
                         list(land.STEPS))


class Guarded(unittest.TestCase):

    def test_what_a_slice_may_not_change(self):
        for path in ("tools/nisse/cli.py", "tools/nisse/MANIFEST",
                     "tools/nisse", ".claude/settings.json",
                     ".claude/hooks/stop.py", "app/.claude/settings.json",
                     "CLAUDE.md", "app/CLAUDE.md", ".github/workflows/ci.yml",
                     "docs/sources/first-plan.md", "docs/NISSE.md",
                     "CLAUDE.local.md", "app/CLAUDE.local.md", ".mcp.json",
                     "app/.mcp.json"):
            self.assertTrue(land.guarded(path), path)
        for path in ("tools/other/cli.py", "docs/modules/commands.md",
                     "docs/CLAUDE.md.txt", "app/tools/nisse/cli.py",
                     ".github/ISSUE_TEMPLATE.md", "docs/NISSE.md.bak",
                     "docs/sourcesx/a.md", "claude/x", "tally/store.py",
                     "app/docs/NISSE.md", "docs/INDEX.md", "mcp.json",
                     ".mcp.json.txt", "docs/CLAUDE.local.md.bak"):
            self.assertFalse(land.guarded(path), path)
        self.assertEqual(land.listed(["a", "b", "c", "d", "e"]),
                         "a, b, c and 2 more")
        self.assertEqual(land.listed(["a`b"]), plan.clean("a`b"))


class NotItsOwn(unittest.TestCase):
    """D35: what of the module docs' front matter a slice may not
    change, read from two plans."""

    BUILD = plan.Slice("alarm", 2, "build", "ring", "S", "todo", 1)
    DESIGN = BUILD._replace(id=1, kind="design")

    def plan(self, **modules):
        return plan.Plan([
            plan.Module(name, f"docs/modules/{name}.md", dict(
                {"state": "approved", "connectors": [], "review": "false",
                 "done_check": "true"}, **fields), "")
            for name, fields in modules.items()])

    def test_an_account_is_set_by_the_modules_own_design_slice_only(self):
        before = self.plan(alarm={}, time={}, sound={})
        after = self.plan(alarm={"connectors": ["mail"]}, time={})
        self.assertEqual(land.leaves(before, after, self.BUILD), ["alarm"])
        self.assertEqual(land.leaves(before, after, self.DESIGN), [])
        after = self.plan(alarm={}, time={"connectors": ["mail"]})
        self.assertEqual(land.leaves(before, after, self.DESIGN), ["time"])
        # The doc that is gone is told of as a proof that is gone.
        self.assertEqual(land.proofs(before, after, self.DESIGN), ["sound"])
        self.assertEqual(land.leaves(before, before, self.BUILD), [])

    def test_a_design_names_the_accounts_its_module_did_not_have(self):
        before = self.plan(alarm={"connectors": ["mail"]}, time={})
        after = self.plan(alarm={"connectors": ["mail", "files", "dates"]},
                          time={"connectors": ["mail"]})
        self.assertEqual(land.asked(before, after, self.DESIGN),
                         ["dates", "files"])
        self.assertEqual(land.asked(before, after, self.BUILD), [])
        self.assertEqual(land.asked(after, before, self.DESIGN), [])
        self.assertEqual(land.asked(before, self.plan(time={}), self.DESIGN),
                         [])
        self.assertEqual(land.accounts(["mail"]),
                         "the connected account `mail`")
        self.assertEqual(land.accounts(["files", "mail"]),
                         "the connected accounts `files` and `mail`")

    def test_an_account_named_is_left_to_the_owner(self):
        before = self.plan(alarm={"state": "stub"})
        asks = {"state": "designed", "connectors": ["mail"]}
        def asking(question):
            return plan.Plan([plan.Module(
                "alarm", "docs/modules/alarm.md", asks,
                "## 7. Open questions\n\n" + question)])

        after = asking(MAIL)
        self.assertEqual(land.unasked(before, after, self.DESIGN), [])
        # With no question that blocks the build and names it, or
        # approved, it is not.
        for question in (base.QUESTION, MAIL.replace("`mail`", "mail"),
                         MAIL.replace("build: yes", "build: no"),
                         MAIL.replace("?\n", "?\n\nDecided: Yes, by a "
                                      "helper, today.\n", 1)):
            self.assertEqual(land.unasked(before, asking(question),
                                          self.DESIGN), ["mail"], question)
        self.assertEqual(land.unasked(before, self.plan(alarm=asks),
                                      self.DESIGN), ["mail"])
        after.named["alarm"].state = "approved"
        self.assertEqual(land.unasked(before, after, self.DESIGN), ["mail"])
        self.assertEqual(land.unasked(before, before, self.DESIGN), [])

    def test_of_its_own_list_of_slices_a_slice_sets_its_own_state(self):
        """D37."""
        def rows(*rows):
            return self.plan(alarm={"slices": [
                {"id": str(at), "kind": kind, "title": "t", "state": state}
                for at, (kind, state) in enumerate(rows, 1)]})

        before = rows(("design", "landed"), ("build", "todo"),
                      ("build", "todo"))
        self.assertFalse(land.recut(before, before, self.BUILD))
        self.assertFalse(land.recut(before, rows(
            ("design", "landed"), ("build", "landed"), ("build", "todo")),
            self.BUILD))
        for after in (
                rows(("design", "landed"), ("build", "todo"),
                     ("build", "landed")),               # Another's state.
                rows(("design", "todo"), ("build", "todo"),
                     ("build", "todo")),
                rows(("design", "landed"), ("garden", "todo"),
                     ("build", "todo")),                 # Its own kind.
                rows(("design", "landed"), ("build", "todo")),
                rows(("design", "landed"), ("build", "todo"),
                     ("build", "todo"), ("design", "todo")),
                self.plan(alarm={"slices": "none"}),
                self.plan(alarm={})):
            self.assertTrue(land.recut(before, after, self.BUILD),
                            after.named["alarm"].fields)
        # A module that is gone, or new, is told of by other rules.
        self.assertFalse(land.recut(before, self.plan(time={}), self.BUILD))
        self.assertFalse(land.recut(self.plan(time={}), before, self.BUILD))

    def test_a_look_adds_build_slices_at_the_end_of_its_list(self):
        """D40."""
        def rows(*rows):
            return self.plan(alarm={"slices": [
                {"id": str(at), "kind": kind, "title": "t", "state": state}
                for at, kind, state in rows]})

        look = self.BUILD._replace(id=plan.LOOK, kind="design")
        before = rows((1, "design", "landed"), (2, "build", "landed"))
        for after in (
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (3, "build", "todo")),
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (5, "build", "todo"), (6, "build", "todo"))):
            self.assertFalse(land.recut(before, after, look))
            self.assertTrue(land.recut(before, after, self.BUILD))
            self.assertTrue(land.recut(before, after, self.DESIGN))
        for after in (
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (3, "design", "todo")),            # Another kind.
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (3, "build", "landed")),           # Built already.
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (2, "build", "todo")),             # No new id.
                rows((1, "design", "landed"), (2, "build", "landed"),
                     (4, "build", "todo"), (3, "build", "todo")),
                rows((1, "design", "landed"), (3, "build", "todo"),
                     (2, "build", "landed")),           # Not at the end.
                rows((1, "design", "landed"), (2, "build", "todo"),
                     (3, "build", "todo")),             # One before changed.
                rows((1, "design", "landed"), (3, "build", "todo"))):
            self.assertTrue(land.recut(before, after, look),
                            after.named["alarm"].fields)

    def test_designed_is_left_by_the_owners_answer_only(self):
        waits = self.plan(alarm={"state": "designed"})
        for state in ("approved", "building", "built", "parked", "stub"):
            self.assertTrue(land.answered(waits, self.plan(
                alarm={"state": state}), self.BUILD), state)
        self.assertFalse(land.answered(waits, waits, self.DESIGN))
        self.assertFalse(land.answered(self.plan(alarm={"state": "stub"}),
                                       self.plan(alarm={}), self.DESIGN))
        self.assertFalse(land.answered(waits, self.plan(time={}),
                                       self.BUILD))

    def test_of_another_modules_front_matter_only_the_mark_is_set(self):
        before = self.plan(alarm={}, time={}, sound={"review": "true"})
        same = ([], [])
        self.assertEqual(land.others(before, before, self.BUILD), same)
        for fields in ({"state": "built"}, {"approved": "2026-12-09"},
                       {"depends": ["alarm"]}, {"files": ["src/**"]},
                       {"slices": [{"id": "1", "state": "landed"}]},
                       {"phase": "1"}, {"more": "x"}):
            after = self.plan(alarm={}, time=fields, sound={"review": "true"})
            self.assertEqual(land.others(before, after, self.BUILD),
                             (["time"], []), fields)
        # Its own module's is its own, and the two fields with a rule
        # of their own are told of there.
        after = self.plan(
            alarm={"state": "built", "depends": ["time"]},
            time={"review": "true", "done_check": "false"},
            sound={"review": "true", "connectors": ["mail"]})
        self.assertEqual(land.others(before, after, self.BUILD), same)
        self.assertEqual(land.others(before, after, self.BUILD, before), same)

    def test_a_mark_main_still_has_is_not_taken_off(self):
        before = self.plan(alarm={"review": "true"}, sound={"review": "true"})
        after = self.plan(alarm={}, sound={})
        self.assertEqual(land.others(before, after, self.BUILD), ([], []))
        self.assertEqual(land.others(before, after, self.BUILD, before),
                         (["sound"], []))
        # Main took it off since the branch left it: nothing is lost.
        self.assertEqual(land.others(before, after, self.BUILD, after),
                         ([], []))
        self.assertEqual(land.others(before, after, self.BUILD, self.plan(
            alarm={})), ([], []))

    def test_a_slice_adds_no_module(self):
        before = self.plan(time={})
        after = self.plan(alarm={}, time={}, more={}, again={})
        self.assertEqual(land.others(before, after, self.BUILD),
                         ([], ["again", "more"]))


if __name__ == "__main__":
    unittest.main()
