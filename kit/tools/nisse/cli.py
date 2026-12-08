"""The `nisse` command: what in a run needs no judgment.

    nisse <subcommand> [--json]

Each subcommand can be run twice safely and prints at most about 40
lines. A failure names the file or the step, the rule and the fix.
It exits 0 when done, 1 when a check failed, 2 to stop and report, and
3 when the environment is broken. tools/nisse/SCHEMA.md gives the
`--json` forms.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

import docs_check
import kit
import plan

HOME = Path(__file__).resolve().parents[2]      # The folder the kit is in.
INDEX = "docs/INDEX.md"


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
    return [f"{file}: {rule}.", f"  Fix: {fix}."]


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
    return [{"file": at + file, "rule": rule, "fix": fix}
            for file, rule in kit.verify(HOME)]


def check_quick(root):
    """The project's quick check. Only a failure's lines are passed on."""
    settings, _ = plan.front(root / "docs" / "NISSE.md")
    command = plan.word(settings.get("quick_check"))
    result = {"command": command, "exit": None, "seconds": 0, "output": ""}
    if not command:
        return result, ["quick check: none. docs/NISSE.md names no "
                        "`quick_check`"]
    start = time.monotonic()
    run = subprocess.run(
        command, shell=True, cwd=root, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    result.update(exit=run.returncode,
                  seconds=round(time.monotonic() - start, 1))
    if not run.returncode:
        return result, [f"quick check: ok, in {result['seconds']} s"]
    output = run.stdout.decode("utf-8", "replace")
    result["output"] = keep("quick-check.txt", output)
    last = [line[:160] for line in output.splitlines() if line.strip()][-10:]
    return result, [
        f"quick check: `{command}` failed (exit {run.returncode}). "
        "Its last lines:", *(f"  {line}" for line in last),
        "  Fix: make it pass. It is the `quick_check` of docs/NISSE.md, "
        "and CI runs it"
        + (f". All it printed: {result['output']}" if result["output"]
           else "") + "."]


def check(root):
    """The docs check, the kit's checksums, then the quick check."""
    found = docs_check.check(root, index=plan.index)
    lines, code = docs_check.report(found, most=20)
    broken = check_kit(root)
    lines += [f"{one['file']}: {one['rule']}." for one in broken[:5]]
    if len(broken) > 5:
        lines.append(f"... and {len(broken) - 5} more kit files.")
    if broken:      # One fix puts every kit file right.
        lines.append(f"  Fix: {broken[0]['fix']}.")
    lines.append(f"kit: {len(broken)} to fix" if broken else
                 f"kit: ok, version {kit.version(HOME)}")
    quick, said = check_quick(root)
    failed = code or broken or quick["exit"]
    return 1 if failed else 0, lines + said, {
        "ok": not failed,
        "docs": [one._asdict() for one in found],
        "kit": broken, "quick_check": quick}


# nisse index

def index(root):
    """Write docs/INDEX.md from the module docs and the shelf."""
    file, text = root / INDEX, plan.index(root).encode("utf-8")
    if not file.parent.is_dir():
        return 1, told("docs", "the project's docs folder is not there",
                       "Run it in the project's folder. A project gets its "
                       "docs from start or adapt"), {
            "file": INDEX, "written": False}
    written = not file.is_file() or file.read_bytes() != text
    if written:
        file.write_bytes(text)
    return 0, [f"{INDEX}: " + ("written" if written else
                               "already what the module docs say")], {
        "file": INDEX, "written": written}


# nisse status

def status(root):
    """One screen: what is now and next, and what is parked."""
    now = plan.read(root)

    def said(one):
        return plan.line(one).replace("`", "") if one else "nothing"

    def form(one):
        return one and {"module": one.module, "slice": one.id,
                        "kind": one.kind, "title": one.title,
                        "size": one.size, "phase": one.phase}

    built = sum(module.state == "built" for module in now.modules)
    held = now.held()
    lines = [f"{now.name}: " + (
        "every slice has landed" if now.phase is None and now.modules
        else f"phase {now.phase}" if now.modules else "no module doc yet")
        + f". {built} of {len(now.modules)} modules built.",
        f"Now:  {said(now.now)}", f"Next: {said(now.next)}"]
    for name, what, holds in held[:8]:
        lines.append(f"Parked: {name}: {'; '.join(what)}"
                     + (f" (holds back {', '.join(holds)})" if holds else ""))
    if len(held) > 8:
        lines.append(f"... and {len(held) - 8} more parked.")
    if not held:
        lines.append("Parked: nothing")
    if not now.now and now.waiting:
        lines.append("Nothing is ready:")
        lines += [f"  {name}: {why}".replace("`", "")
                  for name, why in list(now.waiting.items())[:8]]
        if len(now.waiting) > 8:
            lines.append(f"  ... and {len(now.waiting) - 8} more. "
                         "`nisse status --json` lists them all.")
    return 0, lines, {
        "project": now.name, "phase": now.phase,
        "modules": len(now.modules), "built": built,
        "now": form(now.now), "next": form(now.next),
        "parked": [{"module": name, "why": what, "holds": holds}
                   for name, what, holds in held],
        "waiting": [{"module": name, "why": why.replace("`", "")}
                    for name, why in now.waiting.items()]}


# nisse manifest

def manifest(root):
    """Write the kit's list of checksums, in the kit's own folder."""
    file, text = HOME / kit.MANIFEST, kit.manifest(HOME).encode("utf-8")
    written = not file.is_file() or file.read_bytes() != text
    if written:
        file.write_bytes(text)
    count = len(text.splitlines())
    return 0, [f"{kit.MANIFEST}: " + ("written" if written else
                                      "already right") + f", {count} files"], {
        "file": kit.MANIFEST, "written": written, "files": count}


COMMANDS = {
    "check": (check, "the docs check, the kit's checksums and the quick "
              "check. Writes nothing"),
    "index": (index, "writes docs/INDEX.md from the module docs and the "
              "shelf"),
    "status": (status, "what is now and next, and what is parked"),
    "manifest": (manifest, "writes the kit's checksums. For the kit's own "
                 "build, never for a helper"),
}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    args = [arg for arg in args if arg != "--json"]
    if hasattr(sys.stdout, "reconfigure"):      # An odd file name prints.
        sys.stdout.reconfigure(errors="replace")
    usage = ["nisse <subcommand> [--json]"] + [
        f"  {name}: {what[1]}" for name, what in COMMANDS.items()]
    if not args or args[0] in ("help", "-h", "--help"):
        print("\n".join(usage))
        return 0 if args else 2
    name, rest = args[0], args[1:]
    if name not in COMMANDS or rest:
        print(f"nisse: `nisse {' '.join(args)}` is not in this kit, version "
              f"{kit.version(HOME) or 'unknown'}.\n  Fix: run one of these. "
              "A subcommand takes no argument but `--json`.")
        print("\n".join(usage))
        return 2
    try:
        code, lines, data = COMMANDS[name][0](project())
    except Exception:       # A fault of the kit's own must still teach.
        kept = keep(f"{name}-fault.txt", traceback.format_exc())
        print(f"nisse {name}: stopped on a fault in the kit, not in your "
              f"work: {traceback.format_exc(limit=0).strip()}.\n  Fix: do "
              "not work around it. Report it to the owner with the file "
              f"that says where it stopped: {kept or 'it could not be kept'}.")
        return 2
    print(json.dumps(data) if as_json else "\n".join(lines))
    return code
