"""What a session keeps outside the checkout, for itself and for
the kit's hooks (F19, F20): the run it opened, how a helper's
subcommand left its slice, and the helper's own record.
"""

import json
import os
import re
import tempfile
import threading
from pathlib import Path

import measure
import plan
import repo
from place import own, project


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


# What the hooks and a helper's subcommands share, in the session's
# own folder (F19, F20).
LIVE = "hooks.json"     # The session-start hook ran in this session.
ENDED = "ended.json"    # What a helper's subcommand last told it.
# The kit's hooks, by the event Claude Code runs each on.
HOOKS = {"SessionStart": "session_start.py", "Stop": "stop.py",
         "SubagentStop": "subagent_stop.py"}


def kept(name):
    """What the session's folder keeps under a name, or nothing."""
    try:
        found = json.loads((scratch() / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def keep_json(name, data):
    try:
        (scratch() / name).write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass


def hooked(text):
    """What a hook was given, and the project it runs in. A hook whose
    session gives it no id of its own takes the one it was given, so
    that it shares the session's folder with the subcommands."""
    try:
        data = json.loads(text)
    except ValueError:
        data = {}
    data = data if isinstance(data, dict) else {}
    session = data.get("session_id")
    if isinstance(session, str) and session and not (
            os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID")
            or os.environ.get("CLAUDE_CODE_SESSION_ID")):
        os.environ["CLAUDE_CODE_SESSION_ID"] = session
    where = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd")
    return data, project(where if isinstance(where, str) and where
                         else None)


def ended(asked, word, commit=""):
    """Tell the Stop hook how a helper's subcommand left the slice:
    `finished` at a commit, `parked`, `blocked`, or `nothing` here to
    do."""
    keep_json(ENDED, {"slice": asked, "word": word, "commit": commit})


def ending(asked):
    """How a helper's subcommand last left this slice, or nothing."""
    said = kept(ENDED)
    return said if said.get("slice") == asked else {}


def guarded(root):
    """The slice a helper's hooks guard: the one its branch names, where
    main's docs or the checkout's have it. Main's count, so a helper
    that breaks its own module doc is still guarded. Nothing off a
    slice's branch."""
    _, asked = own(root)
    for docs in (repo.At(root, f"origin/{repo.MAIN}"), root) if asked else ():
        try:
            if plan.read(docs).slice(asked):
                return asked
        except Exception:   # Docs that cannot be read name no slice.
            continue
    return ""


def bounded(seconds, work, late):
    """What `work()` gives within `seconds`: a hook's time is the
    platform's to cut off, and GitHub can be slow. Past them it raises
    `TimeoutError(late)`, and the work is dropped when the hook ends."""
    said = []

    def run():
        try:
            said.append((True, work()))
        except Exception as error:
            said.append((False, error))
    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(seconds)
    if not said:
        raise TimeoutError(late)
    done, value = said[0]
    if not done:
        raise value
    return value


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


def record(given=""):
    """The helper's own record: the file a hook was given, or this
    session's, found by its id."""
    if given:
        path = Path(given)
        return path if path.is_file() else None
    return measure.located(os.environ.get("CLAUDE_CODE_SESSION_ID", ""),
                           os.environ.get("CLAUDE_CONFIG_DIR"))
