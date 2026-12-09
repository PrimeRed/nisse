"""A project's own commands, run for it: its quick check, its full
check and its modules' done-checks.

Only a failure's lines are passed on, with one summary line: a screen
of "passed" would be paid for again on every later step.
"""

import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

import docs_check
import kit
import plan
from base import HOME, keep

LAST = 10           # The most lines a command printed that are passed on.
TRIAL = "trial:"    # A done-check that a trial's write-up proves.


def run(root, command, kept):
    """Run one command of the project's, in its folder. Gives its
    result and its last lines.

    What it prints goes to the file `kept`, outside the checkout,
    never through a pipe: a pipe would wait on anything the command
    left running. Python is told to write at once, so that the last
    lines are the verdict, and to leave no bytecode behind. The file
    stays only when the command failed.
    """
    result = {"command": command, "exit": None, "seconds": 0, "output": ""}
    start = time.monotonic()
    try:
        file = open(kept, "w+b")
    except OSError:
        file = tempfile.TemporaryFile()
    with file:
        done = subprocess.run(
            command, shell=True, cwd=root, stdin=subprocess.DEVNULL,
            stdout=file, stderr=subprocess.STDOUT,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                     PYTHONUNBUFFERED="1"))
        file.seek(max(0, file.seek(0, os.SEEK_END) - 8000))
        output = file.read().decode("utf-8", "replace")
    result.update(exit=done.returncode,
                  seconds=round(time.monotonic() - start, 1))
    whole = file.name if isinstance(file.name, str) else ""
    if done.returncode:
        result["output"] = whole
    elif whole:
        os.unlink(whole)
    last = [re.sub(r"[^\x20-\x7e\xa0-￿]", "?", line)[:160]
            for line in output.splitlines() if line.strip()][-LAST:]
    return result, last


def failed(what, result, last, fix):
    """The lines for a command that failed: its last lines, then the
    fix and where all it printed is kept."""
    whole = result["output"]
    return [f"{what}: `{result['command']}` failed (exit {result['exit']}). "
            "Its last lines:", *(f"  {line}" for line in last),
            f"  Fix: {fix}" + (f". All it printed: {whole}" * bool(whole))
            + "."]


def named(root, what, setting, kept):
    """Run the command docs/NISSE.md names under `setting`: the quick
    check or the full check. Gives its result, the lines to print and
    its last lines. A setting that is not there is nothing to run."""
    held = plan.front(Path(root) / plan.SETTINGS)[0].get(setting)
    command = plan.word(held)
    result = {"command": command, "exit": None, "seconds": 0, "output": ""}
    if held and not command:
        result["exit"] = 1
        return result, [
            f"{plan.SETTINGS}: its `{setting}` is not one command.",
            "  Fix: Write the command on the line, as "
            f"`{setting}: make test`."], []
    if not command:
        return result, [f"{what}: none. {plan.SETTINGS} names no "
                        f"`{setting}`"], []
    result, last = run(root, command, kept)
    if not result["exit"]:
        return result, [f"{what}: ok, in {result['seconds']} s"], last
    return result, failed(
        what, result, last, f"make it pass. It is the `{setting}` of "
        f"{plan.SETTINGS}, and CI runs it"), last


def everything(root):
    """Every file of the project. It stands in for a diff that cannot
    be read: a check that cannot see the diff counts every file as
    changed."""
    root, found = Path(root), []
    for path in sorted(root.rglob("*")):
        file = path.relative_to(root).as_posix()
        if docs_check.present(path, Path.is_file) \
                and not file.startswith(".git/"):
            found.append(file)
    return found


def touched(project, changed):
    """The modules whose files the changed paths touch, in the
    project's own order."""
    fields = {module.name: {"files": module.files}
              for module in project.modules}
    names = {docs_check.owner(fields, path) for path in changed}
    return [module for module in project.modules if module.name in names]


def done(root, modules, folder):
    """Run the done-check of each module, each command once. Gives what
    ran, as a result for each module, the modules a trial proves, the
    lines to print (a failure's own, then one summary line), and the
    last lines each module's done-check printed."""
    ran, trials, lines, seen, said = [], [], [], {}, {}
    for module in modules:
        command = module.done_check.strip()
        if command.startswith(TRIAL):
            trials.append({"module": module.name,
                           "trial": command[len(TRIAL):].strip()})
            continue
        if not command:
            ran.append({"module": module.name, "command": "", "exit": 1,
                        "seconds": 0, "output": ""})
            lines += [f"{plan.clean(module.file)}: it names no `done_check`, "
                      "and its module's files changed.",
                      "  Fix: Put its `done_check` back as it is on "
                      "origin/main. The design sets it: it is the one "
                      "command that proves the module."]
            continue
        if command not in seen:
            seen[command] = run(root, command, Path(
                folder, "done-check-" + re.sub(r"[^\w-]", "", module.name)
                + ".txt"))
            result, last = seen[command]
            if result["exit"]:
                lines += failed(
                    f"done-check of `{plan.clean(module.name)}`", result,
                    last, "make it pass. It is the `done_check` of "
                    f"{plan.clean(module.file)}, the one command that proves "
                    "the module, and CI runs it")
        ran.append(dict(seen[command][0], module=module.name))
        said[module.name] = seen[command][1]
    if trials:
        lines.append("done-checks: proved by a trial, and so not run here: "
                     + plan.clean(", ".join(one["module"] for one in trials)))
    bad = [one["module"] for one in ran if one["exit"]]
    if bad:
        lines.append(f"done-checks: {len(bad)} of {len(ran)} failed")
    elif ran:
        seconds = round(sum(result["seconds"]
                            for result, _ in seen.values()), 1)
        lines.append(f"done-checks: ok, {len(ran)} run (" + plan.clean(
            ", ".join(one["module"] for one in ran)) + f"), in {seconds} s")
    else:
        lines.append("done-checks: none to run" + (
            "" if trials else ": the diff touches no module's files"))
    return ran, trials, lines, said


def kit_files(root):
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


def docs(root):
    """The docs check and the kit's checksums: the lines to print,
    whether either failed, and both as data."""
    found = docs_check.check(root, index=plan.index)
    lines, code = docs_check.report(found, most=20)
    broken = kit_files(root)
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
    return lines, bool(code or broken), {
        "docs": [one._asdict() for one in found], "kit": broken}
