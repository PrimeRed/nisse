"""doc-model: the templates a project's first docs are copied from,
and the docs check that holds a project's docs to their format.

Every test of the check runs on a copy of the structured fixture.
Each class is one acceptance line of docs/modules/doc-model.md.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "templates"
FIXTURE = REPO / "fixtures" / "structured"
KIT = REPO / "kit" / "tools" / "nisse" / "docs_check.py"

spec = importlib.util.spec_from_file_location("docs_check", KIT)
docs_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(docs_check)

THE_SET = ["ARCHITECTURE.md", "CLAUDE.md", "NISSE.md", "PLAN.md",
           "QUEUE.md", "RULES.md", "module.md"]
# QUEUE.md is ready as it is. Start or adapt must fill every other one.
TO_FILL = [name for name in THE_SET if name != "QUEUE.md"]

MODULE_FIELDS = ["module", "state", "kind", "phase", "order", "depends",
                 "files", "sources", "connectors", "done_check", "review",
                 "slices"]
SETTINGS_FIELDS = ["name", "setup", "quick_check", "full_check",
                   "screenshot", "sensitive", "extra_sections"]
SECTIONS = ["Purpose", "Behaviour", "Interface", "Acceptance", "Decisions",
            "Map", "Open questions", "Built"]

FIELD = re.compile(r'^[a-z_]+: (\[.*\]|".*"|[a-z]+)$')
SLICE = re.compile(r'^  - \{id: \d+, kind: [a-z]+, title: ".+", '
                   r'size: [SML], state: [a-z]+\}$')
# Code is where the docs check does not look for placeholders.
CODE = re.compile(r"^```.*?^```|`[^`]+`", re.M | re.S)


def read(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def front_matter(text):
    """The lines between the opening `---` and the closing one."""
    lines = text.split("\n")
    if lines[0] != "---":
        raise AssertionError("no front matter on the first line")
    return lines[1:lines.index("---", 1)]


def fields(text):
    return [line.split(":")[0] for line in front_matter(text)
            if not line.startswith(" ")]


def sections(text):
    """Each `## n. Title` of a module doc, with the text under it."""
    parts = re.split(r"^## (\d\. .+)$", text, flags=re.M)
    return dict(zip(parts[1::2], (body.strip() for body in parts[2::2])))


class Templates(unittest.TestCase):

    def test_the_set_is_these_seven(self):
        self.assertEqual(sorted(p.name for p in TEMPLATES.iterdir()),
                         sorted(THE_SET))

    def test_a_module_doc_has_every_field_in_order(self):
        self.assertEqual(fields(read("module.md")), MODULE_FIELDS)

    def test_the_settings_have_every_field_in_order(self):
        self.assertEqual(fields(read("NISSE.md")), SETTINGS_FIELDS)

    def test_front_matter_holds_lists_quoted_slots_and_plain_words(self):
        for name in ("module.md", "NISSE.md"):
            for line in front_matter(read(name)):
                ok = (line == "slices:" or FIELD.match(line)
                      or SLICE.match(line))
                self.assertTrue(ok, f"{name}: {line!r}")

    def test_a_project_designs_and_builds_to_the_five_principles(self):
        # The owner's decision of 19 December 2026 (D49 of the nisse):
        # a rule the reviewer enforces, the seams the architecture
        # names, and an Interface each design keeps narrow.
        rule, = [line for line in read("RULES.md").split("\n")
                 if "five SOLID principles" in line]
        self.assertIn("`docs/ARCHITECTURE.md` names the seams", rule)
        self.assertTrue(rule.endswith("| the review of each slice, by "
                                      "`.claude/agents/nisse-reviewer.md` |"))
        self.assertTrue((REPO / "kit" / ".claude" / "agents"
                         / "nisse-reviewer.md").is_file())
        architecture = read("ARCHITECTURE.md")
        seams = architecture.split("## The seams\n")[1].split("\n## ")[0]
        self.assertIn("TODO: where the parts are joined", seams)
        self.assertIn("five principles in\n`docs/RULES.md`", seams)
        interface = " ".join(sections(read("module.md"))[
            "3. Interface"].split())
        for words in ("the narrowest each user needs",
                      "the interfaces it depends on, never another module's "
                      "insides", "where it grows without being edited"):
            self.assertIn(words, interface)

    def test_a_module_doc_starts_as_a_stub(self):
        lines = front_matter(read("module.md"))
        self.assertIn("state: stub", lines)
        self.assertIn("review: false", lines)
        self.assertRegex(lines[-1], r"state: todo\}$")

    def test_a_module_doc_has_the_eight_sections_in_order(self):
        self.assertEqual(
            list(sections(read("module.md"))),
            [f"{n}. {title}" for n, title in enumerate(SECTIONS, 1)])

    def test_a_stub_says_which_sections_are_not_written(self):
        opening = {"4. Acceptance": "Draft.", "8. Built": "Nothing yet."}
        for title, body in sections(read("module.md")).items():
            if title == "1. Purpose":
                continue
            want = opening.get(title, "Not designed yet.")
            self.assertTrue(body.startswith(want), f"{title}: {want}")

    def test_every_slot_is_marked_todo_with_what_goes_there(self):
        for name in THE_SET:
            text = read(name)
            self.assertNotRegex(text, r"TODO(?!: \S)", name)
            self.assertNotRegex(text, r"(?i)\b(TBD|FIXME|XXX)\b", name)
            self.assertEqual("TODO" in text, name in TO_FILL, name)

    def test_no_slot_hides_in_code(self):
        for name in THE_SET:
            for code in CODE.findall(read(name)):
                self.assertNotIn("TODO", code, name)


QUESTION = """### Should a count below zero be shown?

- No, it stops at zero (recommended): a list of minus numbers is
  noise.
- Yes: it shows a mistake at once.
- Blocks the build: no
- Can be undone: yes
- Decides: the owner
"""


class OnTheFixture(unittest.TestCase):
    """A copy of Tally to break, one rule at a time."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "tally"
        shutil.copytree(FIXTURE, self.root,
                        ignore=shutil.ignore_patterns("__pycache__"))

    def write(self, file, text):
        (self.root / file).parent.mkdir(parents=True, exist_ok=True)
        (self.root / file).write_text(text, encoding="utf-8")

    def edit(self, file, old, new):
        text = (self.root / file).read_text(encoding="utf-8")
        self.assertIn(old, text, file)
        self.write(file, text.replace(old, new, 1))

    def grow(self, file, size):
        """Pad a doc with prose until it is `size` bytes."""
        path = self.root / file
        short = size - len(path.read_bytes())
        self.write(file, path.read_text(encoding="utf-8")
                   + ("word " * (short // 5 + 1))[:short - 1] + "\n")
        self.assertEqual(len(path.read_bytes()), size)

    def check(self, changed=(), **more):
        """What the check finds. No file counts as changed unless named."""
        found = docs_check.check(
            self.root, changed=changed and list(changed), **more)
        for one in found:
            self.assertTrue(one.file and one.rule and one.fix, one)
        return found

    def failures(self, changed=(), **more):
        return [one for one in self.check(changed, **more)
                if not one.warning]

    def assert_teaches(self, found, file, rule, fix):
        """One failure, in `file`: its rule and its fix say these words."""
        self.assertEqual([one.file for one in found], [file], found)
        self.assertIn(rule, found[0].rule)
        self.assertIn(fix, found[0].fix)

    def git(self, *args, at=None):
        done = subprocess.run(
            ["git", "-C", str(at or self.root), "-c", "user.name=t",
             "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false",
             *args], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def on_a_branch(self, at=None):
        """Make the copy a clone whose origin/main is its first commit."""
        self.git("init", "-q", at=at)
        self.git("add", ".", at=at)
        self.git("commit", "-q", "-m", "start", at=at)
        self.git("update-ref", "refs/remotes/origin/main", "HEAD", at=at)

    def snapshot(self):
        return {path.relative_to(self.root).as_posix():
                (path.read_bytes(), path.stat().st_mtime_ns)
                for path in self.root.rglob("*") if path.is_file()}


class ModuleDocs(OnTheFixture):
    """1. A module doc out of format fails, with the file, rule and fix."""

    CASES = [
        # file, text to replace, its replacement, the rule, the fix
        ("commands", "## 6. Map", "## 6. Reading",
         "no Map section", "`## 6. Map` after Decisions"),
        ("commands", "## 6. Map", "## 6. Map\n\n## Budget",
         "\"Budget\" is not one this project uses", "extra_sections"),
        ("commands", "## 2. Behaviour", "## 4. Behaviour\n\n## 2. Behaviour",
         "out of order, or one comes twice", "Purpose, Behaviour, Interface"),
        ("commands", "done_check: python3 -m unittest tests.test_commands\n",
         "", "lacks `done_check`", "the one command that proves it"),
        ("commands", "connectors: []", "owner: someone",
         "`owner` is not a field", "the name that was meant"),
        ("commands", "state: approved", "state: done",
         "its `state` is `done`", "one of stub, designed, approved"),
        ("commands", "approved: 2026-12-08\n", "",
         "`approved` gives no date", "approved: YYYY-MM-DD"),
        ("commands", "module: commands", "module: command",
         "its `module` is `command`", "the same as the file's"),
        ("commands", "phase: 1", "phase: one",
         "its `phase` is `one`", "the number of its phase"),
        ("commands", "depends: [store]", "depends: store",
         "its `depends` is `store`", "as `[a, b]` or `[]`"),
        ("commands", "depends: [store]", "depends: [storage]",
         "depends on `storage`, which is not another module",
         "write its stub first"),
        ("commands", "review: false", "review false",
         "line 13 cannot be read: `review false`", "`name: value`"),
        ("commands", "---\nmodule", "module",
         "no front matter", "between two lines of `---`"),
        ("commands", "size: S, state: todo}", "size: XL, state: doing}",
         "slice 1 is wrong in `size` and `state`", "todo, landed or deferred"),
        ("commands", "{id: 2,", "{id: 1,",
         "two of its slices have the id 1", "a number of its own"),
        ("commands", "phase: 1", "phase: 1\nphase: 2",
         "line 7 gives `phase` a second time", "`name: value`"),
        ("commands", "order: 2", "order: second",
         "its `order` is `second`", "a number"),
        # A digit that is not one of the ten is no number.
        ("commands", "order: 2", "order: \u00b2",
         "its `order` is `\u00b2`", "a number"),
        ("commands", "{id: 2,", "{id: \u00b2,",
         "slice \u00b2 is wrong in `id`", "a number of its own"),
        ("commands", "review: false", "review: no",
         "its `review` is `no`", "`true` or `false`"),
        ("commands", "connectors: []", "connectors: none",
         "its `connectors` is `none`", "as `[name]` or `[]`"),
        ("commands", "depends: [store]", "depends: [commands]",
         "depends on `commands`, which is not another module", "its stub"),
        ("commands", "kind: build, title: \"add", "kind: make, title: \"add",
         "slice 1 is wrong in `kind`", "one of design, build"),
        ("commands", "size: S, state: todo}", "size: S, state: todo, by: x}",
         "slice 1 is wrong in `by`", "A slice is"),
        ("commands", "size: S, state: todo}",
         "size: S, state: todo, phase: two}",
         "slice 1 is wrong in `phase`", "`phase: <n>`"),
        # Slice states that disagree with the module's state.
        ("store", "state: landed}", "state: todo}",
         "its state is `built`, and its slices make it `stub`, `designed` "
         "or `approved`", "when every slice has landed"),
        ("commands", "state: todo}", "state: landed}",
         "its state is `approved`, and its slices make it `building`",
         "once a build slice has"),
        ("history", "state: todo}", "state: landed}",
         "its state is `stub`, and its slices make it `designed` or "
         "`approved`", "no longer `stub` once a design slice has landed"),
        # A state that says more than the doc holds.
        ("history", "state: stub", "state: designed",
         "its state is `designed` and its Behaviour section still opens "
         "\"Not designed yet\"", "Write the section"),
        ("history", "state: stub", "state: designed",
         "its Acceptance section still opens \"Draft\"", "Write the section"),
        ("store", "**Outcome.**", "Nothing yet. **Outcome.**",
         "its state is `built` and its Built section still opens "
         "\"Nothing yet\"", "each slice that lands leaves its entry"),
    ]

    def test_the_fixture_is_in_format(self):
        self.assertEqual(self.check(changed=None, base="origin/none"), [])

    def test_a_doc_with_empty_front_matter_lacks_everything(self):
        for text in ("---\n---\n\n# ghost\n", "---\n\n# a comment\n---\n"):
            self.write("docs/modules/ghost.md", text)
            rules = [one.rule for one in self.failures()]
            self.assertEqual(len(rules), 9, rules)
            self.assertIn("its front matter lacks `module`, `state`",
                          rules[0])
            self.assertEqual(rules[1], "it has no Purpose section")

    def test_a_readme_among_the_module_docs_is_not_a_module(self):
        self.write("docs/modules/README.md", "# The modules\n")
        self.assertEqual(self.failures(["docs/modules/README.md"]), [])

    def test_a_byte_order_mark_does_not_hide_the_front_matter(self):
        self.edit("docs/modules/commands.md", "---\nmodule",
                  "\ufeff---\nmodule")
        self.assertEqual(self.failures(), [])

    def test_no_shape_of_doc_stops_the_check(self):
        long = "a" * 300
        files = "files: [tally/commands.py, tally/__main__.py, " \
                "tests/test_commands.py]"
        for file, old, new in [
                ("docs/modules/commands.md", "depends: [store]",
                 "depends:\n  - {a: b}\n  - [store]"),
                ("docs/modules/commands.md", files, "files:\n  - {a: b}"),
                ("docs/modules/commands.md",
                 "sources: [docs/sources/first-plan.md#counting]",
                 "sources:\n  - {a: b}"),
                ("docs/modules/commands.md", "state: approved",
                 "state: [approved]"),
                ("docs/modules/commands.md", "{id: 1,", "{"),
                ("docs/modules/commands.md", "[`store`](store.md)",
                 f"[`store`]({long}.md) and [x](../sources#a)"),
                ("docs/modules/store.md", "`tests.test_store.Load."
                 "test_a_missing_file_is_an_empty_tally`", f"`{long}.x`"),
                ("docs/NISSE.md", "extra_sections: []",
                 "sections:\n  - {a: b}"),
                ("docs/NISSE.md", "extra_sections: []",
                 f"module_docs: {long}/{long}")]:
            with self.subTest(new[:30]):
                self.setUp()
                self.edit(file, old, new)
                (self.root / "docs" / "modules" / "folder.md").mkdir()
                (self.root / "docs" / "modules" / "loose.md").symlink_to(
                    self.root / "nowhere.md")
                self.assertTrue(self.failures([file, "tally/commands.py"]))

    def test_slices_with_no_id_are_told_so(self):
        for old in ("{id: 1,", "{id: 2,"):
            self.edit("docs/modules/commands.md", old, "{")
        self.assertEqual([one.rule for one in self.failures()],
                         ["slice ? is wrong in `id`"] * 2)

    def test_each_break_fails_with_its_file_its_rule_and_its_fix(self):
        for name, old, new, rule, fix in self.CASES:
            with self.subTest(rule):
                self.setUp()
                file = f"docs/modules/{name}.md"
                self.edit(file, old, new)
                found = self.failures()
                self.assertIn(file, [one.file for one in found])
                mine = [one for one in found if rule in one.rule]
                self.assertEqual(len(mine), 1, found)
                self.assertIn(fix, mine[0].fix)

    def test_a_parked_module_keeps_whatever_slices_it_has(self):
        self.edit("docs/modules/commands.md", "state: todo}",
                  "state: landed}")
        self.edit("docs/modules/commands.md", "state: approved",
                  "state: parked")
        self.assertEqual(self.failures(), [])

    def test_a_value_may_be_quoted_and_a_line_may_end_in_a_comment(self):
        self.edit("docs/modules/commands.md", "state: approved",
                  'state: "approved"   # set by nisse answer')
        self.edit("docs/modules/commands.md", "depends: [store]",
                  'depends: ["store"]')
        self.assertEqual(self.failures(), [])

    def test_a_title_keeps_its_commas_colons_and_quotes(self):
        fields, body, problems = docs_check.read(
            '---\nslices:\n  - {id: 1, title: "a, b: \\"c\\" # d"}\n---\n# x')
        self.assertEqual(fields, {"slices": [
            {"id": "1", "title": 'a, b: "c" # d'}]})
        self.assertEqual((body, problems), ("# x", []))

    def test_a_slice_and_a_cap_may_take_a_line_to_each_field(self):
        # For a project that holds its lines to a width of its own.
        fields, _, problems = docs_check.read(
            "---\nfiles:\n  - tally/commands.py\nlimits:\n"
            "  module: 30 KB\n  docs/PLAN.md: 12 KB\nslices:\n"
            '  - id: 1   # The first.\n    title: "add: and show"\n'
            "    state: todo\n  - {id: 2, title: b}\n---\n")
        self.assertEqual(problems, [])
        self.assertEqual(fields, {
            "files": ["tally/commands.py"],
            "limits": {"module": "30 KB", "docs/PLAN.md": "12 KB"},
            "slices": [{"id": "1", "title": "add: and show",
                        "state": "todo"}, {"id": "2", "title": "b"}]})
        self.edit("docs/modules/commands.md",
                  '  - {id: 1, kind: build, title: "add and show", size: S, '
                  'state: todo}\n',
                  "  - id: 1\n    kind: build\n    title: add and show\n"
                  "    size: S\n    state: todo\n")
        self.assertEqual(self.failures(), [])
        for old, new in [("    size: S\n", "      size: S\n"),
                         ("    size: S\n", "    size: S\n    size: M\n")]:
            with self.subTest(new):
                text = (self.root / "docs/modules/commands.md").read_text(
                    encoding="utf-8")
                self.edit("docs/modules/commands.md", old, new)
                found = [one for one in self.failures()
                         if "cannot be read: `size: " in one.rule]
                self.assertEqual(len(found), 1, found)
                self.assertIn("one field to a line", found[0].fix)
                (self.root / "docs/modules/commands.md").write_text(
                    text, encoding="utf-8")

    def test_only_a_slice_is_read_as_a_map_a_field_to_a_line(self):
        # A list item with a colon in it stays a word, and a field of a
        # slice is read as the one-line form reads it.
        fields, _, problems = docs_check.read(
            "---\nsections:\n  - Design: the parts\n  - Map\nslices:\n"
            "  - id: 1\n    title: [wip] add [x]\n---\n")
        self.assertEqual(problems, [])
        self.assertEqual(fields["sections"], ["Design: the parts", "Map"])
        self.assertEqual(fields["slices"],
                         [{"id": "1", "title": "[wip] add [x]"}])


class Ownership(OnTheFixture):
    """2. A branch may change only the files of approved modules."""

    def test_a_stubs_file_may_not_change(self):
        self.assert_teaches(
            self.failures(["tally/history.py", "tests/test_store.py"]),
            "docs/modules/history.md",
            "tally/history.py changed, and the module that owns it is `stub`",
            "Only a module that is approved, building or built")

    def test_files_of_approved_modules_and_files_nobody_owns_may(self):
        self.assertEqual(self.failures(
            ["tally/commands.py", "tally/store.py", "notes.txt"]), [])

    def test_a_parked_modules_file_may_not_change(self):
        self.edit("docs/modules/commands.md", "state: approved",
                  "state: parked")
        self.assert_teaches(self.failures(["tally/__main__.py"]),
                            "docs/modules/commands.md", "is `parked`", "")

    def test_a_designed_modules_file_may_not_change(self):
        self.edit("docs/modules/commands.md", "state: approved",
                  "state: designed")
        self.assert_teaches(self.failures(["tally/__main__.py"]),
                            "docs/modules/commands.md", "is `designed`", "")

    def test_the_glob_with_the_longer_fixed_part_owns_a_file(self):
        self.edit("docs/modules/history.md", "files: [tally/history.py,",
                  "files: [tally/**, tests/*.py, walk?.py,")
        self.edit("docs/modules/look-back.md", "files: [",
                  "files: [tally/**, ")
        modules = docs_check.Check(self.root, changed=[]).modules
        for path, name in [("tally/store.py", "store"),
                           ("tally/deep/er.py", "history"),
                           ("tests/test_commands.py", "commands"),
                           ("tests/test_new.py", "history"),
                           ("tests/deep/test_new.py", None),
                           ("walks.py", "history"), ("walk/.py", None),
                           ("walkthroughs/__init__.py", "first-count")]:
            self.assertEqual(docs_check.owner(modules, path), name, path)
        self.assertEqual(self.failures(["tally/store.py"]), [])
        self.assertEqual(len(self.failures(["tally/deep/er.py"])), 1)

    def test_the_diff_is_read_from_git_against_origin_main(self):
        self.on_a_branch()
        self.assertEqual(docs_check.changed_files(self.root), [])
        self.write("tally/history.py", "")          # new, not yet added
        self.edit("tally/store.py", "import", "import  ")   # not committed
        self.git("mv", "tests/test_store.py", "tests/test_moved.py")
        self.git("commit", "-q", "-m", "work")      # committed on the branch
        self.assertEqual(docs_check.changed_files(self.root), [
            "tally/history.py", "tally/store.py", "tests/test_moved.py",
            "tests/test_store.py"])
        found = [one for one in docs_check.check(self.root)
                 if "changed" in one.rule]
        self.assert_teaches(found, "docs/modules/history.md",
                            "tally/history.py changed", "origin/main")

    def test_a_project_in_a_subfolder_sees_its_own_files_only(self):
        self.on_a_branch(at=self.root.parent)
        self.write("tally/history.py", "")
        self.write("../beside.txt", "")
        self.edit("docs/PLAN.md", "# The plan", "# The  plan")
        self.assertEqual(docs_check.changed_files(self.root),
                         ["docs/PLAN.md", "tally/history.py"])

    def test_with_no_origin_main_every_file_counts_as_changed(self):
        self.write("tally/history.py", "")
        self.assertIsNone(docs_check.changed_files(self.root, "origin/none"))
        self.assert_teaches(docs_check.check(self.root, base="origin/none"),
                            "docs/modules/history.md",
                            "tally/history.py changed", "fetch-depth: 0")

    def test_a_diff_git_cannot_give_counts_every_file_as_changed(self):
        self.on_a_branch()
        self.write("tally/history.py", "")
        self.write(".git/index", "not an index")
        self.assertIsNone(docs_check.changed_files(self.root))
        self.assert_teaches(docs_check.check(self.root),
                            "docs/modules/history.md",
                            "tally/history.py changed",
                            "The diff against origin/main could not be read")


class Built(OnTheFixture):
    """3. A built module's acceptance lines each name a check that exists."""

    FILE = "docs/modules/store.md"
    PROOF = "`tests.test_store.Load.test_a_missing_file_is_an_empty_tally`"

    def test_build_notes_left_in_a_built_doc_are_to_watch(self):
        """Its doc is its reference: one short paragraph under Built."""
        outcome = "**Outcome.** `load`, `save` and `StoreError` landed"
        for notes in ("- **Slice 1.** `load` and `save`.\n- **Slice 2.**",
                      "Slice 1.\n\nSlice 2.", "Slice 1. " + "x" * 600):
            with self.subTest(notes):
                self.setUp()
                self.edit(self.FILE, outcome, notes + "\n\n" + outcome
                          if "\n" not in notes else notes)
                found = self.check()
                self.assertEqual(self.failures(), [])
                self.assertEqual(
                    [(one.file, one.warning) for one in found
                     if "build notes" in one.rule], [(self.FILE, True)])
                self.assertIn("fold what the notes settled", "".join(
                    one.fix for one in found if "build notes" in one.rule))
        self.setUp()
        self.assertEqual([one for one in self.check()
                          if "build notes" in one.rule], [])

    def test_a_line_whose_test_is_gone_fails(self):
        for proof in ("`tests.test_store.Load.test_no_such_test`",
                      "`tests.test_gone.Load`", "a test", "`load`",
                      "`tests/test_store.py::test_no_such_test`"):
            with self.subTest(proof):
                self.setUp()
                self.edit(self.FILE, self.PROOF, proof)
                self.assert_teaches(
                    self.failures(), self.FILE,
                    "acceptance line 1 names no check that exists",
                    "`Proved by` and its test in backticks")

    def test_every_line_is_held_to_it_not_only_the_first(self):
        self.edit(self.FILE, "test_what_is_not_a_tally_is_not_saved`",
                  "test_gone`")
        self.assert_teaches(self.failures(), self.FILE,
                            "acceptance line 6 names no check", "")

    def test_only_a_check_named_after_proved_by_counts(self):
        self.edit(self.FILE, "`load` SHALL give", "`tests.test_store` SHALL "
                  "give")
        self.edit(self.FILE, self.PROOF, "a test")
        self.assertEqual(len(self.failures()), 1)

    def test_by_hand_in_passing_is_not_a_proof(self):
        self.edit(self.FILE, "Proved\n   by " + self.PROOF,
                  "It is never edited by hand")
        self.assertEqual(len(self.failures()), 1)

    def test_criteria_that_are_not_numbered_fail(self):
        text = (self.root / self.FILE).read_text(encoding="utf-8")
        self.write(self.FILE, re.sub(r"^\d\. (?=WHEN|The|A )", "- ", text,
                                     flags=re.M))
        self.assert_teaches(self.failures(), self.FILE,
                            "its Acceptance section has no numbered line",
                            "`1. WHEN ... SHALL ...`")

    def test_a_test_may_be_named_by_its_class_its_file_or_its_command(self):
        for proof in ("`tests.test_store.Load`", "`tests/test_store.py`",
                      "`tests/test_store.py::Load`",
                      "`python3 -m unittest tests.test_store`"):
            with self.subTest(proof):
                self.setUp()
                self.edit(self.FILE, self.PROOF, proof)
                self.assertEqual(self.failures(), [])

    def test_a_line_only_a_person_can_prove_says_by_hand(self):
        self.edit(self.FILE, "Proved\n   by " + self.PROOF, "By hand")
        self.assertEqual(self.failures(), [])

    def test_a_module_still_being_built_need_not_name_its_checks(self):
        self.edit(self.FILE, self.PROOF, "a test")
        self.edit(self.FILE, "state: landed}", "state: landed}\n  - {id: 2, "
                  'kind: build, title: "more", size: S, state: todo}')
        self.edit(self.FILE, "state: built", "state: building")
        self.assertEqual(self.failures(), [])


class Caps(OnTheFixture):
    """4. A doc over its cap fails, and one at 90% of it warns."""

    def test_a_doc_over_its_cap_fails_and_at_nine_tenths_warns(self):
        for file, cap in [("docs/modules/commands.md", 24),
                          ("docs/PLAN.md", 12), ("docs/ARCHITECTURE.md", 16),
                          ("docs/RULES.md", 8), ("docs/NISSE.md", 4)]:
            with self.subTest(file):
                self.setUp()
                self.grow(file, cap * 900 - 1)
                self.assertEqual(self.check(), [])
                self.grow(file, cap * 900)
                found = self.check()
                self.assertEqual([one.warning for one in found], [True])
                self.assertIn(f" of a cap of {cap} KB", found[0].rule)
                self.assertEqual(docs_check.report(found)[1], 0)
                self.grow(file, cap * 1000)
                self.assertEqual(self.failures(), [])
                self.grow(file, cap * 1000 + 1)
                self.assert_teaches(self.failures(), file,
                                    f"over the cap of {cap} KB",
                                    "Only the owner raises a cap")
                self.assertEqual(docs_check.report(self.check())[1], 1)

    def test_claude_md_is_capped_in_lines(self):
        text = (self.root / "CLAUDE.md").read_text(encoding="utf-8")
        lines = text.count("\n")
        self.write("CLAUDE.md", text + "line\n" * (179 - lines))
        self.assertEqual(self.check(), [])
        self.write("CLAUDE.md", text + "line\n" * (200 - lines))
        self.assertEqual([one.rule for one in self.check()],
                         ["it is 200 lines of a cap of 200 lines, so 0 are left"])
        self.write("CLAUDE.md", text + "line\n" * (201 - lines))
        self.assert_teaches(self.failures(), "CLAUDE.md",
                            "it is 201 lines, over the cap of 200 lines, by 1", "")

    def test_the_must_read_is_capped_as_a_whole(self):
        self.grow("CLAUDE.md", 14000)
        self.grow("docs/RULES.md", 7000)
        self.grow("docs/modules/commands.md", 19001)
        self.assert_teaches(
            self.failures(), "docs/modules/commands.md",
            "the must-read (CLAUDE.md 14,000 bytes, docs/RULES.md 7,000 bytes, "
            "docs/modules/commands.md 19,001 bytes) is 40,001 bytes, over the "
            "cap of 40 KB, which is 40,000 bytes, by 1", "Cut the largest of them")

    def test_the_must_read_is_said_once_on_its_largest_part(self):
        self.grow("CLAUDE.md", 36000)
        self.assert_teaches(self.failures(), "CLAUDE.md",
                            "the must-read (CLAUDE.md 36,000 bytes", "")

    def test_no_cap_counts_a_module_docs_open_questions(self):
        # A question for the owner, and the answer under it, are never
        # stopped by a doc's size: parking one on a full doc lands.
        file = "docs/modules/commands.md"
        text = (self.root / file).read_text(encoding="utf-8")
        asked = ("### Should a count below zero be shown?\n\n"
                 "- No, it stops at zero (recommended): "
                 + "a list of minus numbers is noise. " * 120
                 + "\n- Yes: it shows a mistake at once.\n"
                 "- Blocks the build: no\n- Can be undone: yes\n"
                 "- Decides: the owner\n")
        self.write(file, text.replace("## 7. Open questions\n\nNone.\n",
                                      "## 7. Open questions\n\n" + asked))
        self.grow(file, len((self.root / file).read_bytes()) + 24000
                  - len(text.encode("utf-8")) - 2500)
        self.assertGreater(len((self.root / file).read_bytes()), 24000)
        self.assertEqual([one.rule for one in self.failures()], [])
        # The rest of the doc is still capped, questions or none.
        self.grow(file, len((self.root / file).read_bytes()) + 2600)
        self.assert_teaches(self.failures(), file, "over the cap of 24 KB",
                            "Only the owner raises a cap")

    def test_the_must_read_counts_no_open_questions_either(self):
        file = "docs/modules/commands.md"
        text = (self.root / file).read_text(encoding="utf-8")
        self.write(file, text.replace(
            "## 7. Open questions\n\nNone.\n",
            "## 7. Open questions\n\n### Is it right?\n\n- Yes "
            "(recommended): " + "it is. " * 3000 + "\n- No: it is not.\n"
            "- Blocks the build: no\n- Can be undone: yes\n"
            "- Decides: the owner\n"))
        self.grow("CLAUDE.md", 14000)
        self.grow("docs/RULES.md", 7000)
        self.assertEqual([one.rule for one in self.failures()], [])

    def test_the_shelf_and_the_index_have_no_cap(self):
        self.grow("docs/sources/first-plan.md", 100000)
        self.grow("docs/QUEUE.md", 100000)
        self.write("docs/INDEX.md", "x" * 100000)
        self.assertEqual(self.check(), [])


class Index(OnTheFixture):
    """5. docs/INDEX.md is exactly what `nisse index` would write."""

    @staticmethod
    def index(root):
        return f"# Index\n\n{len(list(root.glob('docs/modules/*.md')))}\n"

    def test_a_missing_index_fails(self):
        self.assert_teaches(self.failures(index=self.index),
                            "docs/INDEX.md", "it is not there",
                            "Run `tools/nisse/nisse index`")

    def test_an_index_that_differs_fails(self):
        self.write("docs/INDEX.md", "# Index\n\n4\n")
        self.assert_teaches(
            self.failures(index=self.index), "docs/INDEX.md",
            "it is not what `nisse index` would write", "never edit it")

    def test_the_index_as_written_passes_and_nothing_near_it_does(self):
        self.write("docs/INDEX.md", "# Index\n\n5\n")
        self.assertEqual(self.check(["docs/INDEX.md"], index=self.index), [])
        self.write("docs/INDEX.md", "# Index\n\n5\n\n")
        self.assertEqual(len(self.failures(index=self.index)), 1)

    def test_what_the_index_holds_is_the_index_writers_business(self):
        self.write("docs/INDEX.md", "TODO: [a module](gone.md)\n")
        self.assertEqual(self.check(["docs/INDEX.md"]), [])


class Questions(OnTheFixture):
    """6. An open question is ready to tap."""

    FILE = "docs/modules/commands.md"

    def ask(self, question):
        self.edit(self.FILE, "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n" + question)

    def test_a_question_ready_to_tap_passes(self):
        self.ask(QUESTION)
        self.assertEqual(self.check([self.FILE]), [])

    def test_a_question_lacking_a_part_fails_and_is_shown_the_shape(self):
        for old, new, lacks in [
                ("- Yes: it shows a mistake at once.\n", "",
                 "two to four answers"),
                ("- Yes:", "- A\n- B\n- C\n- Yes:", "two to four answers"),
                (" (recommended)", "", "the recommended answer first"),
                (" (recommended): a list of minus numbers is\n  noise.\n"
                 "- Yes:", ": a list of minus numbers is\n  noise.\n"
                 "- Yes (recommended):", "the recommended answer first"),
                ("- Decides: the owner", "- Decides:\n- As Decided: before",
                 "`Decides:` and who answers"),
                ("- Blocks the build: no\n", "", "`Blocks the build: yes`"),
                ("- Can be undone: yes", "- Can be undone: perhaps",
                 "`Can be undone: yes` or `no`"),
                ("- Decides: the owner", "- Decides:",
                 "`Decides:` and who answers")]:
            with self.subTest(lacks):
                self.setUp()
                self.ask(QUESTION.replace(old, new))
                self.assert_teaches(
                    self.failures(), self.FILE,
                    "\"Should a count below zero be shown?\" lacks " + lacks,
                    "- <the recommended answer> (recommended): <why>")

    def test_yes_and_no_may_be_written_large(self):
        self.ask(QUESTION.replace("build: no", "build: No"))
        self.assertEqual(self.failures(), [])

    def test_an_answered_question_is_closed(self):
        self.ask("### Should a count below zero be shown?\n\n"
                 "Decided: no, by the owner, 9 December 2026.\n")
        self.assertEqual(self.failures(), [])

    def test_a_question_that_is_not_under_a_heading_fails(self):
        self.ask("Should a count below zero be shown?\n")
        self.assert_teaches(self.failures(), self.FILE,
                            "holds text that is not a question",
                            "### <the question>")

    def test_an_approved_module_has_no_question_that_blocks_the_build(self):
        self.ask(QUESTION.replace("build: no", "build: yes"))
        self.assert_teaches(
            self.failures(), self.FILE, "its state is `approved` and the "
            "open question \"Should a count below zero be shown?\" blocks "
            "the build", "set the state to `designed`")
        self.edit(self.FILE, "state: approved", "state: designed")
        self.assertEqual(self.failures(), [])

    def test_nor_has_a_module_that_is_built(self):
        self.edit("docs/modules/store.md", "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n"
                  + QUESTION.replace("build: no", "build: yes"))
        self.assert_teaches(self.failures(), "docs/modules/store.md",
                            "its state is `built` and the open question", "")


class ChangedDocs(OnTheFixture):
    """7. A changed doc holds no placeholder and no dead link."""

    FILE = "docs/modules/commands.md"

    def test_a_placeholder_fails_in_a_changed_doc_only(self):
        for word in ("TODO: say what it prints", "TBD", "fixme", "XXX"):
            with self.subTest(word):
                self.setUp()
                self.edit(self.FILE, "Run as", word + ". Run as")
                self.assertEqual(self.failures(["docs/PLAN.md"]), [])
                self.assert_teaches(
                    self.failures([self.FILE]), self.FILE,
                    "a placeholder is left on line 32", "Write what belongs")

    def test_a_placeholder_in_code_and_the_state_word_are_left_alone(self):
        self.edit(self.FILE, "Run as", "The state `TODO` or\n`TBD "
                  "FIXME`, a todo, a to-do, and:\n\n```\nTODO: XXX\n```\n\n"
                  "~~~\nTODO\n~~~\n\n````md\n```\nTODO\n```\n````\n\n"
                  "Run as")
        self.assertEqual(self.failures([self.FILE]), [])

    def test_a_changed_doc_that_is_gone_is_passed_over(self):
        (self.root / "docs" / "ARCHITECTURE.md").unlink()
        self.assertEqual(self.failures(["docs/ARCHITECTURE.md"]), [])

    def test_a_template_copied_in_and_left_unfilled_fails(self):
        for name in THE_SET:
            file = ("CLAUDE.md" if name == "CLAUDE.md" else
                    "docs/modules/new.md" if name == "module.md" else
                    f"docs/{name}")
            with self.subTest(name):
                self.setUp()
                self.write(file, read(name))
                slots = [one for one in self.failures([file])
                         if "placeholder" in one.rule]
                self.assertEqual([one.file for one in slots],
                                 [file] * (name in TO_FILL))

    def test_a_link_to_a_file_or_a_section_that_is_not_there_fails(self):
        for target, rule, fix in [
                ("stor.md", "it links to stor.md, and there is no such file",
                 "starts from the folder of the doc"),
                ("../sources/gone.md#counting", "there is no such file", ""),
                ("store.md#behavior",
                 "it links to store.md#behavior, and store.md has no "
                 "section #behavior",
                 "It has: store-the-tally-file, 1-purpose, 2-behaviour"),
                ("#map", "commands.md has no section #map", "6-map"),
                ("/PLAN.md", "there is no such file", "or with `/`"),
                ("../RULES.md?plain=1#rule", "has no section #rule",
                 "It has: rules"),
                ("../../tally/__init__.py#L1", None, None),
                ("../sources/#counting", None, None)]:
            with self.subTest(target):
                self.setUp()
                self.edit(self.FILE, "[`store`](store.md)",
                          f"[`store`]({target})")
                self.assertEqual(self.failures(["docs/PLAN.md"]), [])
                if rule is None:
                    self.assertEqual(self.failures([self.FILE]), [])
                    continue
                self.assert_teaches(self.failures([self.FILE]), self.FILE,
                                    rule, fix)

    def test_a_link_into_a_doc_with_no_heading_says_so(self):
        self.write("docs/bare.md", "No heading here.\n")
        self.edit(self.FILE, "[`store`](store.md)", "[x](../bare.md#top)")
        self.assert_teaches(self.failures([self.FILE]), self.FILE,
                            "bare.md has no section #top",
                            "That file has no heading to point at")

    def test_anchors_are_made_as_github_makes_them(self):
        self.assertEqual(docs_check.anchors(
            "# A `b`, c!\n## Notes\n## Notes\n## Notes\n"
            "```\n## In code\n```\n### See [x_y](z.md) #\n"),
            ["a-b-c", "notes", "notes-1", "notes-2", "see-x_y"])

    def test_links_that_hold_pass(self):
        self.edit(self.FILE, "[`store`](store.md)",
                  "[`store`](store.md#2-behaviour), [here](#6-map), "
                  "[the folder](../sources/), [the web](https://example.com/"
                  "x.md#y), [mail](mailto:a@example.com), `[code](gone.md)`, "
                  "[shouted](HTTPS://EXAMPLE.COM), [bare](//example.com/a), "
                  "[from the top](/docs/PLAN.md#phases), [as text]"
                  "(../PLAN.md?plain=1) and [a title](<../PLAN.md> "
                  "\"the plan\")")
        self.assertEqual(self.failures([self.FILE]), [])

    def test_a_source_that_is_not_on_the_shelf_fails(self):
        self.edit(self.FILE, "first-plan.md#counting]",
                  "first-plan.md#selling]")
        self.assert_teaches(
            self.failures([self.FILE]), self.FILE, "its `sources` name "
            "docs/sources/first-plan.md#selling, and first-plan.md has no "
            "section #selling", "It has: tally-first-notes, counting")

    def test_the_shelf_keeps_whatever_the_owner_gave(self):
        file = "docs/sources/first-plan.md"
        self.edit(file, "## Someday", "TODO: [more](gone.md)\n\n## Someday")
        self.assertEqual(self.failures([file]), [])


class WritesNothing(OnTheFixture):
    """8. The check changes no file."""

    def test_a_run_with_everything_to_say_leaves_the_folder_as_it_was(self):
        self.on_a_branch()
        self.write("tally/history.py", "")
        self.edit("docs/modules/commands.md", "state: approved",
                  "state: done")
        # Touched and not changed: git would like to note that down.
        os.utime(self.root / "tally" / "store.py", (0, 0))
        before = self.snapshot()
        found = docs_check.check(self.root, index=lambda root: "")
        self.assertEqual(len(found), 3, found)
        self.assertEqual(self.snapshot(), before)
        self.assertNotIn("tally/store.py",
                         docs_check.changed_files(self.root))

    def test_a_file_name_that_is_not_text_is_no_trouble(self):
        self.on_a_branch()
        with open(os.fsencode(self.root) + b"/caf\xe9.txt", "w"):
            pass
        run = subprocess.run([sys.executable, str(KIT), str(self.root)],
                             capture_output=True)
        self.assertEqual((run.returncode, run.stderr), (0, b""))

    def test_run_as_a_command_it_prints_and_leaves_the_folder_as_it_was(self):
        self.on_a_branch()
        before = self.snapshot()
        run = subprocess.run([sys.executable, str(KIT), str(self.root)],
                             capture_output=True, text=True)
        self.assertEqual((run.returncode, run.stdout, run.stderr),
                         (0, "docs check: ok\n", ""))
        self.edit("docs/modules/commands.md", "state: approved",
                  "state: done")
        self.grow("docs/PLAN.md", 11000)
        before = self.snapshot()
        run = subprocess.run([sys.executable, str(KIT)], cwd=self.root,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout.split("\n"), [
            "docs/modules/commands.md: its `state` is `done`.",
            "  Fix: `state` is one of stub, designed, approved, building, "
            "built, parked.",
            "warning: docs/PLAN.md: it is 11,000 bytes of a cap of 12 KB, "
            "which is 12,000 bytes, so 1,000 are left.",
            "  Fix: Nothing fails until it is over. " + docs_check.CUT + ".",
            "docs check: 1 to fix, 1 to watch", ""])
        self.assertEqual(self.snapshot(), before)

    def test_a_long_list_is_cut_short(self):
        for doc in (self.root / "docs" / "modules").glob("*.md"):
            self.edit(f"docs/modules/{doc.name}", "kind:", "sort:")
        lines, code = docs_check.report(self.check(), most=6)
        self.assertEqual(code, 1)
        self.assertEqual(lines[4:], [
            "docs/modules/first-count.md: its front matter lacks `kind`.",
            "  Fix: as for docs/modules/commands.md, above.",
            "... and 7 more. Fix these and run it again.",
            "docs check: 10 to fix"])

    def test_many_long_fixes_still_fit_a_screen(self):
        self.edit("docs/modules/commands.md", "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n"
                  + "".join(f"### Question {n}?\n\n- One answer\n\n"
                            for n in range(30)))
        lines, code = docs_check.report(self.check())
        self.assertEqual(lines[-2:], ["... and 17 more. Fix these and run "
                                      "it again.", "docs check: 30 to fix"])
        self.assertEqual(len(lines), 37)


class OwnFormat(OnTheFixture):
    """9. docs/NISSE.md can name the project's own format."""

    def setting(self, line):
        self.edit("docs/NISSE.md", "extra_sections: []", line)

    def test_its_own_section_names_stand_in_for_the_eight(self):
        self.setting("sections: [Purpose, Design, Built]")
        found = self.failures()
        self.assertEqual(len(found), 5 * (1 + 6), found)
        self.assertIn("Add the heading `## Design` after Purpose",
                      found[0].fix)
        for doc in (self.root / "docs" / "modules").glob("*.md"):
            text = doc.read_text(encoding="utf-8")
            text = re.sub(r"## 2\. .*## 8\. ", "## Design\n\nAs built.\n\n"
                          "## 2. ", text, flags=re.S)
            doc.write_text(text, encoding="utf-8")
        self.assertEqual(self.failures(), [])

    def test_an_extra_section_is_allowed_once_it_is_listed(self):
        self.edit("docs/modules/commands.md", "## 6. Map",
                  "## Budget\n\nNone.\n\n## 6. Map")
        self.assertEqual(len(self.failures()), 1)
        self.setting("extra_sections: [Budget]")
        self.assertEqual(self.failures(), [])

    def test_its_own_size_limits_stand_in_for_the_defaults(self):
        self.grow("docs/modules/commands.md", 30000)
        self.grow("docs/modules/store.md", 30001)
        self.grow("docs/PLAN.md", 12001)
        self.grow("CLAUDE.md", 12000)
        self.assertEqual(len(self.failures()), 4)
        self.setting("limits: {module: 30 KB, docs/PLAN.md: 12.5 KB, "
                     "docs/modules/store.md: 31 KB, CLAUDE.md: 15 KB, "
                     "must-read: 50 KB, docs/QUEUE.md: 2 KB}")
        self.assertEqual(self.failures(), [])
        # What grows store.md, which is built, lands under its Built.
        self.assertEqual(
            sorted(one.rule for one in self.check() if "cap" in one.rule),
            ["it is 12,001 bytes of a cap of 12.5 KB, which is 12,500 bytes, "
             "so 499 are left",
             "it is 30,000 bytes of a cap of 30 KB, which is 30,000 bytes, "
             "so 0 are left",
             "it is 30,001 bytes of a cap of 31 KB, which is 31,000 bytes, "
             "so 999 are left"])
        self.grow("docs/QUEUE.md", 3000)
        self.assert_teaches(self.failures(), "docs/QUEUE.md",
                            "it is 3,000 bytes, over the cap of 2 KB, which is 2,000 "
                            "bytes, by 1,000", "")

    def test_nine_tenths_is_exact_whatever_the_cap(self):
        self.setting("limits: {module: 13 KB}")
        self.grow("docs/modules/commands.md", 11699)
        self.assertEqual(self.check(), [])
        self.grow("docs/modules/commands.md", 11700)
        self.assertEqual(len(self.check()), 1)

    def test_its_own_folder_of_module_docs_is_the_one_read(self):
        (self.root / "docs" / "modules").rename(self.root / "modules")
        self.assert_teaches(self.failures(), "docs/modules",
                            "the folder of module docs is not there",
                            "`module_docs` in docs/NISSE.md")
        self.setting("module_docs: modules")
        self.assertEqual(self.failures(), [])
        self.assert_teaches(
            self.failures(["modules/history.md", "tally/history.py"]),
            "modules/history.md", "tally/history.py changed", "")
        self.edit("modules/store.md", "state: built", "state: finished")
        self.assert_teaches(self.failures(), "modules/store.md",
                            "its `state` is `finished`", "")

    def test_its_own_record_of_questions_stands_above_the_nisses(self):
        # An adopted project keeps the questions it answered in its own
        # way. Only those in the nisse's shape below them are read.
        record = ("Two, answered by the owner.\n\n"
                  "1. Should a count below zero be shown?\n"
                  "   a. No (recommended): a list of minus numbers is noise."
                  "\n   b. Yes.\n   Decided: a (the owner, 2 December "
                  "2026).\n")
        self.edit("docs/modules/commands.md",
                  "## 7. Open questions\n\nNone.",
                  "## 7. Open questions\n\n" + record)
        self.assert_teaches(self.failures(), "docs/modules/commands.md",
                            "holds text that is not a question",
                            "### <the question>")
        self.setting("sections:\n  - Purpose\n  - Behaviour\n"
                     "  - Interface\n  - Acceptance\n  - Decisions\n"
                     "  - Map\n  - Open questions\n  - Built")
        self.assertEqual(self.failures(), [])
        self.edit("docs/modules/commands.md", record,
                  record + "\n" + QUESTION.replace(" (recommended)", ""))
        self.assert_teaches(
            self.failures(), "docs/modules/commands.md",
            "\"Should a count below zero be shown?\" lacks the recommended "
            "answer first", "- <the recommended answer> (recommended)")

    def test_a_setting_it_cannot_read_fails(self):
        for line, rule, fix in [
                ("section: [Purpose]", "`section` is not a setting",
                 "`sections`"),
                ("sections: Purpose", "`sections` is not a list",
                 "`[Purpose, Design]`"),
                ("limits: [24 KB]", "`limits` is not a map",
                 "`{module: 40 KB}`"),
                ("limits: {module: big}", "the limit for `module` is `big`",
                 "a number and `KB` or `lines`"),
                ("limits: {modules: 30 KB}", "the limit for `modules` is "
                 "for no doc that is there", "or for `module`"),
                ("extra_sections:\n  - [Budget]",
                 "`extra_sections` is not a list", "`[Budget]`"),
                ("limits: {module 40 KB}", "line 8 cannot be read",
                 "`name: value`"),
                ("main_push: always", "`main_push` is not one of `quiet` "
                 "or `runs`", "Write it as one of `quiet` or `runs`")]:
            with self.subTest(line):
                self.setUp()
                self.setting(line)
                self.assert_teaches(self.failures(), "docs/NISSE.md",
                                    rule, fix)


if __name__ == "__main__":
    unittest.main()
