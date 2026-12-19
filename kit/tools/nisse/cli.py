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
import sys
import traceback

import github
import kit
import plan
import repo
from answering import answer_
from checking import check, index, manifest, status
from finishing import done_checks, finish_, measure_
from landing import land_, main_
from parking import blocked, park
from place import HOME, project
from running import log, report_, run_close, run_open, run_take
from say import BROKEN, stop
from session import keep
from slicing import begin, next_, open_


LONG, WIDE = 44, 600        # The most lines printed, and the widest.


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
    "run take": (run_take, "hands the open run to another keeper, on the "
                 "owner's word. Takes `--me <session>`"),
    "log": (log, "appends one entry to the run issue. Takes the event and "
            "its fields, each as `name=value`"),
    "next": (next_, "decides the keeper's next action and prints it as "
             "JSON. Takes `--me <session>`, `--helper <state>` and `--usage "
             "<state>`"),
    "open": (open_, "makes a slice's branch and opens its pull request, "
             "for the keeper. Takes the slice, as `commands-1`"),
    "begin": (begin, "puts a helper on its slice's branch and prints its "
              "brief. Takes the slice, as `commands-1`"),
    "finish": (finish_, "checks a helper's slice, writes its states into "
               "the docs, measures it, and commits and pushes it to its pull "
               "request. Takes `--why \"<five lines>\"` where it asks why"),
    "measure": (measure_, "the figures of a helper's work so far, from its "
                "own record. Takes `--record <path>` where a hook names it"),
    "report": (report_, "what a run cost, added up from its log: the open "
               "run, or the last. Takes `--run <issue>`, or `--all` for "
               "every run"),
    "land": (land_, "proves a pull request safe to merge and merges it, "
             "for the keeper. Takes its number and `--me <session>`, or "
             "`--setup` between runs"),
    "park": (park, "parks a helper's slice behind a question for the "
             "owner. Takes the question, two to four answers and "
             "`undo=<yes|no>`"),
    "blocked": (blocked, "tells the run that a helper's task or "
                "environment is broken. Takes what is broken, in quotes"),
    "answer": (answer_, "writes the owner's answer to an open question, "
               "or to a choice taken for review, into a module doc, between "
               "runs. Takes the module, the question and the choice; or "
               "`--process` and a proposal of the analyst's the owner said "
               "yes to. Given nothing, lists what waits on the owner"),
    "done-checks": (done_checks, "runs the done-check of every module "
                    "whose files the branch changed. For CI"),
    "main": (main_, "what main's checks say: those of its newest commit, "
             "or of the head a landing holds the files of. Writes nothing"),
}
# These take arguments.
TAKES = ("run open", "run close", "run take", "log", "next", "open", "begin",
         "finish", "measure", "report", "land", "park", "blocked", "answer")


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
