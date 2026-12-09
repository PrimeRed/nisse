"""keeper: the skill that runs a run.

The skill is prose, so these tests hold its shape: what Claude Code
reads of it, and that every command, action, state and setting it
names is one the kit has. Whether a keeper lands a slice with it is
the Phase 2 trial's to prove.
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks as helper  # noqa: E402
import decide  # noqa: E402
import docs_check  # noqa: E402
import repo  # noqa: E402
import run  # noqa: E402

REPO = helper.REPO
FOLDER = REPO / "skills" / "nisse"
SKILL = FOLDER / "SKILL.md"
SETTINGS = FOLDER / "settings.md"
ANALYST = FOLDER / "analyst.md"

# A subcommand named as `tools/nisse/nisse <word>`, or `... run <word>`.
COMMAND = re.compile(r"tools/nisse/nisse ((?:run )?[a-z][a-z-]*)")
# What the owner says to open the skill.
PHRASES = ("assign a nisse", "how is the nisse", "stop the nisse")
# The state of a helper that the skill does not give yet: how a helper
# cut off by a usage limit looks from outside is `keeper` 2's to build.
TO_COME = {"limit"}
# The session's own tools that a wake cannot do without.
TOOLS = ("get_session", "create_session", "subscribe_pr_activity",
         "unsubscribe_pr_activity", "send_later", "delete_trigger",
         "list_triggers", "list_sessions", "set_session_title",
         "send_message", "interrupt_session")
# What `next` answers, each with the entry the keeper logs for it.
ACTIONS = {"start": "started", "land": "landed", "wait": None,
           "close": None, "send_back": "sent_back", "rerun": "rerun",
           "recover": "recovered", "defer": "deferred",
           "review": "reviewed"}


def rows(text, head):
    """The first cell of each row of the table whose heading row opens
    with `head`, without its backticks."""
    lines = text.split("\n")
    at = next(number for number, line in enumerate(lines)
              if line.strip().startswith(f"| {head} |"))
    found = []
    for line in lines[at + 2:]:
        if not line.strip().startswith("|"):
            break
        found.append(line.strip().split("|")[1].strip().strip("`"))
    return found


def cells(text, head, column):
    """One column of the same table, as written."""
    lines = text.split("\n")
    at = next(number for number, line in enumerate(lines)
              if line.strip().startswith(f"| {head} |"))
    found = []
    for line in lines[at + 2:]:
        if not line.strip().startswith("|"):
            break
        found.append(line.strip().split("|")[column + 1].strip())
    return found


class Skill(unittest.TestCase):
    """skills/nisse/SKILL.md"""

    @classmethod
    def setUpClass(cls):
        cls.fields, cls.lines = helper.front(SKILL)
        cls.body = "\n".join(cls.lines)

    def test_it_is_named_as_its_folder_and_says_what_it_is_for(self):
        self.assertEqual(set(self.fields), {"name", "description"})
        self.assertEqual(self.fields["name"], FOLDER.name)
        self.assertEqual(self.fields["name"], "nisse")

    def test_its_description_holds_what_the_owner_says(self):
        for phrase in PHRASES:
            with self.subTest(phrase):
                self.assertIn(f'"{phrase}"', self.fields["description"])
                self.assertIn(f'"{phrase}"', self.body)

    def test_its_description_keeps_a_helper_out(self):
        # Account skills load in helpers too. A helper knows itself by
        # what its first message calls it, and by its branch.
        said = self.fields["description"]
        words = "a helper of the nisse"
        self.assertIn(words, decide.MESSAGE)
        self.assertIn(f"Never for {words}", said)
        self.assertIn(f"a {repo.BRANCHES} branch", said)
        self.assertIn(f"`{repo.BRANCHES}`\nbranch, this skill is not for you",
                      self.body)

    def test_the_helpers_skill_names_it_as_not_for_a_helper(self):
        self.assertIn(f"`{self.fields['name']}`",
                      helper.SKILL.read_text(encoding="utf-8"))

    def test_its_description_is_listed_whole(self):
        # Claude Code cuts a skill's listing at 1,536 characters. Well
        # under that, every conversation on the account carries less.
        self.assertLess(len(self.fields["description"]), 700)

    def test_it_is_under_200_lines(self):
        self.assertLess(
            len(SKILL.read_text(encoding="utf-8").splitlines()), 200)

    def test_every_command_it_names_is_the_kits(self):
        have = helper.subcommands()
        for file in (SKILL, SETTINGS):
            named = set(COMMAND.findall(file.read_text(encoding="utf-8")))
            self.assertTrue(named)
            self.assertLessEqual(named, have, file.name)

    def test_it_names_every_command_a_keeper_runs(self):
        named = set(COMMAND.findall(self.body))
        self.assertLessEqual(
            {"check", "status", "run open", "run close", "next", "open",
             "land", "log"}, named)

    def test_it_names_no_command_that_is_a_helpers(self):
        for name in ("begin", "finish", "park", "blocked"):
            self.assertNotIn(name, COMMAND.findall(self.body))

    def test_it_has_a_row_for_every_action_the_kit_answers(self):
        # When `next` learns a new action, this says to give the
        # keeper its row.
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        answers = set(re.findall(r'"action": "([a-z_]+)"', source))
        self.assertEqual(answers, set(ACTIONS))
        self.assertEqual(sorted(rows(self.body, "`action`")),
                         sorted(answers))

    def test_each_action_is_logged_with_what_the_log_needs(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))
        for action, event in ACTIONS.items():
            with self.subTest(action):
                lines = re.findall(r"`(tools/nisse/nisse log [^`]+)`",
                                   said[action])
                if not event:
                    self.assertEqual(lines, [])
                    continue
                line, = lines
                self.assertTrue(line.startswith(
                    f"tools/nisse/nisse log {event} "), line)
                named = re.findall(r"([a-z_]+)=", line)
                self.assertEqual(named[:len(run.NEEDS[event])],
                                 run.NEEDS[event])
                # A helper that ends gives its cost, landed or not, for
                # `nisse report`.
                ends = event in ("landed", "deferred", "recovered")
                self.assertEqual(named, run.NEEDS[event] + ["cost"] * ends)

    def test_a_helper_that_waits_on_nobody_is_interrupted_first(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        self.assertIn('{"interrupt": session}', source)
        for action in ("recover", "defer"):
            self.assertTrue(said[action].startswith(
                "Where it carries `interrupt`, first `interrupt_session`"),
                action)
        for action in ("start", "send_back", "recover"):
            self.assertIn(f"set the check-in {decide.CHECK_IN} minutes "
                          "ahead", said[action].replace("Set", "set"),
                          action)

    def test_it_gives_next_the_three_things_it_asks_for(self):
        line, = re.findall(r"`(tools/nisse/nisse next [^`]+)`", self.body)
        for name in ("--me", "--helper", "--usage"):
            self.assertIn(f"{name} <", line)

    def test_every_state_of_a_helper_it_gives_is_one_next_takes(self):
        given = {cell.strip("`") for cell in
                 cells(self.body, "Its `status_bucket` ends in", 1)}
        self.assertEqual(given, set(decide.HELPERS) - TO_COME)

    def test_it_reads_every_state_a_session_can_be_in(self):
        # The five the platform gives a session seen from outside (F13).
        seen = " ".join(cells(self.body, "Its `status_bucket` ends in", 0))
        for bucket in ("WORKING", "BLOCKED", "REVIEW_READY", "COMPLETED",
                       "FAILED"):
            self.assertIn(f"`{bucket}`", seen)

    def test_it_gives_usage_as_next_reads_it(self):
        self.assertIn("`--usage ok`", self.body)
        self.assertIn("`--usage limit:<its resetsAt>`", self.body)
        # A limit that has lifted is none: `next` would take its time
        # all the same, and wake the keeper every minute.
        self.assertRegex(self.body, r"only where the `status` does not\s+"
                         r"begin `allowed` and `resetsAt` is still ahead")

    def test_the_first_check_in_is_the_kits_own(self):
        start = dict(zip(rows(self.body, "`action`"),
                         cells(self.body, "`action`", 1)))["start"]
        self.assertIn(f"set the check-in {decide.CHECK_IN} minutes ahead",
                      start)
        self.assertRegex(self.body, r"no turn of\s+yours ends without one "
                         r"pending")

    def test_a_landing_that_stopped_is_not_asked_for_again(self):
        land = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["land"]
        self.assertTrue(land.endswith("Unless it stopped, wake again"))
        self.assertIn("`unsubscribe_pr_activity`", land)
        self.assertIn("rounded to cents", land)

    def test_the_analysts_look_is_a_subagent_given_its_brief(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["review"]
        self.assertIn("`Agent`", said)
        self.assertIn("[`analyst.md`](analyst.md)", said)
        brief = ANALYST.read_text(encoding="utf-8")
        # What the brief reads is what `review` carries, and what it
        # answers is what `nisse log reviewed` takes.
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        for name in ("over", "figures", "why"):
            self.assertIn(f'"{name}":', source, name)
            self.assertIn(f"- `{name}`:", brief, name)
        for answer in run.LOOKED:
            self.assertIn(f"`{answer}`", brief, answer)
            self.assertIn(f"`{answer}`", said, answer)
        self.assertNotIn("instead_of", self.body + source)

    def test_a_run_closed_before_is_not_closed_again(self):
        self.assertIn('`"closed": true`', self.body)
        self.assertIn('"closed": bool(written)', (
            helper.TOOLS / "cli.py").read_text(encoding="utf-8"))

    def test_what_it_reads_of_the_status_is_what_the_kit_writes(self):
        source = (helper.TOOLS / "cli.py").read_text(encoding="utf-8")
        for name in ("run", "last_run", "reminder", "github", "project"):
            self.assertIn(f"`{name}`", self.body, name)
            self.assertIn(f'"{name}": ', source, name)

    def test_a_started_entry_names_what_the_log_needs(self):
        line, = re.findall(r"`(tools/nisse/nisse log started [^`]+)`",
                           self.body)
        self.assertEqual(re.findall(r"([a-z_]+)=", line),
                         run.NEEDS["started"])

    def test_a_landing_is_logged_with_its_slice_and_its_cost(self):
        line, = re.findall(r"`(tools/nisse/nisse log landed [^`]+)`",
                           self.body)
        self.assertEqual(re.findall(r"([a-z_]+)=", line),
                         run.NEEDS["landed"] + ["cost"])

    def test_the_run_is_opened_landed_and_closed_as_its_keeper(self):
        for name in ("run open", "run close", "next", "land <pr>"):
            self.assertIn(f"`tools/nisse/nisse {name} --me <your id>",
                          self.body, name)

    def test_a_helper_is_given_its_message_word_for_word(self):
        start = next(cell for name, cell in zip(
            rows(self.body, "`action`"), cells(self.body, "`action`", 1))
            if name == "start")
        self.assertIn("`message` word for word", start)
        for field in ("title", "model", "effort", "source_url"):
            self.assertIn(f"`{field}`", start)
        # The pull request is open, and watched, before the helper
        # starts (D34), and the log names the helper after.
        order = [start.index(word) for word in (
            "nisse open", "subscribe_pr_activity", "check-in",
            "create_session", "nisse log started")]
        self.assertEqual(order, sorted(order))

    def test_it_names_the_tools_a_wake_needs(self):
        for tool in TOOLS:
            self.assertIn(f"`{tool}`", self.body, tool)

    def test_every_file_it_points_to_is_beside_it(self):
        linked = set(re.findall(r"\]\(([^)]+)\)", self.body))
        self.assertEqual(linked, {SETTINGS.name, ANALYST.name})
        for name in linked:
            self.assertTrue((FOLDER / name).is_file(), name)

    def test_the_folder_holds_what_a_skill_is_uploaded_with(self):
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()),
                         ["SKILL.md", "analyst.md", "settings.md"])

    def test_no_line_of_prose_runs_past_72_characters(self):
        for file in (SKILL, SETTINGS, ANALYST):
            for number, line in enumerate(
                    file.read_text(encoding="utf-8").split("\n"), 1):
                if line.startswith(("|", "description: ")) \
                        or line.strip().startswith("`"):
                    continue
                self.assertLessEqual(len(line), 72, f"{file.name}:{number}")

    def test_it_has_no_em_dash(self):
        for file in (SKILL, SETTINGS):
            self.assertNotIn("—", file.read_text(encoding="utf-8"))


class Settings(unittest.TestCase):
    """skills/nisse/settings.md"""

    @classmethod
    def setUpClass(cls):
        cls.text = SETTINGS.read_text(encoding="utf-8")
        # Each setting's row, in the three tables of three columns: its
        # answers, and what `run open` is given.
        cls.given = {}
        for line in cls.text.split("\n"):
            parts = [part.strip() for part in line.split("|")]
            if len(parts) == 5 and parts[1] not in ("Setting", "---"):
                cls.given[parts[1]] = (parts[2], parts[3])

    def test_ten_settings_are_asked_in_three_groups(self):
        self.assertEqual(len(self.given), 10)
        self.assertEqual(self.text.count("| Setting | Answers, the "
                                         "recommended first | Give |"), 3)
        self.assertIn("three questions", self.text)

    def test_every_setting_of_a_run_is_asked(self):
        named = set()
        for _, give in self.given.values():
            named |= set(re.findall(r"`([a-z_]+)=", give))
        self.assertEqual(named, set(run.SETTINGS))

    def test_the_name_is_asked_and_is_no_setting_of_the_run(self):
        self.assertEqual(self.given["Name"][1], "nothing: see below")
        self.assertIn("`name:` in `docs/NISSE.md`", self.text)
        self.assertIn("`tools/nisse/nisse land <pr> --setup`", self.text)

    def test_what_it_recommends_is_what_a_first_run_gets(self):
        # `run open` gives a first run these where it is told nothing.
        start = run.START
        asked = {name: answers for name, (answers, _) in self.given.items()}
        self.assertEqual(start["modules"], 2)
        self.assertTrue(asked["Modules this run"].startswith(
            "2 (recommended)"))
        self.assertIs(start["stop_at_phase_end"], True)
        self.assertTrue(asked["Stop at the end of the phase"].startswith(
            "yes (recommended)"))
        self.assertEqual(start["choices"], "park")
        self.assertTrue(asked["Choices about what the user sees"].startswith(
            "park them for me (recommended)"))
        self.assertEqual(start["effort"], "high")
        self.assertTrue(asked["Effort"].startswith("high (recommended)"))
        self.assertEqual(start["may_do"], docs_check.KINDS)
        self.assertIn("All six are recommended", asked["May do, several"])
        for name in ("From the queue, several", "Leave alone, several"):
            self.assertIn("Recommended: none", asked[name])
        self.assertEqual((start["queue"], start["leave_alone"]), ([], []))

    def test_every_kind_of_slice_can_be_allowed(self):
        answers = self.given["May do, several"][0]
        self.assertEqual(len(docs_check.KINDS), 6)
        for kind in docs_check.KINDS:
            self.assertRegex(answers, rf"\b{kind}\b")

    def test_every_effort_it_gives_is_one_the_kit_takes(self):
        give = self.given["Effort"][1]
        self.assertEqual(sorted(re.findall(r"`(?:effort=)?([a-z]+)`", give)),
                         sorted(run.EFFORTS))

    def test_the_two_answers_about_choices_are_the_kits(self):
        self.assertEqual(
            re.findall(r"`choices=([a-z]+)`",
                       self.given["Choices about what the user sees"][1]),
            ["park", "decide"])
        self.assertIn("`choices=park` or `choices=decide`",
                      run.SETTINGS["choices"])

    def test_an_empty_list_is_given_as_the_kit_reads_one(self):
        for name in ("queue", "leave_alone"):
            self.assertIn(f"for none, `{name}=`", self.text)

    def test_go_is_the_owners_word_for_merging(self):
        said, = re.findall(r"(?m)((?:^> .*\n)+)", self.text)
        said = " ".join(line[2:] for line in said.splitlines())
        self.assertTrue(said.startswith(
            "Go is your word for everything this run does without you."))
        self.assertIn("it merges each pull request whose checks pass", said)
        self.assertEqual(rows(self.text, "Answer"),
                         ["Go", "Change some", "Change all"])

    def test_no_question_is_given_more_than_the_tool_takes(self):
        # AskUserQuestion takes four questions, of four answers each.
        self.assertIn("at most four questions to a call and four answers",
                      self.text)
        self.assertIn("Six do not fit one question",
                      self.given["May do, several"][0])
        self.assertIn("the first four",
                      self.given["From the queue, several"][0])

    def test_a_first_run_is_given_every_setting(self):
        self.assertRegex(self.text, r"Give\s+`run open` every setting then")

    def test_a_changed_name_waits_with_a_net_and_is_no_wake(self):
        said = self.text[self.text.index("## A changed name"):]
        for words in ("`send_later`", "is not a wake", "unsubscribe"):
            self.assertIn(words, said)


if __name__ == "__main__":
    unittest.main()
