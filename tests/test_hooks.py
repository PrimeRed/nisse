"""helper: what a project's repository gives a helper.

The skill, the reviewer and the settings are prose and settings, so
the first tests hold their shape: what Claude Code reads of each, and
what the kit's scripts and the helper's first message count on. The
hooks are run as Claude Code runs them, on Tally with the kit
installed, with GitHub as the toolkit's tests stand it in: the Stop
hook, the session-start hook, and the SubagentStop hook with the
review record `nisse finish` asks for. Whether a helper lands a slice
with all of it is the Phase 2 trial's to prove.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KIT = REPO / "kit"
TOOLS = KIT / "tools" / "nisse"
SKILL = KIT / ".claude" / "skills" / "nisse-helper" / "SKILL.md"
REVIEWER = KIT / ".claude" / "agents" / "nisse-reviewer.md"
SETTINGS = KIT / ".claude" / "settings.json"

sys.dont_write_bytecode = True      # These tests leave no bytecode.
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(REPO / "tests"))
import session  # noqa: E402
import slicing  # noqa: E402
import decide  # noqa: E402
import test_landing as landing  # noqa: E402
import test_toolkit as base  # noqa: E402
from test_measure import Record  # noqa: E402

# A subcommand the skill names as `tools/nisse/nisse <word>`.
COMMAND = re.compile(r"tools/nisse/nisse ([a-z][a-z-]*)")
# A finding, as the reviewer writes one: its number, its rating, what
# it is about, and its file and line.
FINDING = re.compile(r"\d+\. (high|medium|low), "
                     r"(acceptance \d+|rule|design|correctness), `[^`:]+:\d+`: \S")
# What starts a value that YAML reads as more than words.
MORE_THAN_WORDS = tuple("[{\"'|>*&!%@`#")


def front(path):
    """A file's front matter, as {field: value}, and the lines below
    it. Each field is one line of plain words, as these files keep it:
    anything else fails here, before a session reads it otherwise."""
    lines = path.read_text(encoding="utf-8").split("\n")
    assert lines[0] == "---", f"{path.name} does not open with front matter"
    end = lines.index("---", 1)
    fields = {}
    for line in lines[1:end]:
        name, colon, value = line.partition(": ")
        assert colon and re.fullmatch(r"[a-z][a-z_-]*", name), line
        assert name not in fields, f"{name} is given twice"
        assert value == value.strip() and value, line
        assert not value.startswith(MORE_THAN_WORDS), line
        assert ": " not in value and " #" not in value, (
            f"YAML would not read the {name} of {path.name} as words: "
            "take the colon or the hash out of it")
        fields[name] = value
    return fields, lines[end + 1:]


def subcommands():
    run = subprocess.run(
        [sys.executable, "-B", str(TOOLS / "nisse"), "help", "--json"],
        capture_output=True, text=True, cwd=REPO)
    return set(json.loads(run.stdout)["subcommands"])


class Skill(unittest.TestCase):
    """.claude/skills/nisse-helper/SKILL.md"""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = front(SKILL)
        cls.body = "\n".join(cls.lines)

    def test_it_is_named_as_its_folder_and_says_what_it_is_for(self):
        self.assertEqual(set(self.fields), {"name", "description"})
        self.assertEqual(self.fields["name"], SKILL.parent.name)
        self.assertEqual(self.fields["name"], "nisse-helper")

    def test_its_description_uses_the_first_messages_own_words(self):
        # A helper opens the skill because its description fits what
        # the first message called it. The two must not drift apart.
        words = "a helper of the nisse"
        self.assertIn(words, decide.MESSAGE)
        self.assertIn(words, self.fields["description"])

    def test_its_description_is_listed_whole(self):
        # Claude Code cuts a skill's listing at 1,536 characters.
        self.assertLess(len(self.fields["description"]), 600)

    def test_its_description_keeps_other_conversations_out(self):
        said = self.fields["description"]
        self.assertIn("Not for", said)
        self.assertIn("owner", said)
        self.assertIn("keeper", said)

    def test_it_is_short(self):
        self.assertLessEqual(len(self.lines), 120)

    def test_it_gives_the_four_commands_exactly(self):
        for name in ("begin", "finish", "park", "blocked"):
            self.assertIn(f"`tools/nisse/nisse {name}", self.body, name)

    def test_every_command_it_names_is_the_kits(self):
        named = set(COMMAND.findall(self.body))
        self.assertEqual(named - subcommands(), set())
        self.assertEqual(named, {"begin", "finish", "park", "blocked"})

    def test_it_never_names_what_only_the_keeper_runs(self):
        for name in ("land", "open", "next", "run", "manifest"):
            self.assertNotIn(name, COMMAND.findall(self.body))
            self.assertNotRegex(self.body, rf"`(nisse )?{name}\b")

    def test_the_diff_it_has_written_is_whole_and_leaves_no_file(self):
        """The review's one command, run as the skill gives it: on a
        slice's branch with a changed file, a new one in a new folder,
        one deleted and one that git ignores."""
        command, = re.findall(r"^ +`(git add -N .+)`$", self.body, re.M)
        where = re.search(r"--output=(\S+)", command)[1]
        self.assertIn(where.rpartition("/")[2], self.body)
        with tempfile.TemporaryDirectory() as folder:
            def git(*args):
                return subprocess.run(
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t",
                     *args], cwd=folder, check=True, capture_output=True,
                    text=True).stdout

            git("init", "-q", "-b", "main")
            for name, text in (("kept.txt", "one\n"), ("gone.txt", "x\n"),
                               (".gitignore", "*.log\n")):
                Path(folder, name).write_text(text)
            git("add", "-A")
            git("commit", "-q", "-m", "main")
            git("update-ref", "refs/remotes/origin/main", "HEAD")
            git("checkout", "-q", "-b", "nisse/x-1")
            Path(folder, "kept.txt").write_text("one\ntwo\n")
            Path(folder, "gone.txt").unlink()
            Path(folder, "new").mkdir()
            Path(folder, "new", "made.txt").write_text("made\n")
            Path(folder, "build.log").write_text("noise\n")
            subprocess.run(command, shell=True, cwd=folder, check=True,
                           capture_output=True)
            diff = Path(folder, where).read_text()
            for line in ("+two", "+made", "+++ b/new/made.txt",
                         "--- a/gone.txt"):
                self.assertIn(f"\n{line}\n", diff)
            self.assertNotIn("build.log", diff)
            # Nothing new for git to see, and so nothing for `finish`
            # to commit or for the platform's own Stop hook to find.
            self.assertEqual(
                [line[3:] for line in git("status", "--porcelain",
                                          "-uall").splitlines()],
                ["gone.txt", "kept.txt", "new/made.txt"])

    def test_it_calls_the_reviewer_by_its_name(self):
        self.assertIn(f"`{front(REVIEWER)[0]['name']}`", self.body)

    def test_it_gives_the_reviewer_the_runs_setting_for_choices(self):
        # The brief gives it on a line of its own: the first landing's
        # reviewers were not told it (trials/first-landing.md, 5).
        self.assertTrue(slicing.CHOICES)
        self.assertIn("the brief's `Choices` line", " ".join(
            self.body.split()))

    def test_it_says_which_front_matter_a_slice_may_change(self):
        said = " ".join(self.body.split())
        for field in ("`done_check`", "`connectors`", "`depends`",
                      "`files`", "`sources`", "`approved`", "`affects:`"):
            self.assertIn(field, said)

    def test_it_designs_and_builds_to_the_five_principles(self):
        # D49: in a design, the Interface and its seams; in code, the
        # five, and among what is always done.
        said = " ".join(self.body.split())
        for words in ("**The five principles (SOLID)**, in a design and in "
                      "code", "one job to each module, file and function",
                      "behaviour added at a seam, not by editing what others "
                      "rely on", "a stand-in keeps the whole contract",
                      "each user gets the narrowest interface",
                      "higher-level code depends on interfaces, never on a "
                      "lower part's insides"):
            self.assertIn(words, said)
        design = " ".join(re.findall(r"^\| design \|(.+)\|$", self.body,
                                     re.M))
        self.assertIn("Its Interface is the narrowest each user needs, and "
                      "names its seams", design)
        always, = re.findall(r"^\| Always \|(.+)\|$", self.body, re.M)
        self.assertIn("keep the five principles", always)

    def test_it_has_each_command_run_alone(self):
        # A pipe hides the exit code a stop is told by.
        self.assertIn("as written and alone", " ".join(self.body.split()))

    def test_it_says_the_accounts_skills_are_not_for_a_helper(self):
        for name in ("`nisse`", "`nisse-start`", "`nisse-adapt`"):
            self.assertIn(name, self.body)

    def test_it_has_the_owners_questions_looked_for_before_any_build(self):
        # The first helper of antikron's `power` 2 built 1,051 lines and
        # only then parked, on a question its design left open: $14.52
        # that landed nothing (trials/phase-3.md, finding 2).
        heads = [line[3:] for line in self.lines if line.startswith("## ")]
        self.assertLess(heads.index("Before you build"),
                        heads.index("The work"))
        part = self.body.split("## Before you build\n")[1].split("\n## ")[0]
        said = " ".join(part.split())
        for words in ("before any code", "the boundaries below park",
                      "the brief's `Choices` line", "`park`",
                      "with nothing built", "a look parks it"):
            self.assertIn(words, said)
        # A design slice that writes a design asks the owner instead.
        self.assertIn("asks it as an open question", said)
        # On the Freezer List, store 3 built 362 lines before it parked
        # on a fault line's words; the owner agreed on 14 December 2026
        # that each line shown is looked for first.
        self.assertIn("what a person sees, the words of each line shown "
                      "among them", said)
        # A look's brief says the same of a look.
        self.assertIn("A question for the owner parks the module",
                      slicing.LOOK_MAY)

    def test_a_design_lists_every_line_a_person_sees_for_the_owner(self):
        # On the Freezer List three build slices parked on the words of
        # a fault line no design had listed; the owner agreed on 14
        # December 2026 that designs list them and ask their words.
        design = " ".join(re.findall(
            r"^\| design \|(.+)\|$", self.body, re.M))
        for words in ("lists every line it shows them",
                      "fault lines among them", "in the words they will read",
                      "one open question that blocks the build"):
            self.assertIn(words, design)
        reviewer = " ".join((REPO / "kit" / ".claude" / "agents"
                             / "nisse-reviewer.md").read_text(
                                 encoding="utf-8").split())
        self.assertIn("lists every line it shows, fault lines among them",
                      reviewer)

    def test_every_project_file_it_names_is_one_a_project_has(self):
        named = set(re.findall(r"`((?:docs/)?[A-Z]+\.md)`", self.body))
        self.assertLessEqual({"docs/QUEUE.md"}, named)
        for file in named:
            with self.subTest(file):
                self.assertTrue(
                    (REPO / "templates" / Path(file).name).is_file())


class Reviewer(unittest.TestCase):
    """.claude/agents/nisse-reviewer.md"""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = front(REVIEWER)
        cls.body = "\n".join(cls.lines)

    def test_it_is_named_as_its_file(self):
        self.assertEqual(self.fields["name"], REVIEWER.stem)
        self.assertEqual(self.fields["name"], "nisse-reviewer")
        self.assertIn("description", self.fields)

    def test_its_tools_only_read(self):
        # With no list a subagent has every tool, so the list is there.
        tools = {tool.strip() for tool in self.fields["tools"].split(",")}
        self.assertEqual(tools, {"Read", "Grep", "Glob"})

    def test_it_runs_on_the_runs_own_model(self):
        self.assertEqual(self.fields["model"], "inherit")

    def test_it_has_no_field_claude_code_does_not_read(self):
        self.assertEqual(set(self.fields),
                         {"name", "description", "tools", "model"})

    def test_it_is_told_the_four_things_to_look_for(self):
        for word in ("Acceptance", "Rules", "Correctness", "Design"):
            self.assertRegex(self.body, rf"(?m)^\d\. \*\*{word}")

    def test_it_finds_a_break_of_the_five_principles(self):
        # The owner's decision of 19 December 2026 (D49): the nisse
        # designs and builds to SOLID, and the review finds a break.
        said = " ".join(self.body.split())
        for words in ("the five principles (SOLID)",
                      "a second job for a module, file or function",
                      "where a seam would take it",
                      "a stand-in that accepts or promises less",
                      "a user tied to more than it uses",
                      "code reaching past an interface",
                      "In a design, an Interface wider than needed",
                      "`rule`, `design` or `correctness`",
                      "or a design break"):
            self.assertIn(words, said)

    def test_it_reads_the_rules_and_the_module_doc(self):
        self.assertIn("`docs/RULES.md`", self.body)
        self.assertIn("module doc", self.body)

    def test_its_answer_opens_with_a_line_a_script_can_read(self):
        self.assertIn("\nFindings: <n>\n", self.body)
        self.assertIn("\nFindings: 0\n", self.body)
        self.assertIn("\nNo review: <why>\n", self.body)

    def test_each_finding_it_shows_has_the_form_a_script_can_read(self):
        shown = re.findall(r"^\d+\. (?!\*\*).*$", self.body, re.M)
        self.assertEqual(len(shown), 2)
        for line in shown:
            self.assertRegex(line, FINDING)

    def test_it_is_told_the_runs_setting_for_choices(self):
        said = " ".join(self.body.split())
        self.assertIn("the run's setting for choices about what a person "
                      "sees, as the brief's `Choices` line says it", said)
        self.assertIn("a choice about what a person sees taken and logged, "
                      "where the run parks such a choice or the setting was "
                      "not given", said)
        # The brief's line says which, in words the reviewer can match.
        self.assertTrue(slicing.CHOICES["park"].startswith(
            "this run parks a choice about what the user sees"))

    def test_its_line_is_the_sources_and_not_the_diffs(self):
        self.assertIn("the line of the file as the checkout has it, never a "
                      "line of the diff's file", " ".join(self.body.split()))

    def test_a_design_slice_may_set_its_own_done_check(self):
        self.assertRegex(self.body, r"`done_check` changed, other than by "
                         r"a design\s+slice of\s+that module")

    def test_each_finding_is_rated(self):
        for rating in ("high", "medium", "low"):
            self.assertRegex(self.body, rf"\*\*{rating}\*\*")

    def test_it_is_short(self):
        self.assertLessEqual(len(self.lines), 80)


class Settings(unittest.TestCase):
    """.claude/settings.json"""

    @classmethod
    def setUpClass(cls):
        cls.settings = json.loads(SETTINGS.read_text(encoding="utf-8"))

    def test_a_helper_runs_the_kit_git_and_the_rest_api_unasked(self):
        self.assertEqual(self.settings["permissions"], {"allow": [
            "Bash(tools/nisse/nisse:*)", "Bash(git:*)", "Bash(gh api:*)"]})

    def test_each_hook_is_the_kits_own_script_run_with_no_bytecode(self):
        hooks = self.settings["hooks"]
        self.assertEqual(set(hooks), set(session.HOOKS))
        for event, script in session.HOOKS.items():
            with self.subTest(event):
                group, = hooks[event]
                # No matcher: it runs for every one of its kind.
                self.assertEqual(set(group), {"hooks"})
                hook, = group["hooks"]
                self.assertEqual(hook["type"], "command")
                self.assertEqual(hook["command"], 'python3 -B '
                                 '"$CLAUDE_PROJECT_DIR/tools/nisse/hooks/'
                                 f'{script}"')
                self.assertTrue((TOOLS / "hooks" / script).is_file())

    def test_each_hook_has_time_for_its_work(self):
        limits = {event: group[0]["hooks"][0]["timeout"]
                  for event, group in self.settings["hooks"].items()}
        self.assertEqual(limits, {"SessionStart": 600, "Stop": 120,
                                  "SubagentStop": 60})
        # Each part has a time of its own, which ends before the hook's,
        # so that it says what took too long and the rest still counts.
        def seconds(script, name):
            return int(re.search(rf"^{name} = (\d+)", (
                TOOLS / "hooks" / script).read_text(), re.M)[1])
        self.assertLess(seconds("session_start.py", "STATUS")
                        + seconds("session_start.py", "LIMIT"),
                        limits["SessionStart"] - 10)
        self.assertLess(seconds("stop.py", "MEASURED"), limits["Stop"] - 30)

    def test_every_hook_script_is_on_the_kits_list(self):
        listed = (TOOLS / "MANIFEST").read_text(encoding="utf-8")
        for script in (TOOLS / "hooks").iterdir():
            self.assertIn(f"  tools/nisse/hooks/{script.name}\n", listed)

    def test_it_ends_as_a_text_file_does(self):
        self.assertTrue(SETTINGS.read_text(encoding="utf-8").endswith("}\n"))


UNFINISHED = ("nisse: you may not end your turn yet: the slice commands-1 "
              "is not finished, parked or reported blocked. Finish it with "
              "`tools/nisse/nisse "
              "finish`. A choice that is the owner's is parked with "
              "`tools/nisse/nisse park`, and a task or an environment that "
              "is broken is reported with `tools/nisse/nisse blocked`. Then "
              "end your turn.")
AGAIN = "Run `tools/nisse/nisse finish` again: it checks the work and pushes it"


class Stop(landing.OnASlice):
    """The Stop hook. A helper on its slice's branch ends its turn when
    its slice is finished, parked or reported, and not before."""

    def stop(self, active=False, me="session_h1", **given):
        """The hook, as Claude Code runs it when the helper's turn
        would end: its decision, or None where the turn may end."""
        code, said = self.hook("stop", self.work, me, stop_hook_active=active,
                               hook_event_name="Stop", **given)
        self.assertEqual(code, 0)
        return json.loads(said) if said.strip() else None

    def test_a_helper_that_has_not_finished_is_held(self):
        """1. Nothing finished, parked or reported: held."""
        self.assertEqual(self.stop(), {"decision": "block",
                                       "reason": UNFINISHED})

    def test_once_finish_has_pushed_the_turn_may_end(self):
        self.finish()
        self.assertIsNone(self.stop())
        # Run again, as the platform may, it says the same.
        self.assertIsNone(self.stop())

    def test_a_finish_cut_short_after_its_push_is_held(self):
        """1. Pushed, with no `pr` entry for the keeper: not finished."""
        self.github(refuse={"POST /issues/7/comments": [502, "Bad Gateway"]})
        self.finish(code=3)
        self.assertEqual(self.at("HEAD", self.work), self.head())
        self.assertEqual(self.stop(), {"decision": "block",
                                       "reason": UNFINISHED})
        self.github(refuse={})
        self.finish()
        self.assertIsNone(self.stop(active=True))

    def test_a_module_doc_the_helper_broke_does_not_lift_the_guard(self):
        """1. Main's docs name the slice, whatever the branch's say."""
        self.swap("docs/modules/commands.md", "\nslices:\n", "\nslices: [\n")
        self.assertEqual(self.stop(), {"decision": "block",
                                       "reason": UNFINISHED})

    def test_work_made_after_the_push_is_held_until_it_is_pushed(self):
        """1. Work that is not pushed: held."""
        self.finish()
        self.put("tally/commands.py", landing.CODE + "# later\n")
        said = self.stop()["reason"]
        self.assertTrue(said.startswith(
            "nisse: you may not end your turn yet: the checkout has work "
            "that is not committed, made since `tools/nisse/nisse finish` "
            f"pushed {self.head()[:7]}. {AGAIN}."), said)
        self.git("commit", "-q", "-am", "later", at=self.work)
        said = self.stop(active=True)["reason"]
        self.assertIn(f"this checkout is at {self.at('HEAD', self.work)[:7]},"
                      f" and `tools/nisse/nisse finish` pushed "
                      f"{self.head()[:7]}. {AGAIN}", said)
        self.finish()
        self.assertIsNone(self.stop(active=True))

    def test_a_parked_slice_may_end(self):
        self.helper("park", "Should `add` print the new count?",
                    "Yes (recommended): a person sees it took",
                    "No: the shell's habit", "undo=yes")
        self.assertIsNone(self.stop())

    def test_a_park_cut_short_after_its_push_is_held(self):
        asked = ("park", "Should `add` print the new count?",
                 "Yes (recommended): a person sees it took",
                 "No: the shell's habit", "undo=yes")
        self.github(refuse={"POST /issues/7/comments": [502, "Bad Gateway"]})
        self.helper(*asked, code=3)
        self.assertEqual(self.stop(), {"decision": "block",
                                       "reason": UNFINISHED})
        self.github(refuse={})
        self.helper(*asked)
        self.assertIsNone(self.stop(active=True))

    def test_a_slice_reported_blocked_may_end(self):
        self.helper("blocked", "CI will not start")
        self.assertIsNone(self.stop())

    def test_a_slice_with_nothing_left_to_do_here_may_end(self):
        self.landed()
        self.assertIn("There is nothing here to finish",
                      "\n".join(self.finish(code=2)))
        self.assertIsNone(self.stop())

    def test_another_slices_word_does_not_count(self):
        self.helper("blocked", "CI will not start")
        self.git("checkout", "-q", "-b", "nisse/commands-2", at=self.work)
        self.assertEqual(self.stop()["reason"],
                         UNFINISHED.replace("commands-1", "commands-2"))

    def test_off_a_slices_branch_it_does_nothing(self):
        """2. Another branch, or one named for no slice: nothing, and
        nothing is asked of GitHub."""
        for branch in ("main", "nisse/answers", "nisse/nowhere-9"):
            with self.subTest(branch):
                self.git("checkout", "-q", "-B", branch, at=self.work)
                self.github(calls=[])
                self.assertIsNone(self.stop())
                self.assertEqual(self.held("calls"), [])

    def test_it_lets_the_turn_end_after_eight_blocks_in_a_row(self):
        self.assertTrue(self.stop(active=False))
        for _ in range(7):
            self.assertTrue(self.stop(active=True))
        self.assertIsNone(self.stop(active=True))
        # The next turn's stop starts a count of its own.
        self.assertTrue(self.stop(active=False))
        self.assertTrue(self.stop(active=True))

    def test_every_stop_measures_the_helpers_work(self):
        record = Record(self.scratch / "claude").request().write()
        self.github(calls=[])
        self.stop(transcript_path=str(record))
        body = self.pull()["body"]
        self.assertIn("## What the helper's work has cost so far", body)
        self.assertIn("| Steps | 1 |", body)
        kept = json.loads((self.scratch / "nisse-session_h1"
                           / "measure.json").read_text())
        self.assertEqual(kept["steps"], 1)

    def test_it_leaves_nothing_in_the_checkout(self):
        before = self.checkout(self.work)
        self.stop()
        self.stop(active=True)
        self.assertEqual(self.checkout(self.work), before)
        self.assertEqual(list(self.work.rglob("__pycache__")), [])


class SessionStart(base.InARun):
    """The session-start hook: every conversation begins with the state
    in view and a working checkout."""

    SETUP = "echo ready >> setup.log"

    def setup(self, command):
        self.edit("docs/NISSE.md", 'setup: ""', f"setup: {command}")
        self.write(".gitignore", "setup.log\n")

    def test_it_prints_the_status(self):
        said = self.started().split("\n")
        self.assertEqual(said, self.nisse("status"))

    def test_it_runs_the_setup_and_says_so(self):
        self.setup(self.SETUP)
        said = self.started().split("\n")
        self.assertRegex(said[-1], r"^setup: ok, in [\d.]+ s$")
        self.assertEqual(said[:-1], self.nisse("status"))
        self.assertEqual((self.root / "setup.log").read_text(), "ready\n")

    def test_run_twice_it_leaves_the_checkout_as_one_run_did(self):
        """3. The setup runs once in a session, a resume included."""
        self.setup(self.SETUP)
        self.started()
        once = self.checkout()
        said = self.started(source="resume")
        self.assertEqual(said.split("\n")[-1],
                         "setup: ran already in this session.")
        self.assertEqual(self.checkout(), once)
        self.assertEqual((self.root / "setup.log").read_text(), "ready\n")
        # A session of its own readies its own checkout.
        self.started(session="session_other")
        self.assertEqual((self.root / "setup.log").read_text(),
                         "ready\nready\n")

    def test_a_failing_setup_is_said_and_tried_again_next_time(self):
        self.setup("echo broken >> setup.log; exit 3")
        said = self.started().split("\n")
        self.assertEqual(said[:len(self.nisse("status"))],
                         self.nisse("status"))
        self.assertIn("setup: `echo broken >> setup.log; exit 3` failed "
                      "(exit 3). Its last lines:", said)
        self.assertTrue(said[-1].startswith(
            "  Fix: it is the `setup` of docs/NISSE.md, which readies a "
            "fresh clone. Until it passes, the checks may not start here. "
            "All it printed: "), said[-1])
        self.started()
        self.assertEqual((self.root / "setup.log").read_text(),
                         "broken\nbroken\n")

    def test_it_marks_the_session_as_one_its_hooks_run_in(self):
        self.started()
        kept = json.loads((self.scratch / "nisse-session_test"
                           / "hooks.json").read_text())
        self.assertEqual(kept["source"], "startup")

    def test_a_session_given_no_id_of_its_own_takes_the_hooks(self):
        self.env.pop("CLAUDE_CODE_REMOTE_SESSION_ID")
        run = subprocess.run(
            [sys.executable, "-B", str(self.root / "tools" / "nisse" / "hooks"
                                       / "session_start.py")],
            input=json.dumps({"session_id": "abc-123", "source": "startup"}),
            cwd=self.root, capture_output=True, text=True,
            env=dict(self.env, CLAUDE_PROJECT_DIR=str(self.root)))
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        self.assertTrue((self.scratch / "nisse-abc-123" / "hooks.json")
                        .is_file())

    def test_what_it_prints_fits_what_the_platform_takes(self):
        self.setup("python3 -c \"print('x' * 200 + chr(10)) \" ; exit 1")
        self.assertLessEqual(len(self.started()), 10000)

    def test_it_leaves_nothing_in_the_checkout(self):
        before = self.checkout()
        self.started()
        self.assertEqual(self.checkout(), before)
        self.assertEqual(list(self.root.rglob("__pycache__")), [])


REVIEWED = """Findings: 1

1. medium, acceptance 2, `tally/commands.py:14`: an empty tally prints
   nothing. Print `Nothing counted yet.` as the line asks."""


class Review(landing.OnASlice):
    """The SubagentStop hook keeps the review, and `nisse finish` asks
    for it."""

    reviewing = False

    def refused(self, rule, fix):
        first = self.head()
        said = self.finish(code=1)
        self.assert_teaches(said, "review", rule, fix)
        self.assertEqual(said[-2:], [
            "The docs are put back as you had them.",
            "finish: stopped at the review. Nothing was committed or "
            "pushed."])
        self.assertEqual((self.head(), self.writes()), (first, []))
        self.assertIn("add and show\", size: S, state: todo}", (
            self.work / "docs/modules/commands.md").read_text())
        return said

    def test_an_answer_not_in_the_reviewers_form_is_no_review(self):
        """4. An empty answer, or one with no line `Findings: <n>`, is
        none: a reviewer that ended on a fault reviewed nothing."""
        for answer in ("", "Looks fine to me."):
            self.reviewed(self.work, "session_h1", answer=answer)
            self.refused("the newest review reviewed nothing: its answer has "
                         "no line in the reviewer's form, neither `Findings: "
                         "<n>` nor `No review:`", "Write the slice's whole "
                         "diff")
        # A line of its own before the form is let pass.
        self.reviewed(self.work, "session_h1",
                      answer="I read the diff.\n\n**Findings: 0**")
        self.assertEqual(self.told()["reviewed"], {"runs": 3, "findings": 0})

    def test_with_no_review_finish_refuses(self):
        """4. No review record."""
        self.refused("no review of this slice is recorded in this session",
                     "Write the slice's whole diff with `git add -N . && git "
                     "diff --merge-base origin/main --output=.git/nisse-"
                     "review.diff`, call the subagent `nisse-reviewer` on it "
                     "as your skill says")
        told = self.told(code=1)
        self.assertEqual((told["failed"], told["times"]), ("review", 2))

    def test_a_review_of_an_older_diff_is_refused_until_one_sees_it_all(self):
        """4. A record for an older diff: one without a file the work now
        changes."""
        self.reviewed(self.work, "session_h1")
        self.put("tally/later.py", "LATER = 1\n")
        self.refused("the newest review saw an older diff: the work now "
                     "changes tally/later.py, which that diff did not",
                     "Write the diff again with `git add -N . && git diff "
                     "--merge-base origin/main --output=.git/nisse-review."
                     "diff`, call `nisse-reviewer` on it once more")
        self.reviewed(self.work, "session_h1", answer=REVIEWED)
        self.finish()
        body = self.pull()["body"]
        self.assertIn("\n## The review\n\nThe kit's reviewer, "
                      "`nisse-reviewer`, was called 2 times on this slice. "
                      "Its last answer, on a diff of 4 files:\n\n```text\n"
                      + REVIEWED + "\n```\n", body)

    def test_fixes_to_what_the_review_saw_need_no_second_review(self):
        self.reviewed(self.work, "session_h1", answer=REVIEWED)
        self.put("tally/commands.py", landing.CODE + "# fixed\n")
        self.assertEqual(self.told()["reviewed"], {"runs": 1, "findings": 1})

    def test_a_review_that_reviewed_nothing_is_refused(self):
        self.reviewed(self.work, "session_h1",
                      answer="No review: the diff's file is empty.")
        self.refused("the newest review reviewed nothing: No review: the "
                     "diff's file is empty.", "Write the slice's whole diff")

    def test_a_review_with_no_diff_to_read_is_refused(self):
        self.reviewed(self.work, "session_h1", write=False)
        self.refused("the newest review reviewed nothing: the diff's file "
                     ".git/nisse-review.diff was missing or empty",
                     "Write the slice's whole diff")

    def test_a_review_in_another_session_does_not_count(self):
        """A helper that takes over a slice has its own reviewed."""
        self.reviewed(self.work, "session_h0")
        self.refused("no review of this slice is recorded in this session",
                     "Write the slice's whole diff")

    def test_another_subagent_is_no_review(self):
        self.git("add", "-N", ".", at=self.work)
        self.assertEqual(self.hook(
            "subagent_stop", self.work, "session_h1",
            hook_event_name="SubagentStop", agent_type="Explore",
            agent_id="a1", last_assistant_message="Findings: 0"), (0, ""))
        self.refused("no review of this slice is recorded in this session",
                     "Write the slice's whole diff")

    def test_the_record_holds_what_the_reviewer_was_given_and_said(self):
        self.git("add", "-N", ".", at=self.work)
        self.assertEqual(self.hook(
            "subagent_stop", self.work, "session_h1",
            hook_event_name="SubagentStop", agent_type="nisse-reviewer",
            agent_id="a7", last_assistant_message=REVIEWED,
            agent_transcript_path="/nowhere"), (0, ""))
        kept, = json.loads((self.scratch / "nisse-session_h1"
                            / "review.json").read_text())
        self.assertEqual(kept["paths"], [])         # No diff was written.
        subprocess.run(base.REVIEW_DIFF, shell=True, cwd=self.work,
                       check=True, capture_output=True)
        self.hook("subagent_stop", self.work, "session_h1",
                  hook_event_name="SubagentStop",
                  agent_type="nisse-reviewer", agent_id="a8",
                  last_assistant_message=REVIEWED)
        _, kept = json.loads((self.scratch / "nisse-session_h1"
                              / "review.json").read_text())
        diff = (self.work / ".git" / "nisse-review.diff").read_bytes()
        self.assertEqual(
            {key: kept[key] for key in ("slice", "agent", "paths",
                                        "reviewed", "findings", "answer")},
            {"slice": "commands-1", "agent": "a8", "paths": [
                "docs/modules/commands.md", "tally/commands.py",
                "tests/test_commands.py"], "reviewed": True, "findings": 1,
             "answer": REVIEWED})
        import hashlib
        self.assertEqual(kept["diff"], hashlib.sha256(diff).hexdigest())

    def test_an_answer_handed_back_is_kept(self):
        """A reviewer may answer with a `SubagentHandback` tool call, so
        its last message has no text (F14): its record has the answer."""
        subprocess.run(base.REVIEW_DIFF, shell=True, cwd=self.work,
                       check=True, capture_output=True)
        record = self.scratch / "agent-handback.jsonl"
        record.write_text("".join(json.dumps(entry) + "\n" for entry in [
            {"type": "assistant", "message": {"role": "assistant",
             "content": [{"type": "text", "text": "Reading the diff."}]}},
            {"type": "assistant", "message": {"role": "assistant",
             "content": [{"type": "tool_use", "id": "t1",
                          "name": "SubagentHandback",
                          "input": {"message": REVIEWED}}]}},
            {"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": "t1",
                 "content": "Report delivered to your caller."}]}}]))
        for given in ("", "Handing the review back."):
            self.hook("subagent_stop", self.work, "session_h1",
                      hook_event_name="SubagentStop",
                      agent_type="nisse-reviewer", agent_id="a9",
                      last_assistant_message=given,
                      agent_transcript_path=str(record))
        kept = json.loads((self.scratch / "nisse-session_h1"
                           / "review.json").read_text())
        self.assertEqual([(one["reviewed"], one["findings"], one["answer"])
                          for one in kept], [(True, 1, REVIEWED)] * 2)

    def test_off_a_slices_branch_nothing_is_kept(self):
        self.git("checkout", "-q", "-B", "main", at=self.work)
        self.reviewed(self.work, "session_h1")
        self.assertFalse((self.scratch / "nisse-session_h1"
                          / "review.json").exists())


if __name__ == "__main__":
    unittest.main()


class Garden(landing.OnASlice):
    """4. A garden slice is not reviewed (D9): `finish` asks for none."""

    reviewing = False

    def ground(self):
        self.on_main(("docs/modules/commands.md", "{id: 1, kind: build,",
                      "{id: 1, kind: garden,"))

    def test_it_finishes_with_no_review(self):
        said = self.told()
        self.assertEqual((said["reviewed"], said["pushed"]), (None, True))
        self.assertNotIn("## The review", self.pull()["body"])
