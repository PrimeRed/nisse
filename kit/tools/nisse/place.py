"""Where the kit works: the project's folder, the kit's own, the
slice the checkout's branch names, the plan on GitHub's main,
and a file written only when it differs.
"""

import os
from pathlib import Path

import plan
import repo
from say import told


HOME = Path(__file__).resolve().parents[2]      # The folder the kit is in.
INDEX = "docs/INDEX.md"


def project(start=None):
    """The project's folder: the nearest one, upward, that git keeps."""
    here = Path(start or os.getcwd()).resolve()
    return next((folder for folder in [here, *here.parents]
                 if (folder / ".git").exists()), here)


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


def own(root):
    """The branch the checkout is on, and the slice whose branch that
    is, as `commands-1`, or nothing."""
    try:
        on = repo.branch(root)
    except repo.Failed:
        on = ""
    return on, on[len(repo.BRANCHES):] if on.startswith(repo.BRANCHES) else ""


def on_main(root):
    """The plan as GitHub's main has it now, read with no checkout."""
    repo.fetch(root)
    return plan.read(repo.At(root, f"origin/{repo.MAIN}"))
