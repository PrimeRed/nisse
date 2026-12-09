# Recorded answers from GitHub

Real answers from GitHub's REST API, through `gh api` in a cloud
session, for the toolkit's unit tests. Recorded on 8 December 2026
from `PrimeRed/nisse-test`, apart from those marked "this
repository". Each path follows `/repos/{owner}/{repo}`. What was
seen while recording is in
[`../../trials/spikes/NOTES.md`](../../trials/spikes/NOTES.md), S2.

| File | The call | What it shows |
|---|---|---|
| `actions-runs-list.json` | `GET /actions/runs` | one workflow run, green, on `main` |
| `branches-list.json` | `GET /branches?per_page=100` | every branch with its head commit; one of them is the branch of a merged pull request, left behind |
| `check-runs-green.json` | `GET /commits/{sha}/check-runs` | one check run, completed, `success` |
| `check-runs-red.json` | `GET /commits/{sha}/check-runs` | the same commit earlier: completed, `failure` |
| `check-runs-after-update.json` | `GET /commits/{sha}/check-runs` | the new head commit after `update-branch`, with a run of its own: completed, `failure` |
| `check-runs-queued.json` | `GET /commits/{sha}/check-runs` | seconds after a push: `queued`, with no `conclusion` yet (this repository) |
| `check-runs-in-progress.json` | `GET /commits/{sha}/check-runs` | a little later: `in_progress`, still with no `conclusion` (this repository) |
| `check-runs-none.json` | `GET /commits/{sha}/check-runs` | a commit CI never ran on: an empty list (this repository) |
| `collaborator-permission.json` | `GET /collaborators/{login}/permission` | what an account may do in the repository: here the owner, with `admin` |
| `issue-create.json` | `POST /issues` | the run issue, opened with the `nisse-run` label |
| `issue-get.json` | `GET /issues/{n}` | the run issue read by its number, closed |
| `issue-close.json` | `PATCH /issues/{n}` | the run issue, closed |
| `issue-comment-create.json` | `POST /issues/{n}/comments` | one entry, written as the owner's account |
| `issue-comments-list.json` | `GET /issues/{n}/comments` | the entries, each with its `author_association` |
| `issues-by-label.json` | `GET /issues?labels=nisse-run&state=open` | asked straight after creating: empty, because a listing by label lags |
| `issues-by-label-closed.json` | `GET /issues?labels=nisse-run&state=closed` | one closed run |
| `label-create.json` | `POST /labels` | the `nisse-run` label |
| `merge-ok.json` | `PUT /pulls/{n}/merge` | merged, with the head commit's hash as the guard |
| `merge-stale-sha.json` | `PUT /pulls/{n}/merge` | refused with 409: the hash given was no longer the head |
| `pull-get.json` | `GET /pulls/{n}` | open, `mergeable` true, `mergeable_state` clean |
| `pulls-create.json` | `POST /pulls` | just opened: `mergeable` not worked out yet |
| `pull-files.json` | `GET /pulls/{n}/files` | the files a pull request changes |
| `pulls-list-open.json` | `GET /pulls?state=open` | none open: an empty list |
| `pulls-list-closed.json` | `GET /pulls?state=closed&per_page=1` | the list form of a pull request |
| `ref-get.json` | `GET /git/ref/heads/main` | the commit a branch is at, here `main` (recorded 9 December) |
| `repo-get.json` | `GET` on `/repos/{owner}/{repo}` itself | the repository, with `delete_branch_on_merge` off |
| `rerun-failed-jobs.json` | `POST /actions/runs/{id}/rerun-failed-jobs` | an empty object |
| `run-after-rerun.json` | `GET /actions/runs/{id}` | the run after its rerun: attempt 2, green |
| `run-jobs-green.json` | `GET /actions/runs/{id}/jobs` | the steps `nisse check` and `nisse done-checks`, both green |
| `run-jobs-red.json` | `GET /actions/runs/{id}/jobs` | `nisse check` failed and `nisse done-checks` skipped |
| `update-branch.json` | `PUT /pulls/{n}/update-branch` | accepted; the head commit changes and CI runs again |
