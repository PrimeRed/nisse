"""What a helper's own subcommands share: the slice they are run
for, the figures of its work so far, and the words they end on.
"""

import measure
import plan
import repo
from place import own
from say import stop


END = ("End your turn now. Send nothing to anyone: the run's keeper sees "
       "the pull request's checks by itself")
SAY = "Say so as your last message, and end your turn"
THE = {"rules": "the rules a slice keeps", "quick check": "the quick check",
       "full check": "the full check", "done-check": "the done-check",
       "docs": "the docs", "review": "the review"}


def helping(step, root, does):
    """The slice a helper's subcommand is run for: the branch the
    checkout is on, the slice's name, the plan as the checkout has it,
    and the slice. Or, last, what stops it: the branch is no slice's."""
    on, asked = own(root)
    now = plan.read(root)
    one = now.slice(asked)
    if asked and not one:
        # A look that its own work hides, by a design slice it added to
        # its list, is still the look main has, and is told why.
        try:
            one = plan.read(repo.At(root, f"origin/{repo.MAIN}")).slice(
                asked)
        except repo.Failed:
            one = None
        one = one if one and plan.virtual(one) else None
    return on, asked, now, one, None if one else stop(step, [(
        (f"this checkout is on the branch `{plan.clean(on)}`" if on else
         "this checkout is on no branch") + ", which is no slice's own",
        f"A helper {does} its slice on the slice's branch. "
        "`tools/nisse/nisse begin <slice>` puts you there, with the "
        "slice your first message names")])


def figured(root, one, run, path):
    """The figures of the helper's work so far, and the counters past
    their ceilings. Nothing without a record."""
    if not path:
        return None, []
    full = plan.word(plan.front(root / "docs" / "NISSE.md")[0].get(
        "full_check"))
    found = measure.figures(path, full, measure.changed_lines(root))
    return found, measure.over(found, one.size if one else "",
                               run.per_line if run else {},
                               largest(root))


def largest(root):
    """A whole read of the largest module doc, as this checkout or
    main has it, the larger: a slice that splits the largest doc was
    still to read it whole."""
    try:
        main = plan.read(repo.At(root, f"origin/{repo.MAIN}")).largest
    except repo.Failed:         # No main to read here.
        main = 0
    return max(plan.read(root).largest, main)


def flags(over):
    """The counters past their ceilings, in words."""
    return "; ".join(f"{measure.SAID[one['counter']]} {one['value']:,}, "
                     f"over {one['ceiling']:,}" for one in over)
SAID = 2000     # The most characters of a helper's own words in an entry.
