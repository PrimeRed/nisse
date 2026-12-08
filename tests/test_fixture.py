"""trials: the structured fixture, and the recorded API answers."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
PROJECT = FIXTURES / "structured"
API = FIXTURES / "api"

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
