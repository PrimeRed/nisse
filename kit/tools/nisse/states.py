"""What a slice's state and its parking allow: which slice is none
to open, begin or land, and the words a parking is told by.
"""

import plan


DONE = {"landed": "has landed already", "deferred": "was deferred"}


def not_todo(one):
    """Why a slice that is not `todo` is none to open or to begin."""
    return DONE.get(one.state, f"has the state `{plan.clean(one.state)}`, "
                    "and only a slice that is `todo` is built")
PARKED_BY = "Parked with `tools/nisse/nisse park`"
