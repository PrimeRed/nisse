"""start: the skill that sets a new project up.

The skill is prose, so most of these tests hold its shape, as the
keeper's and adapt's do: what Claude Code reads of it, which of its
steps are built, and that every template, field and command it names
is one the nisse has. One class tries what its first five steps rest
on, with no model: a small project set up from the templates as the
skill says, its stubs and its shelf, which the kit's docs check takes
with only the slots the checks fill still open. Another carries the
same project through steps 6 and 7: its commands, CI as the skill
gives it, and the kit from its archive, whose check then passes. The
CI's own rule for a pull request of docs alone is run as GitHub would
run it. A third runs the kit's own choice of slices over the run that
step 8 opens: it designs the phases the owner chose and closes, and
the first run after it builds. Whether a conversation sets a project
up with the skill is the Phase 4 trial's to prove.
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
import decide  # noqa: E402
import docs_check  # noqa: E402
import kit  # noqa: E402
import land  # noqa: E402
import plan  # noqa: E402
import run  # noqa: E402

REPO = helper.REPO
FOLDER = REPO / "skills" / "nisse-start"
SKILL = FOLDER / "SKILL.md"
INTERVIEW = FOLDER / "interview.md"
SKETCH = FOLDER / "sketch.md"
STRUCTURE = FOLDER / "structure.md"
CHECKS = FOLDER / "checks.md"
DESIGNS = FOLDER / "designs.md"
RUBRIC = FOLDER / "rubric.md"
FILES = (SKILL, INTERVIEW, SKETCH, STRUCTURE, CHECKS, DESIGNS, RUBRIC)
TEMPLATES = REPO / "templates"
DOC = REPO / "docs" / "modules" / "start.md"

# What the owner says to open the skill.
PHRASES = ("start a project", "set up a new project", "plan this idea",
           "turn this plan into a project")
# The steps of the module doc, each with the last slice that built it.
# Slice 4 added the kind of thing it is to the interview and research,
# and slice 5 the sketch that opens the architecture.
STEPS = {"Interview": 4, "The shelf": 1, "Research": 4, "Architecture": 5,
         "Modules": 1, "Checks": 2, "The kit": 2,
         "The first phase's designs": 3, "The rubric": 3}
# The same steps, as the module doc names them.
DOC_STEPS = ["Interview", "The owner's material goes on the shelf, whole",
             "Research", "Architecture", "Modules", "Checks first",
             "The kit", "The first phase is designed", "The rubric"]
# What the interview asks: the topics of the module doc's first step.
TOPICS = ["What it is", "Who it is for", "What done looks like",
          "What matters most", "The constraints", "Whether the owner codes",
          "What kind of thing it is", "The stack", "The name"]
# The commands that are a run's alone. The designs' run, which start
# keeps, is opened with the first, and a question its designs leave
# open is answered with the second.
A_RUNS = adapt.A_RUNS
DESIGNS_RUN = {"run open", "answer"}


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
        # Only the designs' run opens one, and the keeper's skill keeps
        # it: what a wake runs is named there, not here.
        for file in FILES:
            with self.subTest(file.name):
                found = set(keeper.COMMAND.findall(text(file))) & A_RUNS
                self.assertEqual(found, DESIGNS_RUN if file == DESIGNS
                                 else set())

    def test_it_lands_only_as_start_and_adapt_do(self):
        for at in re.finditer(r"tools/nisse/nisse land", self.all):
            self.assertEqual(self.all[at.end():at.end() + 13],
                             " <pr> --setup")

    def test_it_has_a_row_for_every_step_and_says_where_it_is(self):
        slices = {int(row["id"]): row["state"]
                  for row in docs_check.read(text(DOC))[0]["slices"]}
        self.assertEqual(keeper.rows(self.body, "Step"), list(STEPS))
        where = dict(zip(keeper.rows(self.body, "Step"),
                         keeper.cells(self.body, "Step", 2)))
        for step, one in STEPS.items():
            with self.subTest(step):
                # Every step is built, and its row says where.
                self.assertEqual(slices[one], "landed")
                names = re.findall(r"\]\(([a-z]+\.md)\)", where[step])
                self.assertEqual(len(names), 2 if step == "Architecture"
                                 else 1)
                for name in names:
                    self.assertIn(FOLDER / name, FILES)

    def test_its_interview_and_research_rows_are_the_interviews(self):
        where = dict(zip(keeper.rows(self.body, "Step"),
                         keeper.cells(self.body, "Step", 1)))
        asked, at = where["Interview"].lower(), -1
        for topic in TOPICS:
            with self.subTest(topic):
                words = {"The name": "name"}.get(topic, topic.lower())
                found = asked.find(words, at + 1)
                self.assertGreater(found, at)
                at = found
        self.assertIn("always into the kinds of thing it could be, with "
                      "the shape worked out with the owner where none fits",
                      where["Research"])
        self.assertIn("researches the kinds of thing it could be",
                      self.fields["description"])

    def test_its_steps_are_the_module_docs_in_their_order(self):
        steps = re.findall(r"^\d\. \*\*(.+?)[.*]", part(text(DOC),
                           "2. Behaviour"), re.M)
        self.assertEqual(steps, DOC_STEPS)
        self.assertEqual(len(steps), len(STEPS))

    def test_after_step_7_it_lands_designs_and_scores_again(self):
        after = part(self.body, "After step 7")
        self.assertIn("It has no slot left, and its checks pass here",
                      flat(after))
        self.assertIn("by a road that skips the gate", flat(after))
        self.assertIn("Nothing is merged but by the landing", flat(after))
        # The structure lands before the designs, since a helper's
        # branch is cut from main, and the rubric is scored on either
        # side of them.
        order = re.findall(r"^\d\. (.+?)(?=^\d\. |\Z)", after.split(
            "in this order:")[1], re.M | re.S)
        self.assertEqual([re.findall(r"\]\(([a-z]+\.md)\)", one)
                          for one in order],
                         [["rubric.md"], ["designs.md"], ["rubric.md"]])
        self.assertIn("first pass", order[0])
        self.assertIn("second pass", order[2])
        self.assertNotIn("not built", self.body)

    def test_it_goes_on_from_work_begun_already(self):
        find = flat(part(self.body, "Find the project"))
        self.assertIn("an open pull request whose branch holds "
                      "`docs/sources/` or `docs/PLAN.md`", find)
        self.assertIn("repos/<owner>/<repo>/pulls", find)
        self.assertIn("at the first step whose work it lacks", find)
        # Main first: once it holds the structure, every branch holds
        # the shelf, and a slice's branch is never start's.
        self.assertIn("Look at `main` first. Where it has no "
                      "`docs/PLAN.md`", find)
        self.assertIn("a branch not under `nisse/`", find)
        # A structure on main: by its runs, the first pass and the
        # designs, the designs' run of a start that has gone, or what
        # the designs leave and the second pass.
        self.assertIn("Where `main` holds what these steps write and "
                      "nothing more", find)
        self.assertIn("No run open, and none closed: the rubric's first "
                      "pass, on `main`, then the designs", find)
        self.assertIn("take it over as the skill `nisse` takes over a run",
                      find)
        self.assertIn("One closed: what the designs leave", find)
        works = flat(part(self.body, "How you work"))
        self.assertIn("write each answer into its place as it is given",
                      works)
        self.assertIn("Ask the owner to leave the pull request to the "
                      "landing", flat(part(self.body, "After step 7")))

    def test_every_file_it_points_to_is_beside_it(self):
        for file in FILES:
            for name in set(re.findall(r"\]\(([^)]+)\)", text(file))):
                self.assertTrue((FOLDER / name).is_file(),
                                f"{file.name}: {name}")
        self.assertIn("](interview.md)", self.body)
        self.assertIn("](sketch.md)", self.body)
        self.assertIn("](structure.md)", self.body)
        self.assertIn("](checks.md)", self.body)
        self.assertIn("](designs.md)", self.body)
        self.assertIn("](rubric.md)", self.body)

    def test_the_folder_holds_what_a_skill_is_uploaded_with(self):
        # The archives of the templates and the kit join them when the
        # skill is packed.
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()),
                         sorted(file.name for file in FILES))
        self.assertIn("`templates.tar` beside this file", flat(self.body))
        self.assertIn("The kit is `kit.tar` beside this file", flat(
            text(CHECKS)))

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

    def test_a_question_carries_what_it_asks_the_owner_to_agree(self):
        # F23: the phone may show a question without the message
        # before it. Each question that asks agreement offers a way
        # to say so.
        rule = flat(text(SKILL))
        self.assertIn("A question stands on its own", rule)
        self.assertIn('never points to text "above"', rule)
        self.assertIn("never only in your thinking", rule)
        self.assertIn("whole in the preview of each answer that agrees",
                      rule)
        for path, where, asked in (
                (INTERVIEW, "The interview", '"Is this right?"'),
                (INTERVIEW, "Research", '"Is this the shape?"'),
                (STRUCTURE, "The architecture", '"Is this right?"'),
                (STRUCTURE, "The owner agrees the list",
                 '"Is this the breakdown?"'),
                (DESIGNS, "The run's settings", '"Start the designs?"')):
            with self.subTest(asked, where=where):
                said = flat(part(text(path), where))
                self.assertIn(asked, said)
                self.assertIn('"I can\'t see it"', said)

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

    def answers(self, topic):
        return dict(zip(keeper.rows(self.text, "Topic"),
                        keeper.cells(self.text, "Topic", 2)))[topic]

    def test_research_comes_before_the_kind_and_again_before_the_stack(
            self):
        rounds = flat(self.text).split("Ask in this order, in four "
                                       "rounds: ")[1].split(".")[0]
        self.assertEqual(rounds, "the first four topics; then the "
                         "constraints and whether the owner codes; then, "
                         "after research into the kinds, what kind of thing "
                         "it is; then, after research where it is needed, "
                         "the stack and the name")
        self.assertEqual(TOPICS[:4] + ["The constraints",
                                       "Whether the owner codes",
                                       "What kind of thing it is",
                                       "The stack", "The name"], TOPICS)
        research = flat(part(self.text, "Research"))
        heads = re.findall(r"^### (.+)$", part(self.text, "Research"), re.M)
        self.assertEqual(heads, ["Into the kinds", "Shaping it with the "
                                 "owner", "Into the stack"])
        self.assertIn("Into the kinds Always, once the constraints are "
                      "known", research)
        self.assertIn("Into the stack Where the stack or the domain is "
                      "unfamiliar, or the material names no stack for the "
                      "kind chosen, once the kind is known", research)
        self.assertIn("Subagents do it, with the `Agent` tool", research)
        self.assertIn("reads the sources, not only what a search says of "
                      "them", research)
        stack = self.answers("The stack")
        self.assertIn("or else the one you know fits the kind and the "
                      "constraints", stack)
        self.assertIn('"You choose", which takes the first', stack)

    def test_several_kinds_are_looked_at_in_depth_one_less_obvious(self):
        kinds = flat(self.text.split("\n### Into the kinds\n")[1].split(
            "\n### ")[0])
        self.assertIn("Choose three to five that the project could be",
                      kinds)
        self.assertIn("at least one less obvious idea, one a person would "
                      "not name first", kinds)
        self.assertIn("One subagent looks at each, in depth", kinds)
        # What each gives back: D44's usual parts, real examples and
        # what those who built one learned the hard way.
        for words in ("its usual parts;", "real things of that kind",
                      "learned the hard way;", "to build and to run",
                      "how well it fits what the owner has said"):
            self.assertIn(words, kinds)
        self.assertIn("The less obvious idea is among them where it holds "
                      "up against the others", kinds)
        # The owner sees what research found before choosing.
        self.assertIn("Then one message: each kind looked at, in two lines, "
                      "with a real example and the hardest lesson", kinds)
        self.assertIn("Where none fits well, say so and why, and shape it "
                      "with the owner instead of asking", kinds)

    def test_the_kind_is_one_question_with_its_trade_offs(self):
        kind = self.answers("What kind of thing it is")
        # Two or three kinds and the shaping: four answers at most, as
        # every tap question has.
        self.assertIn("two or three kinds that research found to fit, "
                      "each with its trade-off in a line, the closest "
                      "first with its reason", kind)
        self.assertIn('"Shape it with me"', kind)
        self.assertIn("Shape it with me", part(self.text, "Research"))
        # It is asked even where the material names one, and its
        # decision keeps where research looked.
        said = flat(part(self.text, "The interview"))
        self.assertIn("**The kind** is asked even where the material "
                      "names one: that kind is among those research looks "
                      "at and those offered, first where it fits best, and "
                      "otherwise with its trade-off", said)
        self.assertIn("A stack the material names for another kind is then "
                      "asked, not taken", said)
        # What step 4 needs is written as the kind is answered, since the
        # summaries are not kept.
        self.assertIn("the kinds weighed beside it, the lessons the project "
                      "must heed, and the sources research read", said)
        self.assertIn("A shape that mixes kinds names each of them", said)
        self.assertIn("Its usual parts are written at once as the first "
                      "lines of the components in `docs/ARCHITECTURE.md`",
                      said)
        self.assertIn("The summaries are not kept as files",
                      flat(part(self.text, "Research")))
        # Where it runs is the kind's: a tap among the constraints could
        # settle it before research.
        constraints = self.answers("The constraints")
        self.assertNotIn("where it runs,", constraints)
        self.assertIn("since where it runs is the kind's to settle",
                      constraints)
        written = dict(zip(keeper.rows(self.text, "Topic"),
                           keeper.cells(self.text, "Topic", 3)))
        self.assertIn("a decision in `docs/PLAN.md`",
                      written["What kind of thing it is"])

    def test_the_shape_is_worked_out_with_the_owner_where_none_fits(self):
        shaping = flat(self.text.split("\n### Shaping it with the owner\n")[
            1].split("\n### ")[0])
        self.assertIn('Where no kind fits well, or the owner taps "Shape it '
                      'with me" or answers in their own words', shaping)
        self.assertIn("over a few rounds, each one message and one tap "
                      "question", shaping)
        # Mixing kinds, or building on the owner's words.
        self.assertIn("It may mix kinds", shaping)
        self.assertIn("build on the owner's words", shaping)
        self.assertIn("The first round begins from the owner's words where "
                      "they gave some, and otherwise from the kind research "
                      "found closest", shaping)
        self.assertIn('"Is this the shape?", carries the shape and offers '
                      '"Yes, this is it" (recommended, with its reason)',
                      shaping)
        self.assertIn("the next round builds on them", shaping)
        self.assertIn("A kind brought in that research has not looked at "
                      "is looked at", shaping)
        self.assertIn("Where the third round ends with no yes, show the "
                      "shape as the owner's last answer leaves it and ask "
                      '"Go on shaping?", with "Take this shape" '
                      "(recommended:", shaping)
        self.assertIn('At "Keep going", ask it again after each round',
                      shaping)
        self.assertIn("The shape the owner says yes to, or takes, is the "
                      "kind's answer", shaping)

    def test_the_architecture_begins_from_what_research_found(self):
        architecture = flat(part(text(STRUCTURE), "The architecture"))
        self.assertIn("They begin from the usual parts of the kind of "
                      "thing it is, or of each kind its shape mixes, which "
                      "the interview wrote there", architecture)
        self.assertIn("the lessons in the kind's decision: each that a "
                      "check can hold becomes a line of what the build "
                      "refuses, naming that decision", architecture)
        self.assertIn("with a line for each lesson of the kind's decision, "
                      "or finding of its sketch, that no check holds and "
                      "that falls to this module",
                      flat(part(text(STRUCTURE), "A stub for each")))

    def test_anything_long_comes_as_a_file(self):
        gives = flat(part(self.text, "What the owner gives"))
        self.assertIn("Anything longer than a few paragraphs comes as a "
                      "file", gives)
        self.assertIn("Add file, Upload files", gives)
        self.assertNotIn("attach", gives)


class Sketch(unittest.TestCase):
    """sketch.md: the rough version of the main thing that the owner
    tries before the architecture is written (D45)."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(SKETCH)
        cls.flat = flat(cls.text)

    def test_it_opens_step_4_before_the_architecture_is_written(self):
        self.assertIn("The opening of step 4, once the owner has said yes "
                      "to the interview's summary", self.flat)
        self.assertIn("Step 4 opens with the sketch, as "
                      "[`sketch.md`](sketch.md) says: the owner tries a "
                      "rough version of the main thing before the "
                      "architecture is written", flat(text(STRUCTURE)))
        where = dict(zip(keeper.rows(text(SKILL), "Step"),
                         keeper.cells(text(SKILL), "Step", 2)))
        self.assertEqual(where["Architecture"], "[`sketch.md`](sketch.md), "
                         "then [`structure.md`](structure.md)")
        # The module doc's step 4 is what it builds.
        step = flat(part(text(DOC), "2. Behaviour").split("\n4. ")[1]
                    .split("\n5. ")[0])
        self.assertIn("Before the owner agrees it, a rough version of the "
                      "main thing is made for the owner to try, and thrown "
                      "away whatever the answer", step)
        self.assertIn("has the owner try a rough sketch",
                      helper.front(SKILL)[0]["description"])
        # The architecture takes in what the try showed, and a shape
        # changed there, or taken in the shaping, is tried first.
        structure = flat(text(STRUCTURE))
        self.assertIn("which the interview wrote there, and take in what "
                      "the try of the sketch showed", structure)
        self.assertIn("A change that alters the shape goes back to "
                      "[`sketch.md`](sketch.md), and the new shape is tried "
                      "before the architecture is shown again", structure)
        self.assertIn('"Take this shape" (recommended: a rough sketch of it '
                      "is tried before the architecture", flat(text(
                          INTERVIEW)))
        self.assertNotIn("the architecture is shown to the owner next",
                         flat(text(INTERVIEW)))

    def test_a_subagent_makes_it_so_this_conversation_holds_little(self):
        making = flat(part(self.text, "Making it"))
        self.assertIn("One subagent makes it, with the `Agent` tool, so "
                      "that this conversation holds only what it gives "
                      "back", making)
        # It reads what the interview wrote, rather than being told it.
        self.assertIn("what to read: `docs/PLAN.md`", making)
        self.assertIn("the first lines of the components in "
                      "`docs/ARCHITECTURE.md`, the kind's usual parts",
                      making)
        self.assertIn("what it gives back, in ten lines at most: the "
                      "page's link", making)

    def test_it_does_the_main_thing_as_its_kind_would(self):
        making = flat(part(self.text, "Making it"))
        self.assertIn("one page that does the main thing a person does "
                      "with the first version, as it would look and answer "
                      "where it runs", making)
        # The kinds of D44, and the less obvious ones research may bring.
        for words in ("For a screen, as a website or a phone app has",
                      "For a tool typed at a computer",
                      "For a job that runs on its own: what it delivers",
                      "For a chat: the conversation",
                      "A shape that mixes kinds shows each part as its "
                      "kind would"):
            self.assertIn(words, making)
        self.assertIn("sized for the phone the owner tries it on", making)

    def test_it_is_rough_and_fakes_what_it_cannot_do(self):
        making = flat(part(self.text, "Making it"))
        self.assertIn("rough on purpose: the main thing and nothing round "
                      "it, in plain looks", making)
        self.assertIn("made-up data, said once to be made up; nothing "
                      "saved, nothing sent, no sign-in", making)
        self.assertIn("what it fakes", making)
        self.assertIn("what it fakes", flat(part(self.text, "The try")))

    def test_it_is_a_private_page_made_outside_the_checkout(self):
        making = flat(part(self.text, "Making it"))
        # Nothing the session writes may stay in the checkout (F19), and
        # what is kept outside it is keyed by the session's id (F20).
        self.assertIn("the folder to write it in, given in full: outside "
                      "the checkout, with this session's id in its name",
                      making)
        self.assertIn("published as a private page on claude.ai with the "
                      "`claude-artifacts` tools", making)
        self.assertIn("with `SendUserFile`, to render", flat(self.text))
        # Where neither road works, the step does not stall, and neither
        # road is taken as tried.
        self.assertIn("Where that fails too, show the main thing in words",
                      self.flat)
        self.assertIn("Neither road has been tried from the owner's phone "
                      "yet: the Phase 4 trial is the first", self.flat)

    def test_the_owners_verdict_is_a_tap_with_none_recommended(self):
        try_ = part(self.text, "The try")
        self.assertIn('Then "Is this the right shape?", with none '
                      "recommended, since only the owner can judge it",
                      flat(try_))
        self.assertIn("Where the answer is the owner's alone to choose",
                      flat(text(SKILL)))
        answers = keeper.rows(try_, "Answer")
        self.assertEqual(answers, ['"Yes, this is it"', '"Wrong shape"',
                                   '"Not tried yet"'])
        self.assertNotIn("recommended", " ".join(answers))
        # It is thrown away whatever the answer, and the owner is told.
        self.assertIn("it is thrown away whatever the answer, so that only "
                      "whether it is the right thing matters", flat(try_))
        self.assertIn('"Other" takes the owner\'s words. A change within '
                      'the shape counts as "Yes, this is it", with the '
                      "change in the sentence that the try leaves",
                      flat(try_))
        self.assertIn("A later conversation knows no link from an earlier "
                      "one: it makes a new sketch", flat(try_))
        self.assertIn('Words that say the shape is wrong are "Wrong shape"',
                      flat(try_))

    def test_a_wrong_shape_is_shaped_again_and_sketched_in_its_turn(self):
        again = flat(part(self.text, "Shaping again"))
        self.assertIn('Ask "What should it be instead?", with two or three '
                      "answers drafted from the sketch and the kinds "
                      "weighed: a kind that came close in research, the "
                      "closest first with its reason", again)
        self.assertIn("the shaping rounds of [`interview.md`](interview.md) "
                      "begin from it", again)
        self.assertIn("\n### Shaping it with the owner\n", text(INTERVIEW))
        # A replaced decision is marked superseded, as the project's
        # plan says of every decision.
        self.assertIn("The kind's decision is marked superseded, as the "
                      "plan's rule for a replaced decision says, with what "
                      "the try showed", again)
        self.assertIn("A decision that is replaced is marked superseded, "
                      "never rewritten", flat(text(TEMPLATES / "PLAN.md")))
        self.assertIn("naming the scrapped one among the kinds weighed",
                      again)
        # The next sketch reads the new shape's usual parts.
        self.assertIn("Its usual parts replace the old ones as the first "
                      "lines of the components", again)
        self.assertIn("Where the stack was chosen for the old kind, the "
                      "stack is asked again", again)
        self.assertIn("The new shape is sketched and tried in its turn",
                      again)
        self.assertIn("The sketches made so far are counted by the "
                      "superseded kinds' decisions that a try scrapped",
                      again)
        self.assertIn('From the third sketch on, ask first: "Sketch this '
                      'one too?", with "Yes" (recommended:', again)

    def test_what_the_try_showed_is_kept_and_nothing_of_the_sketch(self):
        leaves = flat(part(self.text, "What the try leaves"))
        self.assertIn("After each try, the sketch's folder is deleted",
                      leaves)
        self.assertIn("nothing in the project links to it", leaves)
        # Each way out of the step leaves the sentence that Done reads,
        # so a later conversation knows the step is done.
        done = flat(part(self.text, "Done"))
        tried, untried = re.findall(r'"([^"]+)" the day', leaves)
        self.assertEqual(tried, "Tried as a rough sketch on")
        self.assertEqual(untried, "Not tried as a sketch, on the owner's "
                         "word, on")
        self.assertIn(f'ends with "{tried}" or "{untried}", and the day',
                      done)
        self.assertIn('At "Go on without": "' + untried, leaves)
        self.assertIn("A later conversation that finds it with neither "
                      "makes the sketch before anything else of step 4",
                      done)
        self.assertIn("at the first step whose work it lacks",
                      flat(text(SKILL)))
        self.assertIn("Nothing of the sketch is in the checkout", done)
        self.assertIn("Put any of the sketch in the project, or start a "
                      "module from it: it is thrown away whatever the "
                      "answer", flat(part(text(SKILL), "What you never do")))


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
                                        "What makes a good breakdown"))), 9)

    def test_the_architecture_names_the_seams_of_the_five_principles(self):
        # D49: a design names its seams, so the five principles hold
        # from the first module.
        built = flat(part(self.text, "The architecture"))
        for words in ("**The seams,** so that the five principles in "
                      "`docs/RULES.md` hold from the first module",
                      "the interfaces higher-level code depends on",
                      "where new behaviour is added without editing what "
                      "is there", "passes the concrete parts in"):
            self.assertIn(words, built)
        breakdown = flat(part(self.text, "What makes a good breakdown"))
        self.assertIn("each has one reason to change", breakdown)
        self.assertIn("**Calls go one way.**", breakdown)
        self.assertIn("the seams", flat(row(self.text,
                                            "`docs/ARCHITECTURE.md`")[2]))
        self.assertIn("the five principles among them",
                      flat(row(self.text, "`docs/RULES.md`")[2]))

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


def row(words, first):
    """The cells of the table row that opens with `first`."""
    line, = [line for line in words.split("\n")
             if line.startswith(f"| {first} |")]
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


class Designs(unittest.TestCase):
    """Step 8: the run that this conversation keeps for the designs."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(DESIGNS)
        cls.flat = flat(cls.text)
        cls.keeper = text(keeper.SETTINGS)

    def test_the_structure_lands_before_the_first_helper_starts(self):
        first = flat(part(self.text, "The structure lands first"))
        self.assertIn("A helper's branch is cut from `main`", first)
        self.assertIn("[`rubric.md`](rubric.md)", first)
        # As the keeper does before a run: never on a red main.
        self.assertIn("`tools/nisse/nisse main --json`", first)

    def test_it_asks_how_far_and_the_keepers_models_and_effort(self):
        settings = part(self.text, "The run's settings")
        self.assertEqual(keeper.rows(settings, "Setting"), [
            "How far", "Model for building and review", "Model for tidy-up",
            "Effort"])
        for name in ("Model for building and review", "Model for tidy-up",
                     "Effort"):
            with self.subTest(name):
                # Given to `run open` as the keeper gives it.
                self.assertEqual(row(settings, name)[2],
                                 row(self.keeper, name)[2])
        # The lighter model is offered against the first, so the two
        # are asked one after the other, as the keeper asks them.
        self.assertIn("in two calls: how far and the model for building "
                      "first, then the model for tidy-up and the effort",
                      flat(settings))
        self.assertRegex(self.keeper, r"Ask the two models first, one "
                         r"after the\s+other")
        self.assertIn("Where the project has one phase, how far is not "
                      "asked", flat(settings))
        far = row(settings, "How far")[1]
        self.assertTrue(far.startswith("the first phase, with the count of "
                                       "its modules (recommended)"))
        self.assertIn('offered as "Everything now" where there is no third',
                      far)

    def test_it_gives_run_open_every_setting(self):
        named = set(re.findall(r"`([a-z_]+)=", self.text))
        self.assertEqual(named, set(run.SETTINGS))
        for setting in ("may_do=design", "choices=park", "queue=",
                        "modules=2", "stop_at_phase_end=yes",
                        "leave_alone="):
            self.assertIn(f"`{setting}", self.text)
        # Those it does not ask are the keeper's recommended answers,
        # which the first run shows as last time.
        self.assertEqual((run.START["modules"], run.START["choices"]),
                         (2, "park"))
        self.assertIs(run.START["stop_at_phase_end"], True)
        self.assertIn("`tools/nisse/nisse run open --me <your id>` with "
                      "every setting above", self.flat)

    def test_go_is_asked_in_the_keepers_words(self):
        said, = re.findall(r"(?m)((?:^> .*\n)+)", self.text)
        theirs, = re.findall(r"(?m)((?:^> .*\n)+)", self.keeper)
        self.assertEqual(said, theirs)
        self.assertIn('Answers: "Go" (recommended), "Not now" and "I can\'t '
                      'see it". Only "Go" opens the run', self.flat)

    def test_the_keepers_skill_keeps_the_run(self):
        keeping = flat(part(self.text, "Keeping the run"))
        self.assertIn("load the skill `nisse`, the keeper's, with the "
                      "Skill tool", keeping)
        self.assertIn('"Each wake"', keeping)
        self.assertIn("Each wake", text(keeper.SKILL))
        self.assertIn("do what that skill says and nothing besides",
                      keeping)
        self.assertIn("keeps its name, `<Name>-start`", keeping)

    def test_it_comes_back_from_the_close_in_the_same_turn(self):
        """The keeper's close ends its turn once the answers have
        landed, which would leave the rubric's second pass undone."""
        keeping = flat(part(self.text, "Keeping the run"))
        self.assertIn("Then come back here, in the same turn", keeping)
        close = flat(text(keeper.CLOSE))
        for ending in ("Then say in one line what landed, and end your "
                       "turn", "say nothing more, and end your turn",
                       "there is no step 10"):
            self.assertIn(ending, close)
        self.assertIn('go on with "What the designs leave" instead',
                      keeping)

    def test_what_the_designs_leave_is_told_and_asked(self):
        left = part(self.text, "What the designs leave")
        self.assertEqual(re.findall(r"^- `?([a-z ]+)`?[:`]", left, re.M),
                         ["designed", "stub", "parked", "a design "])
        left = flat(left)
        self.assertIn("`tools/nisse/nisse answer --json` lists it", left)
        self.assertIn('ask "Try it again?", with "Yes" (recommended) and '
                      '"Leave it"', left)
        self.assertIn("set that slice's state back to `todo`", left)
        self.assertIn("[`rubric.md`](rubric.md)", left)


def listed_rubric():
    """The rubric's lines, as the module doc gives them."""
    words = text(DOC).split("### The rubric\n")[1].split("\n### ")[0]
    lines = re.findall(r"^\d+\. (.+?)(?=^\d+\. |\Z)", words, re.M | re.S)
    return [flat(line).split(". This is tested")[0].rstrip(";.")
            for line in lines]


class Rubric(unittest.TestCase):
    """Step 9: the rubric, the landing and the settings on GitHub."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(RUBRIC)
        cls.flat = flat(cls.text)

    def test_its_lines_are_the_module_docs_word_for_word(self):
        self.assertEqual(keeper.rows(self.text, "#"),
                         [str(number) for number in range(1, 13)])
        self.assertEqual(keeper.cells(self.text, "#", 1), listed_rubric())
        # Each says what shows it.
        for number, shown in enumerate(keeper.cells(self.text, "#", 2), 1):
            self.assertTrue(shown, number)

    def test_it_is_scored_on_either_side_of_the_designs(self):
        first = flat(part(self.text, "The first pass, and the landing"))
        self.assertIn("Line 3 asks then only what stubs can show", first)
        self.assertIn("Line 12's right step is the first module's design",
                      first)
        second = flat(part(self.text, "The second pass"))
        self.assertIn("score every line again, line 3 whole", second)
        self.assertIn("Line 12's right step is now what "
                      "`tools/nisse/nisse status` gives as now", second)

    def test_the_fresh_conversation_is_told_only_to_continue(self):
        test = part(self.text, "The fresh-conversation test")
        prompt = flat("\n".join(line for line in test.split("\n")
                                 if line.startswith("    ")))
        self.assertIn("The owner has said only: continue.", prompt)
        self.assertIn("Change nothing.", prompt)
        self.assertIn("`Agent` tool", flat(test))
        self.assertIn("`git status --porcelain` prints nothing", flat(test))

    def test_it_lands_through_the_gate_with_merge_commits(self):
        first = flat(part(self.text, "The first pass, and the landing"))
        self.assertIn("allow_merge_commit", first)
        self.assertIn('with "Done" (recommended) or "Later"', first)
        self.assertIn("nothing can land: say that this skill goes on from "
                      "the open pull request when asked again, and stop",
                      first)
        # A structure an earlier start left on main is scored there.
        self.assertIn("Where the structure is on `main` already", first)
        self.assertIn("`tools/nisse/nisse land <pr> --setup`", first)
        self.assertIn("Where it answers `updated`, the checks run again",
                      first)

    def test_the_settings_on_github_are_read_back(self):
        asked = part(self.text, "The settings on GitHub")
        self.assertIn("delete_branch_on_merge", asked)
        self.assertIn("required_status_checks", asked)
        # The rule asks for the job CI gives the gate.
        self.assertIn("add the check `checks`", flat(asked))
        self.assertIn("  checks:\n", workflow())
        self.assertIn("before the designs' run", flat(asked))
        self.assertIn('Ask "Go on without the rule?", with "Go on" '
                      '(recommended', flat(asked))

    def test_the_end_says_checks_by_hand_are_best_made_now(self):
        end = flat(part(self.text, "At the end"))
        self.assertIn("any checks by hand on the design, such as showing "
                      "it to a coder, are best made now, before anything "
                      "is built", end)
        self.assertIn("checks by hand on the design are best made now",
                      flat(text(DOC)))

    def test_a_faulty_design_is_looked_over_by_the_owners_word(self):
        second = flat(part(self.text, "The second pass"))
        self.assertIn('"Look it over first" (recommended) or "Leave it"',
                      second)
        self.assertIn("set `review: true`", second)
        self.assertIn("review", docs_check.FIELDS)


def workflow():
    """The CI that checks.md gives, as its text."""
    found, = adapt.fenced(text(CHECKS), "yaml")
    return found.rstrip("\n")


def step(lines, name):
    """One step of a workflow, as its lines."""
    lines = lines.split("\n")
    at = lines.index(f"      - name: {name}")
    end = next((number for number in range(at + 1, len(lines))
                if lines[number].startswith("      - ")), len(lines))
    return lines[at:end]


class Checks(unittest.TestCase):
    """checks.md: steps 6 and 7."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(CHECKS)
        cls.ci = workflow()

    def test_its_commands_are_claude_mds_and_the_settings_the_kit_reads(
            self):
        template = text(TEMPLATES / "CLAUDE.md")
        self.assertEqual(
            [row.split(",")[0] for row in keeper.rows(template, "For")],
            keeper.rows(self.text, "Command"))
        settings = [cell.strip("`") for cell in
                    keeper.cells(self.text, "Command", 2)]
        self.assertEqual(settings, ["setup", "quick_check", "none",
                                    "full_check"])
        self.assertLessEqual(set(settings) - {"none"},
                             set(docs_check.SETTINGS))

    def test_its_ci_has_the_steps_the_gate_finds_on_every_change(self):
        names = re.findall(r"^      - name: (.+)$", self.ci, re.M)
        self.assertEqual(names, ["setup", *land.STEPS, "docs only",
                                 "full check"])
        for name in land.STEPS:
            self.assertEqual(step(self.ci, name)[1],
                             f"        run: tools/nisse/{name}")
        self.assertIn("          fetch-depth: 0", self.ci)
        self.assertIn("on:\n  pull_request:\n  push:\n    branches: [main]",
                      self.ci)
        self.assertIn("\n  checks:\n", self.ci)
        # What the owner pays for is only the checks that count.
        self.assertIn("concurrency:\n  group: ci-${{ github.ref }}\n"
                      "  cancel-in-progress: true\n", self.ci)
        self.assertIn("    timeout-minutes: 30\n", self.ci)
        self.assertIn("The job's name, `checks`, is the check a rule on "
                      "main asks for", flat(self.text))
        # The setup and the full check are the settings, word for word.
        self.assertEqual(step(self.ci, "setup")[1:],
                         ["        run: |", "          <setup>"])
        self.assertEqual(step(self.ci, "full check")[-2:],
                         ["        run: |", "          <full check>"])
        self.assertIn("`<setup>` and `<full check>` are the commands of "
                      "`docs/NISSE.md`, word for word", flat(self.text))

    def test_a_push_to_main_always_runs_the_full_check(self):
        docs = step(self.ci, "docs only")
        self.assertIn("        if: github.event_name == 'pull_request'",
                      docs)
        self.assertIn("        if: steps.docs.outputs.only != 'true'",
                      step(self.ci, "full check"))
        self.assertIn("A push to main always runs it",
                      flat(part(self.text, "The quick path")))

    def only(self, changes, main=True, moved=()):
        """What the `docs only` step says of a pull request that makes
        these changes and moves these files, run as GitHub runs it: on
        the merge of the branch into a main that has moved on since the
        branch left it. Its exit code and its output."""
        script = "\n".join(line[10:] for line in step(
            self.ci, "docs only")[4:])
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "repo"

            def git(*args):
                subprocess.run(
                    ["git", "-C", str(root), "-c", "user.name=t", "-c",
                     "user.email=t@example.com", "-c", "commit.gpgsign=false",
                     *args], check=True, capture_output=True)

            def put(files, words):
                for file in files:
                    (root / file).parent.mkdir(parents=True, exist_ok=True)
                    (root / file).write_text(words)
                git("add", "-A")
                git("commit", "-q", "-m", words)

            root.mkdir()
            git("init", "-q", "-b", "main")
            put(["docs/PLAN.md", "plants/water.py"], "first\n")
            git("checkout", "-q", "-b", "branch")
            for old, new in moved:
                (root / new).parent.mkdir(parents=True, exist_ok=True)
                git("mv", old, new)
            put(changes, "changed\n")
            git("checkout", "-q", "main")
            put(["later.py"], "main moved on\n")
            if main:
                git("update-ref", "refs/remotes/origin/main", "HEAD")
            git("checkout", "-q", "--detach", "main")
            git("merge", "-q", "--no-ff", "--no-edit", "branch")
            output = Path(folder) / "output"
            output.write_text("")
            ran = subprocess.run(["bash", "-e", "-c", script], cwd=root,
                                 capture_output=True, text=True,
                                 env=dict(adapt.base.ENV,
                                          GITHUB_OUTPUT=str(output)))
            return ran.returncode, output.read_text()

    def test_a_pull_request_that_changes_only_docs_takes_the_quick_path(
            self):
        # Main's own change since the branch left it counts for nothing.
        self.assertEqual(self.only(["docs/PLAN.md", "docs/modules/a.md"]),
                         (0, "only=true\n"))
        quick = flat(part(self.text, "The quick path"))
        self.assertIn("A pull request whose every change lies under `docs/` "
                      "takes the quick path", quick)
        for changes, moved in (
                (["plants/water.py"], ()), (["docs/PLAN.md", "README.md"], ()),
                (["documents/a.md"], ()), ([".github/workflows/ci.yml"], ()),
                # A file moved out of the code into the docs is a change
                # to the code.
                ([], [("plants/water.py", "docs/water.py")])):
            with self.subTest(changes=changes, moved=moved):
                self.assertEqual(self.only(changes, moved=moved),
                                 (0, "only=false\n"))

    def test_a_diff_it_cannot_read_stops_it_rather_than_skip_the_check(
            self):
        code, said = self.only(["plants/water.py"], main=False)
        self.assertNotEqual(code, 0)
        self.assertEqual(said, "")

    def test_its_scans_are_in_the_full_check(self):
        scans = flat(part(self.text, "The two scans"))
        self.assertIn("The full check ends with two scans, free and "
                      "standard, chosen for the stack", scans)
        for lead in ("Secrets committed by mistake",
                     "Dependencies with known flaws"):
            self.assertIn(lead, leads(part(self.text, "The two scans")))
        self.assertIn("pinned to a version that the setup installs", scans)
        self.assertIn("The secret scan, which is fast, ends the quick "
                      "check too", scans)
        self.assertIn("A secret found in the owner's material is the "
                      "owner's to settle", scans)
        self.assertIn("needs an account, a key or a paid plan", scans)

    def test_the_screenshots_go_where_the_helper_shows_them(self):
        shots = flat(part(self.text, "The screenshot"))
        self.assertIn("`docs/shots/<module>/`", shots)
        for doc in ("helper.md", "doc-model.md"):
            self.assertIn("`docs/shots/<module>/`", text(
                REPO / "docs" / "modules" / doc))
        self.assertIn("Given a module's name as its last word", shots)
        self.assertIn("Where the product has no screen, `screenshot` is "
                      "empty", shots)

    def test_the_publishing_is_the_owners(self):
        steps = flat(part(self.text, "Publishing"))
        self.assertIn('"Is this how it is published?"', steps)
        self.assertIn('"Yes" (recommended)', steps)
        self.assertIn("never send anything out", steps)
        # The keeper's own brief follows the steps written here.
        self.assertIn("the Publishing section of its `docs/NISSE.md`",
                      flat(text(REPO / "skills" / "nisse" / "publish.md")))

    def test_nothing_it_runs_leaves_a_file_in_the_checkout(self):
        self.assertIn("`git status --porcelain` prints nothing", flat(
            self.text))
        self.assertIn("goes outside the checkout or into `.gitignore`",
                      flat(self.text))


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


class Project:
    """A small project set up as the first five steps say, with no
    model: the templates from the archive the skill is packed with,
    the owner's words on the shelf, and a stub for every module."""

    def structure(self, folder):
        self.root = folder / "plants"
        self.root.mkdir(exist_ok=True)
        archive = folder / "templates.tar"
        pack(archive)
        self.unpacked = folder / "templates"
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


class Structured(Project, unittest.TestCase):
    """The project as the first five steps leave it."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.structure(Path(folder.name))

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


# The commands of the small project, as the checks step writes them.
# It has no screen, publishes nothing and needs no setup; its rules
# allow no dependency, so the check that holds that rule stands in for
# the dependency scan.
SECRETS = "gitleaks git --no-banner --log-level warn"
QUICK = f"python3 -m unittest discover -q -s tests -t . && {SECRETS}"
ONE = ("python3 -m unittest -q tests.test_rules.Imports."
       "test_only_the_standard_library_is_imported")
FULL = f"python3 -m unittest discover -q && {SECRETS}"
RULE = """\"\"\"The checks of the project's rules.\"\"\"

import ast
import sys
import unittest
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent / "plants"


class Imports(unittest.TestCase):

    def test_only_the_standard_library_is_imported(self):
        for path in sorted(CODE.rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text("utf-8"))):
                names = ([one.name for one in node.names]
                         if isinstance(node, ast.Import) else
                         [node.module] if isinstance(node, ast.ImportFrom)
                         and not node.level else [])
                for name in names:
                    top = name.split(".")[0]
                    self.assertIn(top, {*sys.stdlib_module_names, "plants"},
                                  f"{path}: imports {top}, which is not in "
                                  "Python's standard library. Fix: use the "
                                  "standard library (docs/RULES.md)")
"""


class Checked(Project, adapt.base.Installed):
    """The same project carried through steps 6 and 7, with no model:
    the commands, the check of its one rule, CI as checks.md gives it,
    and the kit from the archive the skill is packed with, on a branch
    of a repository whose main holds a README. The secret scan is a
    stand-in, as GitHub is in the kit's own tests: whether the scans
    catch what they are for is the Phase 4 trial's to prove."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        folder = Path(folder.name)
        self.scratch = folder / "scratch"
        self.scratch.mkdir()
        stand_in = folder / "bin" / "gitleaks"
        stand_in.parent.mkdir()
        stand_in.write_text("#!/bin/sh\nexit 0\n")
        stand_in.chmod(0o755)
        self.env = dict(adapt.base.ENV, TMPDIR=str(self.scratch),
                        CLAUDE_CODE_REMOTE_SESSION_ID="session_test",
                        PATH=f"{stand_in.parent}:{adapt.base.ENV['PATH']}")
        # The repository the owner made, with "Add a README file" ticked.
        self.root = folder / "plants"
        self.write("README.md", "# plants\n")
        self.git("init", "-q", "-b", "main")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "Initial commit")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "-b", "claude/start")
        self.structure(folder)
        # Step 6: the commands, the check of the rule, and CI.
        for row, command in (
                ("| Setup | TODO: the exact command |",
                 "none: Python 3 and its standard library are all it needs"),
                ("| Quick check | TODO: the exact command |", f"`{QUICK}`"),
                ("| One test | TODO: the exact command, with a sample test "
                 "named |", f"`{ONE}`"),
                ("| Full check, as CI runs it | TODO: the exact command |",
                 f"`{FULL}`")):
            self.edit("CLAUDE.md", row, row.split(" TODO:")[0]
                      + f" {command} |")
        settings = self.read("docs/NISSE.md").split("\n---\n", 1)[1]
        self.write("docs/NISSE.md", "\n".join([
            "---", 'name: "Plants"', 'setup: ""', f'quick_check: "{QUICK}"',
            f'full_check: "{FULL}"', 'screenshot: ""', "sensitive: []",
            "extra_sections: []", "---", settings]))
        self.write("docs/RULES.md", self.read("docs/RULES.md")
                   + "| Python's standard library only | "
                   "`tests.test_rules`, in the quick check |\n")
        self.edit("docs/ARCHITECTURE.md", "what the checks reject, so that "
                  "nobody has to remember it.", "- An import from outside "
                  "Python's standard library: `tests.test_rules`.")
        self.write("tests/__init__.py", "")
        self.write("tests/test_rules.py", RULE)
        self.write(".gitignore", "__pycache__/\n")
        ci = workflow().replace(
            "      - name: setup\n        run: |\n          <setup>\n",
            "").replace("<full check>", FULL)
        self.write(".github/workflows/ci.yml", ci + "\n")
        # Step 7: the kit, unpacked outside the checkout and copied in.
        archive = folder / "kit.tar"
        adapt.pack(archive)
        unpacked = folder / "kit"
        unpacked.mkdir()
        subprocess.run(["tar", "-xf", str(archive), "-C", str(unpacked)],
                       check=True)
        for path in sorted(unpacked.rglob("*")):
            if path.is_file():
                there = self.root / path.relative_to(unpacked)
                self.assertFalse(there.exists(), there)
                there.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, there)
        self.nisse("index")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start: the structure, the checks "
                 "and the kit")

    def test_the_kits_check_passes_with_no_slot_left(self):
        lines = self.nisse("check")
        self.assertIn("docs check: ok", lines)
        self.assertIn(f"kit: ok, version {kit.version(adapt.base.KIT)}",
                      lines)
        self.assertTrue(any(line.startswith("quick check: ok")
                            for line in lines), lines)
        self.assertNotIn("TODO", "".join(
            self.read(file) for file in ("CLAUDE.md", "docs/NISSE.md")))

    def test_cis_done_checks_pass_with_no_module_to_prove(self):
        self.assertEqual(self.nisse("done-checks"), [
            "done-checks: none to run. No module owns a file the branch "
            "changed"])

    def test_its_status_names_the_first_modules_design(self):
        self.assertIn("Now:  plants 1: the design of plants (design, S)",
                      self.nisse("status"))

    def test_the_commands_run_on_a_fresh_clone_quietly_and_leave_nothing(
            self):
        commands = dict(zip(keeper.rows(self.read("CLAUDE.md"), "For"),
                            keeper.cells(self.read("CLAUDE.md"), "For", 1)))
        # The proof, as checks.md gives it: each command as `CLAUDE.md`
        # gives it, with `sh`, as the kit runs it.
        clone = self.scratch / "clone"
        self.git("clone", "-q", str(self.root), str(clone))
        for what in ("Quick check", "One test", "Full check, as CI runs it"):
            with self.subTest(what):
                ran = subprocess.run(
                    ["sh", "-c", commands[what].strip("`")], cwd=clone,
                    capture_output=True, text=True, env=self.env)
                said = (ran.stdout + ran.stderr).strip().split("\n")
                self.assertEqual(ran.returncode, 0, said)
                # Quiet: a short summary, and no line for what passed.
                self.assertLessEqual(len(said), 4, said)
                self.assertNotIn("test_only", "\n".join(said))
        self.assertEqual(self.git("status", "--porcelain", at=clone), "")

    def test_no_file_it_wrote_is_a_stubs(self):
        # The pull request changes no file a stub owns, or the docs
        # check would refuse it: the checks, CI and the kit are no
        # module's.
        changed = docs_check.changed_files(self.root)
        self.assertIn("tests/test_rules.py", changed)
        self.assertIn(".github/workflows/ci.yml", changed)
        modules = {module.name: {"files": module.files}
                   for module in plan.read(self.root).modules}
        self.assertEqual(len(modules), len(MODULES))
        for file in changed:
            with self.subTest(file):
                self.assertIsNone(docs_check.owner(modules, file))


class DesignRun(Project, unittest.TestCase):
    """Step 8, with no model: the kit's own choice of slices, over the
    small project as step 7 leaves it, in the run that designs.md
    opens. Each design lands as a helper's would: its slice landed and
    its module approved."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.structure(Path(folder.name))
        self.names = [name for name in MODULES]

    def settings(self, pairs, before=None):
        found, problems = run.settle(pairs, before, self.names, [])
        self.assertEqual(problems, [])
        return found

    def designs_run(self, leave):
        """The settings designs.md gives `run open`: those it fixes, as
        it writes them, with the owner's answers and `leave_alone`."""
        words = text(DESIGNS)
        fixed = re.findall(r"`((?:may_do|choices|queue|modules|"
                           r"stop_at_phase_end)=[a-z0-9]*)`", words)
        self.assertEqual(len(fixed), 5, fixed)
        self.assertIn("`leave_alone=<module>,<module>`", words)
        return self.settings(fixed + [
            "model=m", "tidy_model=t", "effort=high",
            f"leave_alone={','.join(leave)}"])

    def land(self, name, state="approved\napproved: 2026-12-12"):
        """A design landed, as its helper's `finish` writes it."""
        module, number = name.rsplit("-", 1)
        file = f"docs/modules/{module}.md"
        self.edit(file, "state: stub\n", f"state: {state}\n")
        self.slice(module, number, "landed")

    def slice(self, module, number, state, was="todo"):
        """A design slice's state in its module doc."""
        file = f"docs/modules/{module}.md"
        self.edit(file, f"{{id: {number}, kind: design, title: \"the design "
                  f"of {module}\", size: S, state: {was}}}",
                  f"{{id: {number}, kind: design, title: \"the design of "
                  f"{module}\", size: S, state: {state}}}")

    def through(self, settings, states=None):
        """Each slice the run starts, landed in turn, and why it
        closes. `states` gives a module the state its design leaves."""
        started, entries = [], []
        while True:
            one, why, held = decide.choose(plan.read(self.root), settings,
                                           entries)
            if not one:
                return started, why, held
            started.append(plan.slug(one))
            self.assertEqual(one.kind, "design")
            self.land(plan.slug(one), *(
                [(states or {})[one.module]]
                if one.module in (states or {}) else []))
            entries.append({"event": "landed", "slice": plan.slug(one)})
            self.assertLessEqual(len(started), len(self.names),
                                 started)

    def test_it_designs_the_first_phase_in_order_and_closes(self):
        later = [name for name, values in MODULES.items() if values[0] > 1]
        self.assertEqual(later, ["reminders", "a-week"])
        started, why, held = self.through(self.designs_run(later))
        self.assertEqual(started, ["plants-1", "water-1", "first-water-1"])
        # Nothing it may do is left: the keeper's skill closes it.
        self.assertTrue(why.startswith("nothing is ready"), why)
        reasons = {one["module"]: one["why"] for one in held}
        self.assertEqual(reasons["reminders"], "this run leaves it alone")
        self.assertIn("build slice, which this run may not do",
                      reasons["plants"])

    def test_everything_now_designs_a_project_of_two_phases(self):
        started, why, _ = self.through(self.designs_run([]))
        self.assertEqual(started, ["plants-1", "water-1", "first-water-1",
                                   "reminders-1", "a-week-1"])
        self.assertTrue(why.startswith("nothing is ready"), why)

    def test_no_design_is_written_two_phases_ahead(self):
        # Why "Everything now" is offered for two phases at most.
        self.write("docs/modules/later.md", stub(
            "later", 3, 1, "command", [], [], "Something for later.",
            ["It is there later."]))
        self.names.append("later")
        started, _, held = self.through(self.designs_run([]))
        self.assertNotIn("later-1", started)
        self.assertIn("designs are written one phase ahead",
                      {one["module"]: one["why"] for one in held}["later"])

    def test_a_question_left_open_holds_only_its_modules_build(self):
        # A design that leaves a question blocking the build lands
        # `designed`: what depends on it is designed all the same.
        started, why, held = self.through(
            self.designs_run(["reminders", "a-week"]),
            {"plants": "designed"})
        self.assertEqual(started, ["plants-1", "water-1", "first-water-1"])
        reasons = {one["module"]: one["why"] for one in held}
        self.assertIn("the owner's answers to its open questions come "
                      "first", reasons["plants"])

    def test_a_deferred_design_leaves_what_depends_on_it_a_stub(self):
        # The run's close writes the slice `deferred` in its doc.
        self.slice("plants", 1, "deferred")
        started, why, held = self.through(
            self.designs_run(["reminders", "a-week"]))
        self.assertEqual(started, [])
        self.assertTrue(why.startswith("nothing is ready"), why)
        reasons = {one["module"]: one["why"] for one in held}
        self.assertIn("its slice 1 was deferred", reasons["plants"])
        self.assertIn("plants holds it back", reasons["water"])
        # Tried again on the owner's word: the slice back to `todo`.
        self.slice("plants", 1, "todo", was="deferred")
        started, _, _ = self.through(
            self.designs_run(["reminders", "a-week"]))
        self.assertEqual(started, ["plants-1", "water-1", "first-water-1"])

    def test_the_first_run_after_it_builds_with_no_further_setup(self):
        before = self.designs_run(["reminders", "a-week"])
        self.through(before)
        # The keeper's settings.md, after a run that could only design:
        # as last time, with may do and leave alone recommended.
        after = flat(text(keeper.SETTINGS))
        given = re.search(r"After the first designs\.\*\* (.+?) The rest is "
                          r"as last time\.", after).group(1)
        pairs = re.findall(r"`((?:may_do|leave_alone)=[a-z,]*)`", given)
        self.assertEqual(len(pairs), 2)
        first = self.settings(pairs, before)
        self.assertEqual(sorted(first["may_do"]),
                         sorted(docs_check.KINDS))
        self.assertEqual(first["leave_alone"], [])
        self.assertEqual((first["model"], first["tidy_model"],
                          first["effort"]), ("m", "t", "high"))
        one, _, _ = decide.choose(plan.read(self.root), first, [])
        self.assertEqual((plan.slug(one), one.kind), ("plants-2", "build"))


if __name__ == "__main__":
    unittest.main()
