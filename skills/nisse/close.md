# Closing a run

`next` printed `close`, with its `reason`. The run ends here: what
landed stays landed, and what did not waits for the owner.

1. **Nothing more lands.** Work in hand stays on its branch, pushed.
2. `tools/nisse/nisse run close --me <your id> "<reason>"`. Run
   twice, it changes nothing and gives the same answer.
3. **Stop the wakes.** `delete_trigger` the pending check-in, and
   `unsubscribe_pr_activity` where the `close` names a `pr`.
4. **The close pull request.** Where `run close` gives a `pr`, that
   pull request writes the states of the slices this run deferred.
   It lands through the gate like any other, with `--setup`, since
   the run is closed. Its head is
   `gh api repos/<owner>/<repo>/pulls/<pr> --jq .head.sha`. Read its
   checks as main's in step 2 of assigning a run, with the head in
   place of `main`.
   - Every one has ended, none failed and one at least passed:
     `tools/nisse/nisse land <pr> --setup`. Where it answers
     `updated`, the checks run again: do as for checks still running.
   - Still running, or none yet: set the check-in ten minutes ahead,
     as the skill says, and end your turn. That wake's `next` says
     `"closed": true`, which brings you back to this step.
   - Failed, or `land` stopped: leave it open, and name it under
     Waiting below.
5. **One notification.** `PushNotification`, with `status`
   `proactive` and one line under 200 characters: the project's
   name, and whether work landed or everything waits on the owner.
   As: `Tally: the run has closed. 3 slices landed; 1 question waits
   on you.` It is the one notification of a run: send no other. An
   answer that it was not sent means the owner is here already.
6. **Tell the owner,** as your last message. What landed and what it
   cost are the landings you logged. What waits is the `held` and
   the `pr` of the `close`.

   ```
   Stopped: <the reason, in plain words>.
   Landed: <each slice that landed in this run>. All green.
   Cost: $<the sum of the costs you logged>.
   Waiting: <what is held, and by what; any pull request left open>.
   ```

   Name under Waiting each slice you logged as deferred, with its
   pull request, and the close pull request where it did not land.

## A run you closed before

A `close` that says `"closed": true` is a run you closed already.
Until you have told the owner (step 6), you are waiting on the close
pull request: run step 2 again and go on from step 4. Once you have
told the owner, delete any pending check-in, say nothing more, and
end your turn.
