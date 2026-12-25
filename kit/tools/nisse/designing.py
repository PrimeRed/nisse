"""What a brief adds for a slice that designs, a look over a design
among them: what the doc may still grow by, what the other docs say of
its module, what the landings that set a look off changed of that, and,
for a whole design, a finished one to take its shape from.

It quotes, and points to where each line stands. It is where a helper
starts to read, and forbids it to read nothing.
"""

import posixpath

import docs_check
import mentions
import plan
from session import keep

QUOTED = 10     # The most lines quoted of a kind, the rest kept in a file,
LEAST = 3       # and the least, however little room the brief has left.
AROUND = 9      # The lines a brief may have around those it quotes.
WIDEST = 300    # The most characters of a line quoted.
# The states of a finished design, the best to take a shape from first:
# a built module's doc is its reference, and no design any more.
FINISHED = ("approved", "building", "built")


def brief(root, module, one, marks, left):
    """The lines a brief adds for a slice that designs, and the same as
    data. Nothing for any other. `marks` is what `slicing.marked_by`
    found, for a look, and `left` the lines the brief has room for."""
    if one.kind != "design":
        return [], {}
    now = plan.read(root)
    folder = posixpath.dirname(module.file)
    room = docs_check.room(root, module.file)
    shape = "" if plan.virtual(one) else pattern(now, module)
    linked = links(now, module)
    told = [dict(slice=name, commit=marks.landed[name], **found)
            for name in marks.set_by for found in [mentions.changed(
                root, folder, module.name, marks.landed[name])] if found]
    said = first(mentions.named(plan.Folder(root), folder, module.name),
                 [f"{folder}/{name}.md" for name in linked])
    lines = [spare(module.file, room),
             *([f"A finished design to take the shape from: {shape}. Its "
                "facts are its own."] if shape else []),
             *linking(module, linked, now), *quoted(
                 module.name, told, said,
                 max(LEAST, min(QUOTED, (left - AROUND) // 2)))]
    return [plan.clean(line) for line in lines], {
        "room": room, "pattern": shape, "linked": linked,
        "told": [dict(each, new=listed(each["new"]),
                      gone=listed(each["gone"])) for each in told],
        "said": listed(said)}


def listed(lines):
    return [line._asdict() for line in lines]


def spare(file, room):
    """What a module doc has left under its caps, in words."""
    doc, whole = room["doc"], room["must_read"]
    left = doc["most"] - doc["used"]
    said = (f"Size: {file} is {doc['used']:,} {doc['unit']}, of a cap of "
            f"{doc['most']:,}: " + (f"{left:,} are left" if left >= 0 else
                                    f"it is over by {-left:,}")
            + ". Its open questions do not count.")
    more = whole["most"] - whole["used"]
    if whole["unit"] == doc["unit"] and more < left:
        said += (f" The must-read, which is CLAUDE.md, docs/RULES.md and "
                 f"the doc together, has a cap of {whole['most']:,}, and "
                 + (f"leaves {more:,}." if more >= 0 else
                    f"is over it by {-more:,}."))
    return said


def pattern(now, module):
    """The doc of a finished design to take the shape from, or nothing:
    one of the same kind of part where there is one, still to be built
    where there is one, and of those the middle one by size, which is
    neither the thinnest nor the one that filled its cap."""
    ranked = {}
    for other in now.modules:
        if other.name != module.name and other.state in FINISHED \
                and not other.unread and not other.review:
            ranked.setdefault((other.kind != module.kind, FINISHED.index(
                other.state)), []).append(other)
    best = sorted(ranked[min(ranked)], key=lambda other: (
        other.read, other.name)) if ranked else []
    return best[(len(best) - 1) // 2].file if best else ""


def links(now, module):
    """The modules it depends on, then those that depend on it."""
    return [name for name in module.depends if name in now.named] + [
        other.name for other in now.modules if module.name in other.depends]


def linking(module, linked, now):
    """How it is linked to other modules, in words."""
    on = [name for name in linked if name in module.depends]
    by = [name for name in linked if name not in module.depends]
    said = ([f"it depends on {docs_check.listed(on)}"] if on else []) + (
        [f"{docs_check.listed(by)} depend{'s' * (len(by) == 1)} on it"]
        if by else [])
    return [f"Linked modules: {', and '.join(said)}."] if said else []


def first(said, files):
    """The lines of the linked modules' docs before any other's, each
    set in the order it was."""
    return [one for one in said if one.file in files] + [
        one for one in said if one.file not in files]


def cut(text, name):
    """A line short enough to print, with the module's name in it."""
    found = mentions.naming(name).search(text)
    at = max(0, found.end() - WIDEST) if found else 0
    return "... " * bool(at) + text[at:at + WIDEST] + " ..." * (
        len(text) > at + WIDEST)


def quoted(name, told, said, most):
    """What the landings changed of the lines that name the module, then
    the other lines that name it now, at most `most` of each. Where
    either is cut, all of it is kept in a file whose path is printed."""
    changes, new = [], set()
    for each in told:
        who = f"{each['slice']}, {each['commit'][:7]}"
        changes += [(f"{who}, new in ", one) for one in each["new"]] + [
            (f"{who}, taken out of ", one) for one in each["gone"]]
        new |= {(one.file, one.text) for one in each["new"]}
        if not each["new"] and not each["gone"]:
            changes.append((f"{who}: none. `git diff {each['commit'][:7]}^1 "
                            f"{each['commit'][:7]} -- docs` shows what else "
                            "it changed", None))
    rest = [("", one) for one in said if (one.file, one.text) not in new]
    lines, whole = [], []
    for title, some in (
            (f"What each landing changed of the lines that name `{name}` in "
             "the other docs:", changes),
            (f"What the other docs say of `{name}`, by the lines that name "
             "it" + " beside those" * bool(new) + ":", rest)):
        if some:
            lines += [title] + [f"  {where(*one, name)}"
                                for one in some[:most]]
            whole += [title] + [f"  {where(*one)}" for one in some] + [""]
        if len(some) > most:
            lines.append(f"  ... and {len(some) - most} more")
    if not lines:
        return [f"No other doc names `{name}`."]
    kept = keep(f"said-of-{name}.txt", "\n".join(whole)) \
        if set(lines) - set(whole) else ""
    return lines + [("Each of them whole: " + kept + ". " if kept else "")
                    + "Read on around a line where it is not enough."]


def where(who, one, name=""):
    """A quoted line, and where it stands. One taken out stands nowhere
    any more, and its place is where it stood."""
    if not one:
        return who
    return f"{who}{one.file}:{one.line}: " + (
        cut(one.text, name) if name else one.text)
