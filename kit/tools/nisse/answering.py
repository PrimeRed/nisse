"""The owner's answers: `nisse answer`, where it writes them, and
the pull request they wait in until it lands.
"""

import re
from datetime import datetime
from datetime import timezone

import docs_check
import finish
import github
import land
import plan
import pulls
import questions
import repo
import run as runs
from place import INDEX
from say import NO_ORIGIN, stop
from session import known


# nisse answer

ANSWERS = repo.BRANCHES + "answers"     # The branch the answers wait on.
ANSWER = ("Run it as `tools/nisse/nisse answer <module> \"<the question>\" "
          "<choice>`: the question, or a choice taken for review, by its "
          "words in the module's doc, and the choice as the number of the "
          "answer the owner tapped, from 1, or the owner's own words in "
          "quotes. `tools/nisse/nisse answer` alone lists what waits on the "
          "owner")
PROCESS = ("Run it as `tools/nisse/nisse answer --process \"<the "
           "proposal>\"`, with words of one of the changes the analyst "
           "proposed at the close of the last run, once the owner has said "
           "yes to it")
WRITTEN = ("The owner's answer for {module}\n\n{question}\n{answer}\n\n"
           "Written with `tools/nisse/nisse answer`.")
ANSWERED = ("The owner's answers to open questions",
            "The owner's answers to open questions of the module docs, to "
            "choices taken for review, and to the analyst's proposals, each "
            "written with `tools/nisse/nisse answer`, with the owner "
            "present. It lands between runs, with `tools/nisse/nisse land "
            "<this pull request's number> --setup`.")
# What the answers' branch may change.
ANSWERABLE = re.compile(r"docs/INDEX\.md|docs/QUEUE\.md|docs/modules/[^/]+\.md")


def kept_to_docs(branch):
    """True for a branch that only `nisse answer` or `nisse run close`
    writes, which lands with `--setup` and no one present."""
    return branch == ANSWERS or bool(re.fullmatch(
        re.escape(repo.BRANCHES) + r"close-[0-9]+", branch))


def strange(root, head):
    """What a branch of `kept_to_docs` changes besides module docs,
    the index and the queue, listed, or nothing."""
    try:
        return land.listed([path for path in repo.changed(root, head)[1]
                            if not ANSWERABLE.fullmatch(path)])
    except repo.Unrelated:
        return "what it holds, with none of main's history"


def today():
    now = datetime.now(timezone.utc)
    return f"{now.day} {now:%B} {now.year}"


def answering(root, step, name):
    """Where an answer is written: on the answers' branch where it
    holds answers that wait to land, or else on main. With it, whether
    answers wait; or, in their place, the lines that stop it."""
    main, there = repo.fetch(root), repo.remote(root, ANSWERS)
    if there:
        repo.fetch(root, ANSWERS)
    # Answers that wait to land are built on. Once they have landed,
    # the next start from main.
    waiting = bool(there) and repo.lacks(root, main, there) > 0
    if waiting and not any(pulls.of(name, ANSWERS, "open")):
        return None, False, stop(step, [(
            f"the branch {ANSWERS} holds answers that main lacks, and no "
            "open pull request carries them", "The owner closed that pull "
            "request without merging. Ask the owner: open it again on "
            f"github.com, or delete the branch {ANSWERS} there to start "
            "again from main. Then run this again")])
    if waiting:
        more = strange(root, there)
        if more:
            return None, False, stop(step, [(
                f"the branch {ANSWERS} changes {more}, and `nisse answer` "
                "writes only module docs, the index and the queue",
                "Do not land it: something else wrote there. Put it to the "
                f"owner, who deletes the branch {ANSWERS} on github.com to "
                "start again from main")])
    return (there if waiting else main), waiting, None


def between_runs(step, name):
    """The lines that stop an answer while a run is open, or nothing."""
    going = runs.Issues(name, known(name)).open()[0]
    return stop(step, [(
        f"a run is open, in issue {going['number']}, and an answer is "
        "written between runs", "What `answer` writes lands with "
        "`tools/nisse/nisse land --setup`, which lands nothing while a "
        "run is open. The run's keeper closes the run first")]) \
        if going else None


def waits(name, lines, about, written, waiting):
    """An answer's last lines, and its pull request: opened once, with
    every answer since the last landing."""
    if not written and not waiting:
        return 0, lines + ["  It is in the docs on main already."], dict(
            about, pr=None)
    pull = next(iter(pulls.of(name, ANSWERS, "open")), None)
    opened = not pull
    if opened:
        try:
            pull = pulls.create(name, ANSWERS, ANSWERED[0],
                                ANSWERED[1] + runs.SIGNED)
        except github.Refused as error:     # Opened in the meantime.
            pull = next(iter(pulls.of(name, ANSWERS, "open")), None)
            if error.status != 422 or not pull:
                raise
            opened = False
    return 0, lines + [
        f"  It waits in pull request {pull['number']}, on the branch "
        f"{ANSWERS}, with any other answer given since the last landing. "
        f"GitHub checks it once `tools/nisse/nisse land {pull['number']} "
        f"--setup` asks, and lands it when they are green. {pull['url']}"
    ], dict(about, pr=pull["number"], url=pull["url"], opened=opened)


def checked_in(root, folder, base, message):
    """Commit what an answer wrote in its own tree onto the answers'
    branch, once the docs check passes it. The commit, or the lines
    that stop it."""
    (folder / INDEX).write_bytes(plan.index(folder).encode("utf-8"))
    report, code = docs_check.report(
        docs_check.check(folder, index=plan.index), most=20)
    if code:
        return None, (1, report + [
            "answer: stopped at the docs, as the answer would leave them. "
            "Nothing was written."])
    commit = repo.made(root, repo.tree(folder), [base], repo.quiet(message))
    repo.send(root, commit, ANSWERS)
    return commit, None


def waiting_answers(root):
    """What waits on the owner's answer: each open question of the
    module docs, those that block a build first, and each choice taken
    for the owner's review."""
    step = "nisse answer"
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    base, _, stopped = answering(root, step, name)
    if stopped:
        return stopped
    now, asked, chosen = plan.read(repo.At(root, base)), [], []
    for module in now.modules:
        text = repo.At(root, base).text(module.file) or ""
        asked += [dict({"module": module.name}, **one)
                  for one in questions.waiting(text)]
        chosen += [{"module": module.name, "choice": one["choice"],
                    "why": one["why"], "considered": one["considered"]}
                   for one in questions.taken(text) if not one["answered"]]
    asked.sort(key=lambda one: not one["blocks"])
    lines = [f"answer: {len(asked)} question{'s' * (len(asked) != 1)} and "
             f"{len(chosen)} choice{'s' * (len(chosen) != 1)} taken for "
             "review wait on the owner" + ("." if asked or chosen else
                                           ": nothing waits.")]
    lines += [f"  `{one['module']}`: {one['question']}"
              + " It blocks the build." * one["blocks"] for one in asked]
    lines += [f"  `{one['module']}`, taken for review: {one['choice']}"
              for one in chosen]
    return 0, lines, {"questions": asked, "choices": chosen}


def answer_process(root, args):
    """Keep the owner's yes to one of the changes to the process that
    the analyst proposed at the close of the last run: a line under
    Ideas and discoveries in the queue, until adapt makes the change."""
    step = "nisse answer"
    words = questions.one_line(" ".join(args))
    if not words:
        return stop(step, [("it was not told which proposal the owner said "
                            "yes to", PROCESS)])
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    stopped = between_runs(step, name)
    if stopped:
        return stopped
    seen = runs.Issues(name, known(name))
    last = next(iter(seen.closed()), None)
    closing = next((one for one in reversed(
        seen.entries(last["number"]) if last else [])
        if one["event"] == "closed"), {})
    offered = runs.proposals(closing)["ask"]
    found = [one for one in offered if one.casefold() == words.casefold()] \
        or [one for one in offered if words.casefold() in one.casefold()]
    if len(found) != 1:
        return stop(step, [(
            (f"the last run, issue {last['number']}, has " if last else
             "no run has closed here, so there is ")
            + ("more than one proposal" if found else "no proposal")
            + f" \"{words[:60]}\"", "Give the proposal by its words. "
            + ("The analyst's proposals for the owner were: " + "; ".join(
                f"\"{one}\"" for one in offered) if offered else
               "The last run's analyst proposed no change to the process")
            + ". " + PROCESS)])
    proposal, number = found[0], last["number"]
    base, waiting, stopped = answering(root, step, name)
    if stopped:
        return stopped
    about = {"proposal": proposal, "run": number}
    text = repo.At(root, base).text(plan.QUEUE) or "# Queue\n"
    before = any(line.startswith(f"{proposal.rstrip('.')}. "
                                 f"{questions.proposed(number)}")
                 for line in plan.items(text, "Ideas and discoveries"))
    commit = base
    if not before:
        line = questions.accepted(proposal, number, today())
        with repo.aside(root, base) as folder:
            (folder / plan.QUEUE).write_bytes(finish.queued(
                text, line, "Ideas and discoveries").encode(
                "utf-8", "surrogateescape"))
            commit, stopped = checked_in(root, folder, base, (
                f"The owner's yes to the analyst's proposal\n\n{line}\n\n"
                "Written with `tools/nisse/nisse answer`."))
        if stopped:
            return stopped[0], stopped[1], dict(about, failed="docs")
    about.update(written=not before, commit=commit)
    return waits(name, ["answer: " + (
        "the owner's yes was written before" if before else
        "the owner's yes is written") + f" in {plan.QUEUE}, under Ideas and "
        f"discoveries: {proposal}"], about, not before, waiting)


def answer_(root, args):
    """Write the owner's answer under an open question of a module doc,
    and take the module on when no question blocks its build any more;
    or into the row of a choice taken for review. Given nothing, list
    what waits on the owner. It works on a branch of its own, and
    touches nothing in the checkout."""
    step = "nisse answer"
    if not args:
        return waiting_answers(root)
    if args[0] == "--process":
        return answer_process(root, args[1:])
    given = [questions.one_line(arg) for arg in args]
    if len(given) != 3 or not all(given):
        return stop(step, [("it was not told the module, the question and "
                            "the owner's choice, and those only", ANSWER)])
    wanted, title, choice = given
    name = github.repository(root)
    if not name:
        return stop(step, NO_ORIGIN, 3)
    stopped = between_runs(step, name)
    if stopped:
        return stopped
    base, waiting, stopped = answering(root, step, name)
    if stopped:
        return stopped
    module = plan.read(repo.At(root, base)).named.get(wanted)
    if not module:
        return stop(step, [(
            f"`{wanted}` is no module of this project", "Name the module "
            "by its doc, as `history`. `tools/nisse/nisse answer` lists what "
            "waits on the owner")])
    return answer_question(root, name, base, waiting, module, title, choice)


def answer_question(root, name, base, waiting, module, title, choice):
    """Write the owner's answer under the open question of a module doc
    that `title` names, or into the row of the choice taken for review
    that it names, on the answers' branch."""
    step = "nisse answer"
    about = {"module": module.name, "file": module.file}
    with repo.aside(root, base) as folder:
        path = folder / module.file
        text = path.read_bytes().decode("utf-8", "surrogateescape")
        question, row, stopped = asked_or_taken(step, module, text, title)
        if stopped:
            return stopped
        if row:
            return review(root, folder, base, waiting, name, module, text,
                          row, choice)
        answer, accounts, said, stopped = the_answer(step, module,
                                                     question, choice)
        if stopped:
            return stopped
        about.update(question=question["title"], answer=answer)
        before = questions.decided(question["rest"])
        if before and not before.startswith(f"{answer}, by "):
            return stop(step, [(
                f"that question is decided already: Decided: {before}",
                "An answer is written once. To change one, the owner says "
                "so, and the line in the module's doc is edited with the "
                "owner present")])
        state, dropped, commit, after = module.state, [], base, None
        if not before:
            text, state, dropped, left = with_answer(
                module, text, question, answer, accounts, said)
            after = plan.Module(module.name, module.file, *plan.parse(text))
            if after.state != state or after.connectors != left:
                return stop(step, [(
                    f"the front matter of {module.file} is not written so "
                    "that its `state` and its `connectors` can be set, each "
                    "on a line of its own", "Write `connectors` on one "
                    "line, as `connectors: [gmail]`, with the owner "
                    "present, and run it again")])
            path.write_bytes(text.encode("utf-8", "surrogateescape"))
            commit, stopped = checked_in(root, folder, base, WRITTEN.format(
                module=module.name, question=question["title"],
                answer=questions.decided(questions.named(questions.asked(
                    text), question["title"])[0]["rest"])))
            if stopped:
                return stopped[0], stopped[1], dict(about, failed="docs")
    about.update(state=state, written=not before, commit=commit,
                 connectors_removed=dropped)
    return waits(name, answered_lines(module, question, answer, state,
                                      before, after, dropped),
                 about, not before, waiting)


def asked_or_taken(step, module, text, title):
    """The open question of a module doc that `title` names, or else
    the row of the one choice taken for review that it names. Or, in
    their place, the lines that stop `answer`: it names neither, or
    more than one."""
    held = questions.asked(text)
    found = questions.named(held, title)
    rows = questions.taken(text)
    both = questions.reviewing(rows, title)
    if found and both:
        return None, None, stop(step, [(
            f"\"{title}\" is in a question of {module.file} and in a "
            "choice taken for review there", "Give more of its words, "
            "so that they stand for the one meant and not the other")])
    if not found and len(both) == 1:
        return None, both[0], None
    if len(found) != 1:
        many = found or both
        return None, None, stop(step, [(
            f"{module.file} has " + ("more than one question" if found
                                     else "more than one choice taken "
                                     "for review" if many else
                                     "no question and no choice taken "
                                     "for review") + f" \"{title}\"",
            "Give the question by its heading, or the choice by its "
            "words. " + (
                "Its questions are: " + "; ".join(
                    f"\"{one['title']}\"" for one in held)
                if held else "That doc has no question")
            + (". Its choices taken for review are: " + "; ".join(
                f"\"{one['choice']}\"" for one in rows) if rows else ""))])
    return found[0], None, None


def the_answer(step, module, question, choice):
    """The owner's answer to a question, from the choice given: the
    answer, the accounts the question asks for, and the owner's yes or
    no to them. Or, in their place, the lines that stop `answer`."""
    answer, wrong = questions.chosen(question["rest"], choice)
    if wrong:
        return None, None, None, stop(step, [(wrong, ANSWER)])
    accounts = questions.accounts(question["title"], module.connectors)
    said = questions.YES_NO.match(answer)
    if accounts and not said:
        return None, None, None, stop(step, [(
            f"the question asks for {land.accounts(accounts)}, and the "
            f"answer `{answer}` does not begin with Yes or No",
            "Give the owner's yes or no first, as `Yes` or `\"No, not "
            "yet\"`. A No takes the account out of the module's "
            "`connectors`")])
    return answer, accounts, said, None


def with_answer(module, text, question, answer, accounts, said):
    """A module doc with the owner's answer written under its question:
    the module taken on where no question blocks its build any more,
    and the accounts the owner said no to taken out of `connectors`.
    The doc, the state it gives the module, the accounts taken out, and
    those left."""
    state, dropped = module.state, []
    text = questions.answered(text, question, answer, today())
    after = plan.Module(module.name, module.file, *plan.parse(text))
    # Approved on the answer it is given, never on a `Decided:`
    # line it finds.
    if questions.blocks(question["rest"]) and not after.blocking():
        state = {"designed": "approved",
                 "parked": questions.unparked(after)}.get(state, state)
    if said and said[1].lower() == "no":
        dropped = accounts
    left = [one for one in module.connectors if one not in dropped]
    if dropped:
        text = finish.field(text, "connectors",
                            "[" + ", ".join(left) + "]")
    if state != module.state:
        text = finish.field(text, "state", state)
    if state in docs_check.APPROVED and (
            module.state == "designed"
            or not finish.DATED.fullmatch(module.approved)):
        text = finish.field(
            text, "approved",
            datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    return text, state, dropped, left


def answered_lines(module, question, answer, state, before, after,
                   dropped):
    """What `answer` says of an answer to a question: where it is
    written, what it does to the module's state, and the accounts it
    took out."""
    wanted = module.name
    lines = ["answer: " + ("written" if not before else "it was written "
                            "before") + f" under \"{question['title']}\" in "
             f"{module.file}: {answer}."]
    if state != module.state:
        lines.append(f"  `{wanted}` goes from `{module.state}` to `{state}`.")
    elif not before and state in ("designed", "parked"):
        lines.append(f"  `{wanted}` stays `{state}`: " + (
            "a question still blocks its build."
            if after.blocking() else "this question did not block its "
            "build."))
    if dropped:
        lines.append(f"  Taken out of its `connectors`: "
                     f"{docs_check.listed(dropped)}.")
    return lines


def review(root, folder, base, waiting, name, module, text, row, choice):
    """Write the owner's word on a choice taken for review into its row:
    kept, or to be changed. A change leaves a defect line in the queue,
    for a fix to put right."""
    step = "nisse answer"
    kept, answer, wrong = questions.review_answer(row, choice)
    if wrong:
        return stop(step, [(wrong, ANSWER)])
    said = "kept" if kept else "to be changed"
    about = {"module": module.name, "file": module.file,
             "choice": row["choice"], "kept": kept, "answer": answer}
    if row["answered"] and row["answered"] != said:
        return stop(step, [(
            f"that choice is answered already: {row['answered']}",
            "An answer is written once. To change one, the owner says so, "
            "and the row in the module's doc is edited with the owner "
            "present")])
    commit, before = base, bool(row["answered"])
    line = "" if kept else questions.to_change(module.name, row, answer)
    if not before:
        (folder / module.file).write_bytes(questions.reviewed(
            text, row, kept, today()).encode("utf-8", "surrogateescape"))
        if line:
            queue = folder / plan.QUEUE
            held = queue.read_bytes().decode("utf-8", "surrogateescape") \
                if queue.is_file() else "# Queue\n"
            queue.write_bytes(finish.queued(held, line).encode(
                "utf-8", "surrogateescape"))
        commit, stopped = checked_in(root, folder, base, (
            f"The owner's answer for {module.name}\n\n{row['choice']}\n"
            + ("Kept." if kept else f"To be changed: {answer}") + "\n\n"
            "Written with `tools/nisse/nisse answer`."))
        if stopped:
            return stopped[0], stopped[1], dict(about, failed="docs")
    about.update(written=not before, commit=commit, queued=line)
    return waits(name, ["answer: " + (
        "written" if not before else "it was written before")
        + f" in the row of a choice taken for review in {module.file}: "
        + ("kept." if kept else f"to be changed, to: {answer}.")] + (
        [f"  The change waits in {plan.QUEUE}, as a defect line for a fix: "
         f"{line}"] if line else []), about, not before, waiting)
