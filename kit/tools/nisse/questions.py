"""An open question of a module doc, as a script writes and answers it.

`nisse park` adds one, with the state `parked`. `nisse answer` writes
the owner's answer under it and takes the module on. A doc's text is
changed a line at a time, so that every other line stays as its author
wrote it.
"""

import re
import textwrap

import plan

SECTION = re.compile(r"^## (?:\d+\. )?Open questions[ \t]*\r?$", re.M)
HEADING = re.compile(r"^### +(.*?)[ \t]*\r?$", re.M)
DECIDED = re.compile(r"^Decided:[ \t]*(.*(?:\n[ \t]+\S.*)*)", re.M)
FLAGS = ("Blocks the build", "Can be undone", "Decides")
MARK = "(recommended)"
WIDTH = 72
ACCOUNT = re.compile(r"`([^`\s]+)`")
YES_NO = re.compile(r"(yes|no)\b", re.I)


def one_line(text):
    return " ".join(plan.clean(text).split())


def wrong(question, answers, undo):
    """What is wrong with a question a helper asks to park with, each
    as a rule."""
    rules = []
    if not question or question.startswith("#"):
        rules.append("it was not given the question, in plain words on "
                     "one line")
    if not 2 <= len(answers) <= 4:
        rules.append(f"it was given {len(answers)} "
                     f"answer{'s' * (len(answers) != 1)}, and a question "
                     "has two to four for the owner to tap")
    for answer in answers:
        if answer.split(":")[0].strip() in FLAGS + ("Decided",) \
                or answer.startswith(("#", "-")):
            rules.append(f"the answer `{answer[:60]}` would not be read as "
                         "an answer")
    if len(set(answers)) < len(answers):
        rules.append("two of its answers are the same")
    if undo not in ("yes", "no"):
        rules.append("it was not told whether the choice can be undone "
                     "later, as `undo=yes` or `undo=no`")
    return rules


def parts(answer):
    """An answer's words and its reason: split at the first `: ` that
    is not inside backticks, as in "Yes, as `a: 3`: it shows"."""
    ticks = 0
    for at, char in enumerate(answer):
        if char == "`":
            ticks += 1
        elif answer.startswith(": ", at) and not ticks % 2:
            return answer[:at], answer[at + 2:]
    return answer, ""


def item(text):
    return "\n".join(textwrap.wrap(
        text, WIDTH, initial_indent="- ", subsequent_indent="  ",
        break_long_words=False, break_on_hyphens=False))


def block(question, answers, undo):
    """A question in the shape the docs check asks for: the answer the
    helper recommends first, and the owner to decide. It blocks the
    build: that is why its module is parked."""
    first, *rest = (one_line(one) for one in answers)
    if MARK not in first:
        what, why = parts(first)
        first = f"{what} {MARK}" + f": {why}" * bool(why)
    return "\n".join([
        f"### {question}", "", *map(item, [first, *rest]),
        "- Blocks the build: yes", f"- Can be undone: {undo}",
        "- Decides: the owner"])


def section(text):
    """Where a doc's Open questions section begins, under its heading,
    and where it ends. Nothing for a doc that has none."""
    found = SECTION.search(text)
    if not found:
        return None
    after = re.search(r"^## ", text[found.end():], re.M)
    return found.end(), found.end() + after.start() if after else len(text)


def added(text, asked):
    """A doc's text with a question added under Open questions, last.
    A section that said `None.` says it no longer. Nothing for a doc
    that has no such section."""
    span = section(text)
    if not span:
        return None
    start, end = span
    held = text[start:end].strip()
    if held.rstrip(".").strip() == "None":
        held = ""
    return (text[:start] + "\n\n" + (held + "\n\n") * bool(held) + asked
            + "\n" + ("\n" + text[end:]) * (end < len(text)))


def asked(text):
    """Each question of a doc: its title, where its heading ends, and
    the text under it, in the doc's order."""
    span = section(text)
    if not span:
        return []
    start, end = span
    heads = list(HEADING.finditer(text, start, end))
    return [{"title": one_line(head.group(1)), "at": head.end(),
             "rest": text[head.end():(heads[at + 1].start()
                                      if at + 1 < len(heads) else end)]}
            for at, head in enumerate(heads)]


def named(questions, title):
    """The questions a title stands for: the one that has it, letter
    for letter, or else every one that holds its words."""
    want = one_line(title).casefold()
    same = [one for one in questions if one["title"].casefold() == want]
    return same or [one for one in questions
                    if want and want in one["title"].casefold()]


def answers(rest):
    """The answers under a question, each on one line, as the docs
    check reads them."""
    lines = [re.sub(r"\s+", " ", line) for line in
             re.findall(r"^- (.+(?:\n  +.+)*)", rest, re.M)]
    return [line for line in lines if line.split(":")[0] not in FLAGS]


def blocks(rest):
    return bool(re.search(r"^- Blocks the build:\s*yes\s*$", rest,
                          re.M | re.I))


def decided(rest):
    """What a question's `Decided:` line says, or nothing."""
    found = DECIDED.search(rest)
    return one_line(found.group(1)) if found else ""


def chosen(rest, choice):
    """The answer a choice stands for: an answer by its number, in its
    own words without its reason, or the words that were typed. With
    it, or in its place, what is wrong with the choice."""
    offered = answers(rest)
    choice = one_line(choice)
    if re.fullmatch(r"[0-9]{1,3}", choice):
        if not 1 <= int(choice) <= len(offered):
            return "", (f"the question has {len(offered)} answers, and "
                        f"`{choice}` is none of them")
        said = parts(offered[int(choice) - 1])[0]
        return said.replace(MARK, "").strip().rstrip(".:"), ""
    said = choice.rstrip(".")
    return said, "" if said else "it was not told the owner's answer"


def answered(text, question, answer, when, who="the owner"):
    """A doc's text with the answer written under a question: the line
    that closes it."""
    line = "\n".join(textwrap.wrap(
        f"Decided: {answer}, by {who}, {when}.", WIDTH,
        subsequent_indent="  ", break_long_words=False,
        break_on_hyphens=False))
    return text[:question["at"]] + "\n\n" + line + text[question["at"]:]


def accounts(title, connectors):
    """The connected accounts of a module that a question's title
    names, in backticks."""
    return [name for name in ACCOUNT.findall(title) if name in connectors]


def unparked(module):
    """The state of a parked module once nothing holds it: what its
    slices say. `stub` before its design slice has landed, where it
    has one."""
    landed = [one for one in module.slices if one.state == "landed"]
    if module.slices and len(landed) == len(module.slices):
        return "built"
    if any(one.kind == "build" for one in landed):
        return "building"
    if any(one.kind == "design" for one in module.slices) and not any(
            one.kind == "design" for one in landed):
        return "stub"
    return "designed" if module.blocking() else "approved"
