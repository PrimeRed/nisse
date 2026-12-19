"""The run's issue: `nisse run open`, `run close`, `run take`,
`log` and `report`.
"""

import json
import re

import docs_check
import finish
import github
import measure
import plan
import pulls
import repo
import report
import run as runs
from place import INDEX, on_main
from say import NO_ORIGIN, options, stop
from session import keep, known


def run_open(root, args):
    """Open the run issue, or find this keeper's run open already."""
    step = "nisse run open"
    given, pairs = options(args, "me")
    me, repo = given.get("me"), github.repository(root)
    if not me:
        return stop(step, [(
            "it was not told which session is the keeper",
            "Run it as `tools/nisse/nisse run open --me <your session id> "
            "[setting=value ...]`")])
    if not repo:
        return stop(step, NO_ORIGIN, 3)
    # Asked first: with its Issues switched off, a repository has no
    # listing of them to read.
    now, about = plan.read(root), github.call(repo)
    stopped = unopenable(step, repo, about)
    if stopped:
        return stopped
    seen = runs.Issues(repo, known(repo))
    issue, opened = seen.open()[0], False
    if issue and runs.Run(issue).keeper != me:
        return stop(step, [(
            f"a run is open already, in issue {issue['number']}, and its "
            f"keeper is {runs.Run(issue).keeper or 'not named'}",
            "One run at a time. Its own keeper closes it with `tools/nisse/"
            "nisse run close`, or the owner closes the issue by hand")])
    if not issue:
        issue, stopped = new_run(step, root, repo, seen, now, me, pairs)
        if stopped:
            return stopped
        opened = True
    it = runs.Run(issue)
    if not any(one["event"] == "opened" for one in seen.entries(it.number)):
        # Where main is now: `next` closes the run when main takes on
        # anything since that is no landing of the run's (D38).
        main = pulls.tip(repo)
        runs.write(repo, it.number, {"event": "opened", "keeper": me,
                                     **({"main": main} if main else {})})
    remind = runs.reminder(repo, about)
    lines = [f"run: {'opened' if opened else 'open already'}, as issue "
             f"{it.number}, kept by {me}. {it.url}"]
    if it.settings:
        lines.append(f"  Its settings: {runs.describe(it.settings)}.")
    if pairs and not opened:
        lines.append("  It keeps the settings it was opened with. A run's "
                     "settings do not change.")
    return 0, lines + ([remind["say"]] if remind else []), {
        "issue": it.number, "url": it.url, "opened": opened,
        "keeper": me, "settings": it.settings, "reminder": remind}


def unopenable(step, name, about):
    """The lines that stop a run issue from being opened where the
    repository has its Issues switched off, or this session may not
    write to it. Nothing where it can be opened."""
    cannot = ("its Issues are switched off" if about.get("has_issues")
              is False else "this session may not write to it" if (
                  about.get("permissions") or {}).get("push") is False
              else "")
    if not cannot:
        return None
    return stop(step, [(
        f"the run issue cannot be opened in {name}: {cannot}",
        "Only the owner can change that, on github.com, in the "
        "repository's Settings. A run's log is an issue there")], 3)


def new_run(step, root, name, seen, now, me, pairs):
    """A new run's issue, opened with the settings it was given, and the
    rest as the newest closed run that can be read had them. Or, in its
    place, the lines that stop it: settings that are wrong."""
    # As last time: as the newest closed run that can be read had it.
    last = next((runs.Run(one).settings for one in seen.closed()
                 if runs.Run(one).settings), None)
    settings, problems = runs.settle(pairs, last, list(now.named),
                                     now.defects)
    if problems:
        return None, stop(step, problems)
    issue = runs.open_issue(name, now.name, me, settings,
                            carried_over(root, seen))
    keep("run.json", json.dumps({"repo": name, "issue": issue.get("number")}))
    return issue, None


def carried_over(root, seen):
    """The cost per changed line of the project's newest landings, by
    size, as the newest closed run left it: in its closing entry, or,
    for a run closed by hand, worked out from its log."""
    last = next(iter(seen.closed()), None)
    if not last:
        return {}
    it, entries = runs.Run(last), seen.entries(last["number"])
    said = next((one["per_line"] for one in reversed(entries)
                 if one["event"] == "closed"
                 and isinstance(one.get("per_line"), dict)), None)
    return measure.carried(said, []) if said is not None else \
        measure.carried(it.per_line, report.landings(
            report.rows(entries, plan.read(root))))


CLOSE = ("Run it as `tools/nisse/nisse run close --me <your session id> "
         "\"<the reason `nisse next` gave>\"`, then any of the analyst's "
         "proposals, at most three in all, each as `queue=\"<module>: <the "
         "missing fact, with its figure>\"` or `ask=\"<the change, with its "
         "figure>\"`, and what publishing gave, as `published=\"<the "
         "link>\"`")
# What `run close` takes besides its reason: the analyst's proposals at
# the close, each once, and what publishing gave.
PROPOSED = ("queue", "ask")
MOST_PROPOSED = 3


def closing(words, project):
    """What `nisse run close` was given: the reason, the analyst's
    proposals, and what publishing gave. With what is wrong: a list of
    (rule, fix). A line for the queue names a module of the project."""
    reason, proposed, published, wrong = [], {"queue": [], "ask": []}, \
        None, []
    for word in words:
        name, mark, text = word.partition("=")
        if not mark or name not in PROPOSED + ("published",):
            reason.append(word)
            continue
        text = " ".join(plan.clean(text).split())
        if not text or name == "published" and published is not None:
            wrong.append((f"`{name}={text[:60]}` is not a field with its "
                          "value" + ", given once" * bool(text), CLOSE))
        elif name == "published":
            published = text
        elif docs_check.SLOT.search(text):
            wrong.append((f"`{name}={text[:60]}` holds a word that the docs "
                          "check reads as a gap still to fill", "Say it "
                          "without TODO, TBD, FIXME or XXX"))
        elif name == "queue" and not re.match(plan.DEFECT, text):
            wrong.append((f"the line for the queue `{text[:60]}` does not "
                          "name its module first", CLOSE))
        elif name == "queue" and re.match(plan.DEFECT, text)[1] \
                not in project.named:
            wrong.append((f"the line for the queue `{text[:60]}` names "
                          f"`{re.match(plan.DEFECT, text)[1]}`, which is no "
                          "module of this project", "Name the module the "
                          "missing fact belongs to, by its doc, as "
                          "`queue=\"store: <the fact>\"`"))
        elif text not in proposed[name]:
            proposed[name].append(text)
    if sum(map(len, proposed.values())) > MOST_PROPOSED:
        wrong.append((f"it was given {sum(map(len, proposed.values()))} "
                      "proposals, and the analyst gives at most "
                      f"{MOST_PROPOSED}", CLOSE))
    return plan.clean(" ".join(reason)).strip().rstrip("."), proposed, \
        published, wrong


def run_close(root, args):
    """Write why the run closes into its log, with the analyst's
    proposals and what publishing gave, and close its issue."""
    step = "nisse run close"
    given, words = options(args, "me")
    me, repo = given.get("me"), github.repository(root)
    reason, proposed, published, wrong = closing(words, plan.read(root))
    if not me or not reason:
        return stop(step, [(
            "it was not told " + ("why the run closes" if me else
                                  "which session is closing the run"),
            CLOSE)])
    if wrong:
        return stop(step, wrong)
    if not repo:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(repo, known(repo))
    it, stopped = closed_by(step, seen, me)
    if stopped:
        return stopped
    entries = seen.entries(it.number)
    done = [one for one in entries if one["event"] == "closed"]
    if done:        # What was written the first time stands.
        proposed, published = runs.proposals(done[0]), plan.word(
            done[0].get("published")) or None
    # A slice's size is the same in every checkout.
    found = report.rows(entries, plan.read(root))
    kept = measure.carried(it.per_line, report.landings(found))
    # The deferred slices' states, and the analyst's lines for the
    # queue, go to main in one pull request of their own, which lands
    # through the gate once the run is closed.
    deferred = [one["slice"] for one in found if one["end"] == "deferred"]
    pull = left_behind(root, repo, it.number, on_main(root), deferred,
                       proposed["queue"]) \
        if deferred or proposed["queue"] else None
    if not done:
        runs.write(repo, it.number, {
            "event": "closed", "reason": reason, "per_line": kept,
            "medians": measure.medians(kept),
            **({"proposals": proposed}
               if any(proposed.values()) else {}),
            **({"published": published} if published else {}),
            **({"pr": pull["number"]} if pull else {})})
    closed_issue(repo, seen, it)
    said = plan.clean(done[0].get("reason", "")) if done else reason
    return said_closed(it, said, it.open or not done, pull, kept, proposed,
                       published)


def closed_by(step, seen, me):
    """The run to close: the open one, or else the newest closed. Or,
    in its place, the lines that stop it: no run has been opened, or
    another session keeps it."""
    issue = seen.open()[0] or next(iter(seen.closed()), None)
    if not issue:
        return None, stop(step, [("no run has been opened here, so there "
                                  "is none to close", "Nothing needs doing. "
                                  "`tools/nisse/nisse run open` opens a "
                                  "run")])
    it = runs.Run(issue)
    if it.keeper != me:
        return it, stop(step, [(
            f"the run in issue {it.number} is kept by "
            f"{it.keeper or 'nobody its body names'}, not by {me}",
            "Only a run's keeper closes it with this command. The owner "
            "can close the issue by hand")])
    return it, None


def closed_issue(name, seen, it):
    """The run's issue closed on GitHub, and kept as the session's run
    until the listings name it as closed."""
    if it.number != seen.known:     # Until the listings name it as closed.
        keep("run.json", json.dumps({"repo": name, "issue": it.number}))
    if it.open:
        github.call(name, "PATCH", f"/issues/{it.number}",
                    {"state": "closed"})


def said_closed(it, said, changed, pull, kept, proposed, published):
    """What `run close` says of the run it closed, and the same as
    data."""
    return 0, [f"run: closed{'' if changed else ' already'}, issue "
               f"{it.number}: {said}."] + ([
        f"  What the run leaves behind it is written in pull request "
        f"{pull['number']}. Once its checks are green, it lands with "
        f"`tools/nisse/nisse land {pull['number']} --setup`. {pull['url']}"]
        if pull else []), {
        "issue": it.number, "url": it.url, "closed": changed,
        "reason": said, "pr": pull["number"] if pull else None,
        "medians": measure.medians(kept), "proposals": proposed,
        "published": published or ""}


LEFT = ("Closing run {run}\n\nWhat run {run} leaves behind it, as `nisse "
        "run close` wrote it.")
LEFT_PULL = ("What run #{run} leaves behind it.{deferred}{queue} This lands "
             "with `tools/nisse/nisse land <this pull request's number> "
             "--setup`, once the run is closed.")
DEFERRED = (" The slices it deferred: {slices}. Each one's state in its "
            "module's doc is `deferred`, and the index says so. A slice's "
            "work stays on its own pull request.")
QUEUED = (" The analyst's lines for docs/QUEUE.md, each a fact it found "
          "missing, under Defects: {lines}.")


def left_behind(root, name, number, now, deferred, lines):
    """The pull request that writes what a run leaves behind it: the
    states of its deferred slices, and the analyst's lines for the
    queue. Opened once. Nothing where main has all of it already: a
    fix or a look has no row to write its state in."""
    branch = f"{repo.BRANCHES}close-{number}"
    pull = next(iter(pulls.of(name, branch, "open")), None)
    ones = [one for one in map(now.slice, deferred)
            if one and not plan.virtual(one) and one.state == "todo"]
    lines = [line for line in lines if line not in now.defects]
    if pull or not ones and not lines:
        return pull
    listed = docs_check.listed([plan.slug(one) for one in ones]) \
        if ones else ""
    main = repo.sha(root, f"origin/{repo.MAIN}")
    with repo.aside(root, main) as folder:
        for one in ones:
            path = folder / now.named[one.module].file
            path.write_bytes(finish.landed(path.read_bytes().decode(
                "utf-8", "surrogateescape"), one.id, "deferred").encode(
                "utf-8", "surrogateescape"))
        if lines:
            path = folder / plan.QUEUE
            text = path.read_bytes().decode("utf-8", "surrogateescape") \
                if path.is_file() else "# Queue\n"
            for line in lines:
                text = finish.queued(text, line)
            path.write_bytes(text.encode("utf-8", "surrogateescape"))
        if ones:
            (folder / INDEX).write_bytes(plan.index(folder).encode("utf-8"))
        commit = repo.made(root, repo.tree(folder), [main],
                           LEFT.format(run=number))
    try:
        repo.send(root, commit, branch)
    except repo.Failed:
        if not repo.remote(root, branch):
            raise               # Pushed before: that one is opened.
    said = LEFT_PULL.format(
        run=number, deferred=DEFERRED.format(slices=listed) * bool(ones),
        queue=QUEUED.format(lines="; ".join(
            f"`{line}`" for line in lines)) * bool(lines))
    try:
        return pulls.create(name, branch, f"Closing run {number}" + (
            f": deferred {listed}" if ones else ""), said + runs.SIGNED)
    except github.Refused as error:     # Opened in the meantime.
        pull = next(iter(pulls.of(name, branch, "open")), None)
        if error.status != 422 or not pull:
            raise
        return pull


def run_take(root, args):
    """Write this session in as the keeper of the open run."""
    step = "nisse run take"
    given, rest = options(args, "me")
    me, repo = given.get("me"), github.repository(root)
    if not me or rest:
        return stop(step, [(
            "it was not told which session takes the run over, or was told "
            "more than that", "Run it as `tools/nisse/nisse run take --me "
            "<your session id>`, on the owner's word")])
    if not repo:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(repo, known(repo))
    issue = seen.open()[0]
    it = runs.Run(issue) if issue else None
    if not it or not it.settings:
        return stop(step, [(
            f"the run in issue {it.number} cannot be read: its body is not "
            "what `nisse run open` wrote" if it else
            "no run is open, so there is none to take over",
            "The owner closes that issue by hand, and a new run is opened "
            "with `tools/nisse/nisse run open`" if it else
            "A run is opened with `tools/nisse/nisse run open`, on the "
            "owner's word")])
    took = it.keeper != me
    if took:
        github.call(repo, "PATCH", f"/issues/{it.number}",
                    {"body": runs.handed(issue.get("body"), me)})
    # The entry is written last, and by a second call where the first
    # was cut short before it.
    last = next((plan.word(one.get("keeper")) for one in reversed(
        seen.entries(it.number)) if one["event"] in ("opened", "taken")), "")
    if last != me:
        runs.write(repo, it.number, {"event": "taken", "keeper": me,
                                     "from": it.keeper if took else last})
    was = it.keeper if took else last if last != me else ""
    return 0, [f"run: issue {it.number} is kept by {me}"
               + (f" now, and by {was} no longer. That session's `next` "
                  "and `land` are refused from here on." if took else
                  " already.") + f" {it.url}"], {
        "issue": it.number, "url": it.url, "keeper": me, "taken": took,
        "from": was, "settings": it.settings}


def log(root, args):
    """Append one entry to the open run's issue."""
    entry, problems = runs.entry(args[0] if args else "", args[1:],
                                 plan.read(root))
    repo = github.repository(root)
    if problems:
        return stop("nisse log", problems)
    if not repo:
        return stop("nisse log", NO_ORIGIN, 3)
    seen = runs.Issues(repo, known(repo))
    issue = seen.open()[0]
    if not issue:
        return stop("nisse log", [(
            "no run is open, so there is no log to write to",
            "An entry belongs to an open run. `tools/nisse/nisse status` "
            "says whether one is open")])
    before = [runs.bare(one) for one in seen.entries(issue["number"])]
    # A helper is priced once, whichever entry carried its cost.
    mine = next((one for one in report.slices(before)
                 if one["slice"] == entry.get("slice")), None)
    if entry["event"] == "priced" and not mine:
        return stop("nisse log", [(
            f"the run's log names no helper of {entry['slice']} to price",
            "Price the helper of a slice that `tools/nisse/nisse next` "
            "named in this run, with the cost its session gives")])
    # Run twice, it writes once. A run is told to stop once.
    written = entry not in before[-1:] and not (
        entry["event"] == "stop"
        and any(one["event"] == "stop" for one in before)) and not (
        entry["event"] == "priced"
        and mine["priced"] >= len(mine["helpers"]))
    if written:
        runs.write(repo, issue["number"], entry)
    return 0, [f"log: {'written to' if written else 'already in'} issue "
               f"{issue['number']}: {runs.say(entry)}"], {
        "issue": issue["number"], "written": written, "entry": entry}


REPORT = ("Run it as `tools/nisse/nisse report` for the open run or the "
          "last one, `tools/nisse/nisse report --run <its issue's number>` "
          "for another, or `tools/nisse/nisse report --all` for every run")


def report_(root, args):
    """What runs cost, added up from their logs: the open run, or the
    last one, or the run asked for, or every run."""
    step = "nisse report"
    every = "--all" in args
    given, rest = options([arg for arg in args if arg != "--all"], "run")
    asked = given.get("run")
    if rest or asked is not None and (every or not plan.whole(asked)):
        return stop(step, [((f"`{plan.clean(rest[0])}` is no argument of "
                             "its" if rest else "it was told more than one "
                             "run to add up" if every else
                             f"`--run` is `{asked}`, and no issue's number"),
                            REPORT)])
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    seen = runs.Issues(name, known(name))
    going = seen.open()[0]
    if asked is not None:
        chosen = [seen.read(int(asked))]
        if not chosen[0]:
            return stop(step, [(f"issue {asked} is no run of the nisse's",
                                "Give the number of an issue labelled "
                                f"`{runs.LABEL}`. " + REPORT)])
    else:
        closed = seen.closed()
        chosen = ([going] if going else []) + (
            closed if every else closed[:1] * (not going))
    # The keeper's checkout is not brought up to date: what is built
    # is what main says.
    now, found, looked, begun, helpers = on_main(root), [], [], False, []
    for issue in chosen:
        entries = seen.entries(issue["number"])
        found += report.rows(entries, now, issue["number"])
        looked += report.looks(entries)
        helpers += report.figured(entries, now)
        begun |= issue is chosen[0] and any(
            entry["event"] == "publishing" for entry in entries)
    # The medians the newest of them gives the run after it.
    newest = chosen[0] if chosen else None
    kept = measure.carried(runs.Run(newest).per_line, report.landings(
        [one for one in found if one["run"] == newest["number"]])) \
        if newest else {}
    # The ceilings are as the newest run held its helpers to them, and
    # the one on one output as main's docs set it now.
    ceilings = measure.beside(helpers, runs.Run(newest).per_line,
                              now.largest) if newest else []
    said = dict({"runs": [issue["number"] for issue in chosen]},
                **report.total(found, now, kept, looked, ceilings),
                publishing=begun)
    if not chosen:
        return 0, ["report: no run has been opened here, so there is "
                   "nothing to add up."], said
    which = (f"every run, {len(chosen)} in all" if every else
             f"run {newest['number']}, " + (
                 "open" if newest.get("state") == "open" else "closed"))
    return 0, report.lines(said, which), said
