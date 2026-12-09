"""`nisse land`: the gate a pull request passes to reach main.

The keeper runs it from its own checkout of main, so a helper cannot
change the gate it passes through. It proves that the pull request is
safe to merge, merges it with its head commit as the guard, and logs
the landing. Nothing merges unchecked.

Where a complete kit would send a slice back to its helper, this one
says to close the run, and names what it stood in for.
"""

import re
import time
from datetime import datetime, timedelta, timezone

import decide
import github
import plan
import pulls
import repo
import run as runs
from base import NO_ORIGIN, known, not_todo, on_main, options, stop

STEP = "nisse land"
# What a slice's pull request may not touch. These change only with
# the owner present, through start or adapt, which land with `--setup`.
FOLDERS = ("tools/nisse/", ".claude/", ".github/workflows/", "docs/sources/")
FILES = ("claude.md", "docs/nisse.md")
RAN = "nisse done-checks"       # The step of CI that runs the done-checks.
TRIES, PAUSE = 5, 2             # Looks at a branch GitHub is updating.
# A file that holds tests, by its folder or by its name.
TESTS = re.compile(
    r"(?i)(?:^|/)(?:tests?|__tests__|specs?)/|(?:^|/)test_[^/]*$"
    r"|[._-](?:test|spec)\.[^/.]+$")
USAGE = ("Run it as `tools/nisse/nisse land <pr> --me <your session id>`, "
         "with the number `nisse next` gave with `land`. Start and adapt "
         "land a setup change with `tools/nisse/nisse land <pr> --setup`")
AGAIN = ("Run `tools/nisse/nisse next` again, and do what it prints. It "
         "says `land` only for a commit that `finish` logged and whose "
         "checks are green")
SETUP = ("Put right what this names, on the pull request's branch, and run "
         "it again once its checks are green")
ALLOW = ("GitHub will not merge it as it is. Where it says that merge "
         "commits are not allowed, only the owner can change that: on "
         "github.com, in the repository's Settings, under General, tick "
         "\"Allow merge commits\". Otherwise run it again in a minute")
UNCHANGED = "Nothing was merged"


def protected(path):
    """True for a path that only the owner's own conversations change:
    one of the files, or one of the folders or anything inside it."""
    low = path.lower()
    return low in FILES or f"{low}/".startswith(FOLDERS)


def tests_removed(files):
    """How many lines the diff takes out of files that hold tests."""
    return sum(one["deletions"] for one in files
               if TESTS.search(one["path"]) or TESTS.search(one["was"]))


def proofs_changed(before, after, one):
    """The modules whose done-check the diff changes, or whose doc it
    takes away. A design slice sets the done-check of its own module:
    outside that, the proof is not the builder's to change (D28)."""
    return [module.name for module in before.modules
            if getattr(after.named.get(module.name), "done_check",
                       None) != module.done_check
            and not (one.kind == "design" and module.name == one.module)]


def brought(root, head, commit):
    """True when `head` is the commit GitHub made to bring a branch up
    to date with main: it stands on the commit `finish` logged, and
    its other parent is main's."""
    found = repo.parents(root, head)
    return (len(found) == 2 and len(commit) >= 7
            and found[0].startswith(commit)
            and repo.within(root, found[1], f"origin/{repo.MAIN}"))


class Landing:
    """One pull request at the gate."""

    def __init__(self, root, name, pull, me="", one=None, issue=None,
                 entries=()):
        self.root, self.name, self.pull = root, name, pull
        self.me, self.one, self.issue = me, one, issue
        self.entries = list(entries)
        self.number = pull["number"]
        self.slice = plan.slug(one) if one else ""
        self.what = f"pull request {self.number}" + (
            f" of {self.slice}" if one else "")
        self.about = {"pr": self.number,
                      **({"slice": self.slice} if one else {})}

    # What it answers.

    def held(self, why, more=(), fix=""):
        """Not merged, and not yet to be: `next` says what comes now."""
        return 1, [f"land: {self.what} is not merged: {why}.", *more,
                   f"  Fix: {fix or (AGAIN if self.one else SETUP)}."], {
            "landed": False, "action": "next" if self.one else "retry",
            "why": why, **self.about}

    def close(self, reason, instead_of=""):
        """Not merged, and the run closes over it."""
        if not self.one:
            return self.held(f"it {reason}")
        reason = decide.plain(
            f"{self.what} {reason}" + (
                f", and sending a slice back {decide.NOT_YET}"
                if instead_of else ""))
        return 1, [
            f"land: {reason}.", "  Fix: Close the run with `tools/nisse/"
            f"nisse run close --me {self.me} \"{reason}\"`. {UNCHANGED}."], {
            "landed": False, "action": "close", "reason": reason,
            **({"instead_of": instead_of} if instead_of else {}),
            **self.about}

    def wait(self, why, commit):
        until = decide.stamp(datetime.now(timezone.utc)
                             + timedelta(minutes=decide.CHECKS))
        return 0, [
            f"land: {self.what} is not merged yet: {why}.", "  Next: " + (
                f"Run `tools/nisse/nisse next` again at {until}, in "
                f"{decide.CHECKS} minutes, or when its checks report."
                if self.one else "Run this again once its checks are "
                "green.")], {
            "landed": False, "action": "wait", "why": why, "wake": until,
            "minutes": decide.CHECKS, **self.about, "commit": commit}

    def merged(self, commit, into, files, already=False):
        """Merged: the landing is in the run's log, once."""
        removed = tests_removed(files)
        if self.one and not any(
                entry["event"] == "landed" and entry.get("slice")
                == self.slice and entry.get("pr") == self.number
                for entry in self.entries):
            runs.write(self.name, self.issue, {
                "event": "landed", "slice": self.slice, "pr": self.number,
                "commit": commit, "merged": into, "tests_removed": removed})
        return 0, [
            f"land: {self.what} " + (
                f"was merged already, as {into[:7]}." if already else
                f"is merged into main, as {into[:7]}. Its checks were green "
                f"on {commit[:7]}" + (", the commit `finish` logged."
                                      if self.one else "."))
            + (f" It takes {removed} line{'s' * (removed != 1)} out of the "
               "tests." * bool(removed))], {
            "landed": True, **self.about, "commit": commit, "merged": into,
            "already": already, "tests_removed": removed}

    # The gate.

    def logged(self):
        """The commit the newest `pr` entry of the slice names."""
        return next((plan.word(entry.get("commit"))
                     for entry in reversed(self.entries)
                     if entry["event"] == "pr"
                     and entry.get("slice") == self.slice), "")

    def gate(self):
        pull, head = self.pull, self.pull["head"]
        branch = pull["branch"]
        if repo.fetch(self.root, branch) != head:
            return self.held(f"its branch moved on from {head[:7]} while "
                             "it was being looked at")
        base = repo.fork(self.root, head)
        if not base:
            return stop(STEP, [(
                "this clone's history is too short to set the branch "
                f"{branch} beside main", "Fetch the rest of it with `git "
                "fetch --unshallow origin`, and run it again")], 3)
        commit = self.logged()
        if self.one and not (len(commit) >= 7 and head.startswith(commit)):
            if not brought(self.root, head, commit):
                return self.held(
                    f"its head commit {head[:7]} is not the commit `finish` "
                    "logged" + (f", {commit[:7]}" if commit else ": it has "
                                "logged none"))
            self.log_update(head, commit)
        # 1. The checks on the head commit: every one ended, none
        # failed, and one at least passed.
        checks = pulls.checks(self.name, pull)
        said, failed = decide.verdict(checks["runs"])
        if said == "red":
            return self.held(
                f"{len(failed)} of its checks failed on {head[:7]}",
                [f"  {name}: failed" for name in failed[:10]])
        if said != "green":
            return self.held(
                f"its checks on {head[:7]} are still running"
                if said == "running" else
                f"no check has run on its head commit {head[:7]}")
        # 3 and 4. What a slice may not touch, and the proof it may not
        # change.
        files = pulls.files(self.name, self.number)
        if self.one:
            if pull["files"] is None or len(files) < pull["files"]:
                return self.close("changes more files than GitHub lists, "
                                  "so its diff cannot be held to the gate")
            kept = [path for one in files for path in (one["path"],
                                                       one["was"])
                    if path and protected(path)]
            if kept:
                return self.close(
                    "changes " + ", ".join(dict.fromkeys(kept[:3]))
                    + (f" and {len(kept) - 3} more" if len(kept) > 3 else "")
                    + ", which only the owner's own conversations change",
                    "send_back")
            after = plan.read(repo.At(self.root, head))
            proofs = proofs_changed(plan.read(repo.At(self.root, base)),
                                    after, self.one)
            if proofs:
                return self.close(
                    "changes the done-check of " + ", ".join(proofs[:3])
                    + ", which only that module's design may set",
                    "send_back")
            there = after.slice(self.slice)
            if not there or there.state != "landed":
                return self.close(
                    f"does not leave {self.slice} as `landed` in its "
                    "module's doc, which `nisse finish` writes", "send_back")
        # 6. Main has moved on: the checks ran on what is no longer the
        # merge. Its branch is brought up to date, and they run again.
        if not repo.within(self.root, f"origin/{repo.MAIN}", head):
            return self.bring(head, checks["conflicts"])
        # 5. The done-checks ran: CI's step of that name passed.
        if not pulls.ran(self.name, checks["runs"], RAN):
            return self.close(
                f"cannot land, because the environment is broken: its "
                f"checks are green and none of them ran the step {RAN}. "
                "CI is to run tools/nisse/nisse check and tools/nisse/nisse "
                "done-checks as steps of those names")
        # 7. The merge, guarded by the head commit that was checked.
        try:
            into = pulls.merge(self.name, self.number, head)
        except github.Refused as error:
            if error.status == 405:
                return stop(STEP, [(str(error), ALLOW)], 3)
            if error.status != 409:
                raise
            return self.held("a commit was pushed to it after its checks "
                             f"ran on {head[:7]}")
        return self.merged(head, into, files)

    def log_update(self, head, commit):
        """The run's log names the commit that brought the branch up to
        date, so that `next` goes on to wait for its checks."""
        entry = {"event": "pr", "slice": self.slice, "pr": self.number,
                 "commit": head, "was": commit}
        runs.write(self.name, self.issue, entry)
        self.entries.append(entry)

    def bring(self, head, conflicts):
        """Have GitHub bring the branch up to date with main."""
        if conflicts:
            return self.close("conflicts with main", "send_back")
        try:
            pulls.update(self.name, self.number, head)
        except github.Refused as error:
            now = pulls.read(self.name, self.number)
            if error.status != 422 or not now:
                raise
            if now["head"] != head:
                return self.held("a commit was pushed to it after its "
                                 f"checks ran on {head[:7]}")
            if now["conflicts"]:
                return self.close("conflicts with main", "send_back")
            if now["conflicts"] is None:
                return self.held("GitHub has not said yet whether it "
                                 "conflicts with main")
            raise
        why = ("main has moved on since its checks ran, so its branch was "
               "brought up to date with main and its checks run again")
        if not self.one:
            return self.wait(why, head)
        for _ in range(TRIES):
            now = pulls.read(self.name, self.number)
            if now and now["head"] != head:
                break
            time.sleep(PAUSE)
        else:
            return stop(STEP, [(
                f"GitHub took the update of {self.what}'s branch, and the "
                f"branch is still at {head[:7]}", f"Run `tools/nisse/nisse "
                f"land {self.number} --me {self.me}` again in a minute: it "
                "goes on from here")], 3)
        repo.fetch(self.root)
        repo.fetch(self.root, self.pull["branch"])
        if not brought(self.root, now["head"], head):
            return self.held("a commit was pushed to it while its branch "
                             "was being brought up to date with main")
        self.log_update(now["head"], head)
        return self.wait(why, now["head"])


def land(root, args):
    """Prove a pull request safe to merge, and merge it."""
    given, rest = options(args, "me", flags=("setup",))
    me, setup = given.get("me", ""), bool(given.get("setup"))
    number = plan.whole(rest[0], None) if len(rest) == 1 else None
    if number is None or bool(me) == setup:
        return stop(STEP, [(
            "it was not told which pull request" if number is None else
            "it was told both `--me` and `--setup`" if me else
            "it was not told which session is the keeper", USAGE)])
    name = github.repository(root)
    if not name:
        return stop(STEP, NO_ORIGIN, 3)
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    it = runs.Run(issue) if issue else None
    if setup and issue:
        return stop(STEP, [(
            f"a run is open, in issue {it.number}, and a setup change lands "
            "only while none is", "Land it between runs, with the owner "
            "present. A run's keeper closes its run with `tools/nisse/nisse "
            "run close`")])
    if not setup and (not it or it.keeper != me):
        return stop(STEP, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}"
            if it else "no run is open that this session keeps",
            "Only the keeper a run's issue names lands for the run. Do "
            "nothing more for it")])
    pull = pulls.read(name, number)
    if not pull:
        return stop(STEP, [(
            f"{number} is no pull request of this repository's own into "
            "main", USAGE)])
    one = None
    if not setup:
        asked = pull["branch"][len(repo.BRANCHES):] \
            if pull["branch"].startswith(repo.BRANCHES) else ""
        one = on_main(root).slice(asked)
        if not one:
            return stop(STEP, [(
                f"pull request {number} is on the branch "
                f"{plan.clean(pull['branch'])}, which is no slice's",
                "A run lands the pull request of a slice, from its branch "
                f"`{repo.BRANCHES}<module>-<id>`. A setup change lands with "
                "`--setup`, between runs")])
    else:
        repo.fetch(root)
    here = Landing(root, name, pull, me, one, it and it.number,
                   seen.entries(it.number) if it else ())
    if pull["state"] == "merged":
        return here.merged(pull["head"], pull["merged"],
                           pulls.files(name, number), already=True)
    if pull["state"] != "open":
        return here.held("it was closed without merging")
    if one and one.state != "todo":
        return stop(STEP, [(
            f"{here.slice} {not_todo(one)} on main, and its pull request "
            f"{number} is still open", AGAIN)])
    return here.gate()
