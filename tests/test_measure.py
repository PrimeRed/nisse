"""toolkit: `nisse measure`, the flag, and the figures `finish` keeps.

A helper's record is made up here in the form Claude Code writes one:
a line of JSON for each part of a request's answer, each with the
usage so far, and a line for each tool's answer. The shape is the one
spike S9 read (`fixtures/records/`).
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_landing as landing  # noqa: E402
import test_toolkit as base  # noqa: E402
import finish  # noqa: E402
import measure  # noqa: E402
import plan  # noqa: E402
import report  # noqa: E402

SESSION = "0b5e4c1a-3f2d-4e6a-9c8b-7d1e2f3a4b5c"


class Record:
    """A session's record, written as Claude Code writes one."""

    def __init__(self, folder, session=SESSION):
        self.path = (Path(folder) / "projects" / "-home-user-tally"
                     / f"{session}.jsonl")
        self.lines, self.agents, self.made = [], {}, 0

    def request(self, read=40000, written=2000, output=300, fresh=2,
                hour=True, tools=(), parts=2, sidechain=False, into=None):
        """One request and its answer, in `parts` lines. Each tool is
        (name, what it was given, what it answered, whether it failed)."""
        self.made += 1
        lines = self.lines if into is None else into
        usage = {"input_tokens": fresh, "cache_read_input_tokens": read,
                 "cache_creation_input_tokens": written,
                 "cache_creation": {
                     "ephemeral_1h_input_tokens": written * hour,
                     "ephemeral_5m_input_tokens": written * (not hour)},
                 "output_tokens": output}
        message = {"id": f"msg_{self.made:04d}", "role": "assistant",
                   "model": "claude-test", "usage": usage}
        # Each part of the answer is a line of its own: the thinking,
        # then each tool it calls.
        blocks = [{"type": "thinking", "thinking": "", "signature": ""}] \
            * max(parts - len(tools), 1)
        blocks += [{"type": "tool_use", "id": f"toolu_{self.made}_{at}",
                    "name": name, "input": given}
                   for at, (name, given, _, _) in enumerate(tools)]
        for block in blocks:
            lines.append({"type": "assistant", "isSidechain": sidechain,
                          "message": dict(message, content=[block])})
        for at, (_, _, answer, failed) in enumerate(tools):
            lines.append({"type": "user", "isSidechain": sidechain,
                          "message": {"role": "user", "content": [{
                              "type": "tool_result",
                              "tool_use_id": f"toolu_{self.made}_{at}",
                              "content": answer, "is_error": failed}]}})
        return self

    def agent(self, name, *requests, typed=True):
        """A subagent's record: each request as (read, written, output),
        cached for five minutes, as a subagent's is (F7)."""
        lines = self.agents.setdefault(f"a{len(self.agents)}", [])
        for read, written, output in requests:
            self.request(read, written, output, hour=False, into=lines)
        for line in lines:
            if typed:
                line["attributionAgent"] = name
            line["isSidechain"] = True
        return self

    def write(self, broken=False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        text = "".join(json.dumps(line) + "\n" for line in self.lines)
        self.path.write_text(text + ('{"type": "assist' if broken else ""))
        for name, lines in self.agents.items():
            path = self.path.with_suffix("") / "subagents" / \
                f"agent-{name}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(json.dumps(line) + "\n"
                                    for line in lines))
        return self.path


def bash(command, answer="ok", failed=False):
    return ("Bash", {"command": command, "description": "x"}, answer, failed)


def read(path, answer="text"):
    return ("Read", {"file_path": path}, answer, False)


class Figures(unittest.TestCase):
    """What `measure.figures` counts in a record."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.record = Record(self.folder)

    def figures(self, full="python3 -m unittest discover", lines=0,
                broken=False):
        return measure.figures(self.record.write(broken), full, lines)

    def test_a_request_written_in_parts_is_one_step(self):
        self.record.request(parts=3).request(parts=1).request(parts=2)
        self.assertEqual(self.figures()["steps"], 3)

    def test_tokens_are_counted_by_kind_and_cost_in_fresh_tokens(self):
        self.record.request(read=40000, written=10000, output=500, fresh=3)
        self.record.request(read=50000, written=1000, output=100,
                            hour=False)
        found = self.figures(lines=40)
        self.assertEqual(found["tokens"], {
            "fresh": 5, "cached": 90000, "written": 11000, "output": 600})
        # 5 fresh, 90,000 cached at a tenth, 10,000 written for an hour
        # at twice, 1,000 for five minutes at one and a quarter, and 600
        # out at five times.
        self.assertEqual(found["cost"], 5 + 9000 + 20000 + 1250 + 3000)
        self.assertEqual(found["lines"], 40)
        self.assertEqual(found["per_line"], round(33255 / 40))

    def test_peak_context_is_the_fullest_request(self):
        self.record.request(read=40000, written=5000, fresh=2)
        self.record.request(read=45000, written=30000, fresh=2)
        self.record.request(read=75000, written=1000, fresh=2)
        self.assertEqual(self.figures()["peak"], 76002)

    def test_a_cache_built_anew_is_a_cold_rebuild(self):
        self.record.request(read=0, written=50000)
        self.record.request(read=50000, written=2000)
        self.record.request(read=4000, written=49000)   # The cache lapsed.
        self.record.request(read=53000, written=1000)
        self.assertEqual(self.figures()["cold"], 1)

    def test_files_read_twice_and_the_largest_outputs_are_named(self):
        self.record.request(tools=[read("a.py", "x" * 70), read("b.py", "y")])
        self.record.request(tools=[read("a.py", "x" * 70),
                                   bash("ls", "z" * 90), read("b.py", "y"),
                                   read("c.py", "w" * 10)])
        self.record.request(tools=[read("a.py", "x")])
        found = self.figures()
        self.assertEqual((found["rereads"], found["reread"]),
                         (2, ["a.py", "b.py"]))
        self.assertEqual(found["largest"], [
            {"tool": "Bash", "what": "ls", "chars": 90},
            {"tool": "Read", "what": "a.py", "chars": 70},
            {"tool": "Read", "what": "a.py", "chars": 70}])

    def test_runs_of_the_full_check_and_of_finish_are_counted_apart(self):
        full = "python3 -m unittest discover"
        self.record.request(tools=[
            bash(full), bash(f"cd /x && {full} 2>&1 | tail -5"),
            bash(f"{full} > /tmp/out.txt", "Exit code 1\nFAILED", True),
            # The quick check begins with the same words, and is not it.
            bash(f"{full} -s tests -t ."),
            bash("tools/nisse/nisse finish", "Exit code 1\nstopped", True),
            bash("tools/nisse/nisse finish --why 'x'"),
            bash("echo python3 -m unittest discover")])
        found = self.figures(full)
        self.assertEqual(found["full_checks"], {"runs": 3, "failed": 1})
        self.assertEqual(found["finishes"], {"runs": 2, "failed": 1})
        self.assertEqual(self.figures("")["full_checks"],
                         {"runs": 0, "failed": 0})

    def test_the_reviewers_record_is_its_share_and_counts_in_the_whole(self):
        self.record.request(read=40000, written=0, output=0, fresh=0)
        self.record.agent(measure.REVIEWER, (0, 8000, 400), (8000, 2000, 300))
        self.record.agent("Explore", (0, 1000, 0))
        found = self.figures()
        # Each request of a subagent's here sends two fresh tokens too.
        review = round(2 + 8000 * 1.25 + 400 * 5 + 2 + 800 + 2000 * 1.25
                       + 300 * 5)
        self.assertEqual(found["review"], {"runs": 1, "cost": review})
        self.assertEqual(found["subagents"], 2)
        self.assertEqual(found["cost"], 4000 + review + 2 + 1250)
        self.assertEqual(found["steps"], 1)     # The helper's own only.

    def test_a_subagent_is_known_by_the_call_that_started_it_too(self):
        self.record.request(tools=[("Agent", {"subagent_type":
                                              measure.REVIEWER}, "done",
                                    False)])
        self.record.lines[-1]["toolUseResult"] = {"agentId": "a0"}
        self.record.agent(measure.REVIEWER, (0, 1000, 0), typed=False)
        self.assertEqual(self.figures()["review"]["runs"], 1)

    def test_a_half_written_last_line_is_passed_over(self):
        self.record.request().request()
        self.assertEqual(self.figures(broken=True)["steps"], 2)

    def test_an_empty_record_gives_nothing_but_noughts(self):
        found = self.figures()
        self.assertEqual((found["steps"], found["cost"], found["peak"],
                          found["largest"], found["per_line"]),
                         (0, 0, 0, [], None))

    def test_the_record_is_found_by_the_sessions_id(self):
        path = self.record.write()
        self.assertEqual(measure.located(SESSION, self.folder), path)
        self.assertIsNone(measure.located("other", self.folder))
        self.assertIsNone(measure.located("../x", self.folder))
        self.assertIsNone(measure.located("", self.folder))


def figures(**change):
    """Figures of a slice that is over no ceiling, changed where asked."""
    found = {"steps": 20, "peak": 90000, "rereads": 0, "cold": 0,
             "full_checks": {"runs": 1, "failed": 0}, "largest": [],
             "per_line": 2000}
    found.update(change)
    return found


class Over(unittest.TestCase):
    """The flag: a figure past its ceiling."""

    def test_a_slice_under_every_ceiling_is_not_flagged(self):
        self.assertEqual(measure.over(figures(), "S", {}), [])

    def test_each_figure_past_its_ceiling_is_named_with_it(self):
        found = figures(steps=81, cold=2, largest=[{"chars": 50001}],
                        full_checks={"runs": 9, "failed": 0})
        self.assertEqual(measure.over(found, "S", {}), [
            {"counter": "steps", "value": 81, "ceiling": 80},
            {"counter": "full_checks", "value": 9, "ceiling": 8},
            {"counter": "cold", "value": 2, "ceiling": 1},
            {"counter": "largest", "value": 50001, "ceiling": 50000}])

    def test_the_largest_output_may_be_a_whole_read_of_the_largest_doc(self):
        """A project whose rules have a module doc read whole sets the
        ceiling, where its largest doc gives more than the kit's."""
        found = figures(largest=[{"chars": 70000}])
        self.assertEqual(measure.over(found, "S", {}, 80000), [])
        self.assertEqual(measure.over(found, "S", {}, 60000), [
            {"counter": "largest", "value": 70000, "ceiling": 60000}])
        # A small project's docs never lower the kit's own ceiling.
        self.assertEqual(measure.over(found, "S", {}, 900), [
            {"counter": "largest", "value": 70000, "ceiling": 50000}])
        self.assertEqual(measure.ceilings("S", {}, 80000)["largest"], 80000)

    def test_a_whole_read_counts_each_lines_number_and_tab(self):
        self.assertEqual(plan.as_read("one\ntwo\n"), 8 + 2 * 7)
        self.assertEqual((plan.as_read(""), plan.as_read(None)), (0, 0))

    def test_cost_per_line_is_held_to_twice_the_median_from_five(self):
        kept = {"S": [1000, 1200, 900, 1100], "M": [500] * 5}
        found = figures(per_line=2500)
        # Four slices of its size: the kit's own ceiling stands.
        self.assertEqual(measure.over(found, "S", kept), [])
        kept["S"].append(1000)
        self.assertEqual(measure.over(found, "S", kept), [
            {"counter": "per_line", "value": 2500, "ceiling": 2000}])
        self.assertEqual(measure.over(found, "L", kept), [])

    def test_a_design_is_held_to_its_whole_cost_and_not_by_the_line(self):
        """A look reads much and changes little: every one was over the
        ceiling on a line, however little it cost."""
        look = plan.Slice("a", plan.LOOK, "design", "", "S", "todo", 1)
        self.assertEqual([measure.held_as(one) for one in (
            look, look._replace(id=1), look._replace(id=2, kind="build"),
            look._replace(id="fix-0a1b2c", kind="fix"), None)],
            ["look", "design", "S", "S", ""])
        found = figures(per_line=90000, cost=2000000)
        for held in ("look", "design"):
            self.assertEqual(measure.over(found, held, {}), [], held)
            most = measure.WHOLE[held]
            self.assertEqual(measure.over(dict(found, cost=most + 1), held,
                                          {}), [
                {"counter": "cost", "value": most + 1, "ceiling": most}])
        # A build is held by the line, as before, whatever it cost.
        self.assertEqual(measure.over(dict(found, cost=10 ** 9), "S", {}), [
            {"counter": "per_line", "value": 90000, "ceiling": 10000}])
        # Five of its own kind set its ceiling: twice their median.
        kept = {"look": [900000] * 5, "S": [10] * 5}
        self.assertEqual(measure.over(found, "look", kept), [
            {"counter": "cost", "value": 2000000, "ceiling": 1800000}])
        self.assertEqual(measure.over(found, "design", kept), [])

    def test_with_no_line_known_to_have_changed_no_cost_is_flagged(self):
        # A diff that could not be read is no reason for a why.
        for lines in (None, 0):
            found = dict(figures(), lines=lines, per_line=None)
            self.assertEqual(measure.over(found, "S", {}), [])
        self.assertEqual(measure.changed(found), "0")
        self.assertEqual(measure.changed(dict(found, lines=None)),
                         "unknown, as the diff could not be read")
        self.assertEqual(measure.changed(dict(found, lines=40,
                                              per_line=2500)),
                         "40, so 2,500 a line")

    def test_the_figures_carried_keep_the_newest_of_each_size(self):
        kept = measure.carried({"S": list(range(30)), "M": "no"},
                               [("S", 99), ("L", 5)])
        self.assertEqual(kept, {"S": list(range(6, 30)) + [99], "L": [5]})
        self.assertEqual(measure.medians(kept), {
            "L": {"per_line": 5, "slices": 1},
            "S": {"per_line": 18, "slices": 25}})


class ChangedLines(unittest.TestCase):
    """The lines a branch changed, its work in hand counted."""

    def test_added_and_removed_lines_and_new_files_count(self):
        with tempfile.TemporaryDirectory() as folder:
            def git(*args):
                subprocess.run(["git", "-C", folder, "-c", "user.name=t",
                                "-c", "user.email=t@t", *args], check=True,
                               capture_output=True)

            git("init", "-q", "-b", "main")
            Path(folder, "a.txt").write_text("1\n2\n3\n")
            git("add", "-A")
            git("commit", "-q", "-m", "first")
            git("checkout", "-q", "-b", "nisse/x")
            Path(folder, "a.txt").write_text("1\n2 changed\n3\n4\n")
            Path(folder, "new.txt").write_text("a\nb\n")
            self.assertEqual(measure.changed_lines(folder, "main"), 5)
            # Git's own index is as it was.
            status = subprocess.run(["git", "-C", folder, "status",
                                     "--porcelain"], capture_output=True,
                                    text=True).stdout
            self.assertEqual(status, " M a.txt\n?? new.txt\n")
            self.assertIsNone(measure.changed_lines(folder, "nowhere"))


class Measure(base.Installed):
    """`nisse measure`, run where no slice is in hand."""

    def setUp(self):
        super().setUp()
        self.config = self.scratch / "claude"
        self.record = Record(self.config)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.config),
                        CLAUDE_CODE_SESSION_ID=SESSION)

    def test_it_finds_the_sessions_own_record_and_keeps_the_figures(self):
        self.record.request(read=1000, written=0, output=0, fresh=0).write()
        said = self.nisse("measure")
        self.assertEqual(said, [
            "measure: this session: 1 step, cost 100 in fresh input "
            "tokens; lines changed: unknown, as the diff could not be "
            "read.",
            "  No figure is over its ceiling."])
        kept = json.loads((self.scratch / "nisse-session_test"
                           / "measure.json").read_text())
        self.assertEqual(kept["steps"], 1)

    def test_a_record_a_hook_names_is_read_in_its_place(self):
        path = Record(self.scratch / "other", "x").request().write()
        self.env.pop("CLAUDE_CODE_SESSION_ID")
        told = json.loads(self.nisse("measure", "--record", str(path),
                                     "--json")[0])
        self.assertEqual((told["record"], told["figures"]["steps"]),
                         (str(path), 1))

    def test_a_figure_over_its_ceiling_is_said(self):
        for _ in range(81):
            self.record.request(read=100, written=0, output=0, parts=1)
        self.record.write()
        self.assertEqual(self.nisse("measure")[1],
                         "  Over a ceiling: steps 81, over 80.")

    def test_with_no_record_it_stops_and_says_where_one_is(self):
        self.stops(self.nisse("measure", code=2))
        self.stops(self.nisse("measure", "--record", "/nowhere", code=2))

    def stops(self, said):
        self.assertEqual(said, [
            f"nisse measure: {measure_said('no record')}.",
            "  Fix: Run it in a helper's own session, which keeps its "
            "record, or give the record's path, as `--record <path>`."])


def measure_said(_):
    return ("no record of this session's own was found, so nothing was "
            "measured")


class Flagged(landing.OnASlice):
    """A slice measured by `finish`, flagged or not."""

    def setUp(self):
        super().setUp()
        self.config = self.scratch / "claude"
        self.record = Record(self.config)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.config),
                        CLAUDE_CODE_SESSION_ID=SESSION)

    def over(self):
        for _ in range(81):
            self.record.request(read=100, written=0, output=0, parts=1)
        self.record.write()

    def test_figures_go_into_the_pr_entry_and_the_pull_request(self):
        self.record.request(read=40000, written=2000).write()
        said = self.told()
        self.assertEqual((said["figures"]["steps"], said["flagged"]),
                         (1, []))
        entry = self.entries("pr")[-1]
        self.assertEqual(entry["figures"], said["figures"])
        self.assertGreater(entry["figures"]["lines"], 20)
        self.assertEqual(self.entries("flagged"), [])
        body = self.pull()["body"]
        self.assertIn("\n## What it cost\n\n| Figure | Value |\n", body)
        self.assertIn("| Steps | 1 |", body)
        self.assertNotIn("Flagged", body)

    def test_with_no_record_the_pull_request_says_nothing_was_measured(self):
        said = self.told()
        self.assertEqual((said["figures"], said["flagged"]), (None, []))
        self.assertNotIn("figures", self.entries("pr")[-1])
        self.assertIn("Not measured: no record of this session was found.",
                      self.pull()["body"])

    def test_a_flagged_slice_waits_for_its_helpers_five_lines(self):
        self.over()
        first = self.head()
        doc = (self.work / "docs/modules/commands.md").read_text()
        said = self.finish(code=1)
        self.assertEqual(said[-3:], [
            "finish: the slice is flagged: steps 81, over 80.",
            "  Fix: Say why in at most five lines: what cost most, and "
            "which missing fact would have prevented it. Where that fact "
            "belongs in the Map of docs/modules/commands.md, put it there. "
            "Where it belongs elsewhere, add a line for it to "
            "docs/QUEUE.md. Then run `tools/nisse/nisse finish --why \"<your "
            "five lines>\"`.",
            "  The docs are put back as you had them, and nothing was "
            "committed or pushed."])
        self.assertEqual((self.head(), self.writes()), (first, []))
        self.assertEqual((self.work / "docs/modules/commands.md").read_text(),
                         doc)
        told = self.told(code=1)
        self.assertEqual((told["failed"], told["flagged"]), ("flag", [
            {"counter": "steps", "value": 81, "ceiling": 80}]))
        # A flag is no failure: it does not count towards the three.
        for _ in range(3):
            self.finish(code=1)
        why = ("Most of it was reading cli.py whole. The Map did not say "
               "where finish is.")
        said = self.helper("finish", "--why", why)
        self.assertTrue(said[-2].startswith(f"finish: {self.head()[:7]} is "
                                            "pushed"))
        flagged, pushed = self.entries()[-2:]
        self.assertEqual(flagged, {
            "event": "flagged", "slice": "commands-1", "pr": self.number,
            "commit": self.head(), "over": ["steps"], "why": why})
        self.assertEqual(pushed["event"], "pr")
        body = self.pull()["body"]
        self.assertIn("Flagged: steps 81, over 80.", body)
        self.assertIn(f"Why, in the helper's words:\n\n> {why}", body)
        # Run again with nothing changed, it does nothing more, though
        # its record has grown and is still flagged.
        self.record.request(read=100, written=0, output=0, parts=1).write()
        self.github(calls=[])
        self.assertTrue(self.finish()[-1].startswith(
            f"finish: nothing has changed since {self.head()[:7]} was "
            "pushed"))
        self.assertEqual(self.writes(), [])

    def test_a_parking_and_a_report_of_what_is_broken_carry_them(self):
        self.record.request().write()
        self.helper("park", "Should `add` print the new count?",
                    "Yes (recommended): a person sees it took",
                    "No: the shell's habit", "undo=yes")
        self.assertEqual(self.entries("parked")[-1]["figures"]["steps"], 1)
        # Its pull request has them too, under its question.
        body = self.pull()["body"]
        self.assertIn("## Parked by `nisse park`", body)
        self.assertIn("\n## What it cost\n\n| Figure | Value |\n", body)
        self.assertIn("| Steps | 1 |", body)
        self.assertLess(body.index("Parked by"), body.index("What it cost"))

    def test_a_parking_with_no_record_says_nothing_was_measured(self):
        self.env.pop("CLAUDE_CODE_SESSION_ID")
        self.helper("park", "Should `add` print the new count?",
                    "Yes (recommended): a person sees it took",
                    "No: the shell's habit", "undo=yes")
        self.assertNotIn("figures", self.entries("parked")[-1])
        self.assertIn("Not measured: no record of this session was found.",
                      self.pull()["body"])

    def test_blocked_carries_them_and_run_again_writes_nothing_more(self):
        self.record.request().write()
        self.helper("blocked", "CI will not start")
        self.assertEqual(self.entries("blocked")[-1]["figures"]["steps"], 1)
        # The record grows as it is run: that is nothing new to tell.
        self.record.request().write()
        self.assertIn("was told before",
                      self.helper("blocked", "CI will not start")[0])
        self.assertEqual(len(self.entries("blocked")), 1)

    def test_the_figures_are_as_schema_md_shows(self):
        big = "x" * 50001
        self.record.request(tools=[read("tally/store.py", big),
                                   read("tally/store.py", big)])
        self.record.agent(measure.REVIEWER, (0, 1000, 10)).write()
        want = base.shown()["measure"][0]
        told = json.loads(self.helper("measure", "--json")[0])
        self.assertEqual(base.shape(told), base.shape(want))
        self.assertEqual((told["slice"], told["pr"], told["written"]),
                         ("commands-1", self.number, True))
        done = base.shown()["finish"][0]
        said = json.loads(self.helper("finish", "--why", "x", "--json")[0])
        self.assertEqual(base.shape(said["figures"]),
                         base.shape(done["figures"]))
        self.assertEqual(said["flagged"], [
            {"counter": "largest", "value": 50001, "ceiling": 50000}])

    def test_the_ceiling_on_one_output_is_the_projects_largest_doc(self):
        """A read of a module doc that the project keeps over 50,000
        characters is no flag: its rules may have it read whole."""
        doc = self.work / "docs/modules/store.md"
        self.record.request(tools=[read(str(doc), "x" * 60000)]).write()
        self.assertEqual(json.loads(self.helper("measure", "--json")[0])[
            "flagged"], [{"counter": "largest", "value": 60000,
                          "ceiling": 50000}])
        doc.write_text(doc.read_text() + ("A line of the design.\n" * 3000))
        largest = plan.as_read(doc.read_text())
        self.assertEqual(plan.read(self.work).largest, largest)
        self.assertEqual(json.loads(self.helper("measure", "--json")[0])[
            "flagged"], [])
        # A slice that cuts the doc down had main's whole to read.
        self.on_main(("docs/modules/store.md", "## 1. Purpose",
                      "## 1. Purpose\n\n" + "A line of the design.\n" * 3000))
        self.git("checkout", "-q", "--", "docs/modules/store.md",
                 at=self.work)
        self.git("fetch", "-q", "origin", at=self.work)
        self.assertLess(plan.read(self.work).largest, 60000)
        self.assertEqual(json.loads(self.helper("measure", "--json")[0])[
            "flagged"], [])

    def test_measure_writes_into_the_pull_request_until_finish_does(self):
        self.record.request().write()
        self.assertEqual(self.helper("measure")[-1],
                         f"  Written into pull request {self.number}.")
        body = self.pull()["body"]
        self.assertIn("<!-- nisse measure -->\n## What the helper's work "
                      "has cost so far\n\n| Figure | Value |", body)
        self.assertEqual(body.count(base.FOOT), 1)
        self.finish()
        body = self.pull()["body"]
        self.assertNotIn("<!-- nisse measure -->", body)
        self.assertEqual(body.count("| Steps | 1 |"), 1)
        self.github(calls=[])
        self.assertNotIn("Written", self.helper("measure")[-1])
        self.assertEqual(self.writes(), [])

    def test_why_is_held_to_one_short_say(self):
        for args in (["--why", ""], ["--why", "x" * 2001], ["more"]):
            said = self.helper("finish", *args, code=2)
            self.assertTrue(said[0].startswith("nisse finish: "), said)
            self.assertEqual(said[1], "  Fix: Run it as `tools/nisse/nisse "
                             "finish`, or as `tools/nisse/nisse finish --why "
                             "\"<at most five lines>\"` where it asked why.")


def carried(cost, lines, cold=0, review=(0, 0)):
    """A helper's figures, as a `pr` entry carries them."""
    return {"steps": 10, "cost": cost, "lines": lines,
            "per_line": round(cost / lines), "cold": cold,
            "review": {"runs": review[0], "cost": review[1]}}


def log():
    """A run that landed one slice, sent back and then deferred
    another with two helpers, and has a third in flight."""
    did = base.did
    return [
        did("started", "commands-1", session="s1", title="h1"),
        did("flagged", "commands-1", pr=11, over=["steps"], why="x"),
        did("pr", "commands-1", pr=11, commit="0123456",
            figures=carried(1000, 10, cold=1, review=(1, 100))),
        did("landed", "commands-1", pr=11, commit="0123456"),
        did("landed", "commands-1", cost=4.2),
        did("reviewed", answer="carry_on", why="the two were alike",
            proposals="queue: store: a fact, 40 steps"),
        did("started", "history-1", session="s2", title="h2"),
        did("pr", "history-1", pr=12, commit="1234567",
            figures=carried(500, 5)),
        did("sent_back", "history-1", commit="1234567"),
        did("recovered", "history-1", session="s3", title="h3"),
        did("pr", "history-1", pr=12, commit="2345678",
            figures=carried(300, 6)),
        did("deferred", "history-1", why="red twice", cost=1.5),
        did("started", "clock-1", session="s4", title="h4")]


class Report(base.InARun):
    """`nisse report`: what a run cost, added up from its log."""

    def setUp(self):
        super().setUp()
        self.github(issues=[], comments={})
        # Main has built a module that the keeper's checkout, never
        # brought up to date, has not.
        self.on_main(("docs/modules/commands.md", "state: approved",
                      "state: built"))
        self.git("reset", "-q", "--hard", "HEAD~1")

    def test_it_adds_up_the_open_run(self):
        self.a_run(entries=[base.entry(base.runs_say(one), one)
                            for one in log()])
        said = json.loads(self.nisse("report", "--json")[0])
        rows = said.pop("rows")
        self.assertEqual(said, {
            "runs": [7],
            "slices": {"landed": 1, "deferred": 1, "parked": 0,
                       "blocked": 0, "open": 1},
            "dollars": {"all": 5.7, "not_landed": 1.5, "per_module": 5.7},
            "tokens": {"all": 1800, "not_landed": 800},
            # The first helper of history-1 was replaced, and its cost
            # not logged.
            "unmeasured": 0, "unpriced": 1,
            "modules": [{"module": "commands", "dollars": 4.2,
                         "tokens": 1000, "slices": 1}],
            "first_pass": {"slices": 1, "of": 1}, "cold": 1,
            "review": {"runs": 1, "cost": 100}, "flags": {"steps": 1},
            "medians": {"S": {"per_line": 100, "slices": 1}},
            "ceilings": [
                {"counter": "steps", "ceiling": 80, "median": 10,
                 "over": 0, "of": 3},
                {"counter": "cold", "ceiling": 1, "median": 0, "over": 0,
                 "of": 3},
                {"counter": "per_line", "size": "S", "ceiling": 10000,
                 "median": 100, "over": 0, "of": 1},
                {"counter": "cost", "kind": "design",
                 "ceiling": measure.WHOLE["design"], "median": 400,
                 "over": 0, "of": 2}],
            "looks": [{"answer": "carry_on", "why": "the two were alike",
                       "proposals": "queue: store: a fact, 40 steps"}],
            "publishing": False})
        self.assertEqual([(one["slice"], one["end"], one["tokens"],
                           one["lines"], one["helpers"]) for one in rows], [
            ("commands-1", "landed", 1000, 10, 1),
            ("history-1", "deferred", 800, 6, 2),
            ("clock-1", "open", 0, 0, 1)])
        # What the return report names: a slice's kind and its pull
        # request, and a flagged helper's own words on why.
        self.assertEqual([(one["kind"], one["pr"], one["flagged"],
                           one["why"]) for one in rows], [
            ("build", 11, ["steps"], "x"), ("design", 12, [], ""),
            ("", None, [], "")])
        self.assertEqual(self.nisse("report"), [
            "report: run 7, open: 1 landed, 1 deferred, 1 in flight.",
            "Cost: $5.70 as the keeper logged it, $1.50 of it (26%) on "
            "slices that did not land. 1 helper has no price.",
            "Tokens: 1,800 in fresh input tokens, 800 of it (44%) on slices "
            "that did not land.",
            "Per built module: commands $4.20, 1,000 tokens, 1 slice.",
            "Full check: green at the first try for 1 of the 1 slice that "
            "landed.",
            "Cold rebuilds of the cache: 1. The review: 1 run, cost 100.",
            "Flags: steps 1.",
            "Medians of the cost per changed line: S 100 (1 slice).",
            "Ceilings beside the medians of the helpers' figures: steps: "
            "ceiling 80, median 10, 0 of 3 over; cold rebuilds of the cache: "
            "ceiling 1, median 0, 0 of 3 over; cost per changed line (S): "
            "ceiling 10,000, median 100, 0 of 1 over; cost in fresh input "
            "tokens (design): ceiling 3,500,000, median 400, 0 of 2 over."])
        self.assertEqual(self.writes(), [])
        # A keeper that began to publish says so in the log, and the
        # report tells the next wake.
        self.nisse("log", "publishing")
        self.assertTrue(json.loads(self.nisse("report", "--json")[0])[
            "publishing"])

    def test_a_parking_is_priced_and_a_helper_with_no_price_is_counted(
            self):
        """The keeper prices the helper of a parking, and of a slice
        the run closed on, with a `priced` entry. A helper with no price,
        here the blocked one, is counted, and a slice that did not land
        gives its helper's own words on why."""
        did = base.did
        entries = [
            did("started", "commands-look", session="s1", title="h1"),
            did("parked", "commands-look", pr=11, commit="0123456",
                question="Should `add` print the new count?",
                figures=carried(600, 4)),
            did("parked", "commands-look", pr=11, commit="0123456",
                merge="1234567"),
            did("priced", "commands-look", cost=2.27),
            did("started", "history-1", session="s2", title="h2"),
            did("blocked", "history-1", what="CI will not start",
                commit="2345678", figures=carried(300, 3)),
            did("closed", reason="the helper reports that it is broken")]
        self.on_main(("docs/modules/commands.md", "review: false",
                      "review: true"), where=self.clone("elsewhere"))
        self.a_run(entries=[base.entry(base.runs_say(one), one)
                            for one in entries])
        said = json.loads(self.nisse("report", "--json")[0])
        self.assertEqual([(one["slice"], one["kind"], one["size"],
                           one["end"], one["dollars"], one["unpriced"],
                           one["why"]) for one in said["rows"]], [
            ("commands-look", "design", "S", "parked", 2.27, 0,
             "Should `add` print the new count?"),
            ("history-1", "design", "S", "blocked", 0, 1,
             "CI will not start")])
        self.assertEqual((said["dollars"]["not_landed"], said["unpriced"]),
                         (2.27, 1))
        self.assertIn("1 helper has no price.", self.nisse("report")[1])

    def test_a_helper_at_work_again_after_its_slice_ended_waits_to_be_priced(
            self):
        # A look is due again once a later landing marks its module.
        did = base.did
        entries = [did("started", "commands-look", session="s1", title="h1"),
                   did("landed", "commands-look", cost=1.0),
                   did("started", "commands-look", session="s2", title="h2")]
        one, = report.slices(entries)
        self.assertEqual((len(one["helpers"]), one["unpriced"]), (2, 0))
        one, = report.slices(entries + [did("closed", reason="stopped")])
        self.assertEqual(one["unpriced"], 1)

    def test_it_adds_up_the_last_run_another_or_every_run(self):
        self.a_run(5, "closed", entries=[base.entry(base.runs_say(one), one)
                                         for one in log()[:5]],
                   body=base.body(per_line={"S": [300, 500]}))
        self.a_run(6, "closed", entries=[base.entry(base.runs_say(one), one)
                                         for one in log()[5:]])
        said = json.loads(self.nisse("report", "--json")[0])
        self.assertEqual((said["runs"], said["slices"]["deferred"],
                          said["medians"]), ([6], 1, {}))
        said = json.loads(self.nisse("report", "--run", "5", "--json")[0])
        self.assertEqual((said["runs"], said["medians"]), (
            [5], {"S": {"per_line": 300, "slices": 3}}))
        said = json.loads(self.nisse("report", "--all", "--json")[0])
        self.assertEqual((said["runs"], said["tokens"]),
                         ([6, 5], {"all": 1800, "not_landed": 800}))
        self.assertEqual(self.nisse("report", "--all")[0], "report: every "
                         "run, 2 in all: 1 landed, 1 deferred, 1 in flight.")

    def test_with_no_run_it_says_so_and_is_told_what_to_add_up(self):
        self.assertEqual(self.nisse("report"), [
            "report: no run has been opened here, so there is nothing to "
            "add up."])
        for args, rule in ((["--run", "seven"], "`--run` is `seven`"),
                           (["--run", "3"], "issue 3 is no run"),
                           (["--all", "--run", "3"], "more than one run"),
                           (["now"], "`now` is no argument of its")):
            self.stops(self.nisse("report", *args, code=2), "nisse report",
                       rule, "Run it as `tools/nisse/nisse report`")


class Medians(base.InARun):
    """The cost per changed line of a run's landings, carried from its
    close to the next run's body, where the flag reads it."""

    def logged(self):
        return [base.entry(base.runs_say(one), one) for one in log()]

    def test_a_close_keeps_them_and_the_next_run_carries_them(self):
        self.github(issues=[], comments={})
        self.a_run(entries=self.logged(), body=base.body(per_line={
            "S": [200] * 4, "M": [9]}))
        said = json.loads(self.nisse("run", "close", *self.ME, "done",
                                     "--json")[0])
        self.assertEqual(said["medians"], {
            "M": {"per_line": 9, "slices": 1},
            "S": {"per_line": 200, "slices": 5}})
        closed = self.entries(7)[-1]
        self.assertEqual(closed["per_line"], {"S": [200] * 4 + [100],
                                              "M": [9]})
        self.nisse("run", "open", *self.ME, "model=opus-x")
        held = json.loads(re.search(r"```json\n(.*?)\n```", self.held(
            "issues")[-1]["body"], re.S)[1])
        self.assertEqual((held["per_line"], held["medians"]), (
            closed["per_line"], closed["medians"]))

    def test_a_designs_whole_cost_is_carried_apart_from_the_lines(self):
        """A look's cost never moves the median that builds are held to,
        and each of a look's landings in a run counts as one helper's."""
        did = base.did
        self.github(issues=[], comments={})
        entries = [one for at in (1, 2) for one in (
            did("started", "store-look", session=f"s{at}", title="h"),
            did("pr", "store-look", pr=at, commit=f"{at}123456",
                figures=carried(at * 1000, 10)),
            did("landed", "store-look", pr=at, commit=f"{at}123456"))]
        self.a_run(entries=[base.entry(base.runs_say(one), one)
                            for one in entries],
                   body=base.body(per_line={"S": [200]}))
        self.nisse("run", "close", *self.ME, "done")
        closed = self.entries(7)[-1]
        self.assertEqual((closed["per_line"], closed["cost"],
                          closed["medians"]), (
            {"S": [200]}, {"look": [1500]},
            {"S": {"per_line": 200, "slices": 1},
             "look": {"cost": 1500, "slices": 1}}))
        self.assertIn("Medians of the whole cost of a design: look 1,500 "
                      "(1 slice).", self.nisse("report"))
        self.nisse("run", "open", *self.ME, "model=opus-x")
        held = json.loads(re.search(r"```json\n(.*?)\n```", self.held(
            "issues")[-1]["body"], re.S)[1])
        self.assertEqual((held["per_line"], held["cost"]), (
            closed["per_line"], closed["cost"]))

    def test_a_log_of_the_kit_before_it_is_read_as_it_was_written(self):
        """0.1.0 wrote `per_line` and `medians`, and no `cost`."""
        for held in ({"per_line": {"S": [3, 4]}, "medians": {
                "S": {"per_line": 4, "slices": 2}}}, {
                    "per_line": {"S": [3, 4]}, "cost": "?"}):
            self.assertEqual(measure.unwritten(held), {"S": [3, 4]})
        self.assertEqual(measure.unwritten({}), {})
        self.assertEqual(measure.written({}), {"per_line": {},
                                               "medians": {}})
        both = {"S": [3], "look": [5]}
        self.assertEqual(measure.unwritten(measure.written(both)), both)

    def test_a_run_closed_by_hand_is_added_up_from_its_log(self):
        self.github(issues=[], comments={})
        self.a_run(4, "closed", entries=self.logged(),
                   body=base.body(per_line={"S": [300]}))
        self.nisse("run", "open", *self.ME, "model=opus-x")
        held = json.loads(re.search(r"```json\n(.*?)\n```", self.held(
            "issues")[-1]["body"], re.S)[1])
        self.assertEqual(held["per_line"], {"S": [300, 100]})

    def test_a_deferred_slice_is_written_in_a_pull_request_of_its_own(self):
        self.github(issues=[], comments={})
        self.a_run(entries=self.logged())
        lines = self.nisse("run", "close", *self.ME, "done")
        pull = self.held("pulls")[-1]
        self.assertEqual(pull["ref"], "nisse/close-7")
        self.assertEqual(lines[1], "  What the run leaves behind it is "
                         f"written in pull request {pull['number']}. Once "
                         "its checks are green, it lands with `tools/nisse/"
                         f"nisse land {pull['number']} --setup`. "
                         f"https://github.com/tally/tally/pull/"
                         f"{pull['number']}")
        self.assertEqual(self.entries(7)[-1]["pr"], pull["number"])
        self.git("fetch", "-q", "origin", "nisse/close-7")
        head = self.git("rev-parse", "FETCH_HEAD").strip()
        doc = self.git("show", f"{head}:docs/modules/history.md")
        self.assertIn('title: "the design of history", size: S, state: '
                      'deferred}', doc)
        self.assertEqual(self.git("diff", "--name-only", "origin/main",
                                  head).split(),
                         ["docs/INDEX.md", "docs/modules/history.md"])
        # Closed again, it opens no second one.
        self.nisse("run", "close", *self.ME, "done")
        self.assertEqual(len(self.held("pulls")), 1)
        # It lands by the gate, between runs.
        self.checks(head, base.GREEN)
        said = self.nisse("land", str(pull["number"]), "--setup")
        self.assertIn("is merged into main", said[0])
        self.git("pull", "-q", "origin", "main")
        self.assertEqual(plan.read(self.root).slice("history-1").state,
                         "deferred")


FACT = ("store: its doc does not say that a count is read back as text, "
        "which cost store-2 40 steps")
CHANGE = ("Give the reviewer the module's tests to read: 3 of 4 reviews "
          "read them again")


class Queued(unittest.TestCase):
    """A line the kit adds to docs/QUEUE.md: last under its section, as
    the queue's lines are read back."""

    def test_it_joins_the_list_or_starts_one(self):
        text = ("# Queue\n\n## Ideas and discoveries\n\n## Defects\n\n"
                "Each line names its module.\n")
        once = finish.queued(text, "store: a fact")
        self.assertEqual(once, text + "\n- store: a fact\n")
        twice = finish.queued(once, "commands: another")
        self.assertTrue(twice.endswith("- store: a fact\n- commands: "
                                       "another\n"))
        self.assertEqual(finish.queued(twice, "store: a fact"), twice)
        idea = finish.queued(twice, "An idea", "Ideas and discoveries")
        self.assertIn("## Ideas and discoveries\n\n- An idea\n\n## Defects",
                      idea)
        self.assertEqual(plan.items(idea, "Ideas and discoveries"),
                         ["An idea"])
        self.assertEqual(plan.defects(idea), ["store: a fact",
                                              "commands: another"])

    def test_a_section_it_lacks_is_added_and_a_long_line_wrapped(self):
        line = "store: " + "word " * 30
        said = finish.queued("# Queue\n", line.strip())
        self.assertTrue(said.startswith("# Queue\n\n## Defects\n\n- store:"))
        self.assertTrue(all(len(one) <= 72 for one in said.splitlines()))
        self.assertEqual(plan.defects(said), [line.strip()])


class LeftBehind(base.InARun):
    """`nisse run close` given the analyst's proposals and what
    publishing gave: kept in the closing entry, and the lines for the
    queue written in the close's pull request."""

    def close(self, *args, code=0):
        return self.nisse("run", "close", *self.ME, "done", *args,
                          code=code)

    def test_the_analysts_lines_go_to_the_queue_and_the_rest_is_kept(self):
        said = json.loads(self.close(f"queue={FACT}", f"ask={CHANGE}",
                                     "published=https://example.com/tally",
                                     "--json")[0])
        pull = self.held("pulls")[-1]
        self.assertEqual((said["pr"], pull["ref"]),
                         (pull["number"], "nisse/close-7"))
        self.assertEqual((said["proposals"], said["published"]), (
            {"queue": [FACT], "ask": [CHANGE]}, "https://example.com/tally"))
        closed = self.entries(7)[-1]
        self.assertEqual((closed["proposals"], closed["published"],
                          closed["pr"]), (said["proposals"],
                                          said["published"], said["pr"]))
        self.assertIn(f"`{FACT}`", pull["body"])
        self.git("fetch", "-q", "origin", "nisse/close-7")
        head = self.git("rev-parse", "FETCH_HEAD").strip()
        self.assertEqual(self.git("diff", "--name-only", "origin/main",
                                  head).split(), ["docs/QUEUE.md"])
        queue = self.git("show", f"{head}:docs/QUEUE.md")
        self.assertEqual(plan.defects(queue)[-1], FACT)
        self.assertTrue(queue.endswith(
            "- store: a count written as `3.0` is refused, though it is a "
            "whole\n  number.\n- store: its doc does not say that a count "
            "is read back as text, which\n  cost store-2 40 steps\n"))
        # Closed again, what was written the first time stands.
        said = json.loads(self.close("ask=another", "--json")[0])
        self.assertEqual(said["proposals"], {"queue": [FACT],
                                             "ask": [CHANGE]})
        self.assertEqual(len(self.held("pulls")), 1)
        # It lands by the gate, between runs.
        self.checks(head, base.GREEN)
        self.assertIn("is merged into main", self.nisse(
            "land", str(pull["number"]), "--setup")[0])

    def test_a_close_branch_that_holds_more_than_docs_does_not_land(self):
        self.close(f"queue={FACT}")
        pull = self.held("pulls")[-1]
        # Something else pushed to the close's branch, unseen.
        other = self.clone()
        self.git("fetch", "-q", "origin", "nisse/close-7", at=other)
        self.git("checkout", "-q", "FETCH_HEAD", at=other)
        head = self.commit(other, "tally/store.py", "gone = True\n",
                           push="nisse/close-7")
        self.checks(head, base.GREEN)
        said = self.nisse("land", str(pull["number"]), "--setup", code=1)
        self.assertIn("its branch nisse/close-7 changes tally/store.py, "
                      "and `nisse answer` and `nisse run close` write only "
                      "module docs, the index and the queue there",
                      "\n".join(said))
        self.assertFalse(self.held("pulls")[-1]["merged"])

    def test_a_line_the_queue_has_already_opens_nothing(self):
        line = "store: a count written as `3.0` is refused, though it is " \
               "a whole number."
        said = json.loads(self.close(f"queue={line}", "--json")[0])
        self.assertEqual((said["pr"], self.held("pulls")), (None, []))
        self.assertEqual(said["proposals"]["queue"], [line])

    def test_what_it_is_given_is_held_to_its_form(self):
        for args, rule in (
                (["queue=no module named here"], "the line for the queue "
                 "`no module named here` does not name its module first"),
                (["queue=clock: it is slow"], "names `clock`, which is no "
                 "module of this project"),
                ([f"ask={n}" for n in "abcd"], "it was given 4 proposals, "
                 "and the analyst gives at most 3"),
                (["published=a", "published=b"], "`published=b` is not a "
                 "field with its value, given once"),
                (["ask= "], "`ask=` is not a field with its value"),
                (["queue=store: TODO say more"], "`queue=store: TODO say "
                 "more` holds a word that the docs check reads as a gap")):
            self.stops(self.close(*args, code=2), "nisse run close", rule,
                       "")
        self.assertEqual(self.writes(), [])
        self.assertEqual(self.held("issues")[0]["state"], "open")

if __name__ == "__main__":
    unittest.main()
