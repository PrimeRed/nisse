"""The states a module doc holds, written where each one lives: the
front matter of the module's own doc.

`nisse finish` writes them, in the slice's own pull request. Only the
lines that change are touched: a doc keeps its words, its order and
its comments.
"""

import re

import docs_check

AFFECTS = re.compile(r"(?i)\baffects:")
# In a slice's line: a quoted text, which is passed over, or its state.
STATE = re.compile(r"\"(?:[^\"\\]|\\.)*\"|'[^']*'"
                   r"|(\bstate:[ \t]*)(\"[^\"]*\"|'[^']*'|[\w-]+)")
NAME = re.compile(r"[\w.-]+")


def front(text):
    """The doc's lines, and where its front matter ends: the line of
    its second `---`. None for a doc that has none."""
    lines = text.split("\n")
    marks = [at for at, line in enumerate(lines) if line.rstrip() == "---"]
    if lines[0].lstrip("﻿").rstrip() != "---" or len(marks) < 2:
        return lines, None
    return lines, marks[1]


def field(text, name, value, after="state"):
    """The doc's text with one field of its front matter set. A field
    it lacks is added under the field `after`."""
    lines, end = front(text)
    if end is None:
        return text
    line = re.compile(rf"({re.escape(name)}:)[ \t]*(.*?)([ \t]+#.*)?")
    for at in range(1, end):
        found = line.fullmatch(lines[at])
        if found:
            lines[at] = f"{name}: {value}{found[3] or ''}"
            return "\n".join(lines)
    for at in range(1, end):
        if lines[at].startswith(f"{after}:"):
            lines.insert(at + 1, f"{name}: {value}")
            break
    return "\n".join(lines)


def slice_state(text, number, state):
    """The doc's text with one slice's state set, on the slice's own
    line under `slices:`."""
    lines, end = front(text)
    for at in range(1, end or 0):
        row = docs_check.ITEM.match(docs_check.uncomment(lines[at]))
        try:
            held = docs_check.value(row.group(1)) if row else None
        except ValueError:
            held = None
        if isinstance(held, dict) and held.get("id") == str(number):
            first = next((found for found in STATE.finditer(lines[at])
                          if found[1]), None)
            if first:
                lines[at] = (lines[at][:first.start(2)] + state
                             + lines[at][first.end(2):])
    return "\n".join(lines)


def after(module, one):
    """The state a module is in once the slice `one` of its has landed.

    It is `built` when every slice has landed and `building` once a
    build slice has. A design slice leaves it `designed` while an open
    question blocks the build, and `approved` when none does. A module
    that is parked stays parked: only an answer moves it on.
    """
    landed = [each for each in module.slices
              if each.state == "landed" or each.id == one.id]
    if module.state == "parked":
        return "parked"
    if len(landed) == len(module.slices):
        return "built"
    if any(each.kind == "build" for each in landed):
        return "building"
    if one.kind == "design":
        return "designed" if module.questions(blocking=True) else "approved"
    return module.state


def affected(added, names):
    """The modules that the lines added to a doc name under
    `affects:`. What follows that word is read for the names of
    modules, up to the end of its sentence or of its paragraph."""
    found = []
    for part in AFFECTS.split("\n".join(added))[1:]:
        said = re.split(r"\.(?:\s|$)|;|\n[ \t]*\n|\n[ \t]*[-*] ", part)[0]
        for word in NAME.findall(said):
            word = word.strip(".")
            if word in names and word not in found:
                found.append(word)
    return found
