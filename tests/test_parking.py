"""toolkit: what a run does with what only the owner can settle.

`nisse park` and `nisse blocked`, for a helper; the landing of a
parking; `nisse answer`, between runs; `nisse run take`, for a second
keeper; and `nisse open` and `nisse check` where an earlier slice has
been. GitHub is the stand-in of `test_toolkit`.
"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_landing as slices  # noqa: E402
import test_toolkit as base  # noqa: E402
import slicing  # noqa: E402
import plan  # noqa: E402
import questions  # noqa: E402
import repo  # noqa: E402
import run as runs  # noqa: E402

ASKED = ("Should `add` print the new count?",
         "Yes, as `apples: 3` (recommended): a person sees it took",
         "No, it prints nothing: the shell's habit")
PARKED = """### Should `add` print the new count?

- Yes, as `apples: 3` (recommended): a person sees it took
- No, it prints nothing: the shell's habit
- Blocks the build: yes
- Can be undone: yes
- Decides: the owner"""
END = slices.END


class Park(slices.OnASlice):
    """`nisse park`: the module parked behind a question for the owner,
    pushed to the slice's pull request with none of the slice's work."""

    def park(self, *args, code=0):
        return self.helper("park", *(args or ASKED), "undo=yes", code=code)

    def test_it_parks_the_module_and_keeps_the_work_out_of_it(self):
        before, first = self.main(), self.head()
        said = self.park()
        made = self.head()
        kept = self.at(f"{made}^1")
        self.assertEqual(said, [
            f"park: `commands` is parked behind your question, as "
            f"{made[:7]}, in pull request {self.number}, and logged in the "
            f"run's issue 7. https://github.com/tally/tally/pull/"
            f"{self.number}",
            f"  Your work in hand is kept in the branch's history, as "
            f"{kept[:7]}. None of it is in what lands.", END])
        # The work in hand is the first parent: kept, and not landed.
        # GitHub checks the parking, and not the work kept (D48).
        self.assertEqual(self.at(f"{kept}^1"), first)
        self.assertEqual([repo.quiets(self.git(
            "log", "-1", "--format=%B", one, at=self.work))
            for one in (kept, made)], [True, False])
        self.assertEqual(self.git("show", f"{kept}:tally/commands.py",
                                  at=self.work), slices.CODE)
        # What the parking holds is main with the doc and the index.
        self.assertEqual(self.git("diff", "--name-only", before, made,
                                  at=self.work).split(),
                         ["docs/INDEX.md", "docs/modules/commands.md"])
        doc = self.git("show", f"{made}:docs/modules/commands.md",
                       at=self.work)
        self.assertIn("\nstate: parked\n", doc)
        self.assertIn("## 7. Open questions\n\n" + PARKED + "\n\n## 8.", doc)
        self.assertIn("- `commands`: Should `add` print the new count?.",
                      self.git("show", f"{made}:docs/INDEX.md",
                               at=self.work))
        # The helper's checkout is the branch's head, clean.
        self.assertEqual(self.at("HEAD", self.work), made)
        self.assertEqual(self.git("status", "--porcelain", at=self.work), "")
        self.assertEqual(self.entries()[-1], {
            "event": "parked", "slice": "commands-1", "pr": self.number,
            "commit": made, "question": ASKED[0], "kept": kept})
        self.assertIn("## Parked by `nisse park`",
                      self.pull()["body"])
        self.assertIn(PARKED, self.pull()["body"])
        self.assertEqual(self.main(), before)

    def test_run_twice_it_parks_once(self):
        self.park()
        made, count = self.head(), len(self.entries())
        said = self.park()
        self.assertIn("was logged before", said[0])
        self.assertEqual((self.head(), len(self.entries())), (made, count))
        # A second question parks nothing more.
        self.stops(self.helper("park", "Another?", "Yes (recommended): a",
                               "No: b", "undo=no", code=2), "nisse park",
                   "this branch parks `commands` already, behind the "
                   "question \"Should `add` print the new count?\"",
                   "One question parks a slice")
        # Cut short before its entry, it writes the entry.
        self.github(comments={"7": self.held("comments")["7"][:-1]})
        self.assertIn("and logged", self.park()[0])
        self.assertEqual(self.head(), made)

    def test_with_nothing_in_hand_there_is_no_work_to_keep(self):
        self.git("stash", "-q", "-u", at=self.work)
        said = self.park()
        self.assertEqual(len(said), 2)
        self.assertNotIn("kept", self.entries()[-1])
        self.assertEqual(self.at(f"{self.head()}^1"),
                         self.at("refs/heads/nisse/commands-1~1"))

    def test_a_question_is_held_to_its_form(self):
        before = self.head()
        for args, rule in (
                ((), "it was not given the question"),
                (("Which?", "One (recommended): a", "undo=yes"),
                 "it was given 1 answer, and a question has two to four"),
                (("Which?", "a", "b", "c", "d", "e", "undo=yes"),
                 "it was given 5 answers"),
                (("Which?", "a", "a", "undo=yes"), "two of its answers are "
                 "the same"),
                (("Which?", "a", "Blocks the build: no", "undo=yes"),
                 "the answer `Blocks the build: no` would not be read"),
                (("Which?", "a", "b"), "it was not told whether the choice "
                 "can be undone later"),
                (("Which?", "a", "b", "undo=maybe"), "can be undone later"),
                (("## Which?", "a", "b", "undo=no"), "it was not given the "
                 "question")):
            self.stops(self.helper("park", *args, code=2), "nisse park",
                       rule, "Run it as `tools/nisse/nisse park")
        self.assertEqual((self.head(), self.writes()), (before, []))

    def test_a_parking_the_docs_check_refuses_pushes_nothing(self):
        self.on_main(("docs/modules/store.md", "state: built",
                      "state: banana"))
        before = self.head()
        said = self.park(code=1)
        self.assertEqual(said[-1], "park: stopped at the docs, as the "
                         "parking would leave them. Nothing was pushed. Word "
                         "the question so that the docs check passes, and "
                         "run it again.")
        self.assertEqual((self.head(), self.writes()), (before, []))

    def test_a_doc_at_its_cap_is_parked_all_the_same(self):
        # In the Phase 4 trial a look could not park: its doc was 23,993
        # bytes of a cap of 24,000, and the question took it over.
        file = "docs/modules/commands.md"
        size = len((self.root / file).read_bytes())
        pad = 23993 - size - 2
        self.on_main((file, "## 6. Map\n", "## 6. Map\n\n"
                      + ("word " * pad)[:pad - 1] + ".\n"))
        self.assertEqual(len((self.root / file).read_bytes()), 23993)
        said = self.park()
        self.assertIn("is parked behind your question", said[0])
        doc = self.git("show", f"{self.head()}:{file}", at=self.work)
        self.assertIn(PARKED, doc)
        self.assertGreater(len(doc.encode("utf-8")), 24000)

    def test_on_no_slices_branch_and_with_no_run_it_stops(self):
        self.git("checkout", "-q", "-b", "mine", at=self.work)
        self.stops(self.park(code=2), "nisse park", "this checkout is on "
                   "the branch `mine`, which is no slice's own",
                   "A helper parks its slice on the slice's branch")
        self.git("checkout", "-q", self.branch, at=self.work)
        self.close_the_run()
        said = self.park(code=2)
        self.assertIn("and no run is open, so there is no log to write it "
                      "to and no keeper to land it.", said[0])
        self.assertTrue(self.head())

    def test_its_json_is_as_shown(self):
        said = json.loads(self.park("--json", *ASKED)[0])
        self.assertEqual(base.shape(said), base.shape(base.shown()["park"][0]))

    def test_the_brief_and_the_skill_name_it(self):
        skill = (base.TOOLS.parent.parent / ".claude" / "skills"
                 / "nisse-helper" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn('`tools/nisse/nisse park "<question>" "<the answer '
                      'you recommend>: <why>" "<another answer>: <why>" '
                      'undo=<yes|no>`', skill)


class LandAParking(slices.OnASlice):
    """A parking lands through the gate as one, and parks the module on
    main. It lands nothing of the slice."""

    def parked(self, *runs):
        self.helper("park", *ASKED, "undo=yes")
        made = self.head()
        self.checks(made, *(runs or [base.GREEN]))
        self.github(calls=[], sent=[])
        return made

    def test_green_it_lands_and_the_module_is_parked_on_main(self):
        made = self.parked()
        said = self.next("idle")
        self.assertEqual(said, {"action": "land", "slice": "commands-1",
                                "pr": self.number, "commit": made,
                                "parks": "commands"})
        said = json.loads(self.land("--me", "session_keeper", "--json")[0])
        merge = self.main()
        self.assertEqual(said, {"pr": self.number, "slice": "commands-1",
                                "commit": made, "result": "parked",
                                "merge": merge})
        self.assertEqual(self.entries()[-1], {
            "event": "parked", "slice": "commands-1", "pr": self.number,
            "commit": made, "merge": merge})
        self.git("pull", "-q", "origin", "main", at=self.root)
        now = plan.read(self.root)
        self.assertEqual(now.named["commands"].state, "parked")
        self.assertEqual(now.slice("commands-1").state, "todo")
        self.assertFalse((self.root / "tally/commands.py").exists())
        # The slice is in flight no longer, and nothing else is ready.
        said = self.next("idle")
        self.assertEqual(said["action"], "close")
        self.assertTrue(said["reason"].startswith(
            "nothing is ready: commands: it is parked; "), said)
        # Landed already, it says so, and writes nothing more.
        count = len(self.entries())
        said = json.loads(self.land("--me", "session_keeper", "--json")[0])
        self.assertEqual(said["result"], "parked already")
        self.assertEqual(len(self.entries()), count)

    def test_red_it_is_run_again_once_and_then_closes_the_run(self):
        made = self.parked(base.RED)
        said = self.next("idle")
        self.assertEqual((said["action"], said["commit"]), ("rerun", made))
        self.log({"event": "rerun", "slice": "commands-1", "commit": made},
                 at=-11)
        said = self.next("idle")
        self.assertEqual((said["action"], said["reason"]), (
            "close", f"pull request {self.number} of commands-1 failed its "
            "checks (checks), and it only parks commands"))

    def test_a_parking_that_carries_work_is_refused(self):
        made = self.parked()
        doc = self.git("show", f"{made}:docs/modules/commands.md",
                       at=self.work)
        later = self.commit(self.work, "tally/commands.py", slices.CODE)
        self.git("push", "-q", "origin", f"HEAD:{self.branch}", at=self.work)
        self.log({"event": "parked", "slice": "commands-1", "pr": self.number,
                  "commit": later, "question": ASKED[0]}, at=0)
        self.checks(later, base.GREEN)
        self.assertEqual(self.land(code=1)[0], (
            f"nisse land: pull request {self.number}: it parks `commands` and "
            "changes tally/commands.py too, and a parking changes its "
            "module's doc and the index, and of the doc's front matter the "
            "state alone: `nisse park` writes it."))
        said = self.next("idle")
        self.assertEqual((said["action"], said["reason"]), (
            "close", f"pull request {self.number} of commands-1 is green and "
            "may not land: it parks commands and changes tally/commands.py "
            "too, and a parking changes its module's doc and the index, and "
            "of the doc's front matter the state alone: nisse park writes "
            "it, and it only parks commands"))
        self.assertIn("state: parked", doc)

    def test_a_push_after_the_parking_closes_the_run(self):
        self.parked()
        later = self.commit(self.work, "tally/commands.py", slices.CODE)
        self.git("push", "-q", "origin", f"HEAD:{self.branch}", at=self.work)
        self.checks(later, base.GREEN)
        self.assertEqual(self.next("idle")["reason"], f"pull request "
                         f"{self.number} of commands-1 has a commit that was "
                         "pushed after its module was parked")
        self.refused_by(self.land(code=1), "is not one that `nisse park` "
                        "logged")

    def refused_by(self, said, words):
        self.assertIn(words, said[0])


class Blocked(slices.OnASlice):
    """`nisse blocked`: the work in hand kept, and the run told."""

    def test_it_keeps_the_work_and_tells_the_run(self):
        said = self.helper("blocked", "CI will not start: the runner is "
                           "gone")
        made = self.head()
        self.assertEqual(said, [
            "blocked: the run is told, in its issue 7: CI will not start: "
            "the runner is gone", "  Your work in hand is on the slice's "
            f"branch on GitHub, as {made[:7]}.", END])
        self.assertEqual(self.git("show", f"{made}:tally/commands.py",
                                  at=self.work), slices.CODE)
        self.assertEqual(self.entries()[-1], {
            "event": "blocked", "slice": "commands-1", "pr": self.number,
            "what": "CI will not start: the runner is gone",
            "commit": made})
        self.assertEqual(self.git("status", "--porcelain", at=self.work), "")
        # Run twice, it tells the run once.
        self.assertIn("was told before", self.helper(
            "blocked", "CI will not start: the runner is gone")[0])
        self.assertEqual(len(self.entries("blocked")), 1)
        self.assertEqual(self.next("idle")["action"], "close")

    def test_its_json_is_as_shown(self):
        said = json.loads(self.helper("blocked", "CI will not start",
                                      "--json")[0])
        self.assertEqual(base.shape(said),
                         base.shape(base.shown()["blocked"][0]))

    def test_where_git_cannot_commit_it_still_tells_the_run(self):
        before = self.head()
        hook = self.work / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        said = self.helper("blocked", "git will not commit")
        self.assertEqual(said[1], "  Your work in hand could not be "
                         "committed, and stays in this checkout as it is. "
                         "What was committed before is on the slice's "
                         f"branch on GitHub, as {before[:7]}.")
        self.assertEqual(self.entries()[-1], {
            "event": "blocked", "slice": "commands-1", "pr": self.number,
            "what": "git will not commit", "commit": before})
        self.assertTrue(self.git("status", "--porcelain", at=self.work))

    def test_where_finish_gave_up_the_step_is_named(self):
        self.put("tests/test_commands.py", slices.TESTS.replace(
            "assertEqual(commands", "assertEqual(1 + commands"))
        for _ in range(3):
            self.finish(code=2 if _ == 2 else 1)
        self.helper("blocked", "test_what_is_not_understood fails")
        self.assertEqual(self.entries()[-1]["step"], "the quick check")
        said = self.next("idle")
        self.assertEqual((said["action"], said["why"]), (
            "defer", "finish gave up on commands-1 at the quick check: "
            "test_what_is_not_understood fails"))

    def test_with_no_word_or_no_run_it_says_so(self):
        self.stops(self.helper("blocked", code=2), "nisse blocked",
                   "it was not told what is broken", "Run it as "
                   "`tools/nisse/nisse blocked \"<what is broken")
        self.close_the_run()
        said = self.helper("blocked", "the brief says one thing", code=2)
        self.assertEqual(said[0], "nisse blocked: no run is open, so there "
                         "is no log to write it to.")
        self.assertIn("Your work in hand is on the slice's branch", said[1])

    def test_a_push_git_refuses_still_tells_the_run(self):
        self.git("remote", "set-url", "--push", "origin", "/nowhere",
                 at=self.work)
        said = self.helper("blocked", "pushes are refused")
        self.assertIn("could not be pushed", said[1])
        self.assertEqual(self.entries()[-1]["what"], "pushes are refused")


class Answer(slices.OnASlice):
    """`nisse answer`: the owner's answer written under the question,
    between runs, on a branch of its own."""

    def setUp(self):
        super().setUp()
        self.helper("park", *ASKED, "undo=yes")
        self.checks(self.head(), base.GREEN)
        self.land()
        self.git("pull", "-q", "origin", "main", at=self.root)
        self.close_the_run()
        self.github(calls=[], sent=[])

    def answer(self, *args, code=0):
        return self.nisse("answer", *args, code=code)

    def doc(self, at="refs/heads/nisse/answers",
            file="docs/modules/commands.md"):
        """A file as GitHub holds it on a branch."""
        return self.git("show", f"{at}:{file}", at=self.remote)

    def test_its_json_is_as_shown(self):
        said = json.loads(self.answer("commands", "add", "2", "--json")[0])
        self.assertEqual(base.shape(said),
                         base.shape(base.shown()["answer"][0]))
        self.assertEqual(said["answer"], "No, it prints nothing")

    def test_it_builds_only_on_answers_waiting_in_an_open_pull(self):
        self.answer("commands", "add", "1")
        branch = "refs/heads/nisse/answers"
        self.github(pulls=[dict(one, state="closed")
                           for one in self.held("pulls")])
        self.stops(self.answer("history", "anything", "1", code=2),
                   "nisse answer", "the branch nisse/answers holds answers "
                   "that main lacks, and no open pull request carries them",
                   "Ask the owner: open it again on github.com")
        self.github(pulls=[dict(one, state="open")
                           for one in self.held("pulls")])
        other = self.clone("other")
        self.git("checkout", "-q", "nisse/answers", at=other)
        self.commit(other, "tally/x.py", "# x\n", push="nisse/answers")
        before = self.at(branch)
        self.stops(self.answer("history", "anything", "1", code=2),
                   "nisse answer", "the branch nisse/answers changes "
                   "tally/x.py, and `nisse answer` writes only module docs, "
                   "the index and the queue", "Do not land it")
        self.assertEqual(self.at(branch), before)

    def test_it_writes_the_answer_and_takes_the_module_on(self):
        before, mine = self.main(), self.checkout()
        said = self.answer("commands", "should `add` print", "1")
        pr = self.held("pulls")[-1]["number"]
        self.assertEqual(said, [
            "answer: written under \"Should `add` print the new count?\" in "
            "docs/modules/commands.md: Yes, as `apples: 3`.",
            "  `commands` goes from `parked` to `approved`.",
            f"  It waits in pull request {pr}, on the branch nisse/answers, "
            "with any other answer given since the last landing. GitHub "
            f"checks it once `tools/nisse/nisse land {pr} --setup` asks, and "
            f"lands it when they are green. "
            f"https://github.com/tally/tally/pull/{pr}"])
        doc = self.doc()
        self.assertRegex(doc, r"### Should `add` print the new count\?\n\n"
                         r"Decided: Yes, as `apples: 3`, by the owner, "
                         r"\d{1,2} \w+ 20\d\d\.\n\n- Yes")
        self.assertIn("\nstate: approved\n", doc)
        # Main and the keeper's checkout are untouched.
        self.assertEqual((self.main(), self.checkout()), (before, mine))
        self.assertEqual(self.held("pulls")[-1]["ref"], "nisse/answers")
        # Asked again, it writes nothing more.
        head = self.at("refs/heads/nisse/answers")
        said = self.answer("commands", "Should `add` print the new count?",
                           "1")
        self.assertEqual(said[0], "answer: it was written before under "
                         "\"Should `add` print the new count?\" in "
                         "docs/modules/commands.md: Yes, as `apples: 3`.")
        self.assertEqual(self.at("refs/heads/nisse/answers"), head)
        self.assertEqual(len(self.held("pulls")), 2)
        # A different answer is refused: an answer is written once.
        self.stops(self.answer("commands", "Should `add`", "2", code=2),
                   "nisse answer", "that question is decided already",
                   "An answer is written once")

    def test_the_answer_may_be_the_owners_own_words(self):
        self.answer("commands", "Should `add` print", "Only when asked")
        self.assertIn("Decided: Only when asked, by the owner, ", self.doc())

    def test_a_question_that_blocks_nothing_takes_nothing_on(self):
        self.on_main(("docs/modules/store.md", "## 7. Open questions\n\n"
                      "None.", "## 7. Open questions\n\n"
                      + base.QUESTION.replace("build: yes", "build: no")
                      .rstrip()))
        said = self.answer("store", "day start", "2")
        self.assertEqual(len(said), 2)      # The state is as it was.
        doc = self.doc(file="docs/modules/store.md")
        self.assertIn("Decided: No, at four in the morning, by the owner",
                      doc)
        self.assertIn("\nstate: built\n", doc)
        # The answers wait together on one branch, and in one pull request.
        self.answer("commands", "Should `add` print", "2")
        self.assertIn("\nstate: approved\n", self.doc())
        self.assertIn("Decided: No, it prints nothing", self.doc())
        self.assertEqual([one["ref"] for one in self.held("pulls")][-1:],
                         ["nisse/answers"])
        self.assertEqual(sum(one["ref"] == "nisse/answers"
                             for one in self.held("pulls")), 1)

    def test_an_account_is_given_on_a_yes_and_taken_out_on_a_no(self):
        file = "docs/modules/commands.md"
        self.on_main((file, "connectors: []", "connectors: [mail, files]"),
                     (file, PARKED, PARKED + "\n\n" + slices.MAIL
                      + "\n" + slices.MAIL.replace("mail", "files")
                      .rstrip()))
        self.stops(self.answer("commands", "`mail`", "Maybe", code=2),
                   "nisse answer", "the question asks for the connected "
                   "account `mail`, and the answer `Maybe` does not begin "
                   "with Yes or No", "Give the owner's yes or no first")
        for question in ("Should `add` print", "`mail`"):
            said = self.answer("commands", question, "1")
            self.assertEqual(said[1], "  `commands` stays `parked`: a "
                             "question still blocks its build.")
        said = self.answer("commands", "`files`", "No, not yet")
        self.assertEqual(said[1:3], [
            "  `commands` goes from `parked` to `approved`.",
            "  Taken out of its `connectors`: `files`."])
        doc = self.doc(file=file)
        self.assertIn("\nconnectors: [mail]\n", doc)
        self.assertRegex(doc, r"\napproved: \d{4}-\d\d-\d\d\n")
        self.assertIn("Decided: No, not yet, by the owner", doc)

    def test_it_is_told_what_to_answer_and_finds_it(self):
        before = self.writes()
        for args, rule in (
                (("commands", "1"), "it was not told the module, the "
                 "question and the owner's choice"),
                (("nowhere", "Which?", "1"), "`nowhere` is no module of "
                 "this project"),
                (("commands", "When?", "1"), "docs/modules/commands.md has "
                 "no question and no choice taken for review \"When?\""),
                (("commands", "Should `add`", "3"), "the question has 2 "
                 "answers, and `3` is none of them")):
            self.stops(self.answer(*args, code=2), "nisse answer", rule,
                       "")
        self.assertEqual(self.writes(), before)

    def test_while_a_run_is_open_it_writes_nothing(self):
        self.github(issues=[dict(one, state="open")
                            for one in self.held("issues")])
        self.stops(self.answer("commands", "Should", "1", code=2),
                   "nisse answer", "a run is open, in issue 7, and an "
                   "answer is written between runs", "The run's keeper "
                   "closes the run first")
        self.assertEqual(self.writes(), [])

    def test_it_lands_with_setup_and_then_starts_again_from_main(self):
        self.answer("commands", "Should `add` print", "1")
        pr = self.held("pulls")[-1]["number"]
        head = self.at("refs/heads/nisse/answers")
        # GitHub checks nothing as answers are written (D48).
        self.assertTrue(repo.quiets(self.git("log", "-1", "--format=%B",
                                             head, at=self.remote)))
        self.checks(head, base.GREEN)
        said = self.nisse("land", str(pr), "--setup")
        self.assertIn(f"land: pull request {pr} is merged into main", said[0])
        self.git("pull", "-q", "origin", "main", at=self.root)
        self.assertEqual(plan.read(self.root).named["commands"].state,
                         "approved")
        # Asked again once it has landed, it is in the docs on main.
        said = self.answer("commands", "Should `add` print", "1")
        self.assertEqual(said[-1], "  It is in the docs on main already.")
        # A later answer starts from main again.
        self.on_main(("docs/modules/store.md", "## 7. Open questions\n\n"
                      "None.", "## 7. Open questions\n\n"
                      + base.QUESTION.rstrip()))
        self.answer("store", "day start", "1")
        self.assertEqual(self.at("refs/heads/nisse/answers^1"), self.main())


ROW = ("| Write beside the file, then swap | a failure halfway leaves the old "
       "counts whole | writing over the file in place |")
TAKEN = ROW.replace("then swap |", "then swap. Taken, for review |")
CHANGE = ("Give the reviewer the module's tests to read: 3 of 4 reviews "
          "read them again")


class ParkingLanded(slices.OnASlice):
    """A parking that landed, and was answered between runs. The next
    helper's brief names the work in hand that it kept out of main."""

    answer = Answer.answer

    def setUp(self):
        super().setUp()
        self.helper("park", *ASKED, "undo=yes")
        self.checks(self.head(), base.GREEN)
        self.land()
        self.close_the_run()

    def taken_up(self, asked, helper):
        """The owner answers between runs, and the next run opens the
        slice again from main, for a helper in a clone of its own.
        Gives the brief that helper's `begin` prints."""
        self.answer("commands", asked, "1")
        pr = self.held("pulls")[-1]["number"]
        self.checks(self.at("refs/heads/nisse/answers"), base.GREEN)
        self.nisse("land", str(pr), "--setup")
        self.github(issues=[dict(one, state="open", closed_at=None)
                            for one in self.held("issues")],
                    comments={"7": [base.OPENED]}, calls=[], sent=[])
        self.number = json.loads(self.nisse("open", "commands-1",
                                            "--json")[0])["pr"]
        self.work = self.clone(helper)
        self.started(self.work, f"session_{helper}")
        return self.helper("begin", "commands-1", me=f"session_{helper}")

    def told(self, landing, kept, left):
        return (f"Parked before: a parking of this slice landed in "
                f"{landing[:7]}, with none of the work in hand. That work "
                f"is kept as {kept[:7]}, 3 files changed since it left "
                f"main: `git diff {left[:7]} {kept[:7]}` shows it.")

    def test_the_next_helpers_brief_names_the_work_it_kept(self):
        landing = self.main()
        parking = self.at(f"{landing}^2")
        kept, left = self.at(f"{parking}^1"), self.at(f"{landing}^1")
        lines = self.taken_up("Should `add` print", "h2")
        self.assertIn(self.told(landing, kept, left), lines)
        self.assertFalse((self.work / "tally/commands.py").exists())
        self.assertEqual(self.git("show", f"{kept}:tally/commands.py",
                                  at=self.work), slices.CODE)
        said = json.loads(self.helper("begin", "commands-1", "--json",
                                      me="session_h2")[0])
        self.assertEqual(said["parked"], {
            "parking": parking, "landed": landing, "kept": kept,
            "from": left, "files": 3})
        # A look counts only a parking that landed since its mark was
        # set: one before is an earlier look's.
        one = plan.read(self.work).slice("commands-1")
        answered = self.main()
        self.assertEqual(slicing.parked_before(self.work, one, landing),
                         said["parked"])
        self.assertEqual(slicing.parked_before(self.work, one, answered), {})
        self.assertEqual(slicing.parked_before(self.work, one, ""), {})
        # A branch with work of its own goes on from that.
        self.commit(self.work, "tally/commands.py", slices.CODE)
        self.assertNotIn(self.told(landing, kept, left), self.helper(
            "begin", "commands-1", me="session_h2"))

    def test_a_parking_that_kept_nothing_names_the_one_before(self):
        """A helper that parks before it builds keeps no work: the
        work an earlier parking kept is still the one to take up."""
        landing = self.main()
        kept = self.at(f"{landing}^2^1")
        left = self.at(f"{landing}^1")
        self.taken_up("Should `add` print", "h2")
        self.helper("park", "Should `add` take a count?",
                    "Yes, as `add apples 3` (recommended): one step",
                    "No: one at a time", "undo=yes", me="session_h2")
        self.checks(self.head(), base.GREEN)
        self.land()
        self.close_the_run()
        self.assertNotEqual(self.main(), landing)
        lines = self.taken_up("Should `add` take a count", "h3")
        self.assertIn(self.told(landing, kept, left), lines)


class AnswerWhatWaits(Answer):
    """`nisse answer` alone lists what waits on the owner; and the
    owner's word on a choice taken for review, and on a change the
    analyst proposed, are written as answers are."""

    def setUp(self):
        super().setUp()
        self.on_main(("docs/modules/store.md", ROW, TAKEN))

    def test_each_json_is_as_shown(self):
        forms = base.shown()["answer"]
        said = json.loads(self.answer("--json")[0])
        self.assertEqual(base.shape(said), base.shape(forms[3]))
        said = json.loads(self.answer("store", "then swap", "2", "--json")[0])
        self.assertEqual(base.shape(said), base.shape(forms[1]))
        self.log({"event": "closed", "reason": "done",
                  "proposals": {"queue": [], "ask": [CHANGE]}})
        said = json.loads(self.answer("--process", CHANGE, "--json")[0])
        self.assertEqual(base.shape(said), base.shape(forms[2]))

    def test_alone_it_lists_the_questions_and_the_choices(self):
        self.on_main(("docs/modules/store.md", "## 7. Open questions\n\n"
                      "None.", "## 7. Open questions\n\n"
                      + base.QUESTION.replace("build: yes", "build: no")
                      .rstrip()))
        before = self.writes()
        said = json.loads(self.answer("--json")[0])
        self.assertEqual(said["questions"], [
            {"module": "commands",
             "question": "Should `add` print the new count?",
             "answers": [ASKED[1], ASKED[2]], "blocks": True, "undo": "yes"},
            {"module": "store", "question": "Should a day start at midnight?",
             "answers": ["Yes (recommended): it is what a calendar says.",
                         "No, at four in the morning: a late night stays "
                         "one day."], "blocks": False, "undo": "yes"}])
        self.assertEqual(said["choices"], [{
            "module": "store",
            "choice": "Write beside the file, then swap. Taken, for review",
            "why": "a failure halfway leaves the old counts whole",
            "considered": "writing over the file in place"}])
        self.assertEqual(self.answer(), [
            "answer: 2 questions and 1 choice taken for review wait on the "
            "owner.",
            "  `commands`: Should `add` print the new count? It blocks the "
            "build.",
            "  `store`: Should a day start at midnight?",
            "  `store`, taken for review: Write beside the file, then swap. "
            "Taken, for review"])
        self.assertEqual(self.writes(), before)
        # What is answered, and waits to land, is not listed again.
        self.answer("commands", "Should `add` print", "1")
        self.answer("store", "then swap", "1")
        said = json.loads(self.answer("--json")[0])
        self.assertEqual(([one["module"] for one in said["questions"]],
                          said["choices"]), (["store"], []))

    def test_words_in_a_question_and_in_a_choice_stop(self):
        self.on_main(("docs/modules/store.md", "## 7. Open questions\n\n"
                      "None.", "## 7. Open questions\n\n"
                      + base.QUESTION.replace("build: yes", "build: no")
                      .rstrip()))
        before = self.writes()
        self.stops(self.answer("store", "a", "1", code=2), "nisse answer",
                   "\"a\" is in a question of docs/modules/store.md and in "
                   "a choice taken for review there", "Give more of its "
                   "words, so that they stand for the one meant")
        self.assertEqual(self.writes(), before)

    def test_a_choice_kept_says_so_in_its_row(self):
        said = self.answer("store", "then swap", "1")
        pr = self.held("pulls")[-1]["number"]
        self.assertEqual(said[0], "answer: written in the row of a choice "
                         "taken for review in docs/modules/store.md: kept.")
        doc = self.doc(file="docs/modules/store.md")
        self.assertRegex(doc, r"\| Write beside the file, then swap\. Taken, "
                         r"and kept, as the owner answered on \d{1,2} \w+ "
                         r"20\d\d \|")
        self.assertEqual(self.doc(file="docs/QUEUE.md"),
                         self.doc(at="refs/heads/main", file="docs/QUEUE.md"))
        # Asked again, it writes nothing more; asked otherwise, it says no.
        head = self.at("refs/heads/nisse/answers")
        self.assertEqual(self.answer("store", "then swap", "keep")[0],
                         "answer: it was written before in the row of a "
                         "choice taken for review in docs/modules/store.md: "
                         "kept.")
        self.assertEqual(self.at("refs/heads/nisse/answers"), head)
        self.stops(self.answer("store", "then swap", "2", code=2),
                   "nisse answer", "that choice is answered already: kept",
                   "An answer is written once")
        self.assertEqual(self.held("pulls")[-1]["number"], pr)

    def test_a_choice_to_change_leaves_a_line_for_a_fix(self):
        self.on_main(("docs/modules/store.md", "| `save` refuses what `load` "
                      "would refuse |", "| `save` refuses what `load` would "
                      "refuse. Taken, for review |"))
        said = self.answer("store", "Write beside the file", "2")
        line = ("store: the owner would change a choice taken for review, "
                "\"Write beside the file, then swap\", to: writing over the "
                "file in place")
        self.assertEqual(said[1], "  The change waits in docs/QUEUE.md, as a "
                         f"defect line for a fix: {line}")
        self.assertIn("then swap. Taken, and to be changed, as the owner "
                      "answered on ", self.doc(file="docs/modules/store.md"))
        queue = self.doc(file="docs/QUEUE.md")
        self.assertEqual(plan.defects(queue)[-1], line)
        # The owner's own words are the change.
        self.stops(self.answer("store", "save", "3", code=2), "nisse answer",
                   "the choice has 2 answers, and `3` is none of them", "")
        self.answer("store", "`save` refuses", "Check on load alone")
        self.assertEqual(plan.defects(self.doc(file="docs/QUEUE.md"))[-1],
                         "store: the owner would change a choice taken for "
                         "review, \"`save` refuses what `load` would "
                         "refuse\", to: Check on load alone")

    def test_a_yes_to_the_analyst_waits_in_the_queue_for_adapt(self):
        number = self.held("issues")[-1]["number"]
        self.log({"event": "closed", "reason": "done", "proposals": {
            "queue": [], "ask": [CHANGE, "Run the quick check less"]}})
        self.stops(self.answer("--process", "a cache", code=2), "nisse answer",
                   f"the last run, issue {number}, has no proposal "
                   "\"a cache\"", "The analyst's proposals for the owner "
                   f"were: \"{CHANGE}\"")
        said = self.answer("--process", "the reviewer")
        self.assertEqual(said[0], "answer: the owner's yes is written in "
                         "docs/QUEUE.md, under Ideas and discoveries: "
                         f"{CHANGE}")
        ideas = plan.items(self.doc(file="docs/QUEUE.md"),
                           "Ideas and discoveries")
        self.assertRegex(ideas[-1], rf"^{re.escape(CHANGE)}\. The analyst "
                         rf"proposed it at the close of run {number}, and the "
                         r"owner said yes on \d{1,2} \w+ 20\d\d: a change to "
                         r"the process, made through adapt\.$")
        head = self.at("refs/heads/nisse/answers")
        self.assertEqual(self.answer("--process", "the reviewer")[0],
                         "answer: the owner's yes was written before in "
                         "docs/QUEUE.md, under Ideas and discoveries: "
                         f"{CHANGE}")
        self.assertEqual(self.at("refs/heads/nisse/answers"), head)
        self.stops(self.answer("--process", code=2), "nisse answer",
                   "it was not told which proposal", "--process")

class RunTake(base.OnGitHub):
    """`nisse run take`: a second keeper takes the run over, and the
    first is refused from then on."""

    ME = ("--me", "session_second")

    def test_it_writes_the_new_keeper_in_and_logs_it(self):
        self.a_run(entries=[base.OPENED])
        said = self.nisse("run", "take", *self.ME)
        self.assertEqual(said, [
            "run: issue 7 is kept by session_second now, and by "
            "session_keeper no longer. That session's `next` and `land` "
            "are refused from here on. https://github.com/tally/tally/"
            "issues/7"])
        issue = self.held("issues")[0]
        self.assertEqual(runs.Run({"number": 7, "body": issue["body"]})
                         .keeper, "session_second")
        self.assertEqual(runs.fenced(issue["body"])["settings"],
                         base.SETTINGS)
        self.assertTrue(issue["body"].startswith(base.body()[:40]))
        self.assertEqual(self.entries()[1:], [{
            "event": "taken", "keeper": "session_second",
            "from": "session_keeper"}])
        # Run twice, it changes nothing more.
        said = json.loads(self.nisse("run", "take", *self.ME, "--json")[0])
        self.assertEqual(said, {
            "issue": 7, "url": "https://github.com/tally/tally/issues/7",
            "keeper": "session_second", "taken": False, "from": "",
            "settings": base.SETTINGS})
        self.assertEqual(len(self.entries()), 2)
        # The old keeper is refused.
        said = json.loads(self.nisse("next", "--me", "session_keeper",
                                     "--helper", "none", "--usage", "ok",
                                     code=2)[0])
        self.assertIn("kept by session_second, not by session_keeper",
                      said["stopped"])

    def test_its_json_is_as_shown(self):
        self.a_run(entries=[base.OPENED])
        said = json.loads(self.nisse("run", "take", *self.ME, "--json")[0])
        self.assertEqual(base.shape(said),
                         base.shape(base.shown()["run take"][0]))

    def test_cut_short_before_its_entry_it_writes_the_entry(self):
        self.a_run(entries=[base.OPENED])
        self.nisse("run", "take", *self.ME)
        self.github(comments={"7": [base.OPENED]})
        said = json.loads(self.nisse("run", "take", *self.ME, "--json")[0])
        self.assertEqual((said["taken"], said["from"]),
                         (False, "session_keeper"))
        self.assertEqual(self.entries()[1:], [{
            "event": "taken", "keeper": "session_second",
            "from": "session_keeper"}])

    def test_with_no_run_or_no_session_it_stops(self):
        self.stops(self.nisse("run", "take", code=2), "nisse run take",
                   "it was not told which session takes the run over",
                   "Run it as `tools/nisse/nisse run take --me")
        self.github(issues=[])
        self.stops(self.nisse("run", "take", *self.ME, code=2),
                   "nisse run take", "no run is open, so there is none to "
                   "take over", "A run is opened with")
        self.a_run(body="Edited by hand.")
        self.stops(self.nisse("run", "take", *self.ME, code=2),
                   "nisse run take", "the run in issue 7 cannot be read",
                   "The owner closes that issue by hand")
        self.assertEqual(self.writes(), [])


class OpenAgain(base.InARun):
    """A branch that an earlier pull request left behind starts again
    from main."""

    def test_a_merged_branch_left_behind_is_moved_on(self):
        number = self.opened()
        old = self.at("refs/heads/nisse/commands-1")
        self.github(pulls=[dict(one, state="closed", merged=True)
                           for one in self.held("pulls")])
        other = self.clone("other")
        self.git("merge", "-q", "origin/nisse/commands-1", at=other)
        self.commit(other, "tally/new.py", "# new\n", push="main")
        said = json.loads(self.nisse("open", "commands-1", "--json")[0])
        new = self.at("refs/heads/nisse/commands-1")
        self.assertNotEqual(said["pr"], number)
        self.assertEqual(self.at(f"{new}^1"), self.at("refs/heads/main"))
        self.assertNotEqual(new, old)
        self.assertTrue(said["opened"])

    def test_a_branch_with_work_main_lacks_is_kept(self):
        self.opened()
        self.github(pulls=[dict(one, state="closed")
                           for one in self.held("pulls")])
        helper = self.clone("helper")
        self.git("checkout", "-q", "nisse/commands-1", at=helper)
        work = self.commit(helper, "tally/x.py", "# x\n",
                           push="nisse/commands-1")
        said = json.loads(self.nisse("open", "commands-1", "--json")[0])
        self.assertEqual((said["commit"], said["opened"]), (work, True))


class ParkingLeftOpen(slices.OnASlice):
    """A parking whose run closed before it landed. The next run's
    keeper opens the slice again, and its helper goes on from the work
    the parking kept."""

    def test_the_next_run_puts_the_work_back_and_can_finish(self):
        self.helper("park", *ASKED, "undo=yes")
        parking = self.head()
        kept = self.at(f"{parking}^1")
        # While its own run is open, the parking is the keeper's to land.
        said = json.loads(self.nisse("open", "commands-1", "--json")[0])
        self.assertEqual((said["commit"], said["taken_up"]),
                         (parking, False))
        self.assertEqual(self.head(), parking)
        # A later run, whose log has never heard of it.
        self.github(comments={"7": [base.OPENED]}, calls=[], sent=[])
        lines = self.nisse("open", "commands-1")
        made = self.head()
        self.assertEqual(lines[1], "  It held a parking that its run closed "
                         f"on. The work in hand is on the branch again, as "
                         f"{made[:7]}, so that the slice goes on from it.")
        self.assertEqual(self.at(f"{made}^1"), parking)
        self.assertEqual(self.git("rev-parse", f"{made}^{{tree}}"),
                         self.git("rev-parse", f"{kept}^{{tree}}"))
        self.assertNotIn("## Parked by", self.pull()["body"])
        # Asked again, it adds nothing more.
        said = json.loads(self.nisse("open", "commands-1", "--json")[0])
        self.assertEqual((said["commit"], said["taken_up"]), (made, False))
        # The next helper begins on the work, and finishes.
        self.log(dict(base.STARTED, session="session_h2",
                      title="Tally-helper 2"))
        later = self.clone("later")
        self.work = later
        self.started(later, "session_h2")
        self.helper("begin", "commands-1", me="session_h2")
        self.assertEqual((later / "tally/commands.py").read_text(),
                         slices.CODE)
        self.helper("finish", me="session_h2")
        self.assertIn("\nstate: building\n",
                      (later / "docs/modules/commands.md").read_text())


class CheckOnASlice(slices.OnASlice):
    """On a slice's branch the index is `finish`'s to write: `check`
    says so, and does not fail for it."""

    def test_a_stale_index_is_a_note_there(self):
        self.swap("docs/modules/commands.md", "order: 2", "order: 5")
        said = self.helper("check")
        self.assertIn("warning: docs/INDEX.md: it is not what `nisse "
                      "index` would write.", said)
        self.assertIn("  Fix: Leave it. On a slice's branch "
                      "`tools/nisse/nisse finish` writes it, with the "
                      "slice's states, before it commits.", said)
        self.assertNotIn("docs/INDEX.md: it is not what", " ".join(
            line for line in said if not line.startswith("warning")))


class Questions(unittest.TestCase):
    """How a question is written into a doc and found there."""

    DOC = ("---\nstate: approved\n---\n\n## 7. Open questions\n\nNone.\n\n"
           "## 8. Built\n\nNothing yet.\n")

    def test_a_question_goes_last_under_its_heading(self):
        block = questions.block(*ASKED[:1], list(ASKED[1:]), "yes")
        self.assertEqual(block, PARKED)
        once = questions.added(self.DOC, block)
        self.assertEqual(once, self.DOC.replace("None.", PARKED))
        other = questions.block("Which?", ["A: a", "B: b"], "no")
        twice = questions.added(once, other)
        self.assertIn(PARKED + "\n\n" + other + "\n\n## 8.", twice)
        self.assertIsNone(questions.added("# No sections\n", block))
        # A long answer is wrapped as the docs are.
        long = questions.block("Q?", ["word " * 30, "b"], "yes")
        self.assertTrue(all(len(line) <= 72 for line in long.split("\n")))
        self.assertIn("word (recommended)\n- b", long)

    def test_a_question_is_found_by_its_words(self):
        text = questions.added(self.DOC, PARKED)
        held = questions.asked(text)
        self.assertEqual([one["title"] for one in held], [ASKED[0]])
        self.assertEqual(questions.named(held, "should `ADD` print"), held)
        self.assertEqual(questions.named(held, "nothing like it"), [])
        self.assertEqual(questions.chosen(held[0]["rest"], "1"),
                         ("Yes, as `apples: 3`", ""))
        self.assertEqual(questions.chosen(held[0]["rest"], "2"),
                         ("No, it prints nothing", ""))
        self.assertEqual(questions.chosen(held[0]["rest"], "3")[0], "")
        answered = questions.answered(text, held[0], "Yes", "9 December 2026")
        self.assertEqual(questions.decided(questions.asked(answered)[0][
            "rest"]), "Yes, by the owner, 9 December 2026.")

    def test_a_parked_module_takes_the_state_its_slices_give(self):
        def module(*slices, state="parked"):
            return plan.Module("m", "m.md", {"state": state, "slices": [
                {"id": str(at), "kind": kind, "state": landed}
                for at, (kind, landed) in enumerate(slices, 1)]}, "")
        for slices_, want in (
                ((("design", "todo"), ("build", "todo")), "stub"),
                ((("design", "landed"), ("build", "todo")), "approved"),
                ((("build", "landed"), ("build", "todo")), "building"),
                ((("build", "landed"),), "built"),
                ((("build", "todo"),), "approved")):
            self.assertEqual(questions.unparked(module(*slices_)), want,
                             slices_)


if __name__ == "__main__":
    unittest.main()
