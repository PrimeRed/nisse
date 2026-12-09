"""helper: what a project's repository gives a helper.

The skill, the reviewer and the list of commands a helper runs unasked
are prose and settings, so these tests hold their shape: what Claude
Code reads of each, and what the kit's scripts and the helper's first
message count on. Whether a helper lands a slice with them is the
Phase 2 trial's to prove. The hooks' own tests arrive with the hooks.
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
import decide  # noqa: E402

# A subcommand the skill names as `tools/nisse/nisse <word>`.
COMMAND = re.compile(r"tools/nisse/nisse ([a-z][a-z-]*)")
# The two the skill names that the kit does not have yet: `toolkit` 5
# builds them. Until then the kit answers that they are not in it.
TO_COME = {"park", "blocked"}
# A finding, as the reviewer writes one: its number, its rating, what
# it is about, and its file and line.
FINDING = re.compile(r"\d+\. (high|medium|low), "
                     r"(acceptance \d+|rule|correctness), `[^`:]+:\d+`: \S")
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
        have = subcommands()
        self.assertEqual(named - have, TO_COME & named)
        # When `toolkit` 5 has built these two, this line says to take
        # them out of TO_COME.
        self.assertFalse(TO_COME & have)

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

    def test_it_says_the_accounts_skills_are_not_for_a_helper(self):
        for name in ("`nisse`", "`nisse-start`", "`nisse-adapt`"):
            self.assertIn(name, self.body)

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

    def test_it_is_told_the_three_things_to_look_for(self):
        for word in ("Acceptance", "Rules", "Correctness"):
            self.assertRegex(self.body, rf"(?m)^\d\. \*\*{word}")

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

    def test_it_names_no_hook_before_the_hooks_are_built(self):
        # A hook whose script is not there fails in every session.
        hooks = TOOLS / "hooks"
        if not hooks.is_dir():
            self.assertNotIn("hooks", self.settings)

    def test_it_ends_as_a_text_file_does(self):
        self.assertTrue(SETTINGS.read_text(encoding="utf-8").endswith("}\n"))


if __name__ == "__main__":
    unittest.main()
