"""The project's own commands, run within a limit, with what they
print kept in the session's folder.
"""

import os
import re
import subprocess
import tempfile
import time

import plan
from say import told
from session import scratch


TIMED_OUT = 124        # The exit code of a command stopped at its limit.


def ran(root, command, name, limit=None):
    """Run one of the project's own commands: its exit code, how long
    it took, the file that keeps all it printed when it failed, and
    its last lines. A command still running after `limit` seconds is
    stopped, and ends with the code `timeout` gives.

    What it prints goes to a file outside the checkout, never through a
    pipe: a pipe would wait on anything the command left running.
    Python is told to write at once, so that the last lines are the
    verdict, and to leave no bytecode behind.
    """
    start = time.monotonic()
    try:
        kept = open(scratch() / f"{name}.txt", "w+b")
    except OSError:
        kept = tempfile.TemporaryFile()
    with kept:
        try:
            code = subprocess.run(
                command, shell=True, cwd=root, stdin=subprocess.DEVNULL,
                stdout=kept, stderr=subprocess.STDOUT, timeout=limit,
                env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                         PYTHONUNBUFFERED="1")).returncode
        except subprocess.TimeoutExpired:
            code = TIMED_OUT
            kept.write(f"\nStopped after {limit} seconds.\n".encode())
        kept.seek(max(0, kept.seek(0, os.SEEK_END) - 8000))
        output = kept.read().decode("utf-8", "replace")
    whole = kept.name if isinstance(kept.name, str) else ""
    if not code and whole:
        os.unlink(whole)
        whole = ""
    last = [re.sub(r"[^\x20-\x7e\xa0-\uffff]", "?", line)[:160]
            for line in output.splitlines() if line.strip()][-10:]
    return {"command": command, "exit": code,
            "seconds": round(time.monotonic() - start, 1),
            "output": whole}, last


def checked(root, what, command, fix, limit=None):
    """One of the project's own checks, run: its result, its last
    lines, and the lines to print. Only a failure's lines are passed
    on."""
    result, last = ran(root, command, re.sub(r"[^\w-]+", "-", what), limit)
    if not result["exit"]:
        return result, last, [f"{what}: ok, in {result['seconds']} s"]
    whole = result["output"]
    return result, last, [
        f"{what}: `{command}` failed (exit {result['exit']}). "
        "Its last lines:", *(f"  {line}" for line in last),
        f"  Fix: {fix}" + (f". All it printed: {whole}" * bool(whole)) + "."]


def own_check(root, what, name, fix):
    """The check docs/NISSE.md names under `name`, run where it names
    one."""
    setting = plan.front(root / "docs" / "NISSE.md")[0].get(name)
    command = plan.word(setting)
    result = {"command": command, "exit": None, "seconds": 0, "output": ""}
    if setting and not command:
        result["exit"] = 1
        return result, [], told(
            "docs/NISSE.md", f"its `{name}` is not one command",
            f"Write the command on the line, as `{name}: make test`")
    if not command:
        return result, [], [f"{what}: none. docs/NISSE.md names no "
                            f"`{name}`"]
    return checked(root, what, command, fix)
