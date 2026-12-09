"""What every subcommand shares: the project's folder, a folder of
the session's own outside the checkout, and how a stop is said.

A failure names the file or the step, the rule and the fix.
"""

import json
import os
import re
import tempfile
from pathlib import Path

import plan
import repo

HOME = Path(__file__).resolve().parents[2]      # The folder the kit is in.
INDEX = "docs/INDEX.md"
NO_ORIGIN = [("no GitHub repository is this folder's origin",
              "Run it in the project's folder. The nisse works on a "
              "project that GitHub holds, and on no other")]
BROKEN = ("If GitHub still says the same, the environment is broken. Do "
          "not work around it: report these words")
DONE = {"landed": "has landed already", "deferred": "was deferred"}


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


def stop(step, problems, code=2, **more):
    """A subcommand that cannot go on. Each problem is its rule and its
    fix; a fix that follows itself is said once."""
    lines = []
    for at, (rule, fix) in enumerate(problems):
        lines.append(f"{step}: {rule}.")
        if at + 1 == len(problems) or fix != problems[at + 1][1]:
            lines.append(f"  Fix: {fix}.")
    return code, lines, {
        "stopped": "; ".join(rule for rule, _ in problems),
        "fix": "; ".join(dict.fromkeys(fix for _, fix in problems)), **more}


def options(args, *names, flags=()):
    """The `--name value` options among the arguments, the `--flag`
    ones that take no value, and the rest."""
    found, rest, at = {}, [], 0
    while at < len(args):
        if args[at][:2] == "--" and args[at][2:] in flags:
            found[args[at][2:]] = True
            at += 1
        elif args[at][:2] == "--" and args[at][2:] in names \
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


def known(name):
    """The number of the run issue this session opened or closed, where
    it did. A listing may not have caught up with it yet."""
    try:
        kept = json.loads((scratch() / "run.json").read_text(
            encoding="utf-8"))
        return kept["issue"] if kept["repo"] == name \
            and type(kept["issue"]) is int else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def on_main(root):
    """The plan as GitHub's main has it now, read with no checkout."""
    repo.fetch(root)
    return plan.read(repo.At(root, f"origin/{repo.MAIN}"))


def not_todo(one):
    """Why a slice that is not `todo` is none to open, begin or land."""
    return DONE.get(one.state, f"has the state `{plan.clean(one.state)}`, "
                    "and only a slice that is `todo` is built")


def the_slice(step, args, whose):
    """The slice a subcommand was given, as `commands-1`, or the lines
    that stop it."""
    asked = plan.clean(args[0]).strip() if len(args) == 1 else ""
    return asked, [] if asked else [(
        "it was not told which slice, or was told more than that",
        f"Run it as `tools/nisse/nisse {step.split()[1]} <slice>`, with the "
        f"slice {whose} names, as `commands-1`")]
