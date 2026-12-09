"""The `nisse` command: what in a run needs no judgment.

    nisse <subcommand> [arguments] [--json]

Each subcommand can be run twice safely and prints at most about 40
lines. A failure names the file or the step, the rule and the fix.
It exits 0 when done, 1 when a check failed, 2 to stop and report, and
3 when the environment is broken. tools/nisse/SCHEMA.md gives the
arguments and the `--json` forms.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import decide
import docs_check
import github
import kit
import plan
import pulls
import repo
import run as runs

HOME = Path(__file__).resolve().parents[2]      # The folder the kit is in.
INDEX = "docs/INDEX.md"
LONG, WIDE = 44, 600        # The most lines printed, and the widest.


def project(start=None):
    """The project's folder: the nearest one, upward, that git keeps."""
    here = Path(start or os.getcwd()).resolve()
    return next((folder for folder in [here, *here.parents]
                 if (folder / ".git").exists()), here)


def scratch():
    """A folder outside the checkout, for this session alone (F19, F20)."""
    session = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID")
               or os.environ.get("CLAUDE_CODE_SESSION_ID") or "local")
    folder = Path(tempfile.gettempdir(),
                  "nisse-" + re.sub(r"[^\w-]", "", session))
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def keep(name, text):
    """Write the whole of something too long to print, and give its path."""
    try:
        path = scratch() / name
        path.write_text(text, encoding="utf-8", errors="replace")
        return str(path)
    except OSError:
        return ""


def told(file, rule, fix):
    return [f"{plan.clean(file)}: {rule}.", f"  Fix: {fix}."]


def stop(step, problems, code=2):
    """A subcommand that cannot go on. Each problem is its rule and its
    fix; a fix that follows itself is said once."""
    lines = []
    for at, (rule, fix) in enumerate(problems):
        lines.append(f"{step}: {rule}.")
        if at + 1 == len(problems) or fix != problems[at + 1][1]:
            lines.append(f"  Fix: {fix}.")
    return code, lines, {
        "stopped": "; ".join(rule for rule, _ in problems),
        "fix": "; ".join(dict.fromkeys(fix for _, fix in problems))}


def options(args, *names):
    """The `--name value` options among the arguments, and the rest."""
    found, rest, at = {}, [], 0
    while at < len(args):
        if args[at][:2] == "--" and args[at][2:] in names \
                and at + 1 < len(args):
            found[args[at][2:]] = plan.clean(args[at + 1]).strip()
            at += 2
        else:
            rest.append(args[at])
            at += 1
    return found, rest


def write(root, file, data, fix):
    """Write a file only when it differs. Whether it was written, and
    the lines to print when it cannot be."""
    path = root / file
    try:
        written = not path.is_file() or path.read_bytes() != data
        if written:
            path.write_bytes(data)
    except OSError as error:
        return False, told(file, "it cannot be written "
                           f"({error.strerror or error})", fix)
    return written, []


# nisse check

def check_kit(root):
    """The kit that is running, held to its checksums."""
    at = "" if HOME == root else os.path.relpath(HOME, root) + "/"
    if HOME == root:
        fix = ("Put the kit back as it is on origin/main: `git checkout "
               "origin/main -- tools/nisse .claude`. The kit changes only "
               "with the owner present, through start or adapt")
    else:
        fix = (f"Run `{at}tools/nisse/nisse manifest` and commit "
               f"{at}{kit.MANIFEST}, once the change is one you meant")
    return [{"file": plan.clean(at + file), "rule": rule, "fix": fix}
            for file, rule in kit.verify(HOME)]


def check_quick(root):
    """The project's quick check. Only a failure's lines are passed on.

    What it prints goes to a file outside the checkout, never through a
    pipe: a pipe would wait on anything the check left running. Python
    is told to write at once, so that the last lines are the verdict,
    and to leave no bytecode behind.
    """
    setting = plan.front(root / "docs" / "NISSE.md")[0].get("quick_check")
    command = plan.word(setting)
    result = {"command": command, "exit": None, "seconds": 0, "output": ""}
    if setting and not command:
        result["exit"] = 1
        return result, told(
            "docs/NISSE.md", "its `quick_check` is not one command",
            "Write the command on the line, as `quick_check: make test`")
    if not command:
        return result, ["quick check: none. docs/NISSE.md names no "
                        "`quick_check`"]
    start = time.monotonic()
    try:
        kept = open(scratch() / "quick-check.txt", "w+b")
    except OSError:
        kept = tempfile.TemporaryFile()
    with kept:
        run = subprocess.run(
            command, shell=True, cwd=root, stdin=subprocess.DEVNULL,
            stdout=kept, stderr=subprocess.STDOUT,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                     PYTHONUNBUFFERED="1"))
        kept.seek(max(0, kept.seek(0, os.SEEK_END) - 8000))
        output = kept.read().decode("utf-8", "replace")
    result.update(exit=run.returncode,
                  seconds=round(time.monotonic() - start, 1))
    whole = kept.name if isinstance(kept.name, str) else ""
    if not run.returncode:
        if whole:
            os.unlink(whole)
        return result, [f"quick check: ok, in {result['seconds']} s"]
    result["output"] = whole
    last = [re.sub(r"[^\x20-\x7e\xa0-\uffff]", "?", line)[:160]
            for line in output.splitlines() if line.strip()][-10:]
    return result, [
        f"quick check: `{command}` failed (exit {run.returncode}). "
        "Its last lines:", *(f"  {line}" for line in last),
        "  Fix: make it pass. It is the `quick_check` of docs/NISSE.md, "
        "and CI runs it" + (f". All it printed: {whole}" * bool(whole)) + "."]


def check(root):
    """The docs check, the kit's checksums, then the quick check."""
    found = docs_check.check(root, index=plan.index)
    lines, code = docs_check.report(found, most=20)
    broken = check_kit(root)
    cut = len(broken) > 5 or any(line.startswith("... and ")
                                 for line in lines[-2:-1])
    lines += [f"{one['file']}: {one['rule']}." for one in broken[:5]]
    if len(broken) > 5:
        lines.append(f"... and {len(broken) - 5} more kit files.")
    if broken:      # One fix puts every kit file right.
        lines.append(f"  Fix: {broken[0]['fix']}.")
    lines.append(f"kit: {len(broken)} to fix" if broken else
                 f"kit: ok, version {kit.version(HOME)}")
    if cut:
        kept = keep("check.txt", "\n".join(
            docs_check.report(found, most=10 ** 6)[0]
            + [f"{one['file']}: {one['rule']}." for one in broken]) + "\n")
        lines += [f"Every finding: {kept}"] * bool(kept)
    quick, said = check_quick(root)
    failed = code or broken or quick["exit"]
    return 1 if failed else 0, lines + said, {
        "ok": not failed,
        "docs": [one._asdict() for one in found],
        "kit": broken, "quick_check": quick}


# nisse index

def index(root):
    """Write docs/INDEX.md from the module docs and the shelf."""
    if not (root / "docs").is_dir():
        return 1, told("docs", "the project's docs folder is not there",
                       "Run it in the project's folder. A project gets its "
                       "docs from start or adapt"), {
            "file": INDEX, "written": False}
    written, failed = write(
        root, INDEX, plan.index(root).encode("utf-8"),
        "Make the file one that can be written, and run it again")
    return 2 if failed else 0, failed or [f"{INDEX}: " + (
        "written" if written else "already what the module docs say")], {
        "file": INDEX, "written": written}


# nisse status

def known(repo):
    """The number of the run issue this session opened or closed, where
    it did. A listing may not have caught up with it yet."""
    try:
        kept = json.loads((scratch() / "run.json").read_text(
            encoding="utf-8"))
        return kept["issue"] if kept["repo"] == repo \
            and type(kept["issue"]) is int else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def the_run(root):
    """The run, for `nisse status`: what its line says, the lines that
    end the screen, and both as data. GitHub is read, never written."""
    data = {"run": None, "last_run": None, "reminder": None, "github": ""}
    repo = github.repository(root)
    if not repo:
        return 0, ("none. No GitHub repository is this folder's origin, so "
                   "no run can be open here."), [], data
    try:
        seen = runs.Issues(repo, known(repo))
        issue, others = seen.open()
        if issue:
            it, last = runs.Run(issue), None
            entries = seen.entries(it.number)
        else:
            last = next(iter(seen.closed()), None)
        remind = runs.reminder(repo)
    except github.Failed as error:
        data["github"] = str(error)
        return 3, (f"it cannot be read. {error}.\n  Fix: Run it again in a "
                   f"minute. {BROKEN}."), [], data
    data["reminder"], end = remind, [remind["say"]] if remind else []
    if not issue:
        last = last and runs.Run(last)
        data["last_run"] = last and {
            "issue": last.number, "closed": last.closed,
            "settings": last.settings}
        return 0, "none is open. " + (
            f"The last was issue {last.number}, closed on "
            f"{last.closed[:10]}." if last else "None has been."), end, data
    landed = next((
        {name: value for name, value in one.items()
         if name not in ("event", "by")}
        for one in reversed(entries) if one["event"] == "landed"), None)
    stopped = any(one["event"] == "stop" for one in entries)
    data["run"] = {
        "issue": it.number, "url": it.url, "keeper": it.keeper,
        "settings": it.settings, "stop": stopped, "others": others,
        "landed": landed}
    if it.settings:
        count = it.settings["modules"]
        line = (f"issue {it.number}, kept by {it.keeper}, for {count} "
                f"module{'s' * (count != 1)}.")
    else:
        line = (f"issue {it.number}, whose settings cannot be read: its "
                "body is not what `nisse run open` wrote.")
    line += " It has been told to stop." * stopped
    end.insert(0, "Last landing: " + (plan.clean(
        f"{landed.get('slice')}"
        + (f", pull request {landed['pr']}" if "pr" in landed else "")
        + f", on {landed['at'][:10]}.")
        if landed else "none yet in this run."))
    if others:
        end.insert(0, "More than one run issue is open: "
                   + ", ".join(map(str, others)) + " too. The oldest is the "
                   "run. Close the others by hand.")
    return 0, line, end, data


def status(root):
    """One screen: the run, what is now and next, what is parked, and
    the last landing."""
    now = plan.read(root)
    code, run_line, end, seen = the_run(root)

    def said(one):
        return plan.line(one).replace("`", "") if one else "nothing"

    def names(some):
        return plan.clean(", ".join(some))

    def form(one):
        return one and {"module": one.module, "slice": one.id,
                        "kind": one.kind, "title": one.title,
                        "size": one.size, "phase": one.phase}

    built = sum(module.state == "built" for module in now.modules)
    held = now.held()
    unread = [module.name for module in now.modules if module.unread]
    waiting = {name: why for name, why in now.waiting.items()
               if name not in [parked for parked, _, _ in held]}
    lines = [f"{plan.clean(now.name)}: " + (
        "every slice has landed" if now.phase is None and now.modules
        else f"phase {now.phase}" if now.modules else "no module doc yet")
        + f". {built} of {len(now.modules)} modules built.",
        f"Run:  {run_line}",
        f"Now:  {said(now.now)}", f"Next: {said(now.next)}"]
    for name, what, holds in held[:8]:
        lines.append(plan.clean(f"Parked: {name}: {'; '.join(what)}")
                     + (f" (holds back {names(holds)})" if holds else ""))
    if len(held) > 8:
        lines.append(f"... and {len(held) - 8} more parked.")
    if not held:
        lines.append("Parked: nothing")
    if unread:
        lines.append(f"Cannot be read: {names(unread[:8])}"
                     + (" and more" * (len(unread) > 8)) + ". `tools/nisse/"
                     "nisse check` says how to put a doc right.")
    if not now.now and waiting:
        lines.append("Nothing is ready:")
        lines += [plan.clean(f"  {name}: {why}").replace("`", "")
                  for name, why in list(waiting.items())[:8]]
        if len(waiting) > 8:
            lines.append(f"  ... and {len(waiting) - 8} more. "
                         "`nisse status --json` lists them all.")
    return code, lines + end, {
        **seen, "project": now.name, "phase": now.phase,
        "modules": len(now.modules), "built": built,
        "now": form(now.now), "next": form(now.next),
        "parked": [{"module": name, "why": what, "holds": holds}
                   for name, what, holds in held],
        "waiting": [{"module": name, "why": why.replace("`", "")}
                    for name, why in now.waiting.items()],
        "unread": unread}


# nisse manifest

def manifest(root):
    """Write the kit's list of checksums, in the kit's own folder."""
    fix = "Make the kit's files ones that can be read and written"
    try:
        text = kit.manifest(HOME, own=HOME != root).encode("utf-8")
    except OSError as error:
        text, failed = b"", told(error.filename or kit.MANIFEST, "it cannot "
                                 f"be read ({error.strerror or error})", fix)
    else:
        written, failed = write(HOME, kit.MANIFEST, text, fix)
    count = len(text.splitlines())
    return 2 if failed else 0, failed or [f"{kit.MANIFEST}: " + (
        "written" if written else "already right") + f", {count} files"], {
        "file": kit.MANIFEST, "written": not failed and written,
        "files": count}


# nisse run open, nisse run close, nisse log

NO_ORIGIN = [("no GitHub repository is this folder's origin",
              "Run it in the project's folder. The nisse works on a "
              "project that GitHub holds, and on no other")]
BROKEN = ("If GitHub still says the same, the environment is broken. Do "
          "not work around it: report these words")


def run_open(root, args):
    """Open the run issue, or find this keeper's run open already."""
    step = "nisse run open"
    given, pairs = options(args, "me")
    me, repo = given.get("me"), github.repository(root)
    if not me:
        return stop(step, [(
            "it was not told which session is the keeper",
            "Run it as `tools/nisse/nisse run open --me <your session id> "
            "[setting=value ...]`")])
    if not repo:
        return stop(step, NO_ORIGIN, 3)
    # Asked first: with its Issues switched off, a repository has no
    # listing of them to read.
    now, about = plan.read(root), github.call(repo)
    cannot = ("its Issues are switched off" if about.get("has_issues")
              is False else "this session may not write to it" if (
                  about.get("permissions") or {}).get("push") is False
              else "")
    if cannot:
        return stop(step, [(
            f"the run issue cannot be opened in {repo}: {cannot}",
            "Only the owner can change that, on github.com, in the "
            "repository's Settings. A run's log is an issue there")], 3)
    seen = runs.Issues(repo, known(repo))
    issue, opened = seen.open()[0], False
    if issue and runs.Run(issue).keeper != me:
        return stop(step, [(
            f"a run is open already, in issue {issue['number']}, and its "
            f"keeper is {runs.Run(issue).keeper or 'not named'}",
            "One run at a time. Its own keeper closes it with `tools/nisse/"
            "nisse run close`, or the owner closes the issue by hand")])
    if not issue:
        # As last time: as the newest closed run that can be read had it.
        last = next((runs.Run(one).settings for one in seen.closed()
                     if runs.Run(one).settings), None)
        settings, problems = runs.settle(pairs, last, list(now.named),
                                         now.defects)
        if problems:
            return stop(step, problems)
        issue, opened = runs.open_issue(repo, now.name, me, settings), True
        keep("run.json", json.dumps({"repo": repo,
                                     "issue": issue.get("number")}))
    it = runs.Run(issue)
    if not any(one["event"] == "opened" for one in seen.entries(it.number)):
        runs.write(repo, it.number, {"event": "opened", "keeper": me})
    remind = runs.reminder(repo, about)
    lines = [f"run: {'opened' if opened else 'open already'}, as issue "
             f"{it.number}, kept by {me}. {it.url}"]
    if it.settings:
        lines.append(f"  Its settings: {runs.describe(it.settings)}.")
    if pairs and not opened:
        lines.append("  It keeps the settings it was opened with. A run's "
                     "settings do not change.")
    return 0, lines + ([remind["say"]] if remind else []), {
        "issue": it.number, "url": it.url, "opened": opened,
        "keeper": me, "settings": it.settings, "reminder": remind}


def run_close(root, args):
    """Write why the run closes into its log, and close its issue."""
    step = "nisse run close"
    given, words = options(args, "me")
    me, repo = given.get("me"), github.repository(root)
    reason = plan.clean(" ".join(words)).strip().rstrip(".")
    if not me or not reason:
        return stop(step, [(
            "it was not told " + ("why the run closes" if me else
                                  "which session is closing the run"),
            "Run it as `tools/nisse/nisse run close --me <your session id> "
            "\"<the reason `nisse next` gave>\"`")])
    if not repo:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(repo, known(repo))
    issue = seen.open()[0] or next(iter(seen.closed()), None)
    if not issue:
        return stop(step, [("no run has been opened here, so there is none "
                            "to close", "Nothing needs doing. `tools/nisse/"
                            "nisse run open` opens a run")])
    it = runs.Run(issue)
    if it.keeper != me:
        return stop(step, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}",
            "Only a run's keeper closes it with this command. The owner "
            "can close the issue by hand")])
    done = [one for one in seen.entries(it.number)
            if one["event"] == "closed"]
    if not done:
        runs.write(repo, it.number, {"event": "closed", "reason": reason})
    if it.number != seen.known:     # Until the listings name it as closed.
        keep("run.json", json.dumps({"repo": repo, "issue": it.number}))
    if it.open:
        github.call(repo, "PATCH", f"/issues/{it.number}",
                    {"state": "closed"})
    said = plan.clean(done[0].get("reason", "")) if done else reason
    changed = it.open or not done
    return 0, [f"run: closed{'' if changed else ' already'}, issue "
               f"{it.number}: {said}."], {
        "issue": it.number, "url": it.url, "closed": changed,
        "reason": said}


def log(root, args):
    """Append one entry to the open run's issue."""
    entry, problems = runs.entry(args[0] if args else "", args[1:],
                                 plan.read(root))
    repo = github.repository(root)
    if problems:
        return stop("nisse log", problems)
    if not repo:
        return stop("nisse log", NO_ORIGIN, 3)
    seen = runs.Issues(repo, known(repo))
    issue = seen.open()[0]
    if not issue:
        return stop("nisse log", [(
            "no run is open, so there is no log to write to",
            "An entry belongs to an open run. `tools/nisse/nisse status` "
            "says whether one is open")])
    before = [runs.bare(one) for one in seen.entries(issue["number"])]
    # Run twice, it writes once. A run is told to stop once.
    written = entry not in before[-1:] and not (
        entry["event"] == "stop"
        and any(one["event"] == "stop" for one in before))
    if written:
        runs.write(repo, issue["number"], entry)
    return 0, [f"log: {'written to' if written else 'already in'} issue "
               f"{issue['number']}: {runs.say(entry)}"], {
        "issue": issue["number"], "written": written, "entry": entry}


# nisse next, nisse open, nisse begin

NEXT = ("Run it as `tools/nisse/nisse next --me <your session id> --helper "
        "<" + "|".join(decide.HELPERS) + "> --usage <ok|limit:<when it "
        "lifts>>`. The time is as the session's figures give it: ISO 8601, "
        "or seconds since 1970")
SWITCHED_OFF = "the run was switched off"
# What `nisse open` writes: the branch's first commit, and the pull
# request's title and body.
FIRST = ("{title}\n\nThe first commit of this slice's branch. It changes "
         "nothing, so that the slice's pull request is open before the "
         "work starts.")
PULL = ("The slice `{module}` {id} of {project}: {what} ({kind}). Its "
        "helper pushes the work to this branch, and the run's keeper lands "
        "it once its checks are green. The run's log is #{run}.")
ROOM = 30       # The most lines of a module's acceptance a brief prints.
DONE = {"landed": "has landed already", "deferred": "was deferred"}


def not_todo(one):
    """Why a slice that is not `todo` is none to open or to begin."""
    return DONE.get(one.state, f"has the state `{plan.clean(one.state)}`, "
                    "and only a slice that is `todo` is built")


def on_main(root):
    """The plan as GitHub's main has it now, read with no checkout."""
    repo.fetch(root)
    return plan.read(repo.At(root, f"origin/{repo.MAIN}"))


def the_slice(step, args, whose):
    """The slice a subcommand was given, as `commands-1`, or the lines
    that stop it."""
    asked = plan.clean(args[0]).strip() if len(args) == 1 else ""
    return asked, [] if asked else [(
        "it was not told which slice, or was told more than that",
        f"Run it as `tools/nisse/nisse {step.split()[1]} <slice>`, with the "
        f"slice {whose} names, as `commands-1`")]


def next_(root, args):
    """The keeper's one next action. It changes nothing on GitHub."""
    step = "nisse next"
    given, rest = options(args, "me", "helper", "usage")
    me, helper, usage = (given.get(name, "") for name in
                         ("me", "helper", "usage"))
    reset = decide.moment(usage[6:]) if usage.startswith("limit:") else None
    wrong = (f"`{plan.clean(rest[0])}` is no argument of its" if rest else
             "it was not told which session is the keeper" if not me else
             "it was not told what the helper's session is doing: "
             f"`--helper` is `{helper}`" if helper not in decide.HELPERS
             else "it was not told whether usage is at a limit: `--usage` "
             f"is `{usage}`" if usage != "ok" and not reset else "")
    if wrong:
        return stop(step, [(wrong, NEXT)])
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    last = None if issue else next(iter(seen.closed()), None)
    it = runs.Run(issue or last) if issue or last else None
    if not it or it.keeper != me:
        return stop(step, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}"
            if issue else "no run is open that this session keeps",
            "Only the keeper a run's issue names acts on the run. Do "
            "nothing more for it. A run is opened with `tools/nisse/nisse "
            "run open`, on the owner's word")])
    entries = seen.entries(it.number)
    done = [one for one in entries if one["event"] == "closed"]
    written = plan.clean(done[0].get("reason", "")) if done else ""
    if not issue:       # Closed by hand, or by this keeper before now.
        action = {"action": "close", "closed": bool(written),
                  "reason": written or f"{SWITCHED_OFF}: its issue was "
                  "closed by hand"}
    elif done:          # Its log says it closed: its issue is yet to be.
        action = {"action": "close", "reason": written or SWITCHED_OFF}
    elif any(one["event"] == "stop" for one in entries):
        action = {"action": "close", "reason": SWITCHED_OFF}
    elif not it.settings:
        return stop(step, [(
            f"the settings of the run in issue {it.number} cannot be read: "
            "its body is not what `nisse run open` wrote",
            "The owner closes that issue by hand, and a new run is opened "
            "with `tools/nisse/nisse run open`")])
    else:
        action = decide.decide(
            on_main(root), it.settings, entries, helper, reset,
            datetime.now(timezone.utc), pulls.Seen(name))
    return 0, [json.dumps(action)], action


def open_(root, args):
    """Make a slice's branch and open its pull request, before its
    helper starts. Nothing in this checkout is touched."""
    step = "nisse open"
    asked, problems = the_slice(step, args, "`nisse next`")
    name = github.repository(root)
    if problems:
        return stop(step, problems)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    issue = runs.Issues(name, known(name)).open()[0]
    if not issue:
        return stop(step, [(
            "no run is open, and a slice's pull request is opened for a run",
            "A run's keeper runs it, once `tools/nisse/nisse next` has "
            "said `start`. `tools/nisse/nisse status` says what is open")])
    now = on_main(root)
    one = now.slice(asked)
    if not one or one.state != "todo":
        return stop(step, [(
            f"{asked} {not_todo(one)}" if one else
            f"`{asked}` is no slice of this project",
            "Open the slice that `tools/nisse/nisse next` names with "
            "`start`, by its module and its id, as `commands-1`")])
    branch = repo.BRANCHES + asked
    title = plan.clean(f"{one.module} {one.id}: {one.title}")
    head = repo.remote(root, branch)
    made = not head
    if made:
        head = repo.start(root, branch, FIRST.format(title=title))
    pull = None if made else next(iter(pulls.of(name, branch, "open")), None)
    opened = not pull
    if opened:
        body = PULL.format(
            module=one.module, id=one.id, project=plan.clean(now.name),
            what=plan.clean(one.title), kind=one.kind, run=issue["number"])
        try:
            pull = pulls.create(name, branch, title, body + runs.SIGNED)
        except github.Refused as error:     # Opened in the meantime.
            pull = next(iter(pulls.of(name, branch, "open")), None)
            if error.status != 422 or not pull:
                raise
            opened = False
    return 0, [
        f"open: pull request {pull['number']} is "
        f"{'open' if opened or made else 'open already'} for {asked}, on "
        f"the branch {branch}. {pull['url']}"], {
        "slice": asked, "branch": branch, "pr": pull["number"],
        "url": pull["url"], "commit": pull["head"] or head,
        "opened": opened or made}


def begin(root, args):
    """Put a helper on its slice's branch, and print its brief: copied
    from the module doc, never composed."""
    step = "nisse begin"
    asked, problems = the_slice(step, args, "your first message")
    if not problems and not plan.read(root).slice(asked):
        problems = [(f"`{asked}` is no slice of this project",
                     "Give the slice your first message names, by its "
                     "module and its id, as `commands-1`")]
    if problems:
        return stop(step, problems)
    branch = repo.BRANCHES + asked
    try:
        head, built = repo.checkout(root, branch)
    except repo.Missing as error:
        return stop(step, [(
            str(error), "The run's keeper opens a slice's branch before its "
            "helper starts. Do not make the branch yourself: say that it "
            "is missing, and end your turn")])
    now = plan.read(root)
    one = now.slice(asked)
    if not one or one.state != "todo":
        return stop(step, [(
            f"{asked} {not_todo(one)}" if one else
            f"the docs on the branch {branch} have no slice {asked}",
            "There is nothing here for you to build. Say so, and end your "
            "turn")])
    module = now.named[one.module]
    must = [file for file in ("CLAUDE.md", module.file, "docs/RULES.md")
            if docs_check.present(root / file, Path.is_file)]
    sources = module.sources if one.kind == "design" else []
    accept = dict(docs_check.sections(module.body)).get("Acceptance", "")
    accept = accept.split("\n") if accept else []
    lines = [
        f"begin: on the branch {branch}" + (
            "." if built is None else ", with nothing built on it yet."
            if not built else
            f", with {built} commit{'s' * (built > 1)} of work on it "
            "already."),
        f"Slice: {plan.line(one)}",
        f"Done-check: {plan.clean(module.done_check) or 'none is named'}",
        "Must-read:", *(f"  {file}" for file in must)]
    if sources:
        lines += ["Sources, on the shelf:",
                  *(f"  {plan.clean(source)}" for source in sources)]
    if len(accept) > ROOM:
        lines.append(f"Acceptance: {len(accept)} lines, too many to print "
                     f"here. They are in {module.file}, under Acceptance.")
    elif accept:
        lines += [f"Acceptance, as {module.file} has it:",
                  *(f"  {line}".rstrip() for line in accept)]
    return 0, lines, {
        "slice": asked, "module": one.module, "kind": one.kind,
        "title": one.title, "size": one.size, "branch": branch,
        "commit": head, "commits": built, "done_check": module.done_check,
        "must_read": must, "sources": sources, "acceptance": accept}


COMMANDS = {
    "check": (check, "the docs check, the kit's checksums and the quick "
              "check. Writes nothing"),
    "index": (index, "writes docs/INDEX.md from the module docs and the "
              "shelf"),
    "status": (status, "the run, what is now and next, and what is parked"),
    "manifest": (manifest, "writes the kit's checksums. For the kit's own "
                 "build, never for a helper"),
    "run open": (run_open, "opens the run issue, for the keeper. Takes "
                 "`--me <session>` and the run's settings, each as "
                 "`name=value`"),
    "run close": (run_close, "closes the run, for its keeper. Takes `--me "
                  "<session>` and the reason, in quotes"),
    "log": (log, "appends one entry to the run issue. Takes the event and "
            "its fields, each as `name=value`"),
    "next": (next_, "decides the keeper's next action and prints it as "
             "JSON. Takes `--me <session>`, `--helper <state>` and `--usage "
             "<state>`"),
    "open": (open_, "makes a slice's branch and opens its pull request, "
             "for the keeper. Takes the slice, as `commands-1`"),
    "begin": (begin, "puts a helper on its slice's branch and prints its "
              "brief. Takes the slice, as `commands-1`"),
}
# These take arguments.
TAKES = ("run open", "run close", "log", "next", "open", "begin")


def run(args):
    """The exit code, the lines to print, and the same as data."""
    usage = ["nisse <subcommand> [arguments] [--json]"] + [
        f"  {name}: {what[1]}" for name, what in COMMANDS.items()]
    if not args or args[0] in ("help", "-h", "--help"):
        return 0 if args else 2, usage, {"subcommands": list(COMMANDS)}
    name = " ".join(args[:2]) if args[0] == "run" else args[0]
    rest = args[len(name.split()):]
    if name not in COMMANDS or (rest and name not in TAKES):
        stopped = (f"`nisse {plan.clean(' '.join(args))}` is not in this "
                   f"kit, version {kit.version(HOME) or 'unknown'}")
        fix = ("Run one of these. Only a subcommand that says so takes "
               "an argument besides `--json`")
        return 2, [f"nisse: {stopped}.", f"  Fix: {fix}.", *usage], {
            "stopped": stopped, "fix": fix}
    try:
        if name in TAKES:
            return COMMANDS[name][0](project(), rest)
        return COMMANDS[name][0](project())
    except github.Failed as error:
        return stop(f"nisse {name}", [(
            str(error), "Run it again in a minute: what it did before it "
            f"stopped is not done twice. {BROKEN}")], 3)
    except repo.Failed as error:
        return stop(f"nisse {name}", [(
            str(error), "Put right what git names, and run it again: what "
            "it did before it stopped is not done twice. If git still says "
            "the same, the environment is broken. Do not work around it: "
            "report these words")], 3)
    except Exception:       # A fault of the kit's own must still teach.
        kept = keep(f"{name.replace(' ', '-')}-fault.txt",
                    traceback.format_exc())
        stopped = ("stopped on a fault in the kit, not in your work: "
                   + plan.clean(traceback.format_exc(limit=0).strip()))
        fix = ("Do not work around it. Report it to the owner with the file "
               "that says where it stopped: "
               + (kept or "it could not be kept"))
        return 2, [f"nisse {name}: {stopped}.", f"  Fix: {fix}."], {
            "stopped": stopped, "fix": fix}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    asked = [arg for arg in args if arg != "--json"]
    # The keeper's next action is read by a script's rules: always JSON.
    as_json = len(asked) < len(args) or asked[:1] == ["next"]
    code, lines, data = run(asked)
    # However much there is to say, a screen is all that is printed.
    lines = [line if len(line) <= WIDE else line[:WIDE] + " ..."
             for line in "\n".join(lines).split("\n")]
    if len(lines) > LONG:
        lines[LONG - 1:] = [f"... and {len(lines) - LONG + 1} more lines. "
                            "`--json` gives everything."]
    try:
        if hasattr(sys.stdout, "reconfigure"):  # An odd file name prints.
            sys.stdout.reconfigure(errors="replace")
        print(json.dumps(data) if as_json else "\n".join(lines))
        sys.stdout.flush()
    except OSError:         # Nobody is reading: that is no fault.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return code
