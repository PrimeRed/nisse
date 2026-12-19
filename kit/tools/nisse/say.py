"""How a subcommand says it cannot go on: its stops, the lines
that teach a fix, and the options among its arguments.
"""

import plan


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


NO_ORIGIN = [("no GitHub repository is this folder's origin",
              "Run it in the project's folder. The nisse works on a "
              "project that GitHub holds, and on no other")]
BROKEN = ("If GitHub still says the same, the environment is broken. Do "
          "not work around it: report these words")
