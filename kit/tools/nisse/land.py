"""The gate a pull request passes before `nisse land` merges it.

The keeper runs `land` from its own checkout of main, so the rules
here are main's and no helper can change them. Each one reads the pull
request's head commit as GitHub has it, and none changes anything.
`nisse finish` asks the same rules of a helper's own work before it is
pushed, so that the helper learns of a refusal while it can still put
it right.
"""

import docs_check
import plan
import pulls
import repo

# What a slice may not change. These change only with the owner
# present, through start or adapt.
PROTECTED = ("tools/nisse/", ".claude/", "CLAUDE.md", ".github/workflows/",
             "docs/sources/", "docs/NISSE.md")
OWNERS = ("the kit (tools/nisse/ and .claude/), CLAUDE.md, the CI workflows "
          "(.github/workflows/), the shelf (docs/sources/) and docs/NISSE.md "
          "change only with the owner present, through start or adapt")
# The steps of CI that a green run must hold, by their names.
STEPS = ("nisse check", "nisse done-checks")


def guarded(path):
    """True for a path a slice may not change. `CLAUDE.md` and
    `.claude/` are guarded in any folder, the rest where the project's
    own folder has them."""
    parts = path.split("/")
    return ".claude" in parts or parts[-1] == "CLAUDE.md" or any(
        path.startswith(one) or path == one[:-1] if one.endswith("/")
        else path == one for one in PROTECTED)


def protected(paths):
    return [path for path in paths if guarded(path)]


def listed(paths, most=3):
    """A few paths in words, and how many more there are."""
    more = f" and {len(paths) - most} more" if len(paths) > most else ""
    return plan.clean(", ".join(paths[:most])) + more


def proofs(before, after, one):
    """The modules whose done-check a slice changed and may not: one
    that differs between the two plans, and one whose doc is gone or
    cannot be read. Only a design slice sets a done-check, and only
    its own module's (D28)."""
    return sorted(
        name for name, module in before.named.items()
        if not (one.kind == "design" and name == one.module) and getattr(
            after.named.get(name), "done_check", None) != module.done_check)


def diff(root, head, one):
    """What the diff of a slice's pull request may not hold, as rules:
    a protected path, and a done-check that is not the slice's to
    change. Also the paths it changed."""
    try:
        fork, paths = repo.changed(root, head)
    except repo.Unrelated as error:
        return [f"{error}, so what it changes cannot be told"], []
    rules = []
    held = protected(paths)
    if held:
        rules.append(f"it changes {listed(held)}, and {OWNERS}")
    moved = proofs(plan.read(repo.At(root, fork)),
                   plan.read(repo.At(root, head)), one)
    if moved:
        rules.append(
            f"it changes the done-check of {docs_check.listed(moved)}, and "
            "a module's proof is its design's: only a design slice of that "
            "module sets it")
    return rules, paths


def unproved(name, head, checked):
    """The steps a green run must hold that the run on this commit
    does not: each must be there by its name, and have passed."""
    steps = pulls.steps(name, head, checked)
    return [step for step in STEPS if (step, "success") not in steps]


def refusals(root, name, head, one, checked):
    """The rules of the gate that a commit may fail though its checks
    are green, one line for each it does fail. `one` is the slice as
    main has it, and `checked` the commit's check runs. With no slice,
    for what start or adapt wrote with the owner present, only the
    steps of CI are asked for."""
    rules = diff(root, head, one)[0] if one else []
    after = one and plan.read(repo.At(root, head)).slice(plan.slug(one))
    if one and (not after or after.state != "landed"):
        rules.append(f"the docs of its head commit do not say that "
                     f"{plan.slug(one)} has landed, which `nisse finish` "
                     "writes")
    missing = unproved(name, head, checked)
    if missing:
        rules.append(
            f"the run that checked it has no step {docs_check.listed(missing)}"
            " that passed, and the project's CI runs the kit's two commands "
            "as steps of those names")
    return rules


class Seen(pulls.Seen):
    """What `nisse next` asks about the slice in flight: of GitHub, and
    of the gate, so that it never says `land` for a pull request that
    `nisse land` would refuse."""

    def __init__(self, name, root):
        super().__init__(name)
        self.root = root

    def refused(self, pull, one, checked):
        repo.fetch(self.root, pull["branch"])
        return refusals(self.root, self.name, pull["head"], one, checked)


def brought(root, head, logged):
    """True when `head` is the commit `finish` logged, brought up to
    date with main and nothing else: a merge of that commit, first,
    with a commit of main, that holds just what git's own merge of
    the two gives."""
    parents = repo.parents(root, head)
    return (len(logged) >= 7 and len(parents) == 2
            and parents[0].startswith(logged)
            and not repo.lacks(root, f"origin/{repo.MAIN}", parents[1])
            and repo.merges_to(root, head, *parents))


def owners(root, paths, fork=""):
    """The modules that own the paths a branch changed, each with its
    done-check, in the modules' order, and any that owned one where
    the branch left main and has no doc here. A path counts for the
    module that owns it as the docs here say, and for the one that
    owned it at that fork: a branch cannot take a file out of its
    module's proof by rewriting who owns it."""
    here = plan.read(root)
    sets = [{module.name: {"files": module.files}
             for module in here.modules}]
    if fork:
        sets.append({module.name: {"files": module.files} for module in
                     plan.read(repo.At(root, fork)).modules})
    names = {docs_check.owner(modules, path)
             for modules in sets for path in paths} - {None}
    return [(module.name, module.done_check) for module in here.modules
            if module.name in names], sorted(names - set(here.named))
