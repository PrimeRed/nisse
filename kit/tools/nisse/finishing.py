"""A helper's finished slice: `nisse finish`, its `measure` and
the `done-checks` it runs.
"""

import json
import re
from datetime import datetime
from datetime import timezone

import docs_check
import finish
import github
import land
import measure
import plan
import pulls
import questions
import repo
import review as reviews
import run as runs
from checking import index
from helping import END, SAID, SAY, THE, figured, flags, helping
from place import INDEX, own, write
from say import NO_ORIGIN, options, stop, told
from session import ended, keep, known, record, scratch
from shell import checked, own_check


# nisse done-checks

TRIAL = re.compile(r"trial:[\w.-]+")


def done_checks(root):
    """The done-check of every module whose files the branch changed.
    CI runs it, as a step of its own."""
    paths = docs_check.changed_files(root)
    fork = repo.fork(root) if paths is not None else ""
    if not fork:
        return stop("nisse done-checks", [(
            "the diff against origin/main cannot be read, so it cannot "
            "tell which modules' files the branch changed",
            "Run it in a clone that has origin/main and the history back to "
            "where the branch left it. In CI, check out the whole history "
            "(`fetch-depth: 0`)")], 3)
    owned, gone = land.owners(root, paths, fork)
    lines, tried, left = [], [], []
    for name in gone:
        lines += told(f"done-check of {name}", "its module doc is gone from "
                      "this branch, and the module owned a file the branch "
                      "changed", "Put the doc back as main has it. A module's "
                      "done-check is its proof, and its doc names it")
    commands = {}
    for name, command in owned:
        commands.setdefault(command, []).append(name)
    for command, names in commands.items():
        what = plan.clean(f"done-check of {', '.join(names)}")
        if not command or TRIAL.fullmatch(command):
            left.append({"modules": names, "command": command})
            lines.append(f"{what}: " + (
                f"`{command}` is a trial's to prove, and no command. Not run"
                if command else "its doc names none. Not run") + ".")
            continue
        result, _, said = checked(
            root, what, command, "make it pass. It is the `done_check` of "
            "its module doc, and it proves the module")
        tried.append(dict(result, modules=names))
        lines += said
    failed = len(gone) + sum(bool(one["exit"]) for one in tried)
    lines.append(
        "done-checks: " + (f"{failed} to fix" if failed else
                           f"ok, {len(tried)} ran" if tried else
                           "none to run" + ("" if owned else ". No module "
                                            "owns a file the branch changed")))
    return 1 if failed else 0, lines, {
        "ok": not failed, "changed": len(paths), "ran": tried,
        "not_run": left, "gone": gone}
DEFER = ("Do not try again, and do not work around it. Run `tools/nisse/"
         "nisse blocked \"<which step failed, and what it printed>\"`: it "
         "keeps your work on the slice's branch and tells the run. Then end "
         "your turn")
UNREVIEWED = ("garden",)    # The kinds of slice that are not reviewed.
COMMIT = ("{title}\n\nFinished with `tools/nisse/nisse finish`: the checks "
          "passed on this work.")


def put_back(root, kept):
    """Each file as the helper had it: written back, or taken away
    where it had none."""
    for file, data in kept.items():
        try:
            if data is None:
                (root / file).unlink(missing_ok=True)
            elif (root / file).read_bytes() != data:
                (root / file).write_bytes(data)
        except OSError:
            pass


def finish_(root, args=()):
    """Finish a helper's slice: the checks, the states in the docs, the
    figures, the commit, the push, and what was found, for the pull
    request. A slice over a ceiling is finished only with its helper's
    word on why, given as `--why`."""
    step = "nisse finish"
    given, rest = options(args, "why")
    words = given.get("why", "")
    if rest or "why" in given and not words or len(words) > SAID:
        return stop(step, [(
            f"`{plan.clean(rest[0])}` is no argument of its" if rest else
            "its `--why` is empty" if not words else
            f"its `--why` is longer than {SAID:,} characters",
            "Run it as `tools/nisse/nisse finish`, or as `tools/nisse/nisse "
            "finish --why \"<at most five lines>\"` where it asked why")])
    on, asked, now, one, stopped = helping(step, root, "finishes")
    name = github.repository(root)
    if stopped:
        return stopped
    if not name:
        return stop(step, NO_ORIGIN, 3)
    module, folder = now.named[one.module], scratch()
    about = {"slice": asked, "branch": on}
    spent = finish.counted(folder, asked, "", False)
    if spent:
        rule = (f"stop: defer this slice. {THE[spent].capitalize()} failed "
                f"{finish.LIMIT} times in a row")
        return 2, [f"{rule}.", f"  Fix: {DEFER}."], dict(
            about, stopped=rule, fix=DEFER, failed=spent, deferred=True)
    repo.fetch(root)
    try:
        there = repo.fetch(root, on)
    except repo.Missing as error:
        ended(asked, "nothing")
        return stop(step, [(str(error), "The run's keeper opens a slice's "
                            "branch before its helper starts. Do not push "
                            f"the branch yourself. {SAY}")])
    base = plan.read(repo.At(root, f"origin/{repo.MAIN}"))
    was = base.slice(asked)
    if (was and was.state == "landed") or module.state == "parked":
        ended(asked, "nothing")
        return stop(step, [(
            f"{asked} has landed already, as main has it" if was
            and was.state == "landed" else
            f"the module `{one.module}` is parked, and a parked slice is "
            "not finished", f"There is nothing here to finish. {SAY}")])
    behind = repo.lacks(root, "HEAD", f"origin/{on}")
    if behind:
        return stop(step, [(
            f"GitHub's branch {on} has {behind} "
            f"commit{'s' * (behind > 1)} that this checkout lacks",
            f"Take in what was pushed there, with `git merge origin/{on}`, "
            "and run it again")])
    pull = next(iter(pulls.of(name, on, "open")), None)
    if not pull:
        ended(asked, "nothing")
        return stop(step, [(
            f"no pull request is open for the branch {on}",
            "The run's keeper opens a slice's pull request before its "
            f"helper starts. Do not open one yourself. {SAY}")])
    about.update(pr=pull["number"], url=pull["url"])
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    logged = next((plan.word(entry.get("commit")) for entry in reversed(
        seen.entries(issue["number"]) if issue else [])
        if entry["event"] == "pr" and entry.get("slice") == asked), "")
    head = repo.sha(root, "HEAD")
    if len(logged) >= 7 and head.startswith(logged) and there == head \
            and not repo.git(root, "status", "--porcelain").strip():
        ended(asked, "finished", head)
        return 0, [f"finish: nothing has changed since {head[:7]} was "
                   f"pushed to pull request {pull['number']} and logged. "
                   f"{END}."], dict(
            about, commit=head, pushed=False, logged=False,
            state=module.state, review=[], checks=[])
    lines, checks = [], []

    def shown():
        """The checks that were run, without what only the pull request
        is told."""
        return [{key: value for key, value in check.items()
                 if key not in ("last", "why")} for check in checks]

    def failed(what, said):
        """A step that failed: counted, and the slice deferred at the
        third time in a row."""
        times = finish.counted(folder, asked, what, True)
        data = dict(about, failed=what, times=times, checks=shown(),
                    deferred=times >= finish.LIMIT)
        said = lines + said + [f"finish: stopped at {THE[what]}. Nothing "
                               "was committed or pushed."]
        if times < finish.LIMIT:
            return 1, said, data
        rule = (f"stop: defer this slice. {THE[what].capitalize()} failed "
                f"{times} times in a row")
        return 2, said + [f"{rule}.", f"  Fix: {DEFER}."], dict(
            data, stopped=rule, fix=DEFER)

    # What `nisse land` would refuse is said here, while it can be put right.
    held = land.protected(docs_check.changed_files(root) or [])
    fork = repo.fork(root)
    before = plan.read(repo.At(root, fork)) if fork else base
    said = told(land.listed(held), "a slice may not change "
                f"{'it' if len(held) == 1 else 'these'}: {land.OWNERS}",
                "Put each back as main has it, with `git checkout "
                "origin/main -- <path>`, or take out with `git rm` one that "
                "the slice added") if held else []
    mine = was or one       # The slice as main has it, as `land` asks.
    changed, added = land.others(before, now, mine)
    back = "Put the line back as main has it"
    for names, rule, fix in (
            (land.proofs(before, now, mine), "its `done_check` is not what "
             "main has, or the doc cannot be read. A module's proof is its "
             "design's, and only a design slice of that module sets it",
             back),
            (land.leaves(before, now, mine), "its `connectors` are not what "
             "main has. They are the owner's leave to use a connected "
             "account, and only a design slice of that module sets them",
             back),
            (changed, "its front matter is not what main has, and it is "
             "another module's. Of another module's a slice sets only "
             "`review: true`, and `finish` does that from an `affects:` "
             "line under Built in the slice's own doc", "Put its front "
             "matter back as main has it"),
            (added, f"it is a new module doc, and {land.ADDED}",
             "Take the file out of the slice")):
        for other in names:
            said += told(getattr(now.named.get(other), "file",
                                 f"the doc of {other}"), rule, fix)
    new, left = land.asked(before, now, mine), module.after(
        mine, bool(module.blocking()))
    new = new if left != "designed" else land.unnamed(module, new)
    if new:
        it = "it" if len(new) == 1 else "them"
        said += told(
            module.file, f"its design names {land.accounts(new)}, and no "
            f"open question asks the owner for {it}. {land.WAITS[0].upper()}"
            f"{land.WAITS[1:]}",
            f"Ask the owner for {it} under Open questions: a question for "
            "each account, with the account's name in backticks in its "
            "heading, as `gmail`, and `Blocks the build: yes`"
            if module.after(mine, True) == "designed" else
            f"Take {it} out of `connectors`, and say under Open questions "
            f"that the design wants {it}. This slice leaves the module "
            f"`{left}`, which cannot wait for an answer, so it takes an "
            "account only with the owner present")
    if getattr(before.named.get(one.module), "state", "") == "designed" \
            and left != "designed":
        said += told(
            module.file, f"this slice would leave the module `{left}`, and "
            f"main has it `designed`: {land.ANSWER}", "Leave its state, and "
            "the questions that block its build, as main has them")
    if land.recut(before, now, mine):
        said += told(
            module.file, "its list of slices is not what main has, beyond "
            f"this slice's own state. {land.LIST[0].upper()}{land.LIST[1:]}",
            "Put the lines under `slices:` back as main has them. `finish` "
            "sets this slice to `landed` itself. Where the list is wrong, "
            "say so under Open questions")
    if said:
        return failed("rules", said)
    finish.counted(folder, asked, "rules", False)
    full = ("make it pass, and run `tools/nisse/nisse finish` again. It is "
            "the `{}` of {}, and CI runs it")
    for what, setting in (("quick check", "quick_check"),
                          ("full check", "full_check")):
        result, _, said = own_check(root, what, setting, full.format(
            setting, "docs/NISSE.md"))
        checks.append(dict(result, step=what,
                           why=f"docs/NISSE.md names no `{setting}`"))
        if result["exit"]:
            return failed(what, said)
        finish.counted(folder, asked, what, False)
        lines += said
    proof = module.done_check
    why = ("a design slice builds nothing for it to prove yet"
           if one.kind == "design" else
           f"{module.file} names no `done_check`" if not proof else
           f"`{proof}` is a trial's to prove, and no command"
           if TRIAL.fullmatch(proof) else "")
    if why:
        checks.append({"command": proof, "exit": None, "seconds": 0,
                       "output": "", "step": "done-check", "why": why})
        lines.append(plan.clean(f"done-check: not run, because {why}."))
    else:
        result, last, said = checked(root, "done-check", proof, full.format(
            "done_check", module.file))
        checks.append(dict(result, step="done-check", last=last))
        if result["exit"]:
            return failed("done-check", said)
        lines += said
    finish.counted(folder, asked, "done-check", False)
    # The files the helper's own work changes, before `finish` writes
    # the docs: what the review has to have seen.
    reviewed = one.kind not in UNREVIEWED
    work = reviews.work(root) if reviewed else None
    # The states, the index, and then the docs check on what they give.
    changes, state, review, wrong = finish.states(
        now, base, one, datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    said = [line for rule, fix in wrong
            for line in told(module.file, rule, fix)]
    kept = {}       # Each file as the helper had it, or nothing for none.
    fixed = one.kind == "fix" and plan.virtual(one)
    for file in [] if said else [*changes, INDEX] + [plan.QUEUE] * fixed:
        kept[file] = (root / file).read_bytes() \
            if (root / file).is_file() else None
    for file, change in {} if said else changes.items():
        said += write(root, file, finish.apply(kept[file].decode(
            "utf-8", "surrogateescape"), change).encode(
            "utf-8", "surrogateescape"), "Make the file one that can be "
            "written, and run it again")[1]
    if fixed and not said and kept[plan.QUEUE] is not None:
        # The defect is put right, so its line leaves the queue.
        said += write(root, plan.QUEUE, finish.unqueued(
            kept[plan.QUEUE].decode("utf-8", "surrogateescape"),
            f"{one.module}: {one.title}").encode("utf-8", "surrogateescape"),
            "Make the file one that can be written, and run it again")[1]
    if not said:
        code, written, _ = index(root)
        said = written if code else []
    if not said:
        found = docs_check.check(root, index=plan.index)
        report, code = docs_check.report(found, most=20)
        said = report if code else []
    if said:
        # A slice that is not finished does not say that it has landed.
        put_back(root, kept)
        return failed("docs", said + [plan.clean(
            "The docs were checked as this slice would leave them, with "
            f"`{one.module}` {one.id} landed, and are put back as you had "
            "them.")] * bool(kept))
    finish.counted(folder, asked, "docs", False)
    # The review: one in this session, of a diff that has every file the
    # work changes (D9). Fixes to those files after it are the helper's.
    held = reviews.read(folder, asked) if reviewed else []
    said = [line for rule, fix in (reviews.wanted(held, work) if reviewed
                                   else []) for line in told(
        "review", rule, fix)]
    if said:
        put_back(root, kept)
        return failed("review", said + [
            "The docs are put back as you had them."])
    finish.counted(folder, asked, "review", False)
    # The figures. A slice over a ceiling waits for its helper's own
    # word on why, while what it holds is still cached (D14).
    figures, over = figured(root, one, issue and runs.Run(issue), record())
    if over and not words:
        put_back(root, kept)
        rule = f"the slice is flagged: {flags(over)}"
        fix = FLAG.format(file=module.file)
        return 1, lines + [f"finish: {rule}.", f"  Fix: {fix}.",
                           "  The docs are put back as you had them, and "
                           "nothing was committed or pushed."], dict(
            about, failed="flag", flagged=over, figures=figures,
            checks=shown())
    docs = (f"`{one.module}` {one.id} is landed and `{one.module}` is "
            f"{state}" + (". To be looked over, as its `affects:` says: "
                          + docs_check.listed(review) if review else ""))
    lines += [f"docs: {plan.clean(docs)}. {INDEX} is written.",
              "docs check: ok"]
    title = plan.clean(f"{one.module} {one.id}: {one.title}")
    # The head GitHub checks is never one that asks it to start no check.
    head, _ = repo.commit(root, COMMIT.format(title=title),
                          empty=repo.unchecked(root, "HEAD"))
    pushed = head != there
    if pushed:
        repo.push(root, on)
    about.update(commit=head, pushed=pushed, state=state, review=review,
                 checks=shown(), reviewed=reviews.summed(held),
                 figures=figures, flagged=over)
    if not issue:
        ended(asked, "finished", head)
        rule = (f"{head[:7]} is pushed to pull request {pull['number']}, "
                "and no run is open, so there is no log to write it to and "
                "no keeper to land it")
        fix = f"The work is kept on its branch. {SAY}"
        return 2, lines + [f"{step}: {rule}.", f"  Fix: {fix}."], dict(
            about, logged=False, stopped=rule, fix=fix)
    # The entry is written last: it is what tells the keeper that the
    # push is finished, and a `finish` cut short before it runs again.
    whole = pulls.read(name, pull["number"])[0] or pull
    pulls.describe(name, whole, finish.body(
        whole.get("body"), finish.found(head, checks, docs + ".")
        + reviews.told(held) + finish.costs(figures, over, words),
        runs.SIGNED))
    logs = pushed or not (len(logged) >= 7 and head.startswith(logged))
    if logs and over:
        runs.write(name, issue["number"], {
            "event": "flagged", "slice": asked, "pr": pull["number"],
            "commit": head, "over": [one["counter"] for one in over],
            "why": questions.one_line(words)[:SAID]})
    if logs:
        runs.write(name, issue["number"], {
            "event": "pr", "slice": asked, "pr": pull["number"],
            "commit": head, **({"figures": figures} if figures else {})})
    # Only now is the slice finished, for the Stop hook too.
    ended(asked, "finished", head)
    return 0, lines + [
        f"finish: {head[:7]} is " + ("pushed" if pushed else "on GitHub "
                                     "already") + f", in pull request "
        f"{pull['number']}, and " + ("logged" if logs else "was logged "
                                     "before") + f" in the run's issue "
        f"{issue['number']}. {pull['url']}", f"  {END}."], dict(
        about, logged=logs)


# nisse measure

NO_RECORD = ("no record of this session's own was found, so nothing was "
             "measured")
ELSEWHERE = ("Run it in a helper's own session, which keeps its record, or "
             "give the record's path, as `--record <path>`")
FLAG = ("Say why in at most five lines: what cost most, and which missing "
        "fact would have prevented it. Where that fact belongs in the Map "
        "of {file}, put it there. Where it belongs elsewhere, add a line "
        "for it to docs/QUEUE.md. Then run `tools/nisse/nisse finish --why "
        "\"<your five lines>\"`")


def measure_(root, args):
    """The figures of the helper's work so far, from its own record.
    On a slice's branch whose pull request has no `finish` yet, they
    are written into its body too."""
    step = "nisse measure"
    given, rest = options(args, "record")
    if rest:
        return stop(step, [(f"`{plan.clean(rest[0])}` is no argument of "
                            "its", "Run it as `tools/nisse/nisse measure "
                            "[--record <path>]`")])
    path = record(given.get("record", ""))
    if not path:
        return stop(step, [(NO_RECORD, ELSEWHERE)])
    _, asked = own(root)
    one = plan.read(root).slice(asked) if asked else None
    name, run, pull, said = github.repository(root), None, None, ""
    try:
        if one and name:
            issue = runs.Issues(name, known(name)).open()[0]
            run = runs.Run(issue) if issue else None
            pull = next(iter(pulls.of(name, repo.BRANCHES + asked, "open")),
                        None)
    except github.Failed as error:
        said = str(error)
    found, over = figured(root, one, run, path)
    keep("measure.json", json.dumps(found))
    written = False
    try:
        whole = pull and (pulls.read(name, pull["number"])[0] or pull)
        if whole and finish.MARK not in plan.word(whole.get("body")):
            written = pulls.describe(name, whole, finish.measured(
                whole.get("body"), measure.table(found, over), runs.SIGNED))
    except github.Failed as error:
        said = str(error)
    steps = found["steps"]
    lines = [plan.clean(
        f"measure: {asked or 'this session'}: {steps} step"
        f"{'s' * (steps != 1)}, cost {found['cost']:,} in fresh input "
        f"tokens; lines changed: {measure.changed(found)}.")]
    lines.append(f"  Over a ceiling: {flags(over)}." if over else
                 "  No figure is over its ceiling.")
    if written:
        lines.append(f"  Written into pull request {pull['number']}.")
    if said:
        lines.append(plan.clean(f"  GitHub could not be asked: {said}."))
    return 0, lines, {"slice": asked, "record": str(path), "figures": found,
                      "flagged": over, "written": written, "github": said,
                      **({"pr": pull["number"]} if pull else {})}
