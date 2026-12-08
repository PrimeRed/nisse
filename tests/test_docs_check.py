"""doc-model: the templates a project's first docs are copied from.

The tests of the docs check itself join this file with slice 2.
"""

import re
import unittest
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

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


if __name__ == "__main__":
    unittest.main()
