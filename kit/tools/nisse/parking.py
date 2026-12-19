"""A helper's slice set aside: `nisse park`, behind a question for
the owner, and `nisse blocked`, on a broken task or
environment.
"""

import decide
import docs_check
import finish
import github
import plan
import pulls
import questions
import repo
import run as runs
from helping import END, SAID, SAY, THE, figured, helping
from place import INDEX
from say import NO_ORIGIN, stop
from session import ended, known, record, scratch
from states import PARKED_BY, not_todo


# nisse park, nisse blocked

PARK = ("Run it as `tools/nisse/nisse park \"<the question>\" \"<the answer "
        "you recommend>: <why>\" \"<another answer>: <why>\" undo=<yes|no>`"
        ". Two to four answers, each in its own quotes, and `undo` for "
        "whether the choice can be undone later")
BLOCKED = ("Run it as `tools/nisse/nisse blocked \"<what is broken, and what "
           "showed it>\"`")
KEPT = ("Work in hand on {slice}\n\nKept by `tools/nisse/nisse {by}` as it "
        "stood. It is not finished.")
PARKING = ("{title}\n\n" + PARKED_BY + ": the module waits for the owner's "
           "answer to a question. Nothing of the slice's work is in this "
           "commit.")
ASKED = ("## Parked by `nisse park`\n\nThe module `{module}` is parked. It "
         "waits for the owner's answer to this question, which is in its "
         "doc under Open questions:\n\n{asked}\n\nThis pull request holds "
         "the question and the module's state, and nothing of the slice's "
         "work.")
NO_BRANCH = ("The run's keeper opens a slice's branch before its helper "
             "starts. Do not push the branch yourself")


def last_word(entries, asked):
    """The newest entry a helper's own subcommand wrote for a slice."""
    return next((entry for entry in reversed(entries)
                 if entry["event"] in decide.WORDS
                 and entry.get("slice") == asked
                 and not entry.get("merge")), {})


def park(root, args):
    """Park a helper's slice behind a question for the owner: the
    module's state and the question, pushed to the slice's pull request
    with nothing of the slice's work."""
    step = "nisse park"
    undo = [arg[5:].strip().lower() for arg in args
            if arg.startswith("undo=")]
    words = [questions.one_line(arg) for arg in args
             if not arg.startswith("undo=")]
    question, answers = "".join(words[:1]), words[1:]
    rules = questions.wrong(question, answers,
                            undo[0] if len(undo) == 1 else "")
    if rules:
        return stop(step, [(rule, PARK) for rule in rules])
    on, asked, now, one, stopped = helping(step, root, "parks")
    name = github.repository(root)
    if stopped:
        return stopped
    if not name:
        return stop(step, NO_ORIGIN, 3)
    main = repo.fetch(root)
    try:
        there = repo.fetch(root, on)
    except repo.Missing as error:
        ended(asked, "nothing")
        return stop(step, [(str(error), f"{NO_BRANCH}. {SAY}")])
    base = plan.read(repo.At(root, main))
    was, module = base.slice(asked), base.named.get(one.module)
    nothing = f"There is nothing here to park. {SAY}"
    if not was or was.state != "todo" or module.state == "parked":
        ended(asked, "nothing")
        return stop(step, [(
            f"the docs on main have no slice {asked}" if not was else
            f"{asked} {not_todo(was)}, as main has it" if was.state != "todo"
            else f"the module `{one.module}` is parked already, as main "
            "has it", nothing)])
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
    about = {"slice": asked, "branch": on, "module": one.module,
             "question": question, "pr": pull["number"], "url": pull["url"]}
    title = plan.clean(f"{one.module} {one.id}: {one.title}")
    block = questions.block(question, answers, undo[0])
    try:
        figures = figured(root, one, None, record())[0]
    except Exception:       # The parking counts, whatever the figures do.
        figures = None
    mine = now.named[one.module]
    if mine.state == "parked":
        # This branch holds a parking already: a `park` cut short goes
        # on from it, and nothing else is added to it.
        if question not in mine.questions() \
                or repo.git(root, "status", "--porcelain").strip():
            ended(asked, "parked", repo.sha(root, "HEAD"))
            return stop(step, [(
                f"this branch parks `{one.module}` already, behind the "
                "question \"" + plan.clean("; ".join(mine.questions()))
                + "\"", "One question parks a slice, and nothing is added "
                f"to its branch after it. {SAY}")])
        commit = repo.sha(root, "HEAD")
    else:
        if question in [each["title"] for each in questions.asked(
                module.body)]:
            return stop(step, [(
                f"{module.file} has a question of that name already",
                "Word the question so that it is told apart from those the "
                "doc holds, and run it again")])
        head, _ = repo.commit(root, repo.quiet(KEPT.format(
            slice=asked, by="park")))
        with repo.aside(root, main) as folder:
            path = folder / module.file
            text = questions.added(finish.field(path.read_bytes().decode(
                "utf-8", "surrogateescape"), "state", "parked"), block)
            if text is None:
                return stop(step, [(
                    f"{module.file} has no section Open questions to write "
                    "the question into", "A module doc has one. Run "
                    "`tools/nisse/nisse blocked` and say that this one "
                    "does not")])
            path.write_bytes(text.encode("utf-8", "surrogateescape"))
            (folder / INDEX).write_bytes(plan.index(folder).encode("utf-8"))
            report, code = docs_check.report(
                docs_check.check(folder, index=plan.index), most=20)
            tree = "" if code else repo.tree(folder)
        if code:
            return 1, report + [
                "park: stopped at the docs, as the parking would leave "
                "them. Nothing was pushed. Word the question so that the "
                "docs check passes, and run it again."], dict(
                about, failed="docs")
        commit = repo.made(
            root, tree, [head] + [main] * bool(repo.lacks(root, head, main)),
            PARKING.format(title=title))
        repo.forward(root, commit)
    kept = repo.parents(root, commit)[0]
    try:
        work = bool(repo.changed(root, kept)[1])
    except repo.Failed:
        work = True
    pushed = commit != there
    if pushed:
        repo.push(root, on)
    about.update(commit=commit, pushed=pushed, kept=kept if work else "")
    lines = [f"  Your work in hand is kept in the branch's history, as "
             f"{kept[:7]}. None of it is in what lands."] * work
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    if not issue:
        ended(asked, "parked", commit)
        rule = (f"{commit[:7]} is pushed to pull request {pull['number']}, "
                f"and parks `{one.module}`, and no run is open, so there is "
                "no log to write it to and no keeper to land it")
        fix = f"The parking is kept on its branch. {SAY}"
        return 2, [f"{step}: {rule}.", *lines, f"  Fix: {fix}."], dict(
            about, logged=False, stopped=rule, fix=fix)
    # The entry is written last: it tells the keeper that the push is
    # finished, and a `park` cut short before it runs again.
    whole = pulls.read(name, pull["number"])[0] or pull
    pulls.describe(name, whole, finish.body(
        whole.get("body"), ASKED.format(module=one.module, asked=block)
        + finish.costs(figures, [], ""), runs.SIGNED))
    logs = not decide.names(last_word(seen.entries(issue["number"]), asked),
                            commit)
    if logs:
        runs.write(name, issue["number"], {
            "event": "parked", "slice": asked, "pr": pull["number"],
            "commit": commit, "question": question,
            **({"kept": kept} if work else {}),
            **({"figures": figures} if figures else {})})
    ended(asked, "parked", commit)
    return 0, [
        f"park: `{one.module}` is parked behind your question, as "
        f"{commit[:7]}, in pull request {pull['number']}, and "
        + ("logged" if logs else "was logged before") + " in the run's "
        f"issue {issue['number']}. {pull['url']}", *lines, f"  {END}."], dict(
        about, logged=logs)


def blocked(root, args):
    """Tell the run that a helper's task or its environment is broken,
    with the work in hand kept on the slice's branch."""
    step = "nisse blocked"
    what = questions.one_line(" ".join(args))[:SAID]
    if not what:
        return stop(step, [("it was not told what is broken", BLOCKED)])
    on, asked, _, one, stopped = helping(step, root, "reports on")
    name = github.repository(root)
    if stopped:
        return stopped
    if not name:
        return stop(step, NO_ORIGIN, 3)
    try:
        figures = figured(root, one, None, record())[0]
    except Exception:       # The report counts, whatever the figures do.
        figures = None
    # A broken environment may not take a commit or a push: the report
    # is what counts.
    try:
        head, _ = repo.commit(root, repo.quiet(KEPT.format(
            slice=asked, by="blocked")))
        uncommitted = False
    except repo.Failed:
        head, uncommitted = repo.sha(root, "HEAD"), True
    try:
        there = repo.fetch(root, on)
        if there != head and not repo.lacks(root, "HEAD", f"origin/{on}"):
            repo.push(root, on)
            there = head
    except repo.Failed:
        there = ""
    kept = ("Your work in hand could not be committed, and stays in this "
            "checkout as it is. What was committed before is " if uncommitted
            else "Your work in hand is ") + (
        f"on the slice's branch on GitHub, as {head[:7]}" if there == head
        else f"committed in this checkout, as {head[:7]}, and could not be "
        "pushed") + "."
    spent = finish.counted(scratch(), asked, "", False)
    ended(asked, "blocked", head)
    about = {"slice": asked, "branch": on, "what": what, "commit": head,
             "pushed": there == head, "step": spent}
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    if not issue:
        rule = "no run is open, so there is no log to write it to"
        fix = f"{kept} {SAY}"
        return 2, [f"{step}: {rule}.", f"  Fix: {fix}."], dict(
            about, logged=False, stopped=rule, fix=fix)
    pull = next(iter(pulls.of(name, on, "open")), None)
    entry = {"event": "blocked", "slice": asked,
             **({"pr": pull["number"]} if pull else {}), "what": what,
             "commit": head, **({"step": THE[spent]} if spent else {})}
    # Run again, it writes nothing more: the figures grow as it is run.
    logs = entry != {name: value for name, value in runs.bare(last_word(
        seen.entries(issue["number"]), asked)).items() if name != "figures"}
    entry.update({"figures": figures} if figures else {})
    if logs:
        runs.write(name, issue["number"], entry)
    return 0, [
        "blocked: the run " + ("is told" if logs else "was told before")
        + f", in its issue {issue['number']}: {what}", f"  {kept}",
        f"  {END}."], dict(about, logged=logs,
                           **({"pr": pull["number"]} if pull else {}))
