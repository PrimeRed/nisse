"""adapt: the skill that brings what exists into line.

The skill is prose, so most of these tests hold its shape: what
Claude Code reads of it, and that every command, setting, field and
step of CI it names is one the kit has. What it installs is tried
for real: the kit's tar, made as adapt's doc says, put over a copy of
Tally, and the kit's checksums kept where a project has a settings
file of its own. Whether adopt leaves antikron as it says is the
Phase 3 trial's to prove.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks as helper  # noqa: E402
import test_toolkit as base  # noqa: E402
import docs_check  # noqa: E402
import kit  # noqa: E402
import land  # noqa: E402

REPO = helper.REPO
FOLDER = REPO / "skills" / "nisse-adapt"
SKILL = FOLDER / "SKILL.md"
ADOPT = FOLDER / "adopt.md"
DOC = REPO / "docs" / "modules" / "adapt.md"
TAR = "skills/nisse-adapt/kit.tar"
# How the kit's tar is made at packaging, as adapt's doc gives it.
PACK = f"tar -cf {TAR} --exclude=__pycache__ -C kit ."

# A subcommand named as `tools/nisse/nisse <word>`.
COMMAND = re.compile(r"tools/nisse/nisse ([a-z][a-z-]*)")
# What the owner says to open the skill (adapt's Interface).
PHRASES = ("adapt this project", "adopt the nisse here", "shelve this",
           "check this project up", "re-plan", "upgrade the kit")
# The levels of adapt's Behaviour, in its order.
LEVELS = ["Adopt", "Shelve", "Align", "Convert", "Re-plan", "Upgrade"]


def text(path):
    return path.read_text(encoding="utf-8")


def rows(body, head):
    """The first cell of each row of the table whose heading row opens
    with `head`, without its backticks."""
    lines = body.split("\n")
    at = next(number for number, line in enumerate(lines)
              if line.strip().startswith(f"| {head} |"))
    found = []
    for line in lines[at + 2:]:
        if not line.strip().startswith("|"):
            break
        found.append(line.strip().split("|")[1].strip())
    return found


def fenced(body, language):
    """The text of each fenced block of that language."""
    return re.findall(rf"^```{language}\n(.*?)^```", body, re.M | re.S)


class Skill(unittest.TestCase):
    """skills/nisse-adapt/SKILL.md"""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = helper.front(SKILL)
        cls.body = "\n".join(cls.lines)

    def test_it_is_named_as_its_folder_and_says_what_it_is_for(self):
        self.assertEqual(self.fields["name"], FOLDER.name)
        self.assertIn("project that already exists",
                      self.fields["description"])

    def test_its_description_holds_what_the_owner_says(self):
        for phrase in PHRASES:
            self.assertIn(f'"{phrase}"', self.fields["description"])
            self.assertIn(f'"{phrase}"', " ".join(text(DOC).split()))

    def test_its_description_keeps_a_helper_and_a_keeper_out(self):
        self.assertIn("Never for a helper of the nisse, and never for a "
                      "conversation that keeps a run",
                      self.fields["description"])

    def test_the_helper_and_the_keeper_send_their_way_here(self):
        self.assertIn("`nisse-adapt`", text(helper.SKILL))
        self.assertIn("`nisse-adapt` for one that exists",
                      text(REPO / "skills" / "nisse" / "SKILL.md"))

    def test_it_is_under_200_lines(self):
        self.assertLess(len(text(SKILL).split("\n")), 200)

    def test_it_has_a_row_for_every_level_of_the_design(self):
        self.assertEqual(rows(self.body, "Level"), LEVELS)
        self.assertEqual(rows(text(DOC), "Level"), LEVELS)

    def test_only_adopt_is_built_and_it_points_to_its_file(self):
        lines = [line for line in self.body.split("\n")
                 if line.startswith("| ") and line.split("|")[1].strip()
                 in LEVELS]
        built = {line.split("|")[1].strip(): line.split("|")[4].strip()
                 for line in lines}
        self.assertEqual(built.pop("Adopt"), "yes: read [`adopt.md`](adopt.md)")
        self.assertEqual(set(built.values()), {"later"})
        self.assertIn('A level marked "later" is not built yet', self.body)

    def test_it_lands_through_the_gate_whatever_the_project_says(self):
        self.assertIn("The one exception is how this work lands: through "
                      "a pull request and `tools/nisse/nisse land --setup`",
                      " ".join(self.body.split()))

    def test_every_question_is_a_tap_question(self):
        self.assertIn("**Every question is a tap question** "
                      "(`AskUserQuestion`)", self.body)
        self.assertIn("never \"1a, 2c\"", self.body)

    def test_it_reads_the_checks_of_main_as_the_keeper_does(self):
        call = "commits/main/check-runs"
        self.assertIn(call, self.body)
        self.assertIn(call, text(REPO / "skills" / "nisse" / "SKILL.md"))

    def test_every_file_it_points_to_is_beside_it(self):
        linked = set(re.findall(r"\]\(([^)]+)\)", self.body))
        self.assertEqual(linked, {ADOPT.name})
        for name in linked:
            self.assertTrue((FOLDER / name).is_file(), name)

    def test_the_folder_holds_what_is_uploaded_but_the_kit(self):
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()
                                if path.name != "kit.tar"),
                         ["SKILL.md", "adopt.md"])
        ignored = subprocess.run(["git", "check-ignore", "-q", TAR],
                                 cwd=REPO)
        self.assertEqual(ignored.returncode, 0, "git keeps kit.tar")

    def test_no_line_of_prose_runs_past_72_characters(self):
        for file in (SKILL, ADOPT):
            body = re.sub(r"^```.*?^```", "", text(file), flags=re.M | re.S)
            for number, line in enumerate(body.split("\n"), 1):
                if line.strip().startswith(("|", "`")) \
                        or line.startswith("description: "):
                    continue
                self.assertLessEqual(len(line), 72, f"{file.name}:{number}")

    def test_it_has_no_em_dash(self):
        for file in (SKILL, ADOPT):
            self.assertNotIn("—", text(file))


class Adopt(unittest.TestCase):
    """skills/nisse-adapt/adopt.md"""

    @classmethod
    def setUpClass(cls):
        cls.body = text(ADOPT)

    def test_every_command_it_names_is_the_kits(self):
        named = set(COMMAND.findall(text(SKILL) + self.body))
        self.assertEqual(named, {"check", "done-checks", "manifest", "index",
                                 "land", "status"})
        self.assertLessEqual(named, helper.subcommands())

    def test_its_header_is_one_the_docs_check_reads_whole(self):
        block, = fenced(self.body, "yaml")[:1]
        fields, _, problems = docs_check.read(block)
        self.assertEqual(problems, [])
        self.assertEqual(set(fields), {*docs_check.FIELDS, "approved"})

    def test_it_says_where_each_field_is_read_from(self):
        named = {name.strip("` ") for row in rows(self.body, "Field")
                 for name in row.split(",")}
        self.assertEqual(named, {*docs_check.FIELDS, "approved"})

    def test_it_gives_every_state_a_module_can_be_in(self):
        row = next(line for line in self.body.split("\n")
                   if line.startswith("| `state` |"))
        self.assertEqual(re.findall(r"`(\w+)`", row)[1:],
                         docs_check.STATES)

    def test_it_writes_every_setting_the_docs_check_reads(self):
        for name in docs_check.SETTINGS:
            self.assertIn(f"`{name}`", self.body, name)

    def test_the_two_steps_of_ci_are_named_as_land_finds_them(self):
        steps = re.findall(r"- name: (.+)\n +run: (.+)",
                           "".join(fenced(self.body, "yaml")))
        self.assertEqual(tuple(name for name, _ in steps), land.STEPS)
        for name, command in steps:
            self.assertEqual(command, "tools/nisse/" + name)
        self.assertIn("`fetch-depth: 0`", self.body)

    def test_it_lands_through_the_gate_with_the_owner_present(self):
        self.assertIn("`tools/nisse/nisse land <pr> --setup`", self.body)
        self.assertIn("never `main`", self.body)

    def test_it_changes_only_what_the_design_allows_and_asks_the_rest(self):
        allowed = re.search(r"## What adopt may change\n(.*?)\n## ",
                            self.body, re.S).group(1)
        self.assertEqual(re.findall(r"^(\d)\. ", allowed, re.M),
                         list("123456"))
        self.assertIn("the last two only with a yes for each", allowed)
        self.assertIn("(D43)", allowed)
        for written in ("the kit", "the headers", "`docs/NISSE.md`",
                        "the index", "the shelf"):
            self.assertIn(written, " ".join(allowed.split()))
        self.assertIn("D43", text(REPO / "docs" / "PLAN.md"))

    def test_it_installs_the_kit_from_beside_itself(self):
        self.assertIn("`kit.tar`, in the folder this skill was loaded from",
                      self.body)
        self.assertIn("`tar -xf <that folder>/kit.tar -C <the project>`",
                      self.body)
        self.assertIn(f"`{PACK}`", " ".join(text(DOC).split()))

    def test_it_asks_for_the_two_settings_on_github(self):
        self.assertIn("**Automatically delete head branches**", self.body)
        self.assertIn("**A rule on main**", self.body)
        self.assertIn("(D38)", self.body)


class Install(unittest.TestCase):
    """The kit's tar, made as adapt's doc says, put over a project."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.archive = Path(folder.name) / "kit.tar"
        subprocess.run(shlex.split(PACK.replace(TAR, str(self.archive))),
                       cwd=REPO, check=True)
        self.root = Path(folder.name) / "tally"
        shutil.copytree(base.FIXTURE, self.root, ignore=base.BYTECODE)

    def tar(self, *args):
        return subprocess.run(["tar", *args, "-f", str(self.archive), "-C",
                               str(self.root)], check=True,
                              capture_output=True, text=True).stdout

    def nisse(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(self.root / "tools/nisse/nisse"),
             *args], cwd=self.root, capture_output=True, text=True,
            env=base.ENV)

    def test_it_holds_the_kit_and_nothing_else(self):
        held = {os.path.normpath(name) for name in self.tar("-t").split()}
        wanted = {path.relative_to(helper.KIT).as_posix()
                  for path in helper.KIT.rglob("*")
                  if "__pycache__" not in path.parts}
        self.assertEqual(held - {"."}, wanted)

    def test_put_over_a_project_the_kit_holds_to_its_checksums(self):
        self.tar("-x")
        self.assertEqual(kit.verify(self.root), [])
        self.assertTrue(os.access(self.root / "tools/nisse/nisse", os.X_OK))
        self.assertFalse(list(self.root.rglob("__pycache__")))

    def test_a_settings_file_of_the_projects_keeps_all_it_had(self):
        own = {"permissions": {"allow": ["Bash(make:*)"]},
               "env": {"WATCH": "1"}}
        settings = self.root / ".claude" / "settings.json"
        settings.parent.mkdir()
        settings.write_text(json.dumps(own), encoding="utf-8")
        listed = self.tar("-t").split()
        self.assertIn("./.claude/settings.json", listed)
        # As adopt says: the kit's permissions and hooks are added, and
        # nothing of the project's is taken out.
        theirs = json.loads(text(helper.SETTINGS))
        self.tar("-x", "--exclude=./.claude/settings.json")
        merged = dict(own, hooks=theirs["hooks"], permissions={
            "allow": own["permissions"]["allow"]
            + theirs["permissions"]["allow"]})
        settings.write_text(json.dumps(merged, indent=2), encoding="utf-8")
        self.assertEqual([file for file, _ in kit.verify(self.root)],
                         [".claude/settings.json"])
        run = self.nisse("manifest")
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertEqual(kit.verify(self.root), [])
        self.assertIn(".claude/settings.json",
                      text(self.root / kit.MANIFEST))
        self.assertEqual(json.loads(text(settings))["env"], own["env"])


if __name__ == "__main__":
    unittest.main()
