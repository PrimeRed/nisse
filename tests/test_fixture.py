"""trials: the fixtures: structured, idea and rough plan, and the
recorded API answers."""

import collections
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
PROJECT = FIXTURES / "structured"
API = FIXTURES / "api"
IDEA = FIXTURES / "idea" / "idea.md"
PLAN = FIXTURES / "rough-plan" / "plan.md"

sys.path.insert(0, str(FIXTURES.parent / "kit" / "tools" / "nisse"))
import docs_check  # noqa: E402

# Start hands a shelf file over about 30 KB to a subagent to read
# (skills/nisse-start/interview.md). The largest doc the format holds,
# a module doc, is capped at 24 KB (docs/modules/doc-model.md).
READ_BY_A_SUBAGENT = 30_000
LARGEST_CAP = 24_000

# The state the fixture starts in. The toolkit's tests build on it.
MODULES = {"store": "built", "commands": "approved",
           "first-count": "approved", "history": "stub",
           "look-back": "stub"}

CODE = re.compile(r"^```.*?^```|`[^`]+`", re.M | re.S)


def module_docs():
    return sorted((PROJECT / "docs" / "modules").glob("*.md"))


def field(doc, name):
    return re.search(rf"^{name}: (.+)$", doc.read_text(encoding="utf-8"),
                     re.M).group(1)


class Project(unittest.TestCase):

    def test_its_own_full_check_passes(self):
        run = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover"],
            cwd=PROJECT, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_it_has_five_modules_in_these_states(self):
        self.assertEqual({doc.stem: field(doc, "state")
                          for doc in module_docs()}, MODULES)

    def test_each_module_doc_is_named_for_its_module(self):
        for doc in module_docs():
            self.assertEqual(field(doc, "module"), doc.stem)

    def test_each_phase_ends_with_its_walkthrough(self):
        last = {}
        for doc in module_docs():
            phase, order = field(doc, "phase"), int(field(doc, "order"))
            if order > last.get(phase, (0, ""))[0]:
                last[phase] = (order, field(doc, "kind"))
        self.assertEqual({kind for _, kind in last.values()},
                         {"walkthrough"})
        self.assertEqual(sorted(last), ["1", "2"])

    def test_no_slot_is_left_in_its_docs(self):
        docs = [PROJECT / "CLAUDE.md", *(PROJECT / "docs").glob("*.md"),
                *module_docs()]
        self.assertEqual(len(docs), 11)
        for doc in docs:
            text = CODE.sub("", doc.read_text(encoding="utf-8"))
            self.assertNotIn("TODO", text, doc.name)


class Idea(unittest.TestCase):
    """Three sentences describing a small tool, as the owner would type
    them in a first message."""

    def test_it_is_three_sentences_on_one_line(self):
        text = IDEA.read_text(encoding="utf-8")
        self.assertEqual(text.count("\n"), 1)
        self.assertTrue(text.endswith(".\n"))
        self.assertEqual(len(re.findall(r"[.!?](?= |\n)", text)), 3)

    def test_it_names_no_kind_and_no_stack(self):
        # The kind and the stack are start's to ask (D44).
        words = set(re.findall(r"[a-z]+", IDEA.read_text().lower()))
        self.assertFalse(words & {"app", "website", "web", "phone",
                                  "email", "python", "sheet"})


class RoughPlan(unittest.TestCase):
    """One long document mixing goals, design and to-dos, longer than
    the format can hold."""

    @classmethod
    def setUpClass(cls):
        cls.text = PLAN.read_text(encoding="utf-8")
        cls.lines = cls.text.split("\n")
        cls.parts = re.findall(r"^## (.+)$", cls.text, re.M)

    def test_it_is_longer_than_any_doc_and_read_by_a_subagent(self):
        size = len(PLAN.read_bytes())
        self.assertGreater(size, LARGEST_CAP)
        self.assertGreater(size, READ_BY_A_SUBAGENT)

    def test_its_parts_are_the_sections_below_its_one_title(self):
        self.assertTrue(self.lines[0].startswith("# "))
        self.assertEqual(len(re.findall(r"^# ", self.text, re.M)), 1)
        self.assertGreaterEqual(len(self.parts), 20)

    def test_one_heading_comes_twice_and_each_part_has_its_link(self):
        twice = [title for title, count in
                 collections.Counter(self.parts).items() if count > 1]
        self.assertEqual(len(twice), 1)
        names = docs_check.anchors(self.text)
        first = re.sub(r"[^\w\- ]", "", twice[0].lower()).replace(" ", "-")
        self.assertIn(first, names)
        self.assertIn(first + "-1", names)
        self.assertEqual(len(set(names)), len(names))

    def test_it_mixes_goals_design_and_to_dos(self):
        for mark in ("What I want, in order", "What I picture",
                     "- [x] ", "- [ ] ", "UPDATE", "|---|"):
            self.assertIn(mark, self.text)

    def test_it_names_a_stack_and_kinds_for_start_to_ask(self):
        # A stack named for one kind is asked, not taken (D44).
        for name in ("Django", "website", "bot", "form and a sheet"):
            self.assertIn(name, self.text)

    def test_the_owners_placeholder_words_are_bare(self):
        # A stub that quotes them puts them in backticks (structure.md).
        bare = [line for line in self.lines
                if docs_check.SLOT.search(line) and "`" not in line]
        self.assertGreaterEqual(len(bare), 3)
        self.assertNotIn("`", self.text)


class Recordings(unittest.TestCase):

    def test_every_recording_parses_and_is_in_the_index(self):
        names = sorted(path.name for path in API.glob("*.json"))
        for name in names:
            with self.subTest(name):
                json.loads((API / name).read_text(encoding="utf-8"))
        index = (API / "README.md").read_text(encoding="utf-8")
        self.assertEqual(
            sorted(re.findall(r"^\| `([\w-]+\.json)` \|", index, re.M)),
            names)


if __name__ == "__main__":
    unittest.main()
