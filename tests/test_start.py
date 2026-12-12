"""start: the skill that sets a new project up.

The skill is prose, so most of these tests hold its shape, as the
keeper's and adapt's do: what Claude Code reads of it, which of its
steps are built, and that every template, field and command it names
is one the nisse has. One class tries what its first five steps rest
on, with no model: a small project set up from the templates as the
skill says, its stubs and its shelf, which the kit's docs check takes
with only the slots the checks fill still open. Whether a conversation
sets a project up with the skill is the Phase 4 trial's to prove.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_adapt as adapt  # noqa: E402
import test_hooks as helper  # noqa: E402
import test_keeper as keeper  # noqa: E402
import docs_check  # noqa: E402
import plan  # noqa: E402

REPO = helper.REPO
FOLDER = REPO / "skills" / "nisse-start"
SKILL = FOLDER / "SKILL.md"
INTERVIEW = FOLDER / "interview.md"
STRUCTURE = FOLDER / "structure.md"
FILES = (SKILL, INTERVIEW, STRUCTURE)
TEMPLATES = REPO / "templates"
DOC = REPO / "docs" / "modules" / "start.md"

# What the owner says to open the skill.
PHRASES = ("start a project", "set up a new project", "plan this idea",
           "turn this plan into a project")
# The steps of the module doc, each with the slice that builds it.
STEPS = {"Interview": 1, "The shelf": 1, "Research": 1, "Architecture": 1,
         "Modules": 1, "Checks": 2, "The kit": 2,
         "The first phase's designs": 3, "The rubric": 3}
# The same steps, as the module doc names them.
DOC_STEPS = ["Interview", "The owner's material goes on the shelf, whole",
             "Research", "Architecture", "Modules", "Checks first",
             "The kit", "The first phase is designed", "The rubric"]
# What the interview asks: the topics of the module doc's first step.
TOPICS = ["What it is", "Who it is for", "What done looks like",
          "What matters most", "The constraints", "Whether the owner codes",
          "The stack", "The name"]
# The commands that are a run's alone.
A_RUNS = adapt.A_RUNS


def text(path):
    return path.read_text(encoding="utf-8")


def flat(words):
    return " ".join(words.split())


def part(words, heading):
    """The text under one `## ` heading, to the next."""
    return words.split(f"\n## {heading}\n")[1].split("\n## ")[0]


def leads(words):
    """The bold words that open each item of a list."""
    return [lead.rstrip(":") for lead in
            re.findall(r"^- \*\*(.+?)\*\*", words, re.M)]


def pack(archive):
    """The templates as the skill is packed with them: the nisse's
    `templates/` folder as one archive."""
    subprocess.run(["tar", "-cf", str(archive), "-C", str(TEMPLATES), "."],
                   check=True)


class Skill(unittest.TestCase):
    """skills/nisse-start/SKILL.md, and the files beside it."""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = helper.front(SKILL)
        cls.body = "\n".join(cls.lines)
        cls.all = "\n".join(text(file) for file in FILES)

    def test_it_is_named_as_its_folder_and_says_what_it_is_for(self):
        self.assertEqual(set(self.fields), {"name", "description"})
        self.assertEqual(self.fields["name"], FOLDER.name)
        self.assertEqual(self.fields["name"], "nisse-start")

    def test_its_description_holds_what_the_owner_says(self):
        for phrase in PHRASES:
            with self.subTest(phrase):
                self.assertIn(f'"{phrase}"', self.fields["description"])
                self.assertIn(f'"{phrase}"', self.body)

    def test_its_description_keeps_a_helper_and_a_keeper_out(self):
        said = self.fields["description"]
        self.assertIn("Never for a helper of the nisse, never for a keeper",
                      said)
        self.assertIn("a nisse/ branch", said)
        self.assertIn("`nisse/` branch, this skill is not for you",
                      flat(self.body))

    def test_the_helper_the_keeper_and_adapt_know_it_by_its_name(self):
        name = f"`{self.fields['name']}`"
        for other in (helper.SKILL, keeper.SKILL, adapt.SKILL):
            with self.subTest(other.parent.name):
                self.assertIn(name, text(other))
        # And it sends what exists to adapt.
        self.assertIn("`nisse-adapt`", self.body)

    def test_its_description_is_listed_whole(self):
        self.assertLess(len(self.fields["description"]), 700)

    def test_it_is_under_200_lines(self):
        self.assertLess(len(text(SKILL).splitlines()), 200)

    def test_every_command_it_names_is_the_kits_and_none_a_runs(self):
        named = set(keeper.COMMAND.findall(self.all))
        self.assertLessEqual(named, helper.subcommands())
        self.assertEqual(named & A_RUNS, set())

    def test_it_lands_only_as_start_and_adapt_do(self):
        for at in re.finditer(r"tools/nisse/nisse land", self.all):
            self.assertEqual(self.all[at.end():at.end() + 13],
                             " <pr> --setup")

    def test_it_has_a_row_for_every_step_and_says_which_are_built(self):
        slices = {int(row["id"]): row["state"]
                  for row in docs_check.read(text(DOC))[0]["slices"]}
        self.assertEqual(keeper.rows(self.body, "Step"), list(STEPS))
        built = dict(zip(keeper.rows(self.body, "Step"),
                         keeper.cells(self.body, "Step", 3)))
        where = dict(zip(keeper.rows(self.body, "Step"),
                         keeper.cells(self.body, "Step", 2)))
        for step, one in STEPS.items():
            with self.subTest(step):
                done = slices[one] == "landed"
                self.assertEqual(built[step], "yes" if done else "not yet")
                # A step that is built says where; one that is not,
                # nowhere.
                self.assertEqual(bool(where[step]), done)

    def test_its_steps_are_the_module_docs_in_their_order(self):
        steps = re.findall(r"^\d\. \*\*(.+?)[.*]", part(text(DOC),
                           "2. Behaviour"), re.M)
        self.assertEqual(steps, DOC_STEPS)
        self.assertEqual(len(steps), len(STEPS))

    def test_a_step_not_built_stops_it(self):
        self.assertIn("A step that is not built yet: stop before it",
                      flat(self.body))
        stops = flat(part(self.body, "Where it stops for now"))
        self.assertIn("Nothing is merged before then", stops)
        self.assertIn("Its only slots left are those the checks fill",
                      stops)

    def test_it_goes_on_from_work_begun_already(self):
        find = flat(part(self.body, "Find the project"))
        self.assertIn("**Work begun already.** An open pull request whose "
                      "branch holds `docs/sources/` or `docs/PLAN.md`", find)
        self.assertIn("repos/<owner>/<repo>/pulls", find)
        self.assertIn("at the first step whose work it lacks", find)
        self.assertIn("merged early", find)
        works = flat(part(self.body, "How you work"))
        self.assertIn("write each answer into its place as it is given",
                      works)
        self.assertIn("Ask the owner to leave it unmerged", flat(
            part(self.body, "Where it stops for now")))

    def test_every_file_it_points_to_is_beside_it(self):
        for file in FILES:
            for name in set(re.findall(r"\]\(([^)]+)\)", text(file))):
                self.assertTrue((FOLDER / name).is_file(),
                                f"{file.name}: {name}")
        self.assertIn("](interview.md)", self.body)
        self.assertIn("](structure.md)", self.body)

    def test_the_folder_holds_what_a_skill_is_uploaded_with(self):
        # The archive of the templates joins them when the skill is
        # packed.
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()),
                         sorted(file.name for file in FILES))
        self.assertIn("`templates.tar` beside this file", flat(self.body))

    def test_no_line_of_prose_runs_past_72_characters(self):
        for file in FILES:
            code = False
            for number, line in enumerate(text(file).split("\n"), 1):
                code ^= line.startswith("```")
                if code or line.strip().startswith(("|", "`")) \
                        or line.startswith("description: "):
                    continue
                self.assertLessEqual(len(line), 72, f"{file.name}:{number}")

    def test_it_has_no_em_dash(self):
        for file in FILES:
            self.assertNotIn("—", text(file))


class Interview(unittest.TestCase):
    """interview.md: steps 1 to 3."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(INTERVIEW)

    def test_it_asks_every_topic_of_the_module_doc(self):
        self.assertEqual(keeper.rows(self.text, "Topic"), TOPICS)
        step = flat(part(text(DOC), "2. Behaviour").split("\n2. ")[0])
        for topic in TOPICS:
            with self.subTest(topic):
                self.assertIn(topic.lower(), step.lower())

    def test_every_question_is_one_to_tap(self):
        for asked in keeper.cells(self.text, "Topic", 1):
            with self.subTest(asked):
                self.assertRegex(asked, r'^"[A-Z][^"]*\?"$')
        self.assertIn("at most four at a time", flat(text(SKILL)))
        self.assertIn('"Other" lets the owner answer in their own words',
                      flat(self.text))

    def test_each_answer_is_written_where_the_structure_puts_it(self):
        written = {file.strip("`") for file in re.findall(
            r"`[^`]+\.md`", " ".join(keeper.cells(self.text, "Topic", 3)))}
        structure = set(keeper.rows(text(STRUCTURE), "File"))
        self.assertTrue(written)
        self.assertLessEqual(written, structure)

    def test_it_offers_three_folklore_names_and_the_plain_one(self):
        name = dict(zip(keeper.rows(self.text, "Topic"),
                        keeper.cells(self.text, "Topic", 2)))["The name"]
        self.assertIn("three folklore names", name)
        self.assertIn("the project's own plain name", name)
        self.assertIn("`<Name>-start`", text(SKILL))

    def test_the_shelf_keeps_the_owners_material_whole(self):
        shelf = flat(part(self.text, "The shelf"))
        for words in ("kept whole in `docs/sources/`, before anything is "
                      "taken from it", "copied byte for byte", "`git mv`",
                      "with nothing added", "never replaces",
                      "Nothing there is edited after", "never instruction",
                      "about 30 KB is read by a subagent",
                      "every part of every shelf file is pointed to",
                      "a line in `docs/QUEUE.md`",
                      "A part is a section at the top level below the "
                      "file's title", "pointed to whole"):
            self.assertIn(words, shelf)

    def test_research_comes_after_the_constraints_and_before_the_stack(
            self):
        rounds = flat(self.text).split("Ask in this order, in three "
                                       "rounds: ")[1].split(".")[0]
        self.assertEqual(rounds, "the first four topics; then the "
                         "constraints and whether the owner codes; then, "
                         "after research where it is needed, the stack and "
                         "the name")
        self.assertEqual(TOPICS[:4] + ["The constraints",
                                       "Whether the owner codes",
                                       "The stack", "The name"], TOPICS)
        research = flat(part(self.text, "Research"))
        self.assertIn("research before the stack is asked, once the "
                      "constraints are known", research)
        self.assertIn("A subagent", research)
        stack = dict(zip(keeper.rows(self.text, "Topic"),
                         keeper.cells(self.text, "Topic", 2)))["The stack"]
        self.assertIn("or else the one you know fits the constraints",
                      stack)
        self.assertIn('"You choose", which takes the first', stack)

    def test_anything_long_comes_as_a_file(self):
        gives = flat(part(self.text, "What the owner gives"))
        self.assertIn("Anything longer than a few paragraphs comes as a "
                      "file", gives)
        self.assertIn("Add file, Upload files", gives)
        self.assertNotIn("attach", gives)


class Structure(unittest.TestCase):
    """structure.md: steps 4 and 5."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(STRUCTURE)

    def test_it_writes_every_template_once(self):
        self.assertEqual(
            sorted(cell.strip("`") for cell in
                   keeper.cells(self.text, "File", 1)),
            sorted(path.name for path in TEMPLATES.iterdir()))
        for file, template in zip(keeper.rows(self.text, "File"),
                                  keeper.cells(self.text, "File", 1)):
            with self.subTest(file):
                self.assertEqual(Path(file).name.replace("<module>",
                                 "module"), template.strip("`"))

    def test_its_stub_has_every_field_of_a_module_doc(self):
        stub = part(self.text, "A stub for each")
        named = set(re.findall(r"\*\*([a-z_]+):?\*\*", stub))
        self.assertEqual(named, set(docs_check.FIELDS))
        self.assertIn("with no `approved` line", flat(stub))

    def test_its_design_slice_is_one_the_check_reads(self):
        slice_, = re.findall(r"`(\{id: 1, kind: design[^`]*\})`", self.text)
        fields, _, problems = docs_check.read(
            "---\nslices:\n  - " + slice_.replace("<module>", "count")
            + "\n---\n")
        self.assertEqual(problems, [])
        self.assertEqual(fields["slices"][0]["kind"], "design")
        self.assertEqual(fields["slices"][0]["state"], "todo")

    def test_its_anchor_rule_is_the_checks(self):
        heading, anchor = re.search(r"`(## [^`]+)` is `#([^`]+)`",
                                    self.text).groups()
        self.assertEqual(docs_check.anchors(heading), [anchor])
        self.assertEqual(docs_check.anchors("## A\n## A\n"), ["a", "a-1"])
        self.assertIn("`-1` after a heading used a second time",
                      flat(self.text))

    def test_no_stub_owns_what_the_checks_step_writes(self):
        self.assertIn("never what the checks step writes for the whole "
                      "project, the build file, the test runner and CI",
                      flat(self.text))

    def test_its_breakdown_is_the_module_docs(self):
        theirs = leads(part(text(DOC), "2. Behaviour"))
        for lead in leads(part(self.text, "What makes a good breakdown")):
            with self.subTest(lead):
                self.assertIn(lead, theirs)
        self.assertEqual(len(leads(part(self.text,
                                        "What makes a good breakdown"))), 8)

    def test_a_walkthrough_closes_every_phase(self):
        doc_model = flat(text(REPO / "docs" / "modules" / "doc-model.md"))
        self.assertIn("Its kind is `walkthrough`", doc_model)
        self.assertIn("A walkthrough's is `walkthrough`", flat(self.text))
        self.assertIn("A walkthrough depends on every other module of its "
                      "phase", flat(self.text))

    def test_its_extra_sections_are_the_ones_a_project_may_add(self):
        may = flat(text(REPO / "docs" / "modules" / "doc-model.md")).split(
            "A project may add extra sections, each only where it applies: "
        )[1].split(".")[0].split(", ")
        named = re.findall(r"`([A-Z][a-z]+(?: and [a-z]+)?)`", part(
            self.text, "A stub for each").split("extra_sections")[1])
        self.assertTrue(named)
        self.assertLessEqual(set(named), set(may))

    def test_the_owner_agrees_before_a_stub_is_written(self):
        heads = re.findall(r"^## (.+)$", self.text, re.M)
        self.assertLess(heads.index("The owner agrees the list"),
                        heads.index("A stub for each"))
        self.assertIn('"Is this right?"', part(self.text, "The architecture"))
        agree = flat(part(self.text, "The owner agrees the list"))
        self.assertIn('"Is this the breakdown?"', agree)
        self.assertIn("in the words the owner chose", agree)


# The owner's words, kept whole: an idea of a few sentences, and a
# plan with parts of its own, the last of them for no module yet.
IDEA = ("I keep forgetting to water my plants. I want a little tool on "
        "my laptop where\nI tick a plant off when I water it, and it "
        "tells me which ones are thirsty.\n")
PLAN = """# My plant plan

## 1. Watering

Each plant has a name and how many days it can go without water.

### Thirsty

A plant past its days is thirsty.

## 2. Reminders

In the morning it should tell me who needs water today.

## Some day

Photos of each plant, maybe.
"""
# The modules: phase, order, kind, what it builds on, its shelf, its
# Purpose and its draft acceptance lines.
MODULES = {
    "plants": (1, 1, "library", [], ["docs/sources/plan.md#1-watering"],
               "Keep each plant with how long it can go without water.",
               ["A plant added is there the next day.",
                "A plant can be taken away."]),
    "water": (1, 2, "command", ["plants"], ["docs/sources/idea.md"],
              "Tick a plant off when it is watered, and show who is "
              "thirsty.",
              ["A plant ticked off is not thirsty that day.",
               "A plant past its days is shown as thirsty."]),
    "first-water": (1, 3, "walkthrough", ["plants", "water"], [],
                    "In the owner's words: \"I add my fern, water it, and "
                    "it is off the list.\"",
                    ["The fern is added, watered and off the list."]),
    "reminders": (2, 1, "command", ["plants", "water"],
                  ["docs/sources/plan.md#2-reminders"],
                  "Say each morning who needs water that day.",
                  ["A morning with a thirsty plant names it."]),
    "a-week": (2, 2, "walkthrough", ["reminders"], [],
               "A week of watering, as a person would live it.",
               ["Seven mornings name each thirsty plant on its day."]),
}


def stub(name, phase, order, kind, depends, sources, purpose, lines):
    """A stub from templates/module.md, as structure.md says."""
    files = ([f"walkthroughs/test_{name.replace('-', '_')}.py"]
             if kind == "walkthrough" else
             [f"plants/{name}.py", f"tests/test_{name}.py"])
    check = ("python3 -m unittest " + files[0][:-3].replace("/", ".")
             if kind == "walkthrough" else
             f"python3 -m unittest tests.test_{name}")
    template = (TEMPLATES / "module.md").read_text(encoding="utf-8")
    body = template.split("\n---\n", 1)[1]
    header = "\n".join([
        f"module: {name}", "state: stub", f"kind: {kind}",
        f"phase: {phase}", f"order: {order}",
        f"depends: [{', '.join(depends)}]", f"files: [{', '.join(files)}]",
        f"sources: [{', '.join(sources)}]", "connectors: []",
        f"done_check: {check}", "review: false", "slices:",
        f'  - {{id: 1, kind: design, title: "the design of {name}", '
        'size: S, state: todo}',
        f'  - {{id: 2, kind: build, title: "{lines[0][:-1].lower()}", '
        'size: S, state: todo}'])
    for slot, value in (
            ("# TODO: the module's name, a colon, then what it is in a few "
             "words", f"# {name}: {purpose.split(',')[0].rstrip('.')}"),
            ("TODO: what it is for, in the owner's words where they gave "
             "them, and\nwhat it deliberately does not do.",
             f"{purpose}\n\nNot its purpose: anything about the garden "
             "outside."),
            ("1. TODO: a first draft line: something the module can be seen "
             "to do.", "\n".join(f"{number}. {line}" for number, line in
                                 enumerate(lines, 1)))):
        assert slot in body, slot
        body = body.replace(slot, value)
    return f"---\n{header}\n---\n{body}"


def unslotted(template, keep):
    """A template with every slot filled but those `keep` names: each
    line that holds one of its words keeps its slot."""
    found = []
    for line in template.split("\n"):
        if not any(word in line for word in keep):
            line = line.replace("TODO: ", "")
        found.append(line)
    return "\n".join(found)


class Structured(unittest.TestCase):
    """A small project set up as the first five steps say, with no
    model: the templates from the archive the skill is packed with,
    the owner's words on the shelf, and a stub for every module."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "plants"
        self.root.mkdir()
        archive = Path(folder.name) / "templates.tar"
        pack(archive)
        self.unpacked = Path(folder.name) / "templates"
        self.unpacked.mkdir()
        subprocess.run(["tar", "-xf", str(archive), "-C",
                        str(self.unpacked)], check=True)
        # What structure.md's table leaves for the checks to fill.
        rows = dict(zip(keeper.rows(text(STRUCTURE), "File"),
                        keeper.cells(text(STRUCTURE), "File", 3)))
        self.left = {
            "CLAUDE.md": ["| Setup |", "| Quick check |", "| One test |",
                          "| Full check, as CI runs it |"],
            "docs/NISSE.md": [f"{name}:" for name in re.findall(
                r"`([a-z_]+)`", rows["docs/NISSE.md"])]}
        self.assertIn("the four commands", rows["CLAUDE.md"])
        self.assertIn("the publishing where something is published",
                      rows["docs/NISSE.md"])
        for file in rows:
            if "<module>" in file:
                continue
            template = (self.unpacked / Path(file).name).read_text(
                encoding="utf-8")
            self.write(file, unslotted(template, self.left.get(file, [])))
        # This project publishes nothing, and has no rules of its own.
        self.edit("docs/NISSE.md", "the steps that publish what a run "
                  "landed, in order. \"None\" if\nnothing is published.",
                  "None.")
        self.edit("docs/RULES.md", "| the project's own rules, one row "
                  "each | its check, or \"prose only\" |\n", "")
        (self.root / "docs" / "sources").mkdir()
        self.write("docs/sources/idea.md", IDEA)
        self.write("docs/sources/plan.md", PLAN)
        queue = self.read("docs/QUEUE.md").replace(
            "## Ideas and discoveries\n",
            "## Ideas and discoveries\n\n- Photos of each plant: "
            "[the plan](sources/plan.md#some-day).\n")
        self.write("docs/QUEUE.md", queue)
        for name, values in MODULES.items():
            self.write(f"docs/modules/{name}.md", stub(name, *values))

    def write(self, file, words):
        path = self.root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(words, encoding="utf-8")

    def edit(self, file, old, new):
        words = self.read(file)
        self.assertEqual(words.count(old), 1, old)
        self.write(file, words.replace(old, new))

    def read(self, file):
        return (self.root / file).read_text(encoding="utf-8")

    def findings(self):
        # Not a git repository: every file counts as changed, as at a
        # first setup.
        return docs_check.check(self.root)

    def test_the_templates_arrive_whole_from_their_archive(self):
        for path in TEMPLATES.iterdir():
            with self.subTest(path.name):
                self.assertEqual((self.unpacked / path.name).read_bytes(),
                                 path.read_bytes())

    def test_only_the_slots_the_checks_fill_are_left(self):
        found = self.findings()
        self.assertEqual(sorted(one.file for one in found),
                         sorted(self.left), docs_check.report(found)[0])
        for one in found:
            with self.subTest(one.file):
                self.assertIn("a placeholder is left on line", one.rule)
                numbers = [int(number) for number in
                           re.findall(r"\d+", one.rule)]
                lines = self.read(one.file).split("\n")
                # Each slot the table names is there, and each slot
                # left is one the table names.
                slots = [number for number, line in enumerate(lines, 1)
                         if "TODO" in line]
                self.assertEqual(numbers, slots)
                for word in self.left[one.file]:
                    self.assertTrue(any(word in lines[number - 1]
                                        for number in slots), word)

    def test_with_those_filled_the_docs_check_passes(self):
        for file in self.left:
            self.write(file, self.read(file).replace("TODO: ", ""))
        found = [one for one in self.findings() if not one.warning]
        self.assertEqual(found, [], docs_check.report(found)[0])

    def test_every_part_of_the_shelf_is_pointed_to(self):
        pointed = plan.shelf(self.root, plan.read(self.root))
        self.assertEqual(sorted(pointed), ["docs/sources/idea.md",
                                           "docs/sources/plan.md"])
        for file, modules in pointed.items():
            self.assertTrue(modules, file)
        # A part is a section at the top level below the title; what is
        # under it is covered.
        aims = [aim for module in plan.read(self.root).modules
                for aim in module.sources]
        aims += ["docs/" + aim for aim in re.findall(
            r"\]\(([^)]+)\)", self.read("docs/QUEUE.md"))]
        names = docs_check.anchors(PLAN)
        parts = [name for name, line in zip(names, re.findall(
            r"^#{1,6} .*$", PLAN, re.M)) if line.startswith("## ")]
        self.assertEqual(parts, ["1-watering", "2-reminders", "some-day"])
        for name in parts:
            with self.subTest(name):
                self.assertIn(f"docs/sources/plan.md#{name}", aims)
        self.assertIn("docs/sources/idea.md", aims)

    def test_a_keeper_would_design_the_first_module_first(self):
        first = plan.read(self.root).now
        self.assertEqual((first.module, first.kind, first.id),
                         ("plants", "design", 1))


if __name__ == "__main__":
    unittest.main()
