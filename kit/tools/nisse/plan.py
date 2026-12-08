"""What a project's module docs say comes next.

Only the docs are read, so the same docs always give the same answer.
`nisse index` and `nisse status` ask here, and so will `nisse next`.
What a run adds is not known here: its settings, its count of modules
and the defects it took from the queue.
"""

import copy
import posixpath
import re
from collections import namedtuple
from pathlib import Path
from urllib.parse import quote

import docs_check

DESIGNED = ["designed", "approved", "building", "built"]
SHELF = "docs/sources"
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)")

Slice = namedtuple("Slice", "module id kind title size state phase")


def word(value):
    return value if isinstance(value, str) else ""


def words(value):
    if not isinstance(value, list):
        return []
    return [one for one in value if isinstance(one, str)]


def whole(value, otherwise=0):
    return int(value) if word(value).isdigit() else otherwise


def front(path):
    """A doc's front matter and the text below it, however broken it is."""
    try:
        text = path.read_bytes().decode("utf-8", "replace")
    except (OSError, ValueError):
        return {}, ""
    fields, body, _ = docs_check.read(text)
    return fields or {}, body


class Module:
    """One module doc, as far as it can be read."""

    def __init__(self, name, file, fields, body):
        self.name, self.file, self.body = name, file, body
        self.state, self.kind = word(fields.get("state")), word(
            fields.get("kind"))
        self.phase = whole(fields.get("phase"))
        self.order = whole(fields.get("order"))
        self.depends = words(fields.get("depends"))
        self.sources = words(fields.get("sources"))
        self.review = fields.get("review") == "true"
        rows = fields.get("slices")
        self.slices = sorted(
            Slice(name, int(row["id"]), word(row.get("kind")),
                  word(row.get("title")), word(row.get("size")),
                  word(row.get("state")), whole(row.get("phase"), self.phase))
            for row in (rows if isinstance(rows, list) else [])
            if isinstance(row, dict) and word(row.get("id")).isdigit())

    def first(self):
        """The slice that comes next here: the first that has not landed."""
        return next((one for one in self.slices if one.state != "landed"),
                    None)

    def deferred(self):
        return [one for one in self.slices if one.state == "deferred"]

    def stuck(self):
        """Why it holds back what depends on it, or nothing."""
        if self.state == "parked":
            return "is parked"
        if self.deferred():
            return "has a deferred slice"
        return ""

    def questions(self):
        """The open questions that have no `Decided:` line yet."""
        part = re.search(r"^## (?:\d+\. )?Open questions$(.*?)(?=^## |\Z)",
                         self.body, re.M | re.S)
        found = []
        for block in re.split(r"^### +", part.group(1) if part else "",
                              flags=re.M)[1:]:
            title, _, rest = block.partition("\n")
            if not re.search(r"^Decided:", rest, re.M):
                found.append(title.strip())
        return found

    def landing(self, landed):
        """A copy as it stands once `landed` has landed with no question
        left open."""
        after = copy.copy(self)
        after.slices = [one._replace(state="landed") if one == landed
                        else one for one in self.slices]
        if all(one.state == "landed" for one in after.slices):
            after.state = "built"
        elif landed.kind == "design":
            after.state, after.review = "approved", False
        else:
            after.state = "building"
        return after


class Plan:
    """The modules in their order, and what is ready, and what waits.

    `phase` is the one being built: the lowest with a slice that has
    not landed. `ready` is each module's next slice that could start
    now, building before designing, then by phase, order, module name
    and slice id. `waiting` gives every other module's reason.
    """

    def __init__(self, modules, name=""):
        self.name = name
        self.modules = sorted(modules, key=lambda module: (
            module.phase, module.order, module.name))
        self.named = {module.name: module for module in self.modules}
        left = [one.phase for module in self.modules
                for one in module.slices if one.state != "landed"]
        self.phase = min(left) if left else None
        self.ready, self.waiting = [], {}
        for module in self.modules:
            first = module.first()
            if first:
                why = self.why_not(module, first)
                if why:
                    self.waiting[module.name] = why
                else:
                    self.ready.append(first)
        self.ready.sort(key=lambda one: (
            one.kind == "design", one.phase, self.named[one.module].order,
            one.module, one.id))

    def why_not(self, module, first):
        """Why the module's next slice cannot start, or nothing."""
        if module.state == "parked":
            return "it is parked"
        if module.deferred():
            return f"its slice {module.deferred()[0].id} was deferred"
        others = [(name, self.named.get(name)) for name in module.depends]
        for name, other in others:
            if not other:
                return f"it depends on `{name}`, which is not a module"
            if other.stuck():
                return f"`{name}` holds it back: that module {other.stuck()}"
        if first.kind == "design":
            if module.state != "stub" and not module.review:
                return (f"its state is `{module.state}`, and a design slice "
                        "is for a stub")
            if first.phase > self.phase + 1:
                return (f"it is of phase {first.phase}, and designs are "
                        "written one phase ahead")
            for name, other in others:
                if other.state not in DESIGNED:
                    return f"`{name}` is designed first"
            return ""
        if module.review:
            return "its design is looked over first (`review: true`)"
        if module.state == "stub":
            return "it is designed first"
        if module.state == "designed":
            return "the owner's answers to its open questions come first"
        if module.state not in ("approved", "building"):
            return f"its state is `{module.state}`"
        if first.phase > self.phase:
            return (f"it is of phase {first.phase}, and phase {self.phase} "
                    "is not built yet")
        for name, other in others:
            if any(one.state != "landed" and one.phase <= self.phase
                   for one in other.slices):
                return f"`{name}` is built first"
        return ""

    @property
    def now(self):
        return self.ready[0] if self.ready else None

    @property
    def next(self):
        """What would be ready first once `now` has landed."""
        if not self.now:
            return None
        return Plan([module.landing(self.now)
                     if module.name == self.now.module else module
                     for module in self.modules]).now

    def held(self):
        """Each module that is parked or has a deferred slice: its name,
        what holds it, and the modules it holds back in turn."""
        found = []
        for module in self.modules:
            if module.state == "parked":
                what = module.questions() or ["no open question is written"]
            else:
                what = [f"slice {one.id} was deferred"
                        for one in module.deferred()]
            if what:
                found.append((module.name, what, [
                    other.name for other in self.modules
                    if module.name in other.depends]))
        return found


def read(root):
    """The plan of the project at `root`."""
    root = Path(root)
    settings, _ = front(root / "docs" / "NISSE.md")
    folder = (word(settings.get("module_docs")) or "docs/modules").strip("/")
    modules = []
    try:
        docs = sorted((root / folder).glob("*.md"))
    except (OSError, ValueError):
        docs = []
    for path in docs:
        if path.name.lower() != "readme.md" and docs_check.present(
                path, Path.is_file):
            modules.append(Module(path.stem, f"{folder}/{path.name}",
                                  *front(path)))
    return Plan(modules, word(settings.get("name")) or root.name)


def line(one):
    """A slice in a line: `commands` 1: add and show (build, S)."""
    return f"`{one.module}` {one.id}: {one.title} ({one.kind}, {one.size})"


def shelf(root, plan):
    """Each file on the shelf, with the modules that point to it."""
    try:
        files = sorted(path.relative_to(root).as_posix()
                       for path in (root / SHELF).rglob("*")
                       if docs_check.present(path, Path.is_file))
    except (OSError, ValueError):
        files = []
    found = {file: [] for file in files}
    for module in plan.modules:
        folder = posixpath.dirname(module.file)
        aims = [source.lstrip("/") for source in module.sources]
        aims += [link[1:] if link.startswith("/") else
                 posixpath.join(folder, link)
                 for link in LINK.findall(module.body)]
        for aim in aims:
            file = posixpath.normpath(aim.split("#")[0].split("?")[0])
            if file in found and module.name not in found[file]:
                found[file].append(module.name)
    return found


def index(root):
    """The text of docs/INDEX.md, as the module docs and the shelf give it."""
    root = Path(root)
    plan = read(root)

    def cell(text):
        return str(text).replace("|", "\\|")

    def link(name, file):
        """A link from docs/INDEX.md to a file of the project."""
        there = posixpath.relpath(file, "docs")
        return f"[`{cell(name or there)}`]({quote(there)})"

    lines = [
        "# Index", "",
        "Generated by `tools/nisse/nisse index` from the module docs and",
        "the shelf. Never edit it by hand: change a module doc and run it",
        "again.", "",
        "## Modules", "",
        "| Module | Kind | State | Phase | Depends on | Slices landed |",
        "|---|---|---|---|---|---|"]
    for module in plan.modules:
        landed = sum(one.state == "landed" for one in module.slices)
        slices = f"{landed} of {len(module.slices)}"
        if module.deferred():
            slices += f", {len(module.deferred())} deferred"
        state = module.state + (", to be looked over" * module.review)
        lines.append(
            f"| {link(module.name, module.file)} | {cell(module.kind)} | "
            f"{cell(state)} | {module.phase} | "
            + ", ".join(f"`{cell(name)}`" for name in module.depends)
            + f" | {slices} |")
    if plan.now:
        now = [line(plan.now) + "."]
        after = [line(plan.next) + ", once that has landed."
                 if plan.next else "Nothing more is ready after that."]
    elif plan.phase is None:
        now, after = ["Nothing: every slice has landed."], ["Nothing."]
    else:
        now = ["Nothing is ready. `tools/nisse/nisse status` says what each "
               "module waits for."]
        after = ["Nothing."]
    lines += ["", "## Now", "", *now, "", "## Next", "", *after, "",
              "## Parked", ""]
    held = plan.held()
    for name, what, holds in held:
        back = ", ".join(f"`{other}`" for other in holds)
        lines.append(f"- `{name}`: {'; '.join(what)}."
                     + (f" It holds back {back}." if holds else ""))
    lines += ["None."] * (not held) + ["", "## The shelf", ""]
    files = shelf(root, plan)
    if files:
        lines += ["| File | Pointed to by |", "|---|---|"]
    for file, names in files.items():
        lines.append(f"| {link('', file)} | " + (", ".join(
            f"`{cell(name)}`" for name in names) or "nothing points to it")
            + " |")
    lines += ["Nothing is on it."] * (not files)
    return "\n".join(lines) + "\n"
