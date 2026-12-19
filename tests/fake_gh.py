"""A stand-in for `gh`, for the toolkit's tests.

It answers the REST calls the kit makes from a state kept in the file
FAKE_GH names, and shapes each answer on GitHub's own, as recorded in
fixtures/api/. It notes every call it is given, and what was sent.
With no state it fails, so that no test reaches the real GitHub.
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qsl

API = Path(__file__).resolve().parent.parent / "fixtures" / "api"

# The state a test starts from, where it says nothing else.
START = {
    "repo": "tally/tally", "delete_branch_on_merge": True,
    "has_issues": True, "push": True, "labels": [], "issues": [],
    "comments": {}, "branches": [], "pulls": [], "permissions": {},
    "checks": {}, "steps": {}, "git": "", "slow": False, "racing": False,
    "lag": 0, "down": "", "refuse": {}, "calls": [], "sent": [], "ticks": 0, "clock": 0}
LONGEST = 65536     # The most characters GitHub takes in a body.


def recorded(name):
    return json.loads((API / f"{name}.json").read_text(encoding="utf-8"))


def stamp(state):
    """A time of GitHub's: now, as GitHub tells it, and no two the
    same. The kit sets what GitHub wrote against the real time, so a
    time fixed here would one day be long ago."""
    state["ticks"] += 1
    state["clock"] = max(int(time.time()), state.get("clock", 0) + 1)
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(state["clock"]))


def issue(state, one):
    """An issue in the form GitHub gives."""
    shaped = recorded("issue-create")
    label = recorded("label-create")
    shaped.update(
        number=one["number"], title=one["title"], body=one["body"],
        state=one["state"], closed_at=one.get("closed_at"),
        created_at=one.get("created_at", ""),
        author_association=one.get("author_association", "OWNER"),
        labels=[dict(label, name=name) for name in one["labels"]],
        html_url=f"https://github.com/{state['repo']}/issues/"
                 f"{one['number']}")
    shaped["user"] = dict(shaped["user"], login=one.get("login", "owner"))
    if one.get("pull_request"):
        shaped["pull_request"] = {"merged_at": None}
    return shaped


def comment(one):
    """A comment in the form GitHub gives."""
    shaped = recorded("issue-comment-create")
    shaped.update(id=one["id"], body=one["body"], created_at=one["at"],
                  author_association=one.get("author_association", "OWNER"))
    shaped["user"] = dict(shaped["user"], login=one.get("login", "owner"))
    return shaped


def head(state, one):
    """The head commit of a pull request. While it is open that is the
    commit of its branch, where the test gave GitHub a repository of
    git's to hold the branches. Once closed it is the commit the test
    names, or the branch's where it names none."""
    if one.get("says"):         # A moment behind its own branch.
        return one["says"]
    if state["git"] and (one.get("state") == "open" or not one.get("sha")):
        run = subprocess.run(
            ["git", "--git-dir", state["git"], "rev-parse", "--verify",
             "--quiet", f"refs/heads/{one['ref']}"],
            capture_output=True, text=True)
        return run.stdout.strip() or one.get("sha", "")
    return one.get("sha", "")


def git(state, *args, ok=(0,)):
    """What a git command prints, in the repository GitHub holds."""
    who = {f"GIT_{role}_{part}": value
           for role in ("AUTHOR", "COMMITTER")
           for part, value in (("NAME", "GitHub"),
                               ("EMAIL", "noreply@github.com"))}
    run = subprocess.run(["git", "--git-dir", state["git"], *args],
                         capture_output=True, text=True,
                         env=dict(os.environ, **who))
    if run.returncode not in ok:
        raise SystemExit(f"fake gh: git {args[0]}: {run.stderr}")
    return run.stdout.strip() if not run.returncode else ""


def merged(state, onto, other, message):
    """A merge commit of two branches, with `onto` its first parent, or
    nothing where they conflict."""
    tree = git(state, "merge-tree", "--write-tree", f"refs/heads/{onto}",
               f"refs/heads/{other}", ok=(0, 1)).split("\n")[0]
    return tree and git(state, "commit-tree", tree, "-p",
                        f"refs/heads/{onto}", "-p", f"refs/heads/{other}",
                        "-m", message)


def ours(state, text):
    """An address of GitHub's, as this repository would have it."""
    return re.sub(r"github\.com/[\w.-]+/[\w.-]+/", f"github.com/"
                  f"{state['repo']}/", text)


def pull(state, one, form):
    """A pull request in the form GitHub gives: in a listing, read by
    its number, or just opened. A test may say it comes from a copy of
    the repository (`fork`) or aims at another branch (`base`)."""
    shaped = recorded(form)
    shaped = dict(shaped[0] if isinstance(shaped, list) else shaped)
    home = one.get("fork", state["repo"])
    shaped.update(
        number=one["number"], state=one.get("state", "closed"),
        title=one.get("title", ""), body=one.get("body", ""),
        html_url=f"https://github.com/{state['repo']}/pull/{one['number']}",
        merged_at="2026-12-08T17:20:38Z" if one.get("merged") else None,
        head=dict(shaped["head"], ref=one["ref"], sha=head(state, one),
                  label=f"{home.split('/')[0]}:{one['ref']}",
                  repo=dict(shaped["head"]["repo"], full_name=home)),
        base=dict(shaped["base"], ref=one.get("base", "main")))
    if "mergeable" in shaped:       # A listing does not say.
        shaped.update(merged=bool(one.get("merged")), mergeable=one.get(
            "mergeable", None if form == "pulls-create" else True),
            merge_commit_sha=one.get("merge_commit_sha"))
    return shaped


def answer(state, method, path, query, sent):
    """The status and the body of GitHub's answer to one call."""
    numbered = re.fullmatch(r"/issues/(\d+)(/comments)?", path)
    found = numbered and next((one for one in state["issues"] if one[
        "number"] == int(numbered[1])), None)
    if (method, path) == ("GET", ""):
        about = recorded("repo-get")
        about.update(
            full_name=state["repo"], has_issues=state["has_issues"],
            delete_branch_on_merge=state["delete_branch_on_merge"],
            permissions=dict(about["permissions"], push=state["push"]))
        if state["delete_branch_on_merge"] is None:     # Not ours to see.
            del about["delete_branch_on_merge"]
        return 200, about
    if method == "GET" and path.startswith("/collaborators/"):
        login = re.fullmatch(r"/collaborators/([\w-]+)/permission", path)[1]
        said = recorded("collaborator-permission")
        level = state["permissions"].get(login, "read")
        return 200, dict(said, permission=level, role_name=level,
                         user=dict(said["user"], login=login))
    if "/issues" in path and not state["has_issues"]:
        return 410, {"message": "Issues are disabled for this repo"}
    if sent and len(sent.get("body", "")) > LONGEST:
        return 422, {"message": "Validation Failed"}
    if method == "GET" and path.startswith("/labels/"):
        if path[8:] in state["labels"]:
            return 200, dict(recorded("label-create"), name=path[8:])
    elif (method, path) == ("POST", "/labels"):
        if sent["name"] in state["labels"]:
            return 422, {"message": "Validation Failed"}
        state["labels"].append(sent["name"])
        return 201, dict(recorded("label-create"), **sent)
    elif (method, path) == ("GET", "/issues"):
        # A listing lags: it is some calls behind what was opened or
        # closed, and gives an issue as it was.
        listed = [dict(one, state=one["was"]) if one.get("until", 0) > len(
            state["calls"]) else one for one in state["issues"]]
        listed = [one for one in listed
                  if one["state"] == query.get("state", "open")
                  and query.get("labels", "") in [""] + one["labels"]]
        listed.sort(key=lambda one: one["number"],
                    reverse=query.get("direction", "desc") == "desc")
        return 200, [issue(state, one) for one in listed]
    elif (method, path) == ("POST", "/issues"):
        number = max([one["number"] for one in state["issues"]]
                     + [one["number"] for one in state["pulls"]] + [0]) + 1
        state["issues"].append({
            "number": number, "title": sent["title"], "body": sent["body"],
            "state": "open", "created_at": stamp(state),
            "labels": sent.get("labels", []) if state["push"] else [],
            "was": "not there", "until": len(state["calls"]) + state["lag"]})
        state["labels"] += [name for name in sent.get("labels", [])
                            if name not in state["labels"]]
        return 201, issue(state, state["issues"][-1])
    elif found and numbered[2] and method == "GET":
        return 200, [comment(one) for one in state["comments"].get(
            numbered[1], [])]
    elif found and numbered[2] and method == "POST":
        state["comments"].setdefault(numbered[1], []).append({
            "id": 7000 + state["ticks"], "body": sent["body"],
            "at": stamp(state)})
        return 201, comment(state["comments"][numbered[1]][-1])
    elif found and method == "GET":
        return 200, issue(state, found)
    elif found and method == "PATCH":
        found.update(sent, was=found["state"],
                     until=len(state["calls"]) + state["lag"])
        if sent.get("state") == "closed":
            found["closed_at"] = stamp(state)
        return 200, issue(state, found)
    elif (method, path) == ("GET", "/branches"):
        shaped = recorded("branches-list")[0]
        return 200, [dict(shaped, name=one["name"], commit=dict(
            shaped["commit"], sha=one["sha"])) for one in state["branches"]]
    elif (method, path) == ("GET", "/pulls"):
        # A listing lags: a pull request a test hides is left out of
        # that many listings.
        asked = query.get("state", "open")
        hidden = [one for one in state["pulls"] if one.get("hidden", 0) > 0]
        for one in hidden:
            one["hidden"] -= 1
        listed = [pull(state, one, "pulls-list-closed")
                  for one in state["pulls"] if one not in hidden
                  and asked in ("all", one.get("state", "closed"))]
        listed = [one for one in listed if query.get("head") in (
            None, one["head"]["label"])]
        listed.sort(key=lambda one: one["number"],
                    reverse=query.get("direction", "desc") == "desc")
        return 200, listed
    elif (method, path) == ("POST", "/pulls"):
        there = not state["git"] or head(state, {
            "ref": sent["head"], "state": "open"})
        if not there or any(one["ref"] == sent["head"] and one.get(
                "state") == "open" for one in state["pulls"]):
            return 422, {"message": "Validation Failed"}
        state["pulls"].append({
            "number": max([one["number"] for one in state["issues"]]
                          + [one["number"] for one in state["pulls"]]
                          + [0]) + 1,
            "ref": sent["head"], "base": sent["base"], "state": "open",
            "merged": False, "title": sent["title"], "body": sent["body"]})
        return 201, pull(state, state["pulls"][-1], "pulls-create")
    elif re.fullmatch(r"/pulls/\d+(/merge|/update-branch)?", path):
        found = [one for one in state["pulls"]
                 if one["number"] == int(path.split("/")[2])]
        if not found:
            return 404, {"message": "Not Found", "status": "404"}
        one, last = found[0], path.split("/")[-1]
        if method == "GET" and last.isdigit():
            return 200, pull(state, one, "pull-get")
        if method == "PATCH" and last.isdigit():
            one.update({key: sent[key] for key in ("title", "body")
                        if key in sent})
            return 200, pull(state, one, "pull-get")
        if method == "PUT" and last == "merge":
            # GitHub merges a red pull request without complaint. It
            # refuses one that is closed, one whose head is not the
            # commit named, and one that conflicts.
            if one.get("state") != "open":
                return 405, {"message": "Pull Request is not mergeable"}
            if sent.get("sha") != head(state, one):
                return 409, recorded("merge-stale-sha")
            if state["racing"]:     # Main moves on under the merge.
                main = f"refs/heads/{one.get('base', 'main')}"
                git(state, "update-ref", main, git(
                    state, "commit-tree", f"{main}^{{tree}}", "-p", main,
                    "-m", "Another landing"))
                return 405, {"message": "Base branch was modified. Review "
                             "and try the merge again."}
            made = merged(state, one.get("base", "main"), one["ref"],
                          "\n\n".join(sent[key] for key in (
                              "commit_title", "commit_message")
                              if key in sent) or "Merge")
            if not made:
                return 405, {"message": "Pull Request is not mergeable"}
            one.update(sha=head(state, one), state="closed", merged=True,
                       merge_commit_sha=made)
            git(state, "update-ref", f"refs/heads/{one.get('base', 'main')}",
                made)
            return 200, dict(recorded("merge-ok"), sha=made)
        if method == "PUT" and last == "update-branch":
            # Accepted, and done a moment later: at once, here, unless
            # a test says GitHub is slow.
            if sent.get("expected_head_sha", head(state, one)) != head(
                    state, one):
                return 422, {"message": "expected head sha didn't match "
                             "current head ref."}
            made = merged(state, one["ref"], one.get("base", "main"),
                          f"Merge branch 'main' into {one['ref']}")
            if not made:
                return 422, {"message": "merge conflict between base and "
                             "head"}
            if not state["slow"]:
                git(state, "update-ref", f"refs/heads/{one['ref']}", made)
            return 202, recorded("update-branch")
    elif method == "GET" and path.startswith("/git/ref/heads/"):
        # A branch's commit, where the test gave GitHub a repository.
        ref = path[len("/git/ref/heads/"):]
        sha = state["git"] and head(state, {"ref": ref, "state": "open"})
        if sha:
            said = recorded("ref-get")
            return 200, dict(said, ref=f"refs/heads/{ref}",
                             object=dict(said["object"], sha=sha))
    elif method == "GET" and re.fullmatch(r"/commits/\w+/check-runs", path):
        # A test gives a commit's check runs, or names a recorded answer.
        held = state["checks"].get(path.split("/")[2], [])
        if isinstance(held, str):
            said = recorded(held)
            for run in said["check_runs"]:
                run.update(details_url=ours(state, run["details_url"]),
                           head_sha=path.split("/")[2])
            return 200, said
        shaped = recorded("check-runs-green")["check_runs"][0]
        runs = [dict(shaped, **dict({
            "head_sha": path.split("/")[2],
            "details_url": ours(state, shaped["details_url"])}, **one))
            for one in held]
        size, page = (int(query.get(name, default)) for name, default
                      in (("per_page", 30), ("page", 1)))
        return 200, {"total_count": len(runs),
                     "check_runs": runs[(page - 1) * size:page * size]}
    elif method == "GET" and re.fullmatch(r"/actions/runs/\d+/jobs", path):
        # One job for each commit that was checked. Its steps ended as
        # recorded, or as a test says for that commit: a step by its
        # name, and nothing for one the workflow does not have.
        said, jobs = recorded("run-jobs-green"), []
        for commit in state["checks"]:
            ends = state["steps"].get(commit, {})
            job = dict(said["jobs"][0], head_sha=commit,
                       run_id=int(path.split("/")[3]))
            job["steps"] = [
                dict(step, conclusion=ends.get(step["name"],
                                               step["conclusion"]))
                for step in job["steps"]
                if ends.get(step["name"], "") is not None]
            jobs.append(job)
        return 200, {"total_count": len(jobs), "jobs": jobs}
    return 404, {"message": "Not Found", "status": "404"}


def main(argv):
    file = os.environ.get("FAKE_GH", "")
    if not os.path.isfile(file):
        sys.stderr.write("fake gh: no test set GitHub up for `gh "
                         + " ".join(argv) + "`\n")
        return 97
    with open(file, encoding="utf-8") as kept:
        state = dict(START, **json.load(kept))
    method, url, sent, args = "GET", "", None, list(argv[1:])
    while args:
        arg = args.pop(0)
        if arg == "--method":
            method = args.pop(0)
        elif arg == "--input":
            sent = json.loads(sys.stdin.buffer.read().decode("ascii"))
            args.pop(0)
        else:
            url = arg
    path, _, query = url.partition("?")
    query = dict(parse_qsl(query))
    known = argv[:1] == ["api"] and path.startswith(f"repos/{state['repo']}")
    path = path[len(f"repos/{state['repo']}"):] if known else path
    state["calls"].append(f"{method} {path}" + (
        "?" + url.partition("?")[2]) * bool(query) if known
        else "gh " + " ".join(argv))
    if sent is not None:
        state["sent"].append([f"{method} {path}", sent])
    status, body = 0, None
    if state["down"]:
        sys.stderr.write(state["down"] + "\n")
    elif f"{method} {path}" in state["refuse"]:
        status, said = state["refuse"][f"{method} {path}"]
        body = {"message": said, "status": str(status)} if said else None
    elif known:
        status, body = answer(state, method, path, query, sent)
        if isinstance(body, list):          # A page of a listing.
            size, page = (int(query.get(name, default)) for name, default
                          in (("per_page", 30), ("page", 1)))
            body = body[(page - 1) * size:page * size]
    else:
        status, body = 404, {"message": "Not Found", "status": "404"}
    with open(file, "w", encoding="utf-8") as kept:
        json.dump(state, kept)
    if body is not None:
        sys.stdout.write(json.dumps(body))
    if status >= 400:       # As `gh` words it, with GitHub's reason or none.
        sys.stderr.write(f"gh: {body['message']} (HTTP {status})\n" if body
                         else f"gh: HTTP {status}\n")
    return 0 if 200 <= status < 400 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
