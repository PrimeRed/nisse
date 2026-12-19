"""`nisse land`, which proves a pull request safe and merges it,
and `nisse main`, which reads main's checks for a run.
"""

import time

import decide
import github
import land
import plan
import pulls
import repo
import run as runs
from answering import kept_to_docs, strange
from place import on_main
from say import NO_ORIGIN, options, stop
from session import known
from states import not_todo


# nisse land

LAND = ("Run it as `tools/nisse/nisse land <the pull request's number> --me "
        "<your session id>`, with the number `tools/nisse/nisse next` gave. "
        "What start or adapt wrote lands with `--setup` in place of `--me`, "
        "with the owner present")
ASK_NEXT = ("Do not merge it by hand. Run `tools/nisse/nisse next` again, "
            "and do what it prints")
BY_SETUP = ("Nothing was merged. Put it right on the pull request's branch, "
            "with the owner, and run it again")
MOVES = (0, 1, 2, 3, 4)     # Seconds to wait, in turn, for a branch to move.


def refused(number, rules, fix, about):
    """`nisse land` saying no: each rule on a line, and one fix."""
    return 1, [f"nisse land: pull request {number}: {rule}."
               for rule in rules] + [f"  Fix: {fix}."], dict(
        about, result="refused", refused=rules, fix=fix)


# What `land --setup` puts on a branch whose head asked GitHub to start
# no check, as `nisse answer` writes each answer.
READY = ("Ready for its checks\n\nThe commit before this one asked GitHub "
         "to start no check. This one changes nothing, and GitHub checks "
         "it, so that what lands has been checked.")


def ready(root, number, pull, there, about, it):
    """A commit on top of a head that asked GitHub to start no check:
    its files, so that GitHub checks them. Nothing merges unchecked."""
    commit = repo.made(root, repo.git(root, "rev-parse",
                                      f"{there}^{{tree}}").strip(),
                       [there], READY)
    try:
        repo.send(root, commit, pull["branch"])
    except repo.Failed:
        return refused(number, [
            f"its branch {pull['branch']} has moved since GitHub was asked "
            "for its head commit"], BY_SETUP, about)
    return 0, [f"land: wait. The head of pull request {number} asked "
               "GitHub to start no check, so its checks start now, on "
               f"{commit[:7]}, a commit that changes nothing. Nothing is "
               "merged yet." + (" `tools/nisse/nisse next` says when to "
                                "look again." if it else " Run it again "
                                "once they are green.")], dict(
        about, result="updated", commit=commit)


def quietly(root, one):
    """Whether a landing asks GitHub to start no check on main: unless
    the project's main runs more than its checks on a push, as
    docs/NISSE.md's `main_push: runs` says, or the slice is a release,
    which main's push may be what cuts."""
    said = plan.word(plan.front(root / "docs" / "NISSE.md")[0].get(
        "main_push"))
    return said != "runs" and not (one and one.kind == "release")


def moved(root, branch, old):
    """The commit a branch has once GitHub has moved it on from `old`,
    or nothing when it has not in ten seconds."""
    for wait in MOVES:
        time.sleep(wait)
        new = repo.remote(root, branch)
        if new and new != old:
            return new
    return ""


MERGED = ("Do not log it by hand. What merged did not pass through the "
          "gate: close the run with this as its reason, and report it")


def unlanded(root, name, pull, word):
    """Why a merged pull request is no landing of the run's: its head is
    not the commit its helper's last word names, or one that `land`
    brought up to date, or its checks were not green. Nothing where it
    is one that `land` merged and was cut short in logging."""
    head, commit = pull["head"], plan.word(word.get("commit"))
    repo.fetch(root)
    try:
        ours = len(commit) >= 7 and (head.startswith(commit)
                                     or land.brought(root, head, commit))
    except repo.Failed:
        ours = False
    if not ours:
        return (f"its head commit {head[:7]} is not one that `nisse finish` "
                "or `nisse park` logged")
    if decide.verdict(pulls.runs(name, head))[0] != "green":
        return f"its checks on {head[:7]} were not green"
    return ""


def land_(root, args):
    """Prove a pull request safe to merge, and merge it."""
    step = "nisse land"
    setup = "--setup" in args
    given, rest = options([arg for arg in args if arg != "--setup"], "me")
    me = given.get("me", "")
    number = plan.whole(rest[0]) if len(rest) == 1 else 0
    if not number or not (me or setup):
        return stop(step, [(
            "it was not told which pull request to land, or was told more "
            "than that" if not number else
            "it was not told which session is the keeper", LAND)])
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    it = runs.Run(issue) if issue else None
    if setup and it:
        return stop(step, [(
            f"a run is open, in issue {it.number}, and `--setup` lands "
            "nothing while one is", "What changes the kit, the hooks, CI, "
            "CLAUDE.md, the shelf or docs/NISSE.md lands between runs, with "
            "the owner present. The run's keeper closes the run first")])
    if not setup and (not it or it.keeper != me):
        return stop(step, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}"
            if it else "no run is open that this session keeps",
            "Only the keeper a run's issue names lands a slice of the run. "
            "Do nothing more for it")])
    pull, why = pulls.read(name, number)
    if not pull:
        return stop(step, [(why, "Land the pull request that "
                            "`tools/nisse/nisse next` names with `land`, by "
                            "its number")])
    entries = seen.entries(it.number) if it else []
    asked = pull["branch"][len(repo.BRANCHES):] \
        if pull["branch"].startswith(repo.BRANCHES) else ""
    about = {"pr": number, "slice": None if setup else asked,
             "commit": pull["head"]}
    base = on_main(root)
    one = base.slice(asked)
    if not setup and not one:
        return stop(step, [(
            f"pull request {number} is on the branch {pull['branch']}, "
            "which is no slice's branch", "In a run, only a slice's pull "
            "request lands. " + LAND.partition(". ")[2])])

    # The helper's last word on the slice: a finished push, or a parking.
    word = next((entry for entry in reversed(entries)
                 if entry["event"] in ("pr", "parked")
                 and entry.get("slice") == asked
                 and not entry.get("merge")), {}) if one else {}
    parks = word.get("event") == "parked"
    event = "parked" if parks else "landed"

    def logged():
        """True when the log holds this pull request's landing, which
        names its merge. A slice may land twice in a run, as a look
        whose module was marked again, and neither the helper's own
        entry nor the keeper's line of its cost names a merge."""
        return any(entry["event"] == event and entry.get("slice") == asked
                   and entry.get("pr") == number and entry.get("merge")
                   for entry in entries)

    def logged_landing(merge):
        """The landing in the run's log, written once."""
        if not it or logged():
            return False
        runs.write(name, it.number, {
            "event": event, "slice": asked, "pr": number,
            "commit": pull["head"], **({"merge": merge} if merge else {})})
        return True

    if pull["state"] == "merged":
        # A merge the log lacks is the run's own only where `land` was
        # cut short before it logged it: the run's guard (D38) trusts
        # every merge the log names.
        wrong = unlanded(root, name, pull, word) if it and not logged() \
            else ""
        if wrong:
            return stop(step, [(f"pull request {number} was merged, and the "
                                f"run's log has no landing of it: {wrong}",
                                MERGED)])
        logged_landing(pull["merge"])
        return 0, [f"land: pull request {number} was landed already."], dict(
            about, result="parked already" if parks else "landed already",
            merge=pull["merge"])
    if pull["state"] != "open":
        return stop(step, [(
            f"pull request {number} was closed without merging",
            "A closed pull request lands nothing. `tools/nisse/nisse next` "
            "says what becomes of its slice" if not setup else
            "Open it again on github.com, or open a new one")])
    fix = BY_SETUP if setup else ASK_NEXT
    try:
        there = repo.fetch(root, pull["branch"])
    except repo.Missing:
        there = ""
    if there != pull["head"]:
        return refused(number, [
            f"its branch {pull['branch']} has moved since GitHub was asked "
            "for its head commit"], fix, about)
    if not setup:
        if one.state != "todo":
            return refused(number, [
                f"{asked} {not_todo(one)}, as main has it"], fix, about)
        commit = plan.word(word.get("commit"))
        if not (len(commit) >= 7 and there.startswith(commit)):
            if not land.brought(root, there, commit):
                return refused(number, [
                    f"its head commit {there[:7]} is not one that `nisse "
                    f"{'park' if parks else 'finish'}` logged, and a push "
                    "that is not finished lands nothing"], fix, about)
            # The commit that was logged, as an earlier `land` had
            # GitHub bring it up to date with main.
            runs.write(name, it.number, {
                "event": word["event"], "slice": asked, "pr": number,
                "commit": there, "main": repo.parents(root, there)[1]})
    more = setup and kept_to_docs(pull["branch"]) and strange(root, there)
    if more:
        return refused(number, [
            f"its branch {pull['branch']} changes {more}, and `nisse "
            "answer` and `nisse run close` write only module docs, the "
            "index and the queue there: something else wrote to it"],
            fix, about)
    checked_ = pulls.runs(name, there)
    said, red = decide.verdict(checked_)
    if said == "none" and setup and repo.unchecked(root, there):
        return ready(root, number, pull, there, about, it)
    if said != "green":
        return refused(number, (
            [f"its check `{check}` failed" for check in red[:8]] + [
                f"and {len(red) - 8} more failed"] * (len(red) > 8)
            if said == "red" else
            ["its checks are still running"] if said == "running" else
            [f"no check has run on its head commit {there[:7]}, and "
             "nothing merges unchecked"]), fix, about)
    rules = land.refusals(root, name, there, None if setup else one,
                          checked_, parks)
    if rules:
        return refused(number, rules, fix, about)
    behind = repo.lacks(root, there, f"origin/{repo.MAIN}")
    if behind and pull["conflicts"]:
        return refused(number, ["it conflicts with main, which has moved "
                                "on since the branch left it"], fix, about)
    if behind:
        try:
            pulls.update(name, pull)
        except github.Refused as error:
            if error.status not in (409, 422):
                raise
            return refused(number, [
                "main has moved on, and GitHub would not bring the branch "
                f"up to date with it ({error})"], fix, about)
        new = moved(root, pull["branch"], there)
        if not new:
            return stop(step, [(
                f"GitHub took the request to bring pull request {number} up "
                "to date with main, and its branch has not moved yet",
                "Run it again in a minute: it goes on from the new "
                "commit")], 3)
        repo.fetch(root, pull["branch"])
        if it and land.brought(root, new, there):
            runs.write(name, it.number, {
                "event": word["event"], "slice": asked, "pr": number,
                "commit": new, "main": repo.parents(root, new)[1]})
        return 0, [f"land: wait. Main had moved on, so the branch of pull "
                   f"request {number} was brought up to date with it, and "
                   f"its checks run again, on {new[:7]}. Nothing is merged "
                   "yet." + (" `tools/nisse/nisse next` says when to look "
                             "again." if it else " Run it again once they "
                             "are green.")], dict(
            about, result="updated", commit=new)
    merge, why, status = pulls.merge(name, pull, plan.clean(
        f"{pull['title']} (#{number})"), quiet=quietly(root, one))
    if not merge and status != 409 and not repo.lacks(
            root, there, repo.fetch(root)):
        # Nothing has moved, so asking again would get the same answer.
        return stop(step, [(
            f"GitHub will not merge pull request {number} at {there[:7]}, "
            f"though its checks are green and it is up to date with main "
            f"({why})", "Nothing was merged, and asking again will not help: "
            "a setting or a rule of the repository stands in the way, such "
            "as merge commits switched off or a rule on main, and only the "
            "owner can change one, on github.com. " + (
                "Put it to the owner" if setup else
                "Close the run with this as its reason, and report it"))], 3)
    if not merge:
        return refused(number, [f"GitHub would not merge it at {there[:7]}, "
                                f"the commit that was checked ({why})"],
                       fix, about)
    logged_landing(merge)
    return 0, [f"land: pull request {number} is merged into main, as "
               f"{merge[:7]}. Its checks were green on {there[:7]}"
               + (f". It parks `{one.module}`: {asked} has not landed, and "
                  "waits for the owner's answer." if parks else
                  f", and {asked} has landed." if it else ".")], dict(
        about, result=event if parks else "landed", merge=merge)


# nisse main

MAIN_SAYS = {"green": "green", "red": "red", "running": "being checked",
             "none": "unchecked"}


def main_(root):
    """What main's checks say, for a run to start on it: those of its
    newest commit, or, where that commit is a landing that asked GitHub
    to start no check, those of the head it landed, whose files it
    holds (F25). Writes nothing."""
    step = "nisse main"
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    head = repo.fetch(root)
    checked = repo.counted(root, head)
    said, red = decide.verdict(pulls.runs(name, checked))
    landed = checked != head
    lines = [f"main: {head[:7]} is {MAIN_SAYS[said]}" + (
        f", by the checks of {checked[:7]}, the head its landing holds the "
        "files of" if landed else "") + "."]
    lines += [plan.clean(f"  The check `{one}` failed.") for one in red[:8]]
    lines += [f"  And {len(red) - 8} more failed."] * (len(red) > 8)
    return 0, lines, {"commit": head, "checked": checked, "verdict": said,
                      "failed": red, "landed": landed}
