"""`nisse finish`: a helper's last step.

The checks, the doc updates, the commit and the push to the slice's
pull request, then the entry that tells the run's keeper which commit
is the finished one. It stops at the first step that fails, and a step
that has failed three times defers the slice: that limit is kept here,
outside the helper.
"""

import json
import re
import time

import checks
import docs_check
import github
import plan
import pulls
import repo
import run as runs
import states
from base import (INDEX, NO_ORIGIN, known, not_todo, on_main, scratch, stop,
                  told, write)

STEP = "nisse finish"
LIMIT = 3       # A step that has failed this often defers the slice.
# The slices whose own module's done-check runs whatever they changed.
# A design or a garden slice lands docs: for those the diff decides.
PROVED = ("build", "fix", "pin", "release")
MARK = "\n## Finished\n"
END = ("There is nothing here for you to finish. Say so, and end your turn")
DEFER = ("Do not run it again, and do not work around the check. Commit "
         "what is here and push the branch as it is, with `git add --all && "
         "git commit -m \"work in hand\" && git push origin HEAD`. Then "
         "report these lines as the diagnosis, and end your turn")


class Tries:
    """How often each step has failed for a slice in this session, kept
    in a file outside the checkout (F19, F20)."""

    def __init__(self, name):
        self.file = scratch() / (
            "finish-" + re.sub(r"[^\w-]", "", name) + ".json")
        try:
            held = json.loads(self.file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            held = {}
        self.held = held if isinstance(held, dict) else {}

    def spent(self):
        """The step that has used its tries up, with what it said last."""
        return next(((step, about.get("said", []))
                     for step, about in self.held.items()
                     if isinstance(about, dict)
                     and about.get("count", 0) >= LIMIT), None)

    def failed(self, step, said):
        about = self.held.get(step)
        count = about.get("count", 0) if isinstance(about, dict) else 0
        self.held[step] = {"count": count + 1, "said": said}
        try:
            self.file.write_text(json.dumps(self.held), encoding="utf-8")
        except OSError:
            pass

    def clear(self):
        try:
            self.file.unlink()
        except OSError:
            pass


def deferred(step, said):
    """A step has failed for the third time: stop, with the diagnosis."""
    stopped = (f"stop: defer this slice. Its {step} has failed {LIMIT} "
               "times")
    return 2, [*said, f"{STEP}: {stopped}.", f"  Fix: {DEFER}."], {
        "stopped": stopped, "fix": DEFER, "step": step, "diagnosis": said}


def logged(entries, name, commit):
    """True when the newest `pr` entry of a slice names the commit."""
    last = next((plan.word(entry.get("commit")) for entry in reversed(entries)
                 if entry["event"] == "pr" and entry.get("slice") == name),
                "")
    return len(last) >= 7 and commit.startswith(last)


def update(root, here, one):
    """The doc updates of a slice that is done: its state and its
    module's, `review` where the slice says whose ground it changed,
    and the index. Gives the module's state, the modules marked to be
    looked over, and the lines of what could not be written."""
    module = here.named[one.module]
    state = states.after(module, one)
    text = was = (root / module.file).read_text(encoding="utf-8")
    text = states.field(states.slice_state(text, one.id, "landed"),
                        "state", state)
    if state == "approved" and module.state not in docs_check.APPROVED:
        text = states.field(text, "approved", time.strftime("%Y-%m-%d"))
    if one.kind == "design" and module.review:
        text = states.field(text, "review", "false")
    fix = "Make the file one that can be written, and run it again"
    _, problems = write(root, module.file, text.encode("utf-8"), fix)
    base = repo.fork(root)
    added = repo.added(root, base, module.file) if base \
        else was.split("\n")
    marked = states.affected(added, set(here.named) - {module.name})
    for name in marked:
        other = here.named[name]
        if not other.review and not problems:
            _, problems = write(root, other.file, states.field(
                (root / other.file).read_text(encoding="utf-8"), "review",
                "true", after="done_check").encode("utf-8"), fix)
    now = plan.read(root)
    said = now.slice(plan.slug(one))
    if not problems and (
            not said or said.state != "landed"
            or now.named[one.module].state != state
            or not all(now.named[name].review for name in marked)):
        problems = told(
            module.file, "its front matter could not be brought up to date: "
            f"the slice {one.id} is to be `landed` and the module `{state}`"
            + (", and `review: true` belongs on " + docs_check.listed(marked)
               if marked else ""), "Write those states yourself, and run it "
            f"again. {docs_check.SHAPE}")
    if not problems:
        _, problems = write(root, INDEX, plan.index(root).encode("utf-8"),
                            fix)
    return state, marked, problems


def body(old, commit, passed, name, last):
    """The pull request's text once its slice is finished: what it
    opened with, then the evidence."""
    opening = old.split(MARK)[0].replace(runs.SIGNED, "").rstrip()

    def code(text):
        return "`" + plan.clean(text).replace("`", "'") + "`"

    lines = [opening, MARK.rstrip("\n"), "",
             f"`nisse finish` pushed the commit {commit[:12]} once these "
             "had passed in the helper's checkout:", ""]
    lines += [f"- {what}: {code(command)}" if command else f"- {what}"
              for what, command in passed]
    if last:
        lines += ["", f"The last lines of the done-check of {code(name)}:",
                  "", "```", *(line.replace("```", "'''") for line in last),
                  "```"]
    return "\n".join(lines) + runs.SIGNED


def finish(root, args):
    """Check a slice's work, write its states, and push it to its pull
    request."""
    name = github.repository(root)
    if args:
        return stop(STEP, [(
            "it takes no argument", "Run it as `tools/nisse/nisse finish`, "
            "on the branch of your slice")])
    if not name:
        return stop(STEP, NO_ORIGIN, 3)
    branch = repo.on(root)
    asked = branch[len(repo.BRANCHES):] \
        if branch.startswith(repo.BRANCHES) else ""
    if not asked:
        return stop(STEP, [(
            "this checkout is on " + (f"the branch `{plan.clean(branch)}`"
                                      if branch else "no branch")
            + ", and a slice is finished on its own branch",
            "Run `tools/nisse/nisse begin <slice>` with the slice your "
            "first message names. It puts you on the slice's branch, with "
            "what you have built. Then run this again")])
    there = on_main(root).slice(asked)
    if there and there.state == "landed":
        return 0, [f"finish: {asked} has landed already. There is nothing "
                   "more to do: end your turn."], {
            "finished": True, "slice": asked, "landed": True}
    if not there or there.state != "todo":
        return stop(STEP, [(
            f"{asked} {not_todo(there)}" if there else
            f"the docs on main have no slice {asked}", END)])
    try:
        pushed = repo.fetch(root, branch)
    except repo.Missing as error:
        return stop(STEP, [(
            str(error), "The run's keeper opens a slice's branch before its "
            "helper starts. Do not make the branch yourself: say that it "
            "is missing, and end your turn")])
    behind = repo.count(root, f"HEAD..origin/{branch}")
    if behind:
        return stop(STEP, [(
            f"GitHub's branch {branch} has {behind} commit"
            f"{'s' * (behind > 1)} that this checkout lacks",
            f"Take them in with `git merge origin/{branch}`, put right "
            "what git names, and run this again")])
    pull = next(iter(pulls.of(name, branch, "open")), None)
    if not pull:
        return stop(STEP, [(
            f"the branch {branch} has no open pull request to push to",
            "The run's keeper opens it before a helper starts. Keep your "
            "work: commit it and push the branch as it is, with `git push "
            "origin HEAD`. Then say that the pull request is missing, and "
            "end your turn")])
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    entries = seen.entries(issue["number"]) if issue else []
    about = {"slice": asked, "pr": pull["number"], "url": pull["url"],
             "branch": branch}
    head = repo.sha(root, "HEAD")
    if not repo.dirty(root) and head == pushed and logged(entries, asked,
                                                          head):
        module = plan.read(root).named.get(there.module)
        return 0, [f"finish: done already. {asked} is pushed to pull "
                   f"request {pull['number']}, at {head[:7]}, and the run's "
                   "log names that commit. End your turn."], {
            "finished": True, **about, "commit": head, "again": True,
            "logged": True, "state": module.state if module else "",
            "review": [], "committed": False}
    tries = Tries(asked)
    spent = tries.spent()
    if spent:
        return deferred(*spent)
    lines, passed = [], []

    def failed(step, said):
        """A step failed: say so, and count it."""
        tries.failed(step, said)
        if tries.spent():
            return deferred(step, said)
        return 1, lines, {"finished": False, **about, "step": step}

    # 1 and 2. The quick check, then the full check: all that CI runs.
    for step, setting in (("quick check", "quick_check"),
                          ("full check", "full_check")):
        result, said, _ = checks.named(
            root, step, setting, scratch() / f"{step.replace(' ', '-')}.txt")
        lines += said
        if result["exit"]:
            return failed(step, said)
        passed += [(step, result["command"])] * bool(result["command"])
    # 3. The done-checks: the slice's own module first, then every other
    # whose files the diff touches, as CI runs them.
    here = plan.read(root)
    one = here.slice(asked)
    if not one or one.state not in ("todo", "landed"):
        return stop(STEP, [(
            f"the docs in this checkout no longer have {asked} as a slice "
            "to build", "Put the front matter of its module doc back as it "
            "is on origin/main, apart from what your slice is to change, "
            "and run this again")])
    module = here.named[one.module]
    paths = docs_check.changed_files(root)
    modules = checks.touched(here, checks.everything(root)
                             if paths is None else paths)
    modules = [module] * (one.kind in PROVED or module in modules) + [
        other for other in modules if other is not module]
    ran, trials, said, last = checks.done(root, modules, scratch())
    lines += said
    if any(each["exit"] for each in ran):
        return failed("done-check", said)
    passed += [(f"the done-check of `{plan.clean(each['module'])}`",
                each["command"]) for each in ran]
    passed += [(f"the done-check of `{plan.clean(each['module'])}` is "
                f"proved by the trial `{plan.clean(each['trial'])}`", "")
               for each in trials]
    # 4. The doc updates, and then the docs check on what they leave.
    state, marked, problems = update(root, here, one)
    said, bad, _ = checks.docs(root) if not problems else (problems, True, {})
    lines += said
    if bad:
        return failed("docs check", said)
    passed.append(("the docs check and the kit's checksums", ""))
    # 7. The commit and the push, the evidence, and the run's log.
    head, made = repo.commit(root, plan.clean(
        f"{one.module} {one.id}: {one.title}"))
    if head != pushed:
        repo.push(root, branch)
        repo.git(root, "update-ref", f"refs/remotes/origin/{branch}", head)
    text = body(pull["body"], head, passed, module.name,
                last.get(module.name, []))
    if text != pull["body"]:
        pulls.write(name, pull["number"], text)
    if issue and not logged(entries, asked, head):
        runs.write(name, issue["number"], {
            "event": "pr", "slice": asked, "pr": pull["number"],
            "commit": head})
    tries.clear()
    if marked:
        lines.append("Marked to be looked over (`review: true`), as your "
                     "`affects:` names: " + plan.clean(", ".join(marked))
                     + ".")
    lines.append(
        f"finish: {asked} is pushed to pull request {pull['number']}, at "
        f"{head[:7]}. Its module is now `{state}`. " + (
            "The run's log names the commit, and the keeper sees the checks "
            "by itself: end your turn." if issue else
            "No run is open, so no log names the commit: the work is kept "
            "on its branch for the next run. End your turn."))
    return 0, lines, {
        "finished": True, **about, "commit": head, "again": False,
        "logged": bool(issue), "state": state, "review": marked,
        "committed": made}
