"""A slice's start: `nisse next`, which decides the keeper's next
action, `open`, which makes its branch and pull request, and
`begin`, which puts a helper on it with its brief.
"""

import json
import posixpath
from collections import Counter
from datetime import datetime
from datetime import timezone
from pathlib import Path

import decide
import designing
import docs_check
import finish
import github
import land
import plan
import pulls
import repo
import run as runs
from place import on_main
from say import NO_ORIGIN, options, stop
from session import HOOKS, LIVE, ended, kept, known
from shell import ran
from states import PARKED_BY, not_todo


# nisse next, nisse open, nisse begin

NEXT = ("Run it as `tools/nisse/nisse next --me <your session id> --helper "
        "<" + "|".join(decide.HELPERS) + "> --usage <ok|limit:<when it "
        "lifts>>`. The time is as the session's figures give it: ISO 8601, "
        "or seconds since 1970")
SWITCHED_OFF = "the run was switched off"
# What `nisse open` writes: the branch's first commit, and the pull
# request's title and body.
FIRST = ("{title}\n\nThe first commit of this slice's branch. It changes "
         "nothing, so that the slice's pull request is open before the "
         "work starts. GitHub starts no check for it: the checks run on "
         "the work once `finish` pushes it.")
TAKEN_UP = ("{title}\n\nThe work in hand again, as `nisse park` kept it. "
            "A parking of this slice did not land before its run closed, "
            "so the slice goes on from its work. The question it asked is "
            "in the commit before this one.")
PULL = ("The slice `{module}` {id} of {project}: {what} ({kind}). Its "
        "helper pushes the work to this branch, and the run's keeper lands "
        "it once its checks are green. The run's log is #{run}.")
ROOM = 30       # The most lines of a module's acceptance a brief prints,
SCREEN = 42     # and the most it prints in all, where it has a choice.
# What a helper does with a choice about what the user sees, by the
# run's `choices` setting.
CHOICES = {
    "park": "this run parks a choice about what the user sees. Park each "
            "one, with `tools/nisse/nisse park`",
    "decide": "this run decides choices about what the user sees. One "
              "that can be undone later is yours to decide and log",
    "": "no run's settings can be read here, so park a choice about what "
        "the user sees"}
NO_PROOF = ("none is run for a design slice, which builds nothing for it "
            "to prove yet. `finish` runs the docs check, the quick check "
            "and the full check")
FIXED = ("Put it right, with a test that fails without the fix, and say "
         "its cause in the module's Built section. `finish` takes the line "
         "out of the queue")
LOOKING = ("Another slice's work changed ground its design stands on: an "
           "`affects:` line under Built in that slice's own module doc "
           "names this module. Read the design against what landed, and put "
           "the doc right where it no longer holds")
LOOK_MAY = ("What a look changes: its own module's doc, and what is outside "
            "it goes to the queue, as for any slice. "
            "Where another module's design needs work of this one that no "
            "slice in its list builds, add a build slice for that work at "
            "the end of the list, `todo`, with the next id; one that changes "
            "what a person types or sees is a choice. `finish` takes the "
            "mark off. A question for the owner parks the module")
# How far back main's history is read for the landings that marked a
# module to be looked over.
MARKS_BACK = 30
FILES = 5       # The most of a module's files a look's brief names a landing.


class Marks(tuple):
    """What `marked_by` found: `set_by`, the slices whose landings
    marked the module, oldest first; `whole`, whether the commits read
    reach back to where the mark was set; `landed`, the commit of
    main's own line that landed each; and `since`, the oldest commit
    read that carries the mark, which is where it was set when `whole`
    is true."""

    def __new__(cls, set_by, whole, landed, since):
        made = super().__new__(cls, (set_by, whole))
        made.set_by, made.whole = set_by, whole
        made.landed, made.since = landed, since
        return made


def marked_by(root, name, at=f"origin/{repo.MAIN}"):
    """The slices whose landing marked a module to be looked over, as
    main's history has it, oldest first: the landing that set the mark
    main has on it now, and each landing since then whose `affects:`
    line named the module too. A mark that no landing set, as start or
    adapt sets one, names none. A landing is a commit of main's own
    line that gave a module doc a new `affects:` name: a slice that its
    module's list says landed there, a fix whose line left the queue,
    or else a look whose mark came off. Also whether the commits read
    reach back to where the mark was set: see `Marks`."""
    folder = posixpath.dirname(getattr(plan.read(repo.At(root, at)).named.get(
        name), "file", "")) or "docs/modules"
    listed = repo.git(root, "log", "--first-parent", f"-{MARKS_BACK}",
                      "--format=%H", at, "--", folder, plan.QUEUE,
                      ok=(0, 128)).split()
    found, landed, since = [], {}, ""

    def result(whole):
        return Marks(found[::-1], whole, landed, since)

    for commit in listed:
        try:
            after = plan.read(repo.At(root, commit))
            before = plan.read(repo.At(root, f"{commit}^"))
        except repo.Failed:         # The first commit, or a short clone.
            break
        if not getattr(after.named.get(name), "review", False):
            return result(True)
        since = commit
        for module in after.modules:
            was = before.named.get(module.name)
            new = Counter(finish.affects(module.body)) - Counter(
                finish.affects(was.body) if was else [])
            if module.name == name or name not in new:
                continue
            done = {one.id for one in getattr(was, "slices", [])
                    if one.state == "landed"}
            ones = [plan.slug(one) for one in module.slices
                    if one.state == "landed" and one.id not in done]
            ones += [plan.fixing(line) for line in before.defects
                     if line.startswith(f"{module.name}: ")
                     and line not in after.defects]
            # A design slice that landed takes the mark off too.
            if was and was.review and not module.review and not ones:
                ones.append(f"{module.name}-{plan.LOOK}")
            for one in reversed(ones):
                if one not in found:
                    found.append(one)
                    landed[one] = commit
        if not getattr(before.named.get(name), "review", False):
            return result(True)       # The mark was set here.
    return result(False)


def touched(root, name, commit):
    """What a landing changed of a module's files: each path the module
    owns, as main's docs had them then, with the lines added and taken
    out, and how many paths it changed in all. The landing is a commit
    of main's own line: its change is the one from its first parent."""
    try:
        counted = repo.git(root, "diff", "--numstat", "-z", "--no-renames",
                           f"{commit}^1", commit)
        owners = {module.name: {"files": module.files} for module in
                  plan.read(repo.At(root, commit)).modules}
    except repo.Failed:             # A clone too short to hold it.
        return None
    mine, every = [], 0
    for record in counted.split("\0"):
        added, _, rest = record.partition("\t")
        removed, _, path = rest.partition("\t")
        if not path:
            continue
        every += 1
        if docs_check.owner(owners, path) == name:
            mine.append({"path": path, "added": plan.whole(added, None),
                         "removed": plan.whole(removed, None)})
    return {"files": mine, "all": every}


def said_touched(name, commit, found):
    """A landing's line of a look's brief: what `touched` found."""
    mine = found["files"]
    told = [plan.clean(one["path"]) + (
        f" +{one['added']} -{one['removed']}" if one["added"] is not None
        else ", not text") for one in mine[:FILES]]
    more = len(mine) - FILES
    return f"  {name}, landed in {commit[:7]}: " + (
        ", ".join(told) + (f", and {more} more" if more > 0 else "")
        if mine else f"none of them, of the {found['all']} "
        f"file{'s' * (found['all'] != 1)} it changed")


def parked_before(root, one, since=None):
    """The newest parking of a slice that landed on main and kept work
    in hand out of main, as {"parking", "landed", "kept", "from",
    "files"}: the parking's commit, the commit of main's own line that
    landed it, the commit of the work, where that work left main, and
    how many files it changed. A parking that kept no work, as one made
    before anything was built, is passed over for an older one that
    did. Nothing where none did, or the clone is too short to reach it.
    Where `since` is given, as for a look, only a parking that landed
    at or after that commit counts: one before it was an earlier
    look's."""
    main = f"origin/{repo.MAIN}"
    start = plan.clean(f"{one.module} {one.id}: ")
    listed = repo.git(root, "log", "-z", "--fixed-strings",
                      f"--grep={PARKED_BY}", "--format=%H%x1f%B", main,
                      ok=(0, 128))
    for parking, _, message in (record.partition("\x1f")
                                for record in listed.split("\0")):
        if not message.startswith(start) \
                or f"\n\n{PARKED_BY}:" not in message:
            continue
        try:
            landed = repo.git(root, "rev-list", "--first-parent",
                              "--ancestry-path", f"{parking}..{main}").split()
            landed = landed[-1] if landed else ""
            if since is not None and landed and (
                    not since or repo.lacks(root, landed, since)):
                return {}       # Older ones landed before it too.
            kept = (repo.parents(root, parking) or [""])[0]
            left = repo.git(root, "merge-base", kept, f"{landed}^1",
                            ok=(0, 1)).strip() if kept and landed else ""
            files = repo.git(root, "diff", "--name-only", "-z", left,
                             kept).split("\0")[:-1] if left else []
        except repo.Failed:
            return {}
        if files:
            return {"parking": parking, "landed": landed, "kept": kept,
                    "from": left, "files": len(files)}
    return {}


def the_slice(step, args, whose):
    """The slice a subcommand was given, as `commands-1`, or the lines
    that stop it."""
    asked = plan.clean(args[0]).strip() if len(args) == 1 else ""
    return asked, [] if asked else [(
        "it was not told which slice, or was told more than that",
        f"Run it as `tools/nisse/nisse {step.split()[1]} <slice>`, with the "
        f"slice {whose} names, as `commands-1`")]


def choices(root):
    """The open run's `choices` setting, or nothing where no run's
    settings can be read. A brief is printed all the same."""
    name = github.repository(root)
    try:
        issue = runs.Issues(name, known(name)).open()[0] if name else None
    except github.Failed:
        return ""
    held = (runs.Run(issue).settings or {}) if issue else {}
    return held.get("choices", "")


def next_(root, args):
    """The keeper's one next action. It changes nothing on GitHub."""
    step = "nisse next"
    given, rest = options(args, "me", "helper", "usage")
    me, helper, usage = (given.get(name, "") for name in
                         ("me", "helper", "usage"))
    reset = decide.moment(usage[6:]) if usage.startswith("limit:") else None
    wrong = (f"`{plan.clean(rest[0])}` is no argument of its" if rest else
             "it was not told which session is the keeper" if not me else
             "it was not told what the helper's session is doing: "
             f"`--helper` is `{helper}`" if helper not in decide.HELPERS
             else "it was not told whether usage is at a limit: `--usage` "
             f"is `{usage}`" if usage != "ok" and not reset else "")
    if wrong:
        return stop(step, [(wrong, NEXT)])
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(name, known(name))
    issue = seen.open()[0]
    last = None if issue else next(iter(seen.closed()), None)
    it = runs.Run(issue or last) if issue or last else None
    if not it or it.keeper != me:
        return stop(step, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}"
            if issue else "no run is open that this session keeps",
            "Only the keeper a run's issue names acts on the run. Do "
            "nothing more for it. A run is opened with `tools/nisse/nisse "
            "run open`, on the owner's word")])
    entries = seen.entries(it.number)
    done = [one for one in entries if one["event"] == "closed"]
    written = plan.clean(done[0].get("reason", "")) if done else ""
    if not issue:       # Closed by hand, or by this keeper before now.
        action = {"action": "close", "closed": bool(written),
                  "reason": written or f"{SWITCHED_OFF}: its issue was "
                  "closed by hand"}
    elif done:          # Its log says it closed: its issue is yet to be.
        action = {"action": "close", "reason": written or SWITCHED_OFF}
    elif any(one["event"] == "stop" for one in entries):
        action = {"action": "close", "reason": SWITCHED_OFF,
                  **decide.aboard(on_main(root), entries)}
    elif not it.settings:
        return stop(step, [(
            f"the settings of the run in issue {it.number} cannot be read: "
            "its body is not what `nisse run open` wrote",
            "The owner closes that issue by hand, and a new run is opened "
            "with `tools/nisse/nisse run open`")])
    else:
        action = decide.decide(
            on_main(root), it.settings, entries, helper, reset,
            datetime.now(timezone.utc), land.Seen(name, root), it.kept)
    return 0, [json.dumps(action)], action


def open_(root, args):
    """Make a slice's branch and open its pull request, before its
    helper starts. Nothing in this checkout is touched."""
    step = "nisse open"
    asked, problems = the_slice(step, args, "`nisse next`")
    name = github.repository(root)
    if problems:
        return stop(step, problems)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    issue = runs.Issues(name, known(name)).open()[0]
    if not issue:
        return stop(step, [(
            "no run is open, and a slice's pull request is opened for a run",
            "A run's keeper runs it, once `tools/nisse/nisse next` has "
            "said `start`. `tools/nisse/nisse status` says what is open")])
    now = on_main(root)
    one = now.slice(asked)
    if not one or one.state != "todo":
        return stop(step, [(
            f"{asked} {not_todo(one)}" if one else
            f"`{asked}` is no slice of this project",
            "Open the slice that `tools/nisse/nisse next` names with "
            "`start`, by its module and its id, as `commands-1`")])
    branch = repo.BRANCHES + asked
    title = plan.clean(f"{one.module} {one.id}: {one.title}")
    head, pull, made = slice_branch(root, name, branch, title)
    taken = ""
    body = PULL.format(
        module=one.module, id=one.id, project=plan.clean(now.name),
        what=plan.clean(one.title), kind=one.kind, run=issue["number"])
    if pull and head:
        taken = taken_up(root, name, issue, pull, branch, head, title,
                         body + runs.SIGNED)
        head = taken or head
    pull, opened = opened_pull(name, branch, title, body, pull)
    return 0, [
        f"open: pull request {pull['number']} is "
        f"{'open' if opened or made else 'open already'} for {asked}, on "
        f"the branch {branch}. {pull['url']}"] + [
        f"  It held a parking that its run closed on. The work in hand is "
        f"on the branch again, as {taken[:7]}, so that the slice goes on "
        "from it."] * bool(taken), {
        "slice": asked, "branch": branch, "pr": pull["number"],
        "url": pull["url"], "commit": taken or pull["head"] or head,
        "opened": opened or made, "taken_up": bool(taken)}


def slice_branch(root, name, branch, title):
    """The slice's branch on GitHub, made from main where it is not
    there, and its open pull request: the head of the branch, the pull
    request or nothing, and whether the branch was made now."""
    head = repo.remote(root, branch)
    pull = next(iter(pulls.of(name, branch, "open")), None) if head else None
    if head and not pull:
        # A branch that an earlier pull request left behind, with all of
        # it in main already, starts again from main.
        repo.fetch(root, branch)
        head = head * bool(repo.lacks(root, f"origin/{repo.MAIN}", head))
    made = not head
    if made:
        head = repo.start(root, branch, repo.quiet(FIRST.format(
            title=title)))
    return head, pull, made


def opened_pull(name, branch, title, body, pull):
    """The slice's pull request, opened where none is open yet: the
    pull request, and whether it was opened now."""
    opened = not pull
    if opened:
        try:
            pull = pulls.create(name, branch, title, body + runs.SIGNED)
        except github.Refused as error:     # Opened in the meantime.
            pull = next(iter(pulls.of(name, branch, "open")), None)
            if error.status != 422 or not pull:
                raise
            opened = False
    return pull, opened


def taken_up(root, name, issue, pull, branch, head, title, body):
    """Where the branch's head is a parking that an earlier run closed
    on, a commit on top that puts back the work in hand it kept: the
    tree of its first parent. Gives that commit, or nothing. A parking
    of the open run's own is the keeper's to land, and is left."""
    repo.fetch(root, branch)
    said = repo.git(root, "log", "-1", "--format=%B", head)
    if PARKED_BY not in said or any(
            one["event"] == "parked" and decide.names(one, head)
            for one in runs.Issues(name, known(name)).entries(
                issue["number"])):
        return ""
    kept = repo.parents(root, head)[0]
    commit = repo.made(root, repo.git(root, "rev-parse",
                                      f"{kept}^{{tree}}").strip(),
                       [head], repo.quiet(TAKEN_UP.format(title=title)))
    repo.send(root, commit, branch)
    pulls.describe(name, pull, body)
    return commit


SETTINGS = ".claude/settings.json"
UNGUARDED = ("Do not work around it: the environment is broken, and only "
             "the owner can put it right. Run `tools/nisse/nisse blocked "
             "\"<what this line says>\"`, and end your turn")


def unhooked(root):
    """What keeps the kit's hooks from guarding this session: each is
    to be named in the project's settings with its script there, and
    the session-start hook to have run in this session."""
    try:
        settings = json.loads((root / SETTINGS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        settings = None
    if not isinstance(settings, dict):
        return [f"{SETTINGS} is not there or cannot be read, so the kit's "
                "hooks are not installed"]
    hooks = settings.get("hooks")
    hooks = hooks if isinstance(hooks, dict) else {}
    found = []
    for event, script in HOOKS.items():
        path = f"tools/nisse/hooks/{script}"
        groups = hooks.get(event) if isinstance(hooks.get(event),
                                                list) else []
        named = any(isinstance(one, dict) and isinstance(
            one.get("command"), str) and path in one["command"]
            for group in groups if isinstance(group, dict)
            and isinstance(group.get("hooks"), list)
            for one in group["hooks"])
        if not named or not (root / path).is_file():
            found.append(f"the kit's {event} hook is not installed: "
                         f"{SETTINGS} does not name {path}, or the script "
                         "is not there")
    if not found and not kept(LIVE):
        found.append("the kit's hooks did not run in this session: its "
                     "session-start hook left no mark. A session runs a "
                     "project's hooks only when it was started with that "
                     "one repository")
    return found


STARTS = 60     # Seconds `begin` gives the quick check to show it starts.


def unstarted(root):
    """Whether the project's quick check cannot start here at all: a
    command the shell cannot find or run is a broken environment,
    whatever the work does. A check that starts and fails is the
    work's."""
    setting = plan.front(root / "docs" / "NISSE.md")[0].get("quick_check")
    command = plan.word(setting)
    if setting and not command:
        return ["the `quick_check` of docs/NISSE.md is not one command"]
    if not command:
        return []
    # Started is enough: one still running after a minute has started.
    result, _ = ran(root, command, "begin-quick-check", limit=STARTS)
    return [plan.clean(
        f"the quick check `{command}` cannot start here: the shell ended "
        f"it with {result['exit']}, as it does for a command it cannot "
        "find or run")] if result["exit"] in (126, 127) else []


def begin(root, args):
    """Put a helper on its slice's branch, and print its brief: copied
    from the module doc, never composed."""
    step = "nisse begin"
    asked, problems = the_slice(step, args, "your first message")
    if not problems and not plan.read(root).slice(asked):
        problems = [(f"`{asked}` is no slice of this project",
                     "Give the slice your first message names, by its "
                     "module and its id, as `commands-1`")]
    if problems:
        return stop(step, problems)
    branch = repo.BRANCHES + asked
    try:
        head, built = repo.checkout(root, branch)
    except repo.Missing as error:
        return stop(step, [(
            str(error), "The run's keeper opens a slice's branch before its "
            "helper starts. Do not make the branch yourself: say that it "
            "is missing, and end your turn")])
    # Whether it is still to build is main's to say: on its own branch
    # a slice that `finish` has been run on says `landed` already.
    now = plan.read(root)
    one = now.slice(asked)
    was = plan.read(repo.At(root, f"origin/{repo.MAIN}")).slice(asked) or one
    if not one or was.state != "todo":
        ended(asked, "nothing")
        return stop(step, [(
            f"{asked} {not_todo(was)}" if one else
            f"the docs on the branch {branch} have no slice {asked}",
            "There is nothing here for you to build. Say so, and end your "
            "turn")])
    # The hooks guard the helper, and the checks start (step 2).
    broken = unhooked(root) + unstarted(root)
    if broken:
        return stop(step, [(rule, UNGUARDED) for rule in broken])
    return brief(root, asked, branch, head, built, now.named[one.module], one)


def brief(root, asked, branch, head, built, module, one):
    """A helper's brief, copied from its module doc and from what main's
    history says of its slice: the lines `begin` prints, and the same
    as data."""
    must = [file for file in ("CLAUDE.md", module.file, "docs/RULES.md")
            if docs_check.present(root / file, Path.is_file)]
    sources = module.sources if one.kind == "design" else []
    accept = dict(docs_check.sections(module.body)).get("Acceptance", "")
    accept = accept.split("\n") if accept else []
    choose = choices(root)
    looking = plan.virtual(one) and one.kind == "design"
    marks = marked_by(root, one.module) if looking else Marks(
        [], True, {}, None)
    set_by, whole = marks
    changed = [dict(slice=name, commit=marks.landed[name], **found)
               for name in set_by for found in [touched(
                   root, one.module, marks.landed[name])] if found]
    # A branch with work of its own goes on from that: its helper was
    # told of the work kept, and took it up or left it.
    kept = {} if built else parked_before(root, one, marks.since)
    lines = [
        *opening(branch, built, one, module, choose),
        *looked(one, looking, set_by, whole, changed),
        *([plan.clean(
            f"Parked before: a parking of this slice landed in "
            f"{kept['landed'][:7]}, with none of the work in hand. That "
            f"work is kept as {kept['kept'][:7]}, {kept['files']} "
            f"file{'s' * (kept['files'] != 1)} changed since it left main: "
            f"`git diff {kept['from'][:7]} {kept['kept'][:7]}` shows it.")]
          if kept else []),
        "Must-read:", *(f"  {file}" for file in must)]
    if sources:
        lines += ["Sources, on the shelf:",
                  *(f"  {plan.clean(source)}" for source in sources)]
    ahead, told = designing.brief(root, module, one, marks,
                                  SCREEN - len(lines))
    lines += ahead
    # Its heading takes a line too.
    if len(accept) > min(ROOM, SCREEN - len(lines) - 1):
        lines.append(f"Acceptance: {len(accept)} lines, too many to print "
                     f"here. They are in {module.file}, under Acceptance.")
    elif accept:
        lines += [f"Acceptance, as {module.file} has it:",
                  *(f"  {line}".rstrip() for line in accept)]
    return 0, lines, {
        "slice": asked, "module": one.module, "kind": one.kind,
        "title": one.title, "size": one.size, "branch": branch,
        "commit": head, "commits": built, "done_check": module.done_check,
        "choices": choose, "must_read": must, "sources": sources,
        "set_by": set_by, "changed": changed, "parked": kept,
        "design": told,
        "acceptance": accept}


def opening(branch, built, one, module, choose):
    """The first lines of a brief: the branch and the work on it, the
    slice, its done-check, the run's way with choices, and the defect
    that a fix puts right."""
    return [
        f"begin: on the branch {branch}" + (
            "." if built is None else ", with nothing built on it yet."
            if not built else
            f", with {built} commit{'s' * (built > 1)} of work on it "
            "already."),
        f"Slice: {plan.line(one)}",
        "Done-check: " + (NO_PROOF if one.kind == "design" else plan.clean(
            module.done_check) or "none is named"),
        f"Choices: {CHOICES[choose]}.",
        *([plan.clean(f"Defect, from {plan.QUEUE}: {one.module}: "
                      f"{one.title.rstrip('.')}. {FIXED}.")]
          if one.kind == "fix" else [])]


def looked(one, looking, set_by, whole, changed):
    """A look's lines of its brief: which landings marked its module to
    be looked over, and what each of them changed of the module's
    files. None for a slice that is no look."""
    short = "" if whole else (
        f", and perhaps earlier ones, past the newest {MARKS_BACK} changes "
        "to main's docs" if set_by else
        f" that the newest {MARKS_BACK} changes to main's docs name")
    return [
        *([plan.clean(
            f"The look: `{one.module}` is marked `review: true`, " + (
                f"by the landing of {docs_check.listed(set_by)}{short}"
                if set_by else "by no landing"
                + (short or " that main's history names"))
            + f". {LOOKING}."), f"{LOOK_MAY}."] if looking else []),
        *([f"What each landing changed of `{one.module}`'s files, as "
           "`git diff <its commit>^1 <its commit>` shows it:"] + [
            said_touched(each["slice"], each["commit"], each)
            for each in changed] if changed else [])]
