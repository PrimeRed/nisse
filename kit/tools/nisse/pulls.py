"""A slice's pull request, as GitHub has it.

The keeper's script opens it on the slice's branch before the helper
starts. Only a pull request from a branch of the repository itself
counts: nobody outside can push one there, so a stranger's pull
request from a copy of the repository is never taken for a slice's.
"""

import re

import github
import plan
import repo

PAGES = 10      # The most calls for one commit's check runs.
FILES = 30      # And for one pull request's files: GitHub lists 3,000.
# The run of GitHub Actions a check belongs to, in the check's own link.
RUN = re.compile(r"/actions/runs/(\d+)(?:/|$)")


def shaped(one, name, branch=None):
    """A pull request in the few words the kit uses, or nothing for
    one that is not this repository's own, from that branch to main.
    With no branch named, any branch of the repository's own counts."""
    head, base = one.get("head"), one.get("base")
    head = head if isinstance(head, dict) else {}
    home = head.get("repo") if isinstance(head.get("repo"), dict) else {}
    if type(one.get("number")) is not int \
            or not plan.word(head.get("ref")) \
            or head.get("ref") != (branch or head.get("ref")) \
            or plan.word(home.get("full_name")).lower() != name.lower() \
            or not plan.word(head.get("sha")) \
            or not isinstance(base, dict) or base.get("ref") != repo.MAIN:
        return None
    state = ("open" if one.get("state") == "open" else
             "merged" if one.get("merged_at") else "closed")
    can = one.get("mergeable")
    return {"number": one["number"], "url": plan.word(one.get("html_url")),
            "head": head["sha"], "branch": head["ref"], "state": state,
            "body": plan.word(one.get("body")),
            "conflicts": (not can) if isinstance(can, bool) else None,
            "merged": plan.word(one.get("merge_commit_sha"))
            if state == "merged" else "",
            "files": one["changed_files"]
            if type(one.get("changed_files")) is int else None}


def of(name, branch, state="all"):
    """The pull requests of a branch, the newest first."""
    found = github.pages(
        name, "/pulls", most=1, state=state, sort="created",
        direction="desc", head=f"{name.split('/')[0]}:{branch}")
    return [one for one in (shaped(each, name, branch) for each in found)
            if one]


def current(name, branch):
    """The open pull request of a branch. With none open, the newest
    that was. With none at all, nothing."""
    found = of(name, branch)
    return next((one for one in found if one["state"] == "open"),
                found[0] if found else None)


def create(name, branch, title, body):
    """Open the pull request of a branch, into main."""
    made = github.call(name, "POST", "/pulls", {
        "title": title, "head": branch, "base": repo.MAIN, "body": body})
    return shaped(made, name, branch) or {
        "number": made.get("number"), "url": plan.word(made.get("html_url")),
        "head": "", "branch": branch, "state": "open"}


def read(name, number):
    """A pull request by its number, with what a listing leaves out:
    its text, whether it conflicts with main, the commit that merged
    it and how many files it changes. Nothing for a number that is no
    pull request of the repository's own into main."""
    try:
        about = github.call(name, "GET", f"/pulls/{number}")
    except github.Refused as error:
        if error.status != 404:
            raise
        return None
    return shaped(about, name)


def files(name, number):
    """The files a pull request changes: each with its path, the path
    it had before where it was renamed, and the lines it loses."""
    return [{"path": plan.word(one.get("filename")),
             "was": plan.word(one.get("previous_filename")),
             "deletions": one["deletions"]
             if type(one.get("deletions")) is int else 0}
            for one in github.pages(name, f"/pulls/{number}/files",
                                    most=FILES)]


def write(name, number, body):
    """Put a new text on a pull request."""
    github.call(name, "PATCH", f"/pulls/{number}", {"body": body})


def update(name, number, head):
    """Have GitHub bring a pull request's branch up to date with main,
    while its head is still the commit `head`."""
    github.call(name, "PUT", f"/pulls/{number}/update-branch",
                {"expected_head_sha": head})


def merge(name, number, head):
    """Merge a pull request, with its head commit as the guard: GitHub
    refuses when anything was pushed since. Gives the commit main gets."""
    said = github.call(name, "PUT", f"/pulls/{number}/merge", {"sha": head})
    return plan.word(said.get("sha"))


def ran(name, runs, step):
    """True when a run of GitHub Actions behind one of a commit's
    checks ran the step named `step`, and it passed."""
    for number in dict.fromkeys(run["run"] for run in runs if run["run"]):
        said = github.call(name, "GET", f"/actions/runs/{number}/jobs",
                           per_page=100)
        jobs = said.get("jobs")
        for job in jobs if isinstance(jobs, list) else []:
            steps = job.get("steps") if isinstance(job, dict) else None
            for one in steps if isinstance(steps, list) else []:
                if isinstance(one, dict) and one.get("name") == step \
                        and one.get("conclusion") == "success":
                    return True
    return False


def checks(name, pull):
    """What the checks on a pull request's head commit say, and
    whether GitHub says it conflicts with main: yes, no, or nothing
    while GitHub has not worked it out."""
    about = github.call(name, "GET", f"/pulls/{pull['number']}")
    can = about.get("mergeable")
    runs = []
    for page in range(1, PAGES + 1):    # A hundred to a call.
        said = github.call(name, "GET",
                           f"/commits/{pull['head']}/check-runs",
                           per_page=100, page=page)
        got, total = said.get("check_runs"), said.get("total_count")
        got = got if isinstance(got, list) else []
        runs += [run for run in got if isinstance(run, dict)]
        if not got or type(total) is not int or len(runs) >= total:
            break
    return {"conflicts": (not can) if isinstance(can, bool) else None,
            "runs": [{"name": plan.clean(plan.word(run.get("name"))),
                      "status": run.get("status"),
                      "conclusion": run.get("conclusion"),
                      "run": actions(run)} for run in runs]}


def actions(run):
    """The number of the run of GitHub Actions a check belongs to, or
    nothing for a check that another app made."""
    app = run.get("app")
    found = RUN.search(plan.word(run.get("details_url")))
    return found[1] if found and isinstance(app, dict) \
        and app.get("slug") == "github-actions" else ""


class Seen:
    """What `nisse next` asks of GitHub about the slice in flight, and
    asks only when the decision turns on it."""

    def __init__(self, name):
        self.name = name

    def pull(self, slice_name):
        return current(self.name, repo.BRANCHES + slice_name)

    def checks(self, pull):
        return checks(self.name, pull)
