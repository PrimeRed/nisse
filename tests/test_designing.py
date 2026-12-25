"""What a brief adds for a slice that designs: the lines of the other
docs that name its module, what its doc has left under its caps, and a
finished design to take the shape from. The briefs themselves are held
in `tests/test_landing.py` and `tests/test_toolkit.py`.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "kit" / "tools" / "nisse"))
sys.dont_write_bytecode = True

import designing            # noqa: E402
import docs_check           # noqa: E402
import mentions             # noqa: E402
import plan                 # noqa: E402

DOC = """---
module: b
depends: [a]
---

# b: a part that uses `a`

It keeps to `a`. What `a 2` lands, it shows; `ab` and `a-b` are
others. See [the other](a.md#map), e.g. its Map.

- WHEN `a` fails, it says so
  in one line.
1. A line of its own? `a.save()` is called.

| `a` | keeps it. Whole. |

```
`a` in code
```

  affects: a, `a`
"""


class Sentences(unittest.TestCase):
    """What names a module, sentence by sentence, with its line."""

    def named(self, text, name="a"):
        names = mentions.naming(name)
        return [(line, said) for line, said in mentions.sentences(text)
                if names.search(said)]

    def test_each_sentence_that_names_it_is_found_whole_on_its_line(self):
        self.assertEqual(self.named(DOC), [
            (6, "b: a part that uses `a`"),
            (8, "It keeps to `a`."),
            (8, "What `a 2` lands, it shows; `ab` and `a-b` are others."),
            (9, "See [the other](a.md#map), e.g. its Map."),
            (11, "WHEN `a` fails, it says so in one line."),
            (13, "`a.save()` is called."),
            (15, "`a` | keeps it. Whole.")])

    def test_another_modules_name_is_not_its_own(self):
        self.assertEqual(self.named("It is `a-b`, `ab` and [x](ab.md).\n"),
                         [])

    def test_a_line_of_the_queue_names_it_first(self):
        self.assertEqual(self.named("- a: it is slow.\n- b: so is a: no.\n"),
                         [(1, "a: it is slow.")])

    def test_one_that_only_moved_is_no_change(self):
        def line(number, text):
            return mentions.Line("docs/b.md", number, text)
        before = [line(1, "x"), line(2, "y")]
        after = [line(5, "y"), line(6, "y"), line(7, "z")]
        self.assertEqual(mentions.fresh(after, before), [line(6, "y"),
                                                         line(7, "z")])
        self.assertEqual(mentions.fresh(before, after), [line(1, "x")])


class Quoted(unittest.TestCase):
    """The lines a brief quotes, few enough for a screen, and all of
    them in a file."""

    def test_past_the_most_the_rest_are_in_the_file_it_names(self):
        said = [mentions.Line("docs/b.md", n, f"`a` does {n}")
                for n in range(1, 13)]
        lines = designing.quoted("a", [], said, 3)
        self.assertEqual(lines[:5], [
            "What the other docs say of `a`, by the lines that name it:",
            "  docs/b.md:1: `a` does 1", "  docs/b.md:2: `a` does 2",
            "  docs/b.md:3: `a` does 3", "  ... and 9 more"])
        kept = re.match(r"Each of them whole: (\S+)\. ", lines[5])[1]
        self.addCleanup(Path(kept).unlink)
        self.assertIn("  docs/b.md:12: `a` does 12", Path(kept).read_text())

    def test_a_long_line_is_cut_around_the_name(self):
        text = "x " * 400 + "`a` " + "y " * 400
        said = designing.cut(text, "a")
        self.assertIn("`a`", said)
        self.assertLess(len(said), designing.WIDEST + 10)
        self.assertTrue(said.startswith("... ") and said.endswith(" ..."))

    def test_a_line_cut_only_at_its_start_is_in_the_file_whole(self):
        text = "x " * 400 + "`a`"
        lines = designing.quoted("a", [], [
            mentions.Line("docs/b.md", 1, text)], 3)
        self.assertTrue(lines[1].endswith(" `a`"))
        kept = Path(re.match(r"Each of them whole: (\S+)\. ", lines[2])[1])
        self.addCleanup(kept.unlink)
        self.assertIn(text, kept.read_text())

    def test_only_the_modules_own_doc_is_left_out(self):
        with tempfile.TemporaryDirectory() as folder:
            modules = Path(folder, "docs", "modules")
            modules.mkdir(parents=True)
            for file in (modules / "a.md", modules.parent / "a.md"):
                file.write_text("`a` holds X.\n")
            self.assertEqual([one.file for one in mentions.named(
                plan.Folder(Path(folder)), "docs/modules", "a")],
                ["docs/a.md"])

    def test_a_landing_that_changed_none_says_where_to_look(self):
        each = {"slice": "b-1", "commit": "0123456789", "new": [],
                "gone": []}
        self.assertEqual(designing.quoted("a", [each], [], 3)[1],
                         "  b-1, 0123456: none. `git diff 0123456^1 0123456 "
                         "-- docs` shows what else it changed")
        self.assertEqual(designing.quoted("a", [], [], 3),
                         ["No other doc names `a`."])


class Pattern(unittest.TestCase):
    """The finished design a whole design takes its shape from."""

    def module(self, name, state, kind="screen", read=100, review="false"):
        one = plan.Module(name, f"docs/modules/{name}.md", {
            "state": state, "kind": kind, "phase": "1", "order": "1",
            "review": review, "slices": [{
                "id": "1", "kind": "build", "state": "todo"}]}, "")
        one.read = read
        return one

    def shape(self, *others):
        mine = self.module("a", "stub")
        return designing.pattern(plan.Plan([mine, *others]), mine)

    def test_its_kind_comes_first_then_one_to_build_then_the_middle_size(
            self):
        one = self.module
        self.assertEqual(self.shape(), "")
        self.assertEqual(self.shape(one("b", "stub"), one("c", "designed"),
                                    one("d", "approved", review="true")), "")
        others = [one("b", "approved", "store"), one("c", "built")]
        self.assertEqual(self.shape(*others), "docs/modules/c.md")
        others += [one(name, "approved", read=read) for name, read in
                   (("d", 900), ("e", 10), ("f", 300))]
        self.assertEqual(self.shape(*others), "docs/modules/f.md")


class Room(unittest.TestCase):
    """What a doc has left, by its own cap and by the must-read's."""

    def test_the_tighter_of_its_two_caps_is_said(self):
        with tempfile.TemporaryDirectory() as folder:
            docs = Path(folder, "docs", "modules")
            docs.mkdir(parents=True)
            Path(folder, "CLAUDE.md").write_text("c" * 30000)
            docs.joinpath("a.md").write_text(
                "a" * 9000 + "\n## Open questions\n### Which?\n" + "q" * 999)
            room = docs_check.room(folder, "docs/modules/a.md")
        self.assertEqual(room["doc"], {"used": 9018, "most": 24000,
                                       "unit": "bytes"})
        self.assertEqual(room["must_read"]["used"], 39018)
        self.assertEqual(designing.spare("a.md", room), (
            "Size: a.md is 9,018 bytes, of a cap of 24,000: 14,982 are left. "
            "Its open questions do not count. The must-read, which is "
            "CLAUDE.md, docs/RULES.md and the doc together, has a cap of "
            "40,000, and leaves 982."))


if __name__ == "__main__":
    unittest.main()
