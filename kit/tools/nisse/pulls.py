"""A slice's pull request, as GitHub has it.

The keeper's script opens it on the slice's branch before the helper
starts. Only a pull request from a branch of the repository itself
counts: nobody outside can push one there, so a stranger's pull
request from a copy of the repository is never taken for a slice's.
"""

import github
import plan
import repo

PAGES = 10      # The most calls for one commit's check runs.


def shaped(one, name, branch):
    """A pull request in the few words the kit uses, or nothing for
    one that is not this repository's own, from that branch to main."""
    head, base = one.get("head"), one.get("base")
    head = head if isinstance(head, dict) else {}
    home = head.get("repo") if isinstance(head.get("repo"), dict) else {}
    if type(one.get("number")) is not int or head.get("ref") != branch \
            or plan.word(home.get("full_name")).lower() != name.lower() \
            or not plan.word(head.get("sha")) \
            or not isinstance(base, dict) or base.get("ref") != repo.MAIN:
        return None
    return {"number": one["number"], "url": plan.word(one.get("html_url")),
            "head": head["sha"], "branch": branch,
            "state": "open" if one.get("state") == "open" else
            "merged" if one.get("merged_at") else "closed"}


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
                      "conclusion": run.get("conclusion")} for run in runs]}


class Seen:
    """What `nisse next` asks of GitHub about the slice in flight, and
    asks only when the decision turns on it."""

    def __init__(self, name):
        self.name = name

    def pull(self, slice_name):
        return current(self.name, repo.BRANCHES + slice_name)

    def checks(self, pull):
        return checks(self.name, pull)
