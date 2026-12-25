"""What a project's other docs say of a module, sentence by sentence:
for the brief of the helper that designs it, or looks its design over.

An `affects:` line names a module and not what is asked of it. What is
asked stands in the sentences that name the module, in whatever doc
they are, and in what a landing changed of them. A request that was
dropped shows in no doc any more, only in the landing that dropped it.
"""

import re
from collections import Counter, namedtuple

import docs_check
import finish
import plan
import repo
from place import INDEX

# A sentence that names a module, where it stands.
Line = namedtuple("Line", "file line text")
DOCS = "docs"
# Docs that are no one's word on a module: one is generated from the
# others, and one holds settings.
LEFT_OUT = (INDEX, plan.SETTINGS)
# What starts a block of its own, and is no part of its first sentence.
STARTS = re.compile(r"[ \t]*(?:[-*+]|\d+[.)]|#{1,6}|>)[ \t]+|[ \t]*\|")
END = re.compile(r"(?<=[.?!])[\"')*_]*\s+(?=[A-Z0-9`*_\[(\"'])")


def naming(name):
    """What names a module in a doc's prose: its name in backticks,
    alone or with more after it, or a link to its doc. A line of the
    queue names it first, bare."""
    word = re.escape(name)
    return re.compile(rf"`{word}(?![\w-])[^`\n]*`|(?<![\w-]){word}\.md\b"
                      rf"|^{word}: ")


def prose(text):
    """A doc's text with its front matter, its code blocks and its
    `affects:` lines emptied, line for line."""
    lines, end = finish.matter(text)
    text = "\n".join([""] * (end + 1) + lines[end + 1:] if end else lines)
    return docs_check.blank(finish.AFFECTS, docs_check.blank(
        docs_check.FENCE, text))


def blocks(text):
    """Each paragraph, list item, heading and table row of a doc: the
    number of its first line, its lines, and whether it is a row."""
    found, inside = [], False
    for number, line in enumerate(prose(text).split("\n"), 1):
        start = STARTS.match(line)
        if not line.strip():
            inside = False
        elif start or not inside:
            found.append((number, [line[start.end():] if start else line],
                          line.lstrip()[:1] == "|"))
            inside = True
        else:
            found[-1][1].append(line)
    return found


def sentences(text):
    """Each sentence of a doc on one line, with the number of the line
    it starts on. A row of a table is one, whole: its cells are read
    together."""
    found = []
    for first, lines, row in blocks(text):
        whole, at = "\n".join(lines), 0
        for end in [*([] if row else END.finditer(whole)), None]:
            part = whole[at:end.start() if end else len(whole)]
            lead = len(part) - len(part.lstrip())
            said = " ".join(part.split()).strip("| ")
            if said:
                found.append((first + whole.count("\n", 0, at + lead), said))
            at = end.end() if end else at
    return found


def places(files, folder):
    """The docs that may say something of a module."""
    return [file for file in dict.fromkeys(
        files.docs(DOCS) + files.docs(folder)) if file not in LEFT_OUT]


def named(files, folder, name):
    """Every sentence of a project's docs that names a module, but for
    those of its own doc. `files` is a folder's or a commit's."""
    names, found = naming(name), []
    for file in places(files, folder):
        if file != f"{folder}/{name}.md":
            found += [Line(file, line, said) for line, said in
                      sentences(files.text(file) or "") if names.search(said)]
    return found


def changed(root, folder, name, commit):
    """What a landing changed of the sentences that name a module: those
    it wrote, and those it took out. The landing is a commit of main's
    own line, and its change is the one from its first parent. None
    where the clone is too short to hold it."""
    try:
        after, before = (named(repo.At(root, at), folder, name)
                         for at in (commit, f"{commit}^1"))
    except repo.Failed:
        return None
    return {"new": fresh(after, before), "gone": fresh(before, after)}


def fresh(these, those):
    """The sentences of one set that the other lacks, by their file and
    words: one that only moved is no change."""
    held, found = Counter((one.file, one.text) for one in those), []
    for one in these:
        if held[one.file, one.text]:
            held[one.file, one.text] -= 1
        else:
            found.append(one)
    return found
