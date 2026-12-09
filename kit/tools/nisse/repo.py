"""The project's git repository, as a run uses it.

Every git command a run needs is run here: what `origin/main` holds,
a slice's branch with its empty first commit, a helper's checkout of
that branch, and the commit and the push that finish its work. Only
`checkout` changes the files of a working tree, and only `nisse begin`
asks for it. Only `commit` and `push` add to a branch, and only
`nisse finish` asks for those.
"""

import os
import re
import subprocess
from pathlib import Path

MAIN = "main"
BRANCHES = "nisse/"         # A slice's branch is `nisse/<module>-<id>`.
# Git never stops to ask for a name or a password, and it answers in
# the words this file looks for.
ASKS_NOTHING = {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}


class Failed(Exception):
    """A git command that did not do what was asked, in git's words."""


class Missing(Failed):
    """A branch that GitHub does not have."""


def git(root, *args, ok=(0,)):
    """What one git command prints. It fails in git's own words."""
    try:
        run = subprocess.run(
            ["git", "-C", str(root), *args], stdin=subprocess.DEVNULL,
            capture_output=True, timeout=300,
            env=dict(os.environ, **ASKS_NOTHING))
    except FileNotFoundError:
        raise Failed("git cannot be run: it is not installed") from None
    except subprocess.TimeoutExpired:
        raise Failed(f"`git {args[0]}` gave no answer in five "
                     "minutes") from None
    if run.returncode not in ok:
        said = [line.strip() for line in run.stderr.decode(
            "utf-8", "replace").splitlines() if line.strip()]
        told = next((line for line in said if line.startswith(
            ("fatal:", "error:"))), said[-1] if said else "")
        raise Failed(f"`git {args[0]}` failed: " + (re.sub(
            r"[\x00-\x1f\x7f`]", " ", told)[:300]
            or f"it ended with {run.returncode}"))
    return run.stdout.decode("utf-8", "replace")


def sha(root, name):
    """The commit a name stands for in this clone, or nothing."""
    return git(root, "rev-parse", "--verify", "--quiet",
               f"{name}^{{commit}}", ok=(0, 1, 128)).strip()


def remote(root, branch):
    """The commit GitHub has for a branch, or nothing."""
    said = git(root, "ls-remote", "origin", f"refs/heads/{branch}").split()
    return said[0] if said else ""


def fetch(root, branch=MAIN):
    """Bring `origin/<branch>` up to date with GitHub, and give its
    commit. Nothing in the working tree changes."""
    try:
        git(root, "fetch", "--quiet", "origin",
            f"+refs/heads/{branch}:refs/remotes/origin/{branch}")
    except Failed as error:
        if "couldn't find remote ref" not in str(error):
            raise
        raise Missing(f"GitHub has no branch `{branch}` for this "
                      "project") from None
    return sha(root, f"origin/{branch}")


class At:
    """A project's files as a commit has them, read with no checkout."""

    def __init__(self, root, name):
        self.root, self.at, self.name = root, name, Path(root).name

    def text(self, file):
        """A file's text, or None when the commit has no such file.
        Any other failure of git's is a failure, not a missing file."""
        try:
            return git(self.root, "cat-file", "blob", f"{self.at}:{file}")
        except Failed as error:
            if not re.search(r"does not exist in|exists on disk, but not in",
                             str(error)):
                raise
            return None

    def docs(self, folder):
        """The docs straight under a folder, as `folder/name.md`."""
        listed = git(self.root, "ls-tree", "-z", self.at, f"{folder}/")
        found = []
        for entry in listed.split("\0"):
            about, _, file = entry.partition("\t")
            if about.split()[:2] in (["100644", "blob"], ["100755", "blob"]) \
                    and file.endswith(".md"):
                found.append(file)
        return sorted(found)


def start(root, branch, message):
    """Make a slice's branch on GitHub: one commit that changes
    nothing, on top of main as GitHub has it. Gives the commit the
    branch has. No file and no branch of this clone is touched."""
    base = sha(root, f"origin/{MAIN}")
    tree = git(root, "rev-parse", f"{base}^{{tree}}").strip()
    # Signed where this clone signs its commits: `commit-tree` does
    # not by itself.
    signs = git(root, "config", "--type=bool", "--get", "commit.gpgsign",
                ok=(0, 1)).strip() == "true"
    commit = git(root, "commit-tree", tree, "-p", base, *["-S"] * signs,
                 "-m", message).strip()
    try:
        git(root, "push", "--quiet", "origin",
            f"{commit}:refs/heads/{branch}")
    except Failed:
        there = remote(root, branch)
        if not there:
            raise
        return there            # Made in the meantime: it is there.
    return commit


def checkout(root, branch):
    """Put a helper's working tree on a slice's branch. A branch this
    clone has already keeps what was built on it here, and takes in
    what was pushed to it since where that only adds to it. Gives the
    commit it is at, and how many commits of work the branch has,
    beyond its empty first one: None where this clone's history is
    too short to tell."""
    fetch(root)
    fetch(root, branch)
    on = git(root, "symbolic-ref", "--quiet", "--short", "HEAD",
             ok=(0, 1, 128)).strip()
    if not sha(root, f"refs/heads/{branch}"):
        git(root, "checkout", "--quiet", "-b", branch, f"origin/{branch}")
    else:
        if on != branch:
            git(root, "checkout", "--quiet", branch)
        ahead, behind = (int(git(root, "rev-list", "--count", span).strip())
                         for span in (f"origin/{branch}..HEAD",
                                      f"HEAD..origin/{branch}"))
        if behind and not ahead:
            git(root, "merge", "--quiet", "--ff-only", f"origin/{branch}")
    base = git(root, "merge-base", "HEAD", f"origin/{MAIN}",
               ok=(0, 1)).strip()
    count = git(root, "rev-list", "--count", f"{base}..HEAD") if base else ""
    return sha(root, "HEAD"), max(0, int(count) - 1) if base else None


def on(root):
    """The branch the working tree is on, or nothing."""
    return git(root, "symbolic-ref", "--quiet", "--short", "HEAD",
               ok=(0, 1, 128)).strip()


def dirty(root):
    """True while the working tree holds anything not committed."""
    return bool(git(root, "status", "--porcelain").strip())


def count(root, span):
    """How many commits a span holds, as `origin/main..HEAD`."""
    return int(git(root, "rev-list", "--count", span).strip())


def fork(root, name="HEAD"):
    """Where a commit left main: the newest commit it shares with
    `origin/main`. Nothing where this clone's history is too short to
    tell."""
    return git(root, "merge-base", name, f"origin/{MAIN}", ok=(0, 1)).strip()


def within(root, old, new):
    """True when the commit `new` holds everything `old` does."""
    return not subprocess.run(
        ["git", "-C", str(root), "merge-base", "--is-ancestor", old, new],
        stdin=subprocess.DEVNULL, capture_output=True,
        env=dict(os.environ, **ASKS_NOTHING)).returncode


def parents(root, name):
    """The commits a commit was made on."""
    return git(root, "rev-list", "--parents", "-n", "1", name).split()[1:]


def added(root, base, file):
    """The lines the working tree adds to a file since the commit
    `base`, in their order."""
    said = git(root, "diff", "--no-color", "--no-ext-diff", "-U0", base,
               "--", file)
    return [line[1:] for line in said.split("\n")
            if line.startswith("+") and not line.startswith("+++")]


def commit(root, message):
    """Commit all that the working tree holds, on the branch it is on.
    Gives the commit the branch is at, and whether one was made."""
    git(root, "add", "--all")
    staged = bool(git(root, "status", "--porcelain").strip())
    if staged:
        git(root, "commit", "--quiet", "-m", message)
    return sha(root, "HEAD"), staged


def push(root, branch):
    """Push the branch the working tree is on to GitHub's `branch`. It
    only adds to what GitHub has: nothing there is overwritten."""
    git(root, "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}")
