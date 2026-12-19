"""`nisse check`, `index`, `status` and `manifest`: what the
project's docs and the kit say, with no run needed.
"""

import os

import decide
import docs_check
import github
import kit
import plan
import run as runs
from place import HOME, INDEX, own, write
from say import BROKEN, told
from session import keep, known
from shell import own_check


# nisse check

BY_INDEX = "Run `tools/nisse/nisse index`"
LATER = ("Leave it. On a slice's branch `tools/nisse/nisse finish` writes "
         "it, with the slice's states, before it commits")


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
    """The project's quick check."""
    result, _, lines = own_check(
        root, "quick check", "quick_check", "make it pass. It is the "
        "`quick_check` of docs/NISSE.md, and CI runs it")
    return result, lines


def check(root):
    """The docs check, the kit's checksums, then the quick check."""
    found = docs_check.check(root, index=plan.index)
    if own(root)[1]:
        # On a slice's branch the index is `finish`'s to write.
        found = [one._replace(fix=LATER, warning=True) if one.file == INDEX
                 and one.fix.startswith(BY_INDEX) else one for one in found]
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


def the_run(root, now):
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
    landed = last_landing(entries)
    stopped = any(one["event"] == "stop" for one in entries)
    name, flight = in_flight(now, entries)
    data["run"] = {
        "issue": it.number, "url": it.url, "keeper": it.keeper,
        "settings": it.settings, "stop": stopped, "others": others,
        "landed": landed, "flight": flight or None}
    line = run_line(it, stopped, name, flight)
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


def last_landing(entries):
    """The run's last landing, as its log tells it, or nothing. A
    landing may be told in two entries: `nisse land` writes the first,
    and the keeper adds the cost. It is when the first was."""
    told_ = [one for one in entries if one["event"] == "landed"]
    return {name: value for one in told_[::-1]
            if one.get("slice") == told_[-1].get("slice")
            for name, value in one.items()
            if name not in ("event", "by")} or None


def in_flight(now, entries):
    """The slice in flight in the run, and its helper's session and
    title, as the log names them, or nothing."""
    name, _, since = decide.flight(now, entries)
    helper = next((one for one in reversed(since)
                   if one["event"] in ("started", "recovered")), {})
    return name, name and {"slice": name,
                           "session": plan.word(helper.get("session")),
                           "title": plan.word(helper.get("title"))}


def run_line(it, stopped, name, flight):
    """What the line of an open run says: its issue, its keeper and its
    count of modules, whether it was told to stop, and what is in
    flight."""
    if it.settings:
        count = it.settings["modules"]
        line = (f"issue {it.number}, kept by {it.keeper}, for {count} "
                f"module{'s' * (count != 1)}.")
    else:
        line = (f"issue {it.number}, whose settings cannot be read: its "
                "body is not what `nisse run open` wrote.")
    line += " It has been told to stop." * stopped
    if flight:
        line += plan.clean(f" In flight: {name}" + (
            f", with {flight['title']} ({flight['session']})"
            if flight["session"] else "") + ".")
    return line


def status(root):
    """One screen: the run, what is now and next, what is parked, and
    the last landing."""
    now = plan.read(root)
    code, run_line, end, seen = the_run(root, now)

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
