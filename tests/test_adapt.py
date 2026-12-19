"""adapt: the skill that brings what exists into line.

The skill is prose, so most of these tests hold its shape, as the
keeper's do: what Claude Code reads of it, and that every command,
setting, field and step name it gives is one the kit has. One class
tries what Adopt rests on, with no model: a project in a format of its
own takes the kit from the archive the skill is packed with, a header
on each module doc and settings of its own, and the kit's check passes
with every other file as it was. Whether a conversation adopts a
project with the skill is the Phase 3 trial's to prove.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks as helper  # noqa: E402
import test_keeper as keeper  # noqa: E402
import test_toolkit as base  # noqa: E402
import docs_check  # noqa: E402
import finish  # noqa: E402
import kit  # noqa: E402
import land  # noqa: E402
import repo  # noqa: E402

REPO = helper.REPO
FOLDER = REPO / "skills" / "nisse-adapt"
SKILL = FOLDER / "SKILL.md"
ADOPT = FOLDER / "adopt.md"
DOC = REPO / "docs" / "modules" / "adapt.md"

# What the owner says to open the skill.
PHRASES = ("adapt this project", "adopt the nisse here", "shelve this",
           "check this project up", "re-plan", "upgrade the kit")
# The levels, each with the slice of the module doc that builds it.
LEVELS = {"Adopt": 1, "Shelve": 2, "Align": 3, "Convert": 4, "Re-plan": 5,
          "Upgrade": 5}
# The commands an adoption runs, and those that are a run's alone.
ADOPTS = {"check", "index", "manifest", "land", "status"}
A_RUNS = {"begin", "finish", "park", "blocked", "next", "open", "log",
          "answer", "run open", "run close", "run take"}


def fenced(text, language):
    """Each block of a language that the text fences, as its lines."""
    return re.findall(rf"^```{language}\n(.*?)^```$", text, re.M | re.S)


def pack(archive):
    """The kit as the skill is packed with it: the nisse's `kit/` folder
    as one archive, Python's leavings left out."""
    subprocess.run(["tar", "-cf", str(archive), "--exclude=__pycache__",
                    "-C", str(base.KIT), "."], check=True)


class Skill(unittest.TestCase):
    """skills/nisse-adapt/SKILL.md, and adopt.md beside it."""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = helper.front(SKILL)
        cls.body = "\n".join(cls.lines)
        cls.adopt = ADOPT.read_text(encoding="utf-8")

    def test_it_is_named_as_its_folder_and_says_what_it_is_for(self):
        self.assertEqual(set(self.fields), {"name", "description"})
        self.assertEqual(self.fields["name"], FOLDER.name)
        self.assertEqual(self.fields["name"], "nisse-adapt")

    def test_its_description_holds_what_the_owner_says(self):
        for phrase in PHRASES:
            with self.subTest(phrase):
                self.assertIn(f'"{phrase}"', self.fields["description"])
                self.assertIn(f'"{phrase}"', self.body)

    def test_its_description_keeps_a_helper_and_a_keeper_out(self):
        said = self.fields["description"]
        self.assertIn("Never for a helper of the nisse, never for a keeper",
                      said)
        self.assertIn(f"a {repo.BRANCHES} branch", said)
        self.assertIn(f"`{repo.BRANCHES}` branch, this skill is not for "
                      "you", " ".join(self.body.split()))

    def test_the_helper_and_the_keeper_know_it_by_its_name(self):
        # The helper is told it is not for a helper; the keeper sends a
        # project that exists and has no kit to it.
        name = f"`{self.fields['name']}`"
        self.assertIn(name, helper.SKILL.read_text(encoding="utf-8"))
        self.assertIn(name, keeper.SKILL.read_text(encoding="utf-8"))

    def test_its_description_is_listed_whole(self):
        self.assertLess(len(self.fields["description"]), 700)

    def test_it_is_under_200_lines(self):
        self.assertLess(
            len(SKILL.read_text(encoding="utf-8").splitlines()), 200)

    def test_every_command_it_names_is_the_kits_and_an_adoptions(self):
        have = helper.subcommands()
        named = set(keeper.COMMAND.findall(self.body + self.adopt))
        self.assertLessEqual(named, have)
        self.assertLessEqual(ADOPTS, named)
        self.assertEqual(named & A_RUNS, set())

    def test_it_lands_only_as_start_and_adapt_do(self):
        # `land` without `--setup` is the keeper's, inside a run.
        for text in (self.body, self.adopt):
            for at in re.finditer(r"tools/nisse/nisse land", text):
                self.assertEqual(text[at.end():at.end() + 13],
                                 " <pr> --setup")

    def test_it_has_a_row_for_every_level_and_says_which_are_built(self):
        slices = {int(row["id"]): row["state"]
                  for row in docs_check.read(DOC.read_text(
                      encoding="utf-8"))[0]["slices"]}
        self.assertEqual(keeper.rows(self.body, "Level"), list(LEVELS))
        built = dict(zip(keeper.rows(self.body, "Level"),
                         keeper.cells(self.body, "Level", 3)))
        for level, one in LEVELS.items():
            with self.subTest(level):
                self.assertEqual(built[level], "yes" if slices[one] ==
                                 "landed" else "not yet")
                self.assertIn(level, DOC.read_text(encoding="utf-8"))

    def test_every_file_it_points_to_is_beside_it(self):
        for text in (self.body, self.adopt):
            for name in set(re.findall(r"\]\(([^)]+)\)", text)):
                self.assertTrue((FOLDER / name).is_file(), name)
        self.assertIn("](adopt.md)", self.body)

    def test_the_folder_holds_what_a_skill_is_uploaded_with(self):
        # The archive of the kit joins them when the skill is packed.
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()),
                         ["SKILL.md", "adopt.md"])
        self.assertIn("`kit.tar` beside this file", self.adopt)

    def test_no_line_of_prose_runs_past_72_characters(self):
        for file in (SKILL, ADOPT):
            code = False
            for number, line in enumerate(
                    file.read_text(encoding="utf-8").split("\n"), 1):
                code ^= line.startswith("```")
                if code or line.strip().startswith(("|", "`")) \
                        or line.startswith("description: "):
                    continue
                self.assertLessEqual(len(line), 72, f"{file.name}:{number}")

    def test_it_has_no_em_dash(self):
        for file in (SKILL, ADOPT):
            self.assertNotIn("—", file.read_text(encoding="utf-8"))


class Adopt(unittest.TestCase):
    """What adopt.md tells a conversation about the kit is the kit's."""

    @classmethod
    def setUpClass(cls):
        cls.text = ADOPT.read_text(encoding="utf-8")
        cls.header, = fenced(cls.text, "yaml")
        cls.settings, = fenced(cls.text, "markdown")

    def test_its_header_has_every_field_of_a_module_doc(self):
        fields, _, problems = docs_check.read(f"---\n{self.header}---\n")
        self.assertEqual(problems, [])
        self.assertEqual(set(fields), set(docs_check.FIELDS) | {"approved"})

    def test_its_settings_are_the_ones_the_docs_check_reads(self):
        fields, body, problems = docs_check.read(self.settings)
        self.assertEqual(problems, [])
        self.assertLessEqual(set(fields), set(docs_check.SETTINGS))
        for name in ("sections", "extra_sections", "limits",
                     "module_docs"):
            self.assertIn(name, fields)
        for name in fields:
            self.assertIn(f"**{name}**", self.text)
        template = (REPO / "templates" / "NISSE.md").read_text(
            encoding="utf-8")
        self.assertEqual(
            [title for title, _ in docs_check.sections(body)],
            [title for title, _ in docs_check.sections(template)])

    def test_its_example_meets_the_docs_check(self):
        # The header and the settings it shows, in a project of their
        # own: neither may teach a shape the check refuses.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "docs").mkdir()
            (root / "docs" / "NISSE.md").write_text(self.settings)
            fields = docs_check.read(self.settings)[0]
            docs = root / fields["module_docs"]
            docs.mkdir()
            body = "".join(f"\n## {title}\n\nWritten.\n" for title in
                           fields["sections"])
            (docs / "alarm.md").write_text(f"---\n{self.header}---\n{body}")
            for name in docs_check.read(f"---\n{self.header}---\n")[0][
                    "depends"]:
                # What it depends on, with the same header, depending on
                # nothing.
                lines = [f"module: {name}" if line.startswith("module:")
                         else "depends: []" if line.startswith("depends:")
                         else line for line in self.header.split("\n")]
                (docs / f"{name}.md").write_text(
                    "---\n" + "\n".join(lines) + "---\n" + body)
            found = docs_check.check(root, changed=[])
            self.assertEqual(found, [], docs_check.report(found)[0])

    def test_it_names_the_steps_the_gate_looks_for(self):
        for step in land.STEPS:
            self.assertIn(f"`{step}`", self.text)
            self.assertIn(f"`tools/nisse/{step}`", self.text)
        self.assertIn("`fetch-depth: 0`", self.text)

    def test_it_reads_the_settings_a_landing_needs(self):
        # A landing merges with a merge commit, and the kit reminds the
        # owner of the setting that deletes a merged branch.
        source = (base.TOOLS / "pulls.py").read_text(encoding="utf-8")
        self.assertIn('"merge_method": "merge"', source)
        self.assertIn('about.get("has_issues")', (
            base.TOOLS / "running.py").read_text(encoding="utf-8"))
        for setting in ("allow_merge_commit", "delete_branch_on_merge",
                        "has_issues"):
            self.assertIn(f"`{setting}`", self.text + SKILL.read_text(
                encoding="utf-8"))
        self.assertIn("rules/branches/main", self.text)
        self.assertIn("`required_status_checks`", self.text)

    def test_its_dry_run_builds_what_the_project_makes_from_its_docs(self):
        # Antikron's docs page printed each header as text, and no check
        # refused it (trials/phase-3.md, finding 1).
        heads = re.findall(r"^## (.+)$", self.text, re.M)
        built = "What the project builds from its docs"
        self.assertEqual(heads[heads.index(built) - 1],
                         "The project's own checks")
        self.assertLess(heads.index(built), heads.index("Asking"))
        part = " ".join(self.text.split(f"## {built}\n")[1]
                        .split("\n## ")[0].split())
        for words in ("Build it twice", "a second copy of main as it is",
                      "never in the checkout", "never publish",
                      "Compare the two", "(recommended)", "leave it showing",
                      "stop the adoption",
                      "What could not be built here is a question too"):
            self.assertIn(words, part)
        asking = " ".join(self.text.split("## Asking\n")[1]
                          .split("\n## ")[0].split())
        self.assertLess(asking.index("each build the adoption shows in"),
                        asking.index("then the guesses"))
        self.assertIn("A no to a build's change leaves", asking)
        self.assertIn("or a build of the docs needs to leave the headers",
                      " ".join(SKILL.read_text(encoding="utf-8").split()))

    def test_it_names_what_the_kit_writes_and_the_project_may_hold(self):
        # A path of the kit's own that the project has already is asked
        # about before anything.
        listed = (base.TOOLS / "MANIFEST").read_text(encoding="utf-8")
        for path in (".claude/skills/nisse-helper/",
                     ".claude/agents/nisse-reviewer.md"):
            self.assertIn(path, listed)
            self.assertIn(f"`{path}`", self.text)
        for path in ("docs/NISSE.md", "docs/INDEX.md"):
            self.assertIn(f"`{path}`", self.text)


# A project that exists, in a format of its own: its module docs live
# in design/, with sections of their own, one larger than the nisse's
# cap, beside an index of its own. It builds a page from them, as
# antikron does. It has CI, a skill and settings of its own under
# .claude/, and a CLAUDE.md longer than the nisse's. The
# old nisse ran it, and left its settings in docs/NISSE.md. Its built
# module keeps a record of the questions the owner answered, in its own
# words, and every line of its docs is 72 characters at most.
OLD_SETTINGS = """# The nisse

This project's settings for the night's work while the owner is away
(the skill `nisse`, saved on the owner's account).

**Nisse:** off.

## Who starts whom

| What | Value |
|---|---|
| Keeper | Reckoner |
| Helper prompt | "You are a nisse helper. Continue." |

## The checks

`python3 -m unittest discover`, then send the keeper one line.
"""
RECORD = """## 4. Open questions

One, answered by the owner.

1. Should an entry below zero be kept?
   a. Yes (recommended): a refund is an entry too.
   b. No: the book holds only what was spent.
   Decided: a (the owner, 1 December 2026).
"""
# What the ledger makes from its docs: a page, each part's design under
# a list of contents that takes each doc's first line as its title.
PAGES = """import html
import sys
from pathlib import Path

contents, parts = [], []
for doc in sorted(Path("design").glob("*.md")):
    if doc.name == "README.md":
        continue
    text = doc.read_text(encoding="utf-8")
    title = html.escape(text.split("\\n")[0].lstrip("# "))
    contents.append(f'<li><a href="#{doc.stem}">{title}</a></li>')
    parts.append(f'<pre id="{doc.stem}">{html.escape(text)}</pre>')
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text(
    "<ul>" + "".join(contents) + "</ul>" + "".join(parts), encoding="utf-8")
"""
# The smallest change that has the page leave a header out.
UNHEADED = """    text = doc.read_text(encoding="utf-8")
    if text.startswith("---\\n"):
        text = text.split("\\n---\\n", 1)[1].lstrip("\\n")
"""
LEDGER = {
    "CLAUDE.md": "# Ledger\n\n" + "".join(
        f"- Rule {number}: keep the books balanced.\n"
        for number in range(1, 231)),
    "design/README.md": "# Design\n\nOne doc for each part. "
                        "[Entries](entries.md) is built.\n",
    "design/entries.md": "# entries: what was spent\n\n## 1. Goal\n\n"
                         "Keep each entry.\n\n## 2. Design\n\n"
                         + "An entry is a line of the book.\n" * 1000
                         + "\nSee [the code](../ledger/entries.py).\n\n"
                         "## 3. Status\n\nBuilt.\n\n" + RECORD,
    "design/reports.md": "# reports: the month's totals\n\n## 1. Goal\n\n"
                         "Totals by month.\n\n## 2. Design\n\nSum each "
                         "month's entries.\n\n## 3. Budget\n\nA second at "
                         "most.\n\n## 4. Status\n\nDesigned.\n",
    "design/export.md": "# export: the book as a file\n\n## 1. Goal\n\n"
                        "Write the book out.\n\n## 2. Design\n\nTo come."
                        "\n\n## 3. Status\n\nAn idea.\n",
    "pages.py": PAGES,
    "ledger/__init__.py": "",
    "ledger/entries.py": "def total(entries):\n    return sum(entries)\n",
    "tests/__init__.py": "",
    "tests/test_entries.py": (
        "import unittest\n\nfrom ledger.entries import total\n\n\n"
        "class Total(unittest.TestCase):\n    def test_it_adds(self):\n"
        "        self.assertEqual(total([1, 2]), 3)\n"),
    ".claude/settings.json": json.dumps({
        "permissions": {"allow": ["Bash(make:*)"]},
        "hooks": {"SessionStart": [{"hooks": [
            {"type": "command", "command": "echo ledger"}]}]}}, indent=2),
    "docs/NISSE.md": OLD_SETTINGS,
    ".claude/skills/ledger-style/SKILL.md": "---\nname: ledger-style\n"
                                            "description: Ledger's own.\n"
                                            "---\n\nBalance the books.\n",
    ".github/workflows/test.yml": (
        "name: test\non:\n  pull_request:\n  push:\n    branches: [main]\n"
        "jobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - uses: actions/checkout@v5\n"
        "      - run: python3 -m unittest discover\n"),
}

QUICK = "python3 -m unittest discover -s tests -t ."
SETTINGS = f"""---
name: Ledger
setup: ""
quick_check: {QUICK}
full_check: python3 -m unittest discover
screenshot: ""
sensitive: []
module_docs: design
sections: [Goal, Design, Status]
extra_sections: [Budget, Open questions]
limits:
  module: 40 KB
  must-read: 50 KB
  CLAUDE.md: 260 lines
---

# The nisse's settings

What stays the same from run to run. This file is the owner's: it
changes only with the owner present.

## Publishing

None.

## Risky changes

Nobody yet.
"""

HEADERS = {
    "entries": """module: entries
state: built
approved: 2026-12-11
kind: library
phase: 1
order: 1
depends: []
files: [ledger/entries.py, tests/test_entries.py]
sources: []
connectors: []
done_check: python3 -m unittest tests.test_entries
review: false
slices:
  - id: 1
    kind: build
    title: "built before the nisse"
    size: M
    state: landed
""",
    "reports": f"""module: reports
state: approved
approved: 2026-12-11
kind: library
phase: 1
order: 2
depends: [entries]
files: [ledger/reports.py, tests/test_reports.py]
sources: []
connectors: []
done_check: {QUICK}
review: false
slices:
  - id: 1
    kind: build
    title: "the month's totals, and a second line for the year"
    size: S
    state: todo
""",
    "export": f"""module: export
state: stub
kind: command
phase: 2
order: 1
depends: [reports]
files: [ledger/export.py]
sources: []
connectors: []
done_check: {QUICK}
review: false
slices:
  - id: 1
    kind: design
    title: "the export's design"
    size: S
    state: todo
  - {{id: 2, kind: build, title: "as a file", size: M, state: todo}}
""",
}

STEPS = """      - name: nisse check
        run: tools/nisse/nisse check
      - name: nisse done-checks
        run: tools/nisse/nisse done-checks
"""


def merged(theirs, ours):
    """A project's own settings with the kit's added, as adopt.md says:
    every entry of the project's stays."""
    both = json.loads(json.dumps(theirs))
    allow = both.setdefault("permissions", {}).setdefault("allow", [])
    allow += [rule for rule in ours["permissions"]["allow"]
              if rule not in allow]
    for event, entries in ours["hooks"].items():
        both.setdefault("hooks", {}).setdefault(event, []).extend(entries)
    return both


class Adoption(base.Installed):
    """A project that exists, adopted as adopt.md says, with no model."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "ledger"
        self.scratch = Path(folder.name) / "scratch"
        self.scratch.mkdir()
        self.env = dict(base.ENV, TMPDIR=str(self.scratch),
                        CLAUDE_CODE_REMOTE_SESSION_ID="session_test")
        for file, text in LEDGER.items():
            self.write(file, text)
        self.on_a_branch()
        self.before = {file: (self.root / file).read_bytes()
                       for file in LEDGER}
        # The kit, from the archive the skill is packed with, unpacked
        # outside the checkout and copied in.
        archive = Path(folder.name) / "kit.tar"
        pack(archive)
        self.unpacked = Path(folder.name) / "kit"
        self.unpacked.mkdir()
        subprocess.run(["tar", "-xf", str(archive), "-C",
                        str(self.unpacked)], check=True)
        for path in sorted(self.unpacked.rglob("*")):
            file = path.relative_to(self.unpacked)
            there = self.root / file
            if path.is_dir():
                continue
            there.parent.mkdir(parents=True, exist_ok=True)
            if there.exists():
                self.assertEqual(file.as_posix(), ".claude/settings.json")
                there.write_text(json.dumps(merged(
                    json.loads(there.read_text(encoding="utf-8")),
                    json.loads(path.read_text(encoding="utf-8"))),
                    indent=2) + "\n")
            else:
                shutil.copy2(path, there)
        self.nisse("manifest")
        (self.root / "docs" / "sources").mkdir()
        self.git("mv", "docs/NISSE.md", "docs/sources/old-nisse-settings.md")
        self.write("docs/NISSE.md", SETTINGS)
        for name, header in HEADERS.items():
            file = f"design/{name}.md"
            self.write(file, f"---\n{header}---\n\n" + LEDGER[file])
        self.edit(".github/workflows/test.yml",
                  "      - uses: actions/checkout@v5\n",
                  "      - uses: actions/checkout@v5\n        with:\n"
                  "          fetch-depth: 0\n" + STEPS)
        self.nisse("index")

    def changed(self):
        return docs_check.changed_files(self.root)

    def test_the_kits_check_passes_on_the_projects_own_format(self):
        lines = self.nisse("check")
        self.assertIn("docs check: ok", lines)

    def test_the_kit_arrives_whole_from_its_archive(self):
        # One archive keeps the folder whose name starts with a dot,
        # and the launcher's leave to run. Every file the kit's own
        # list names arrives as it is, and only the settings the
        # project had already are merged.
        listed, _, there = kit.entries(base.KIT)
        self.assertTrue(there)
        self.assertEqual(
            sorted(kit.files(self.unpacked, kit.OURS)
                   + kit.files(self.unpacked, kit.SHARED)), sorted(listed))
        self.assertTrue((self.unpacked / kit.MANIFEST).is_file())
        for file, checksum in listed.items():
            with self.subTest(file):
                self.assertEqual(kit.checksum(self.unpacked / file),
                                 checksum)
                if file != ".claude/settings.json":
                    self.assertEqual(kit.checksum(self.root / file),
                                     checksum)
        self.assertTrue((self.root / "tools" / "nisse" / "nisse").stat()
                        .st_mode & 0o111)
        self.assertEqual(kit.verify(self.root), [])

    def test_manifest_lists_the_merged_settings_and_no_file_of_the_projects(
            self):
        # Written again inside the project, the kit's list holds the
        # settings as merged, and none of the project's own files under
        # .claude/, which the check then leaves alone.
        listed = kit.entries(self.root)[0]
        self.assertEqual(listed[".claude/settings.json"], kit.checksum(
            self.root / ".claude" / "settings.json"))
        self.assertNotIn(".claude/skills/ledger-style/SKILL.md", listed)

    def test_adopts_steps_change_only_the_paths_it_names(self):
        kits = set(kit.entries(self.root)[0]) | {kit.MANIFEST}
        self.assertEqual(
            {file for file in self.changed() if file not in kits},
            {"docs/NISSE.md", "docs/INDEX.md", ".github/workflows/test.yml",
             "design/entries.md", "design/reports.md", "design/export.md",
             "docs/sources/old-nisse-settings.md"})
        for file, data in self.before.items():
            now = (self.root / file).read_bytes()
            if file == "docs/NISSE.md":
                self.assertEqual((self.root / "docs" / "sources" /
                                  "old-nisse-settings.md").read_bytes(), data)
            elif file.startswith("design/") and file != "design/README.md":
                self.assertTrue(now.endswith(data), file)
                self.assertTrue(now.startswith(b"---\n"), file)
            elif file not in (".claude/settings.json",
                              ".github/workflows/test.yml"):
                self.assertEqual(now, data, file)

    def test_each_module_doc_gains_one_hunk_above_its_first_line(self):
        self.git("add", "-A")
        for name, header in HEADERS.items():
            diff = self.git("diff", "-U0", "--cached", "origin/main", "--",
                            f"design/{name}.md")
            hunks = re.findall(r"^@@ .* @@", diff, re.M)
            lines = len(header.splitlines()) + 3
            self.assertEqual(hunks, [f"@@ -0,0 +1,{lines} @@"], name)

    def test_the_old_settings_go_to_the_shelf_byte_for_byte(self):
        self.git("add", "-A")
        self.assertIn("C100\tdocs/NISSE.md\tdocs/sources/old-nisse-"
                      "settings.md", self.git(
                          "diff", "--cached", "-C", "--name-status",
                          "origin/main", "--", "docs/"))
        self.assertIn("| [`sources/old-nisse-settings.md`]"
                      "(sources/old-nisse-settings.md) | nothing points to "
                      "it |", (self.root / "docs" / "INDEX.md").read_text(
                          encoding="utf-8"))

    def test_every_line_it_writes_keeps_to_the_projects_width(self):
        # Where a project holds its docs to a width, as antikron holds
        # its own to 72, the headers, the settings and the index keep
        # to it, and so does a slice written a field to a line once it
        # has landed.
        reports = self.root / "design" / "reports.md"
        reports.write_text(finish.landed(reports.read_text(
            encoding="utf-8"), 1), encoding="utf-8")
        self.assertEqual(docs_check.read(reports.read_text(
            encoding="utf-8"))[0]["slices"][0]["state"], "landed")
        for file in ["docs/NISSE.md", "docs/INDEX.md",
                     *(f"design/{name}.md" for name in HEADERS)]:
            for line in (self.root / file).read_text(
                    encoding="utf-8").split("\n"):
                if not line.startswith("|"):
                    self.assertLessEqual(len(line), 72, f"{file}: {line}")

    def test_its_own_record_of_questions_is_left_as_it_was(self):
        self.assertIn(RECORD, (self.root / "design" / "entries.md")
                      .read_text(encoding="utf-8"))
        self.edit("docs/NISSE.md", "sections: [Goal, Design, Status]\n", "")
        found = json.loads(self.nisse("check", "--json", code=1)[0])["docs"]
        self.assertIn(("design/entries.md", "its Open questions section "
                       "holds text that is not a question"),
                      [(one["file"], one["rule"]) for one in found])

    def page(self, at):
        """The page the project builds from its docs, built from `at`."""
        out = self.scratch / f"page-{at.name}"
        subprocess.run([sys.executable, "pages.py", str(out)], cwd=at,
                       check=True)
        return (out / "index.html").read_text(encoding="utf-8")

    def main(self):
        """Main as it is, in a folder of its own outside the checkout."""
        there = self.scratch / "main"
        if not there.exists():
            self.git("worktree", "add", "-q", "--detach", str(there),
                     "origin/main")
        return there

    def test_what_it_builds_from_its_docs_shows_the_headers_unrefused(self):
        # Antikron's docs page printed each header as text, and its
        # checks all passed (trials/phase-3.md, finding 1). Built twice
        # and compared, the page shows it.
        self.assertIn("docs check: ok", self.nisse("check"))
        before, after = self.page(self.main()), self.page(self.root)
        self.assertNotEqual(before, after)
        for name in HEADERS:
            self.assertIn(f"module: {name}\n", after)
            self.assertNotIn(f"module: {name}\n", before)
        self.assertIn('<a href="#entries">---</a>', after)
        self.assertIn('<a href="#entries">entries: what was spent</a>',
                      before)

    def test_the_smallest_change_builds_what_main_builds(self):
        # With the header left out, the page is main's again, byte for
        # byte: nothing else of the build changed.
        self.assertNotEqual(self.page(self.root), self.page(self.main()))
        self.edit("pages.py",
                  '    text = doc.read_text(encoding="utf-8")\n', UNHEADED)
        self.assertEqual(self.page(self.root), self.page(self.main()))

    def test_its_status_names_what_comes_next(self):
        self.assertIn("design/README.md", LEDGER)
        index = (self.root / "docs" / "INDEX.md").read_text(encoding="utf-8")
        self.assertNotIn("README", index)
        self.assertIn("Now:  reports 1: the month's totals, and a second "
                      "line for the year (build, S)",
                      self.nisse("status"))

    def test_the_nisses_own_format_would_fail_it(self):
        self.edit("docs/NISSE.md",
                  "module_docs: design\nsections: [Goal, Design, Status]\n"
                  "extra_sections: [Budget, Open questions]\n",
                  "module_docs: design\n")
        lines = "\n".join(self.nisse("check", code=1))
        self.assertIn("design/entries.md: it has no Purpose section", lines)
        self.assertIn("its section \"Goal\" is not one this project uses",
                      lines)

    def test_a_slip_in_the_projects_own_text_fails_and_names_its_doc(self):
        # Adopt mends none of it: the owner decides.
        self.edit("design/export.md", "To come.", "TODO: write it.")
        self.assert_teaches(self.nisse("check", code=1), "design/export.md",
                            "a placeholder is left on line", "Write what "
                            "belongs there")


if __name__ == "__main__":
    unittest.main()
