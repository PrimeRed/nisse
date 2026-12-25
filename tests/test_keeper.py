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
CLOSE = FOLDER / "close.md"
PUBLISH = FOLDER / "publish.md"

# A subcommand named as `tools/nisse/nisse <word>`, or `... run <word>`.
COMMAND = re.compile(r"tools/nisse/nisse ((?:run )?[a-z][a-z-]*)")
# What the owner says to open the skill.
PHRASES = ("assign a nisse", "how is the nisse", "take over the nisse",
           "stop the nisse")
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
        for file in (SKILL, SETTINGS, CLOSE):
            named = set(COMMAND.findall(file.read_text(encoding="utf-8")))
            self.assertTrue(named)
            self.assertLessEqual(named, have, file.name)

    def test_it_names_every_command_a_keeper_runs(self):
        named = set(COMMAND.findall(self.body + CLOSE.read_text(
            encoding="utf-8")))
        self.assertLessEqual(
            {"check", "status", "run open", "run close", "run take",
             "next", "open", "land", "log", "report", "answer"}, named)

    def test_it_names_no_command_that_is_a_helpers(self):
        for text in (self.body, CLOSE.read_text(encoding="utf-8")):
            for name in ("begin", "finish", "park", "blocked"):
                self.assertNotIn(name, COMMAND.findall(text))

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
                line, *more = lines
                # A parking's helper is priced in place of a landing.
                self.assertEqual(more, [
                    "tools/nisse/nisse log priced slice=<slice> "
                    "cost=<dollars>"] * (action == "land"))
                self.assertTrue(line.startswith(
                    f"tools/nisse/nisse log {event} "), line)
                named = re.findall(r"([a-z_]+)=", line)
                self.assertEqual(named[:len(run.NEEDS[event])],
                                 run.NEEDS[event])
                # A helper that ends gives its cost, landed or not, for
                # `nisse report`. One that could not say why it was
                # set aside is given the analyst's word on it.
                ends = event in ("landed", "deferred", "recovered")
                self.assertEqual(named, run.NEEDS[event] + ["cost"] * ends
                                 + ["diagnosis"] * (event == "deferred")
                                 + ["proposals"] * (event == "reviewed"))

    def test_a_helper_that_waits_on_nobody_is_interrupted_first(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        self.assertIn('{"interrupt": session}', source)
        for action in ("recover", "defer"):
            self.assertTrue(said[action].startswith(
                "Where it carries `interrupt`, first `interrupt_session`"),
                action)
        # A new helper is looked at sooner than one sent back (D41).
        for action, minutes in (("start", decide.FIRST),
                                ("send_back", decide.CHECK_IN),
                                ("recover", decide.FIRST)):
            self.assertIn(f"set the check-in {minutes} minutes ahead",
                          said[action].replace("Set", "set"), action)

    def test_it_gives_next_the_three_things_it_asks_for(self):
        line, = re.findall(r"`(tools/nisse/nisse next [^`]+)`", self.body)
        for name in ("--me", "--helper", "--usage"):
            self.assertIn(f"{name} <", line)

    def test_every_state_of_a_helper_it_gives_is_one_next_takes(self):
        given = [cell.strip("`") for cell in
                 cells(self.body, "Its session", 1)]
        self.assertEqual(set(given), set(decide.HELPERS))

    def test_a_helper_not_yet_begun_is_not_taken_for_one_stopped(self):
        # F24: a session just created reads as idle until its first
        # turn. Read as stopped, it would be given a second helper.
        rows = list(zip(cells(self.body, "Its session", 0),
                        [cell.strip("`") for cell in
                         cells(self.body, "Its session", 1)]))
        young = [n for n, (seen, state) in enumerate(rows)
                 if "created under ten minutes ago" in seen]
        self.assertEqual(len(young), 1)
        seen, state = rows[young[0]]
        self.assertEqual(state, "working")
        self.assertIn("`REVIEW_READY`", seen)
        idle = [n for n, (_, state) in enumerate(rows) if state == "idle"]
        self.assertLess(young[0], idle[0])

    def test_it_reads_every_state_a_session_can_be_in(self):
        # The five the platform gives a session seen from outside (F13).
        seen = " ".join(cells(self.body, "Its session", 0))
        for bucket in ("WORKING", "BLOCKED", "REVIEW_READY", "COMPLETED",
                       "FAILED"):
            self.assertIn(f"`{bucket}`", seen)

    def test_a_helper_cut_off_by_a_limit_is_told_apart(self):
        # S8 has not been run, so what a helper at a limit reads from
        # outside has not been seen. Its own usage state is the sign:
        # a session that a limit refused, and that is not at work.
        said = dict(zip([cell.strip("`") for cell in
                         cells(self.body, "Its session", 1)],
                        cells(self.body, "Its session", 0)))
        # A session that gives no usage state is not taken for one at
        # a limit: that would spend a try on a usage limit never met.
        self.assertIn("`rate_limit_info.status` is given and does not "
                      "begin `allowed`", said["limit"])
        self.assertIn("does not end in `WORKING`", said["limit"])
        # The first row that fits decides, so it comes before the
        # buckets that a helper cut off may read as.
        order = [cell.strip("`") for cell in
                 cells(self.body, "Its session", 1)]
        self.assertLess(order.index("limit"), order.index("idle"))
        self.assertLess(order.index("limit"), order.index("failed"))
        self.assertRegex(self.body, r"The\s+first row that fits gives its "
                         r"state")
        # The kit waits out the limit, then gives the slice a fresh
        # helper: S8's fallback.
        self.assertIn("cut off by a usage limit that has lifted",
                      decide.GONE["limit"])

    def test_a_helper_is_read_by_its_state_whatever_its_age(self):
        # The first landing: a new session reads WORKING from the
        # moment it is made, and two that had finished in under five
        # minutes held the run up for five more.
        self.assertIn("whatever its age", self.body)
        self.assertNotIn("five minutes ago", self.body)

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
        self.assertIn(f"set the check-in {decide.FIRST} minutes ahead",
                      start)
        # Set before the helper starts, so that the wait `next` gives
        # under it, 15 minutes after the helper's `started` entry,
        # falls in the five minutes after it, and the keeper keeps it.
        for action in ("start", "recover"):
            said = dict(zip(rows(self.body, "`action`"),
                            cells(self.body, "`action`", 1)))[action]
            self.assertLess(said.index("the check-in"),
                            said.index("`create_session`"), action)
        self.assertRegex(self.body, r"no turn of\s+yours ends\s+without one "
                         r"pending")

    def test_a_landing_that_stopped_is_not_asked_for_again(self):
        land = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["land"]
        self.assertTrue(land.endswith("Unless it stopped, wake again"))
        self.assertIn("`unsubscribe_pr_activity`", land)
        self.assertIn("rounded to cents", land)

    def test_a_helper_that_could_not_say_why_is_diagnosed(self):
        # The analyst reads the tail of a helper's record only when it
        # died and so could not explain itself (D14).
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["defer"]
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        self.assertIn('f"finish gave up on {name} "', source)
        self.assertIn("Unless its `why` begins `finish gave up`", said)
        self.assertIn("start the analyst as for `review`, with this `defer` "
                      "line and the helper's session id", said)
        self.assertIn("no `diagnosis` where the analyst was not asked", said)
        brief = ANALYST.read_text(encoding="utf-8")
        part = brief[brief.index("## A deferral"):]
        for words in ("`get_session`", "`list_events`",
                      '`["assistant", "result"]`', "`limit` 100",
                      "`before_id`",
                      "Answer in two lines, and nothing else"):
            self.assertIn(words, part)
        self.assertIn("a `review`, a `defer`, or the word `close`", brief)

    def test_the_analysts_proposals_at_a_review_wait_in_the_log(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["review"]
        self.assertIn("any after are its proposals", said)
        self.assertIn("with no `proposals` where it gave none", said)
        # The shell reads a dollar sign or a backtick in double quotes.
        self.assertIn("with no backtick, quote or dollar sign in a value",
                      said)
        brief = ANALYST.read_text(encoding="utf-8")
        self.assertEqual(" ".join(brief.split()).count(
            "no backticks, no quotes and no dollar sign"), 3)
        part = brief[brief.index("## A review"):brief.index("## A deferral")]
        self.assertIn("Answer in two lines, then your proposals", part)
        # What the log keeps, the report gives the look at the close.
        shown = (helper.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn('"looks": [{"answer"', shown)
        self.assertIn("- `looks`:", brief)

    def test_the_analysts_look_is_a_subagent_given_its_brief(self):
        said = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["review"]
        self.assertIn("`Agent`", said)
        self.assertIn("[`analyst.md`](analyst.md)", said)
        brief = ANALYST.read_text(encoding="utf-8")
        # What the brief reads is what `review` carries, and what it
        # answers is what `nisse log reviewed` takes.
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        for name in ("over", "figures", "why", "ceilings"):
            self.assertIn(f'"{name}":', source, name)
            self.assertIn(f"- `{name}`:", brief, name)
        for answer in run.LOOKED:
            self.assertIn(f"`{answer}`", brief, answer)
            self.assertIn(f"`{answer}`", said, answer)
        self.assertNotIn("instead_of", self.body + source)

    def test_the_analyst_weighs_a_ceiling_every_slice_crosses(self):
        """D42: in the Phase 2 trial the look named each slice's own
        reason, and missed a ceiling set under every slice."""
        brief = ANALYST.read_text(encoding="utf-8")
        flat = " ".join(brief.split())
        part = flat[flat.index("## A ceiling most slices cross"):
                    flat.index("## A review")]
        for words in ("weigh the ceilings before the slices",
                      "its `over` is more than half its `of`",
                      # Two of two, at a review, says nothing alone.
                      "and at a review more than 2, the two slices under "
                      "review",
                      # A cause every helper names is no ceiling's fault.
                      "share one cause in the project or the process, "
                      "that cause is what went wrong",
                      "Where each gave a reason of its own, the ceiling "
                      "is at fault and not the slices",
                      "it is no reason to close",
                      "an `ask:` to set it nearer the median, with both "
                      "figures"):
            self.assertIn(words, part)
        self.assertIn("Carry on when the cause belonged to these two "
                      "slices alone, or to a ceiling", flat)
        # What it is shown is what `review` and `report` carry.
        shown = (helper.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        for name in ('"ceiling"', '"median"', '"over"', '"of"'):
            self.assertIn(name, shown)
        for name in ("(`over`)", "(`of`)", "`per_line`", "`cost`",
                     "`look`", "`design`"):
            self.assertIn(name, flat)
        close = flat[flat.index("## The close"):]
        self.assertIn("- `ceilings`:", close)
        self.assertIn('"ceilings": list(ceilings)', (
            helper.TOOLS / "report.py").read_text(encoding="utf-8"))

    def test_a_run_closed_before_is_not_closed_again(self):
        self.assertIn('`"closed": true`', self.body)
        self.assertIn('`"closed": true`', CLOSE.read_text(encoding="utf-8"))
        self.assertIn('"closed": bool(written)', (
            helper.TOOLS / "slicing.py").read_text(encoding="utf-8"))

    def test_a_wait_keeps_a_check_in_that_is_due_by_then(self):
        # The first landing: most wakes ended in `wait`, and each one
        # set again the check-in it had, for almost the same minute.
        wait = dict(zip(rows(self.body, "`action`"),
                        cells(self.body, "`action`", 1)))["wait"]
        self.assertTrue(wait.startswith(
            "Set the check-in `minutes` ahead, unless one still to come is "
            "due (its `run_once_at`) no later than then and at most five "
            "minutes before it: keep that one"))
        # The check-in that woke the keeper is not one to keep: with it
        # kept, a wait of a minute would leave none at all.
        self.assertRegex(self.body, r"A check-in that has woken you is "
                         r"pending no\s+longer")

    def test_a_keeper_touches_no_check_in_but_its_own(self):
        # The account's scheduled messages are every keeper's.
        self.assertRegex(self.body, r"`persistent_session_id` is your own\s+"
                         r"session's")

    def test_a_run_another_keeper_took_is_left_alone(self):
        source = (helper.TOOLS / "slicing.py").read_text(encoding="utf-8")
        self.assertIn("Only the keeper a run's issue names acts on the run.",
                      source)
        self.assertIn("nothing more for it.", source)
        said = self.body[self.body.index("**A run kept by another session"):]
        said = said[:said.index("\n\n")]
        for words in ("delete your check-in", "`unsubscribe_pr_activity`",
                      "end your turn"):
            self.assertIn(words, said)
        # Its own rule for a check-in holds only while the run is its.
        self.assertRegex(self.body, r"While the run is open and yours, no "
                         r"turn of yours ends\s+without one pending")

    def test_what_it_reads_of_the_status_is_what_the_kit_writes(self):
        source = (helper.TOOLS / "checking.py").read_text(encoding="utf-8")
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
        text = self.body + CLOSE.read_text(encoding="utf-8")
        for name in ("run open", "run close", "run take", "next",
                     "land <pr>"):
            self.assertIn(f"`tools/nisse/nisse {name} --me <your id>",
                          text, name)

    def test_a_run_is_taken_over_only_on_the_owners_word(self):
        said = self.body[self.body.index("## Taking over a run"):]
        said = said[:said.index("\n## ")]
        self.assertIn("Only on the owner's word", said)
        self.assertIn("tap question", said)
        self.assertIn('"Take it over" or\n   "Leave it", the second '
                      'recommended where that keeper is at work', said)
        # The pull request's events go to one session at a time, so
        # the new keeper asks for them until the old one has let go.
        self.assertRegex(said, r"At this wake and each one after, while "
                         r"`next` names a `pr`, call\s+`subscribe_pr_activity`"
                         r" for it, until its answer no longer says")
        # A helper the old keeper started is not among this one's.
        self.assertIn("in a run you\ntook over among all of yours "
                      "(`mine: true`)", self.body)
        # The new keeper watches the pull request in flight; its
        # events may still go to the old one, so the check-in carries
        # the run until they do not.
        order = [said.index(word) for word in (
            "`get_session`", "`tools/nisse/nisse run take --me <your id>`",
            "`<Name>-keeper`", "`subscribe_pr_activity`")]
        self.assertEqual(order, sorted(order))
        # A run kept by another is never taken unasked, when a run is
        # assigned either.
        self.assertRegex(self.body, r"kept by another session: take it "
                         r"over, as below,\s+on the owner's word")
        # The helper it started is found in the log, not among the
        # sessions this conversation started.
        self.assertIn("`tools/nisse/nisse status --json` names it, at "
                      "`run.flight`", self.body)
        source = (helper.TOOLS / "checking.py").read_text(encoding="utf-8")
        self.assertIn('"flight": ', source)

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

    def test_the_owner_is_told_how_the_run_ends(self):
        # The first landing: asked for one module, the run wrote the
        # designs ahead too, and the owner had been told of two slices.
        self.assertRegex(self.body, r"the designs it then\s+writes one "
                         r"phase ahead")

    def test_it_names_the_tools_a_wake_needs(self):
        for tool in TOOLS:
            self.assertIn(f"`{tool}`", self.body, tool)

    def test_every_file_it_points_to_is_beside_it(self):
        linked = set(re.findall(r"\]\(([^)]+)\)", self.body))
        self.assertEqual(linked, {SETTINGS.name, ANALYST.name, CLOSE.name})
        for name in linked:
            self.assertTrue((FOLDER / name).is_file(), name)

    def test_the_folder_holds_what_a_skill_is_uploaded_with(self):
        self.assertEqual(sorted(path.name for path in FOLDER.iterdir()),
                         ["SKILL.md", "analyst.md", "close.md", "publish.md",
                          "settings.md"])

    def test_no_line_of_prose_runs_past_72_characters(self):
        for file in (SKILL, SETTINGS, ANALYST, CLOSE, PUBLISH):
            for number, line in enumerate(
                    file.read_text(encoding="utf-8").split("\n"), 1):
                if line.strip().startswith(("|", "`")) \
                        or line.startswith("description: "):
                    continue
                self.assertLessEqual(len(line), 72, f"{file.name}:{number}")

    def test_it_has_no_em_dash(self):
        for file in (SKILL, SETTINGS, ANALYST, CLOSE, PUBLISH):
            self.assertNotIn("—", file.read_text(encoding="utf-8"))


class Close(unittest.TestCase):
    """skills/nisse/close.md"""

    @classmethod
    def setUpClass(cls):
        cls.text = CLOSE.read_text(encoding="utf-8")
        cls.steps = re.findall(r"(?ms)^(\d+)\. (.*?)(?=^\d+\. |^## |\Z)",
                               cls.text)

    def step(self, number):
        return dict(self.steps)[str(number)]

    def test_the_helper_of_a_slice_it_closes_on_is_priced_first(self):
        """Before the report, so that the analyst and the owner read
        what every helper cost."""
        line, = re.findall(r"`(tools/nisse/nisse log priced [^`]+)`",
                           " ".join(self.step(1).split()))
        self.assertEqual(re.findall(r"([a-z_]+)=", line),
                         run.NEEDS["priced"])
        self.assertIn("Where the `close` names a `slice`", self.step(1))

    def test_it_is_ten_steps_in_order(self):
        self.assertEqual([number for number, _ in self.steps],
                         [str(number) for number in range(1, 11)])
        self.assertIn('`tools/nisse/nisse run close --me <your id> '
                      '"<reason>"`', self.step(5))
        # A keeper whose run was taken from it closes nothing.
        self.assertRegex(self.step(5), r"kept by another session,\s+the "
                         r"run\s+is not yours to\s+close")
        for tool in ("`delete_trigger`", "`unsubscribe_pr_activity`"):
            self.assertIn(tool, self.step(6))
        # What `run close` is given is gathered before it: the look at
        # the close and the publishing.
        order = [self.text.index(words) for words in (
            "nisse report --json", "word\n   `close`", "publish.md",
            "nisse run close --me", "PushNotification", "nisse answer "
            "--json", "AskUserQuestion")]
        self.assertEqual(order, sorted(order))

    def test_the_close_pull_request_lands_through_the_gate(self):
        said = self.step(7)
        self.assertIn("`tools/nisse/nisse land <pr> --setup`", said)
        # `--setup` refuses while a run is open: the close comes first.
        self.assertIn("the run is closed", said)
        source = (helper.TOOLS / "running.py").read_text(encoding="utf-8")
        words = "--setup`, once the run is closed."
        self.assertTrue(words in source, words)
        # Green is what it is for main, and nothing less.
        self.assertRegex(said, r"Every one has ended, none failed and one "
                         r"at least\s+passed")
        self.assertIn("`updated`", said)
        self.assertIn("set the check-in ten minutes ahead", said)
        # The wait is bounded, as an unchecked pull request is in a
        # run: checks that never come leave it open, and the report
        # still goes out.
        self.assertRegex(said, r"changed under\s+half an hour ago")
        # An answers' head asked GitHub for no check: `land` asks.
        self.assertIn("- None yet: `tools/nisse/nisse land <pr> --setup` "
                      "all the same", said)
        self.assertIn("- Anything else, or `land` stopped: leave it open",
                      said)
        self.assertIn("the analyst's lines for the queue", said)

    def test_what_the_run_did_is_read_from_its_log(self):
        # Whoever kept the run: a keeper that took it over logged only
        # its own share.
        said = self.step(2)
        self.assertIn("`tools/nisse/nisse report --json`", said)
        shown = (helper.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        for name in ('"rows"', '"end"', '"kind"', '"pr"', '"flagged"',
                     '"dollars"', '"all"', '"per_module"', '"unpriced"'):
            self.assertIn(name, shown)
        for name in ("`rows`", "`end`", "`kind`", "`pr`", "`flagged`",
                     "`dollars`", "`per_module`", "`unpriced`"):
            self.assertIn(name, said)
        report = self.step(9)
        self.assertIn("Cost: $<all>, about $<per_module> a module; "
                      "<n> helpers not priced.", report)
        self.assertRegex(report, r"gives `unpriced` as its `<n>`, only "
                         r"where\s+it is not 0")
        self.assertNotIn("you logged", self.text)

    def test_the_analyst_looks_at_the_close_and_its_proposals_go_on(self):
        said = self.step(3)
        self.assertIn("`Agent`", said)
        self.assertIn("[`analyst.md`](analyst.md)", said)
        self.assertIn("Where the report has rows", said)
        brief = ANALYST.read_text(encoding="utf-8")
        self.assertIn("the word `close`\nand the run's report", brief)
        part = brief[brief.index("## The close"):]
        self.assertIn("at most three, one to a line", part)
        self.assertIn("answer `none`", part)
        # The two kinds the analyst gives are the two `run close` takes,
        # each as `run close` is told it.
        source = (helper.TOOLS / "running.py").read_text(encoding="utf-8")
        self.assertIn('PROPOSED = ("queue", "ask")', source)
        self.assertIn("MOST_PROPOSED = 3", source)
        for kind in ("queue", "ask"):
            self.assertIn(f"- `{kind}: <", brief)
            self.assertIn(f'`{kind}="<what follows {kind}: >"`',
                          " ".join(self.step(5).split()))
        self.assertIn("begins `queue:` or `ask:`", said)

    def test_publishing_is_the_owners_steps_from_main_and_kept_once(self):
        said = " ".join(self.step(4).split())
        self.assertIn("where a row's `end` is `landed`", said)
        # A run that landed designs alone has nothing new to publish.
        self.assertIn("where a row's `end` is `landed` and its `kind` is "
                      "not `design`", said)
        self.assertIn("`git show origin/main:docs/NISSE.md`", said)
        self.assertIn("Where it begins None", said)
        self.assertIn("[`publish.md`](publish.md)", said)
        self.assertIn("Keep that line, and nothing else of it", said)
        # Never on a main that took what no landing made (D38), and
        # never twice: the log says it began, before it begins.
        self.assertIn("the `close` gave no `stray`", said)
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        self.assertIn("stray=True", source)
        self.assertIn("publishing", run.EVENTS)
        self.assertNotIn("publishing", run.OWN)
        self.assertIn('Where the report says `"publishing": true`, you '
                      "began before and were cut short: begin no more", said)
        self.assertLess(said.index("`tools/nisse/nisse log publishing`"),
                        said.index("`Agent`"))
        shown = (helper.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn(' "publishing": false,', shown)
        # What it gave is written in the closing entry, once, so a run
        # closed before is never published again.
        self.assertIn('`published="<the line of step\n   4>"`', self.step(5))
        self.assertIn("run step 5 again and go on from step 7",
                      self.text)
        brief = PUBLISH.read_text(encoding="utf-8")
        for words in ("`git fetch origin main`", "`origin/main`",
                      "`git worktree add --detach`",
                      "Follow the steps in their order, and nothing besides",
                      "stop there", "Change nothing in the repository",
                      "Answer in one line, and nothing else"):
            self.assertIn(words, " ".join(brief.split()))
        # The settings file says where the steps are: no script reads
        # them, a conversation does.
        template = (REPO / "templates" / "NISSE.md").read_text(
            encoding="utf-8")
        self.assertIn("## Publishing", template)
        self.assertIn('"None" if\nnothing is published', template)

    def test_one_notification_goes_to_the_owners_phone(self):
        said = self.step(8)
        self.assertIn("`PushNotification`", said)
        self.assertIn("`status`\n   `proactive`", said)
        self.assertIn("under 200 characters", said)
        example, = re.findall(r"As: `([^`]+)`", said)
        self.assertLess(len(" ".join(example.split())), 200)
        self.assertIn("send no other", said)
        # Nothing else in a run sends one.
        for file in (SKILL, SETTINGS, ANALYST, PUBLISH):
            self.assertNotIn("PushNotification",
                             file.read_text(encoding="utf-8"))

    def test_the_report_says_what_landed_and_what_waits(self):
        said = self.step(9)
        self.assertIn("first thing they read when they come back", said)
        self.assertIn("`tools/nisse/nisse answer --json`", said)
        for line in ("Stopped:", "Landed:", "Designed for next time:",
                     "Cost: $", "Flagged:", "The analyst:",
                     "Decided for you:", "Waiting:", "Published:"):
            self.assertIn(f"   {line}", said)
        self.assertIn("Stopped, Landed and Cost always", said)
        self.assertRegex(said, r"the close pull request where it\s+did not "
                         r"land")
        shown = (helper.TOOLS / "SCHEMA.md").read_text(encoding="utf-8")
        for name in ("questions", "choices"):
            self.assertIn(f'"{name}": [', shown)
            self.assertIn(f"`{name}`", said)

    def test_every_waiting_question_is_asked_and_answered_by_the_kit(self):
        said = " ".join(self.step(10).split())
        self.assertIn("as tap questions (AskUserQuestion), four to a call",
                      said)
        for line in ('`tools/nisse/nisse answer <module> "<a few words of '
                     'the question>" <n>`',
                     '`tools/nisse/nisse answer <module> "<a few words of '
                     'the choice>" <n>`',
                     '`tools/nisse/nisse answer --process "<a few words of '
                     'it>"`'):
            self.assertIn(line, said)
        # A question is held to what `answer` reads: a number from 1,
        # or the owner's words; a choice is kept at 1.
        self.assertIn("the number of the answer tapped, from 1", said)
        self.assertIn('"Keep it" (recommended)', said)
        source = (helper.TOOLS / "questions.py").read_text(encoding="utf-8")
        self.assertIn('offered = ["keep"] + [row["considered"]]', source)
        self.assertIn("no backtick, quote or dollar sign", said)
        self.assertIn("Leave out of each any backtick, quote or dollar "
                      "sign", " ".join(self.step(5).split()))
        # Every question has answers to tap.
        self.assertIn('the answers "Keep it after all" and "Leave it for '
                      'now"', said)
        # The answers land as the close pull request does.
        self.assertIn("Land it as the close pull request in step 7", said)

    def test_a_run_closed_before_goes_on_only_to_its_report(self):
        said = self.text[self.text.index("## A run you closed before"):]
        self.assertIn('`"closed": true`', said)
        self.assertIn("run step 5 again and go on from step 7", said)
        self.assertIn("the answers' pull request", said)
        self.assertIn("say nothing more", said)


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
        self.assertIn("Recommended: none", asked["Leave alone, several"])
        self.assertTrue(asked["From the queue, several"].startswith(
            "first, and recommended: the last run's lines that are still "
            "open, or none where it has no such line"))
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
        # One answer is none, so three lines fit beside it.
        self.assertIn("up to four answers in all",
                      self.given["From the queue, several"][0])

    def test_the_queues_lines_are_offered_with_the_first_question(self):
        """The Phase 2 trial: asked only which groups to change, the
        owner typed the queue's lines a run needed under Other."""
        flat = " ".join(self.text.split())
        self.assertIn("the call that first asks the question above asks "
                      '"From the queue" too, after it, with the lines as '
                      "its answers", flat)
        # As `run open` keeps the last run's lines.
        self.assertIn("As last time, a run takes in only those of the "
                      "last run's lines that the queue still has", flat)
        kept, gone = "store: still open.", "store: fixed since."
        settings, problems = run.settle(
            [], dict(run.START, model="m", queue=[kept, gone]), [], [kept])
        self.assertEqual((settings["queue"], problems), ([kept], []))
        self.assertIn("with the queue's beside it where there are lines",
                      flat)
        self.assertIn("Asked only when there is one, with the first "
                      "question above",
                      self.given["From the queue, several"][0])
        # The two fit one call of the tool.
        self.assertIn("at most four questions to a call", self.text)

    def test_a_first_run_is_given_every_setting(self):
        self.assertRegex(self.text, r"Give\s+`run open` every setting then")

    def test_after_the_first_designs_the_run_may_build_every_module(self):
        """The run in which start has the first phase designed may only
        design, and leaves the later phases alone. The first run that
        builds is shown those two at their recommended answers."""
        flat = " ".join(self.text.split())
        said = flat.split("**After the first designs.** ")[1].split(
            " The rest is as last time.")[0]
        self.assertIn("`may_do` is `design` alone", said)
        given = dict(re.findall(r"`([a-z_]+)=([a-z,]*)`", said))
        self.assertEqual(sorted(given["may_do"].split(",")),
                         sorted(docs_check.KINDS))
        self.assertEqual(given["leave_alone"], "")
        settings, problems = run.settle(
            [f"{name}={value}" for name, value in given.items()],
            dict(run.START, model="m", may_do=["design"],
                 leave_alone=["later"]), ["later"], [])
        self.assertEqual(problems, [])
        self.assertEqual((settings["leave_alone"], settings["model"]),
                         ([], "m"))
        self.assertEqual(sorted(settings["may_do"]),
                         sorted(docs_check.KINDS))

    def test_the_designs_ahead_are_shown_with_the_count(self):
        self.assertIn("the run then writes the designs one phase ahead, "
                      "where it may design", self.given["Modules this run"][0])
        said = self.text[self.text.index("## As last time"):]
        self.assertRegex(said, r"writes the\s+designs one phase ahead")
        self.assertIn("`docs/INDEX.md`", said)
        # As `next` chooses: the designs one phase ahead come once the
        # count, or the phase, is built.
        source = (helper.TOOLS / "decide.py").read_text(encoding="utf-8")
        self.assertIn('one.kind == "design"', source)
        self.assertIn("one.phase <= began + 1", source)

    def test_a_changed_name_waits_with_a_net_and_is_no_wake(self):
        said = self.text[self.text.index("## A changed name"):]
        for words in ("`send_later`", "is not a wake", "unsubscribe"):
            self.assertIn(words, said)


if __name__ == "__main__":
    unittest.main()
