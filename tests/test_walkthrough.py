"""The Phase 1 walkthrough: one slice of Tally, from the keeper's first
`next` to main, with every subcommand a landing needs run in turn as a
run would run them, and no model involved.

GitHub is the stand-in of the toolkit's tests: a bare repository for
its git, and `fake_gh.py` for its REST API.
"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_toolkit as base  # noqa: E402

from test_landing import BUILT, CODE, END, KEEPER, TESTS, timed  # noqa: E402


class Walkthrough(base.InARun):

    def keeper(self, *args, code=0):
        self.session("session_keeper")
        return self.nisse(*args, code=code)

    def helper(self, *args, code=0):
        """The helper's own session, in a clone of its own."""
        self.session("session_h1")
        return self.nisse(*args, code=code, at=self.work,
                          command=self.work / "tools" / "nisse" / "nisse")

    def test_one_slice_goes_from_the_first_next_to_main(self):
        self.github(calls=[], delete_branch_on_merge=False)
        # The keeper asks what to do, and is told to start a helper.
        said = self.next()
        self.assertEqual((said["action"], said["slice"]),
                         ("start", "commands-1"))
        number = json.loads(self.keeper("open", "commands-1", "--json")[0])[
            "pr"]
        self.keeper("log", "started", "slice=commands-1",
                    "session=session_h1", f"title={said['title']}")
        self.assertEqual(self.next("working")["action"], "wait")
        # The helper reads its brief, builds, and finishes.
        self.work = self.clone()
        self.assertIn("In flight: commands-1, with Tally-helper 1",
                      self.started(self.work, "session_h1"))
        brief = self.helper("begin", "commands-1")
        self.assertIn("begin: on the branch nisse/commands-1, with nothing "
                      "built on it yet.", brief)
        (self.work / "tally" / "commands.py").write_text(CODE)
        (self.work / "tests" / "test_commands.py").write_text(TESTS)
        doc = self.work / "docs" / "modules" / "commands.md"
        text = doc.read_text()
        doc.write_text(text[:text.index("## 8. Built")] + BUILT)
        # The kit's reviewer looks the diff over, and its hook keeps that.
        self.reviewed(self.work, "session_h1")
        done = self.helper("finish")
        made = self.at("refs/heads/nisse/commands-1")
        self.assertEqual(timed(done), [
            "quick check: ok, in 0 s", "full check: ok, in 0 s",
            "done-check: ok, in 0 s",
            "docs: `commands` 1 is landed and `commands` is building. "
            "docs/INDEX.md is written.", "docs check: ok",
            f"finish: {made[:7]} is pushed, in pull request {number}, and "
            "logged in the run's issue 7. "
            f"https://github.com/tally/tally/pull/{number}", END])
        self.assertEqual(self.git("status", "--porcelain", at=self.work), "")
        self.assertIn("## The review\n\nThe kit's reviewer, `nisse-reviewer`, "
                      "was called once on this slice.",
                      self.held("pulls")[0]["body"])
        # The helper ends its turn, and the Stop hook lets it.
        self.assertEqual(self.hook("stop", self.work, "session_h1",
                                   stop_hook_active=False), (0, ""))
        # CI runs the kit's two commands on the pushed commit, as steps.
        self.assertEqual(self.helper("check")[-3:-1],
                         ["docs check: ok", "kit: ok, version 0.1.0"])
        self.assertEqual(timed(self.helper("done-checks")), [
            "done-check of commands: ok, in 0 s", "done-checks: ok, 1 ran"])
        # The keeper waits for the checks, and lands on green.
        self.assertEqual(self.next("idle")["action"], "wait")
        self.checks(made, base.RUNNING)
        self.assertEqual(self.next("idle")["action"], "wait")
        self.checks(made, base.GREEN)
        self.assertEqual(self.next("idle"), {
            "action": "land", "slice": "commands-1", "pr": number,
            "commit": made})
        before = self.at("refs/heads/main")
        landed = self.keeper("land", str(number), *KEEPER)
        merge = self.at("refs/heads/main")
        self.assertEqual(landed, [
            f"land: pull request {number} is merged into main, as "
            f"{merge[:7]}. Its checks were green on {made[:7]}, and "
            "commands-1 has landed."])
        self.assertEqual(self.at(f"{merge}^1"), before)
        self.assertEqual(self.at(f"{merge}^2"), made)
        # Main now says so, and the run goes on to the next slice.
        self.assertEqual(self.next()["slice"], "commands-2")
        self.assertIn(f"Last landing: commands-1, pull request {number}, on ",
                      "\n".join(self.keeper("status")))
        # Every call was REST, and the settings were left alone.
        calls = self.held("calls")
        self.assertEqual([call for call in calls if not re.fullmatch(
            r"(GET|POST|PATCH|PUT) (/[\w/-]*)?(\?[\w=&%-]*)?", call)], [])
        self.assertEqual(self.writes(), [
            "POST /pulls", "POST /issues/7/comments", f"PATCH /pulls/{number}",
            "POST /issues/7/comments", f"PUT /pulls/{number}/merge",
            "POST /issues/7/comments"])


if __name__ == "__main__":
    unittest.main()
