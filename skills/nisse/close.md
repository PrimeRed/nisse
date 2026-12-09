# Closing a run

`next` printed `close`, with its `reason`. The run ends here: what
landed stays landed, and what did not waits for the owner.

1. **Nothing more lands.** Work in hand stays on its branch, pushed.
2. `tools/nisse/nisse run close --me <your id> "<reason>"`. Run
   again, it changes nothing more and gives the same `pr`. Where it
   says the run is kept by another session, the run is not yours to
   close: do as the skill says for that, and stop here.
3. **Stop the wakes.** `delete_trigger` the pending check-in, and
   `unsubscribe_pr_activity` where the `close` names a `pr`.
4. **The close pull request.** Where `run close` gives a `pr`, that
   pull request writes the states of the slices this run deferred.
   It lands through the gate like any other, with `--setup`, since
   the run is closed. This gives its head and when it was opened:
   `gh api repos/<owner>/<repo>/pulls/<pr> --jq '[.head.sha, .created_at]'`.
   Read the head's checks as main's in step 2 of assigning a run.
   - Every one has ended, none failed and one at least passed:
     `tools/nisse/nisse land <pr> --setup`. Where it answers
     `updated`, the checks run again: do as for checks still running.
   - Still running, or none yet, and the pull request is under half
     an hour old: set the check-in ten minutes ahead, as the skill
     says, and end your turn. That wake's `next` says
     `"closed": true`, which brings you back to this step.
   - Anything else, or `land` stopped: leave it open, and name it
     under Waiting below.
5. **What the run did.** `tools/nisse/nisse report --json` reads it
   from the run's log, whoever kept the run: its `rows`, each with
   the `end` of its slice, and `dollars.all`, what the helpers cost.
6. **One notification.** `PushNotification`, with `status`
   `proactive` and one line under 200 characters: the project's
   name, and whether work landed or everything waits on the owner.
   As: `Tally: the run has closed. 3 slices landed; 1 question waits
   on you.` It is the one notification of a run: send no other. An
   answer that it was not sent needs nothing more: the report is
   here.
7. **Tell the owner,** as your last message.

   ```
   Stopped: <the reason, in plain words>.
   Landed: <each row whose end is landed>. All green.
   Cost: $<dollars.all>.
   Waiting: <what is held, and by what; any pull request left open>.
   ```

   What is held is the `held` of the `close` that began the close.
   Name under Waiting each row whose `end` is `deferred`, with its
   pull request where you know it, and the close pull request where
   it did not land.

## A run you closed before

A `close` that says `"closed": true` is a run you closed already.
Until you have told the owner (step 7), you are waiting on the close
pull request: run step 2 again and go on from step 4. Once you have
told the owner, delete any pending check-in, say nothing more, and
end your turn.
