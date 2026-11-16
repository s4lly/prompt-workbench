---
name: full-stack
description: Trigger this if the user says 'full stack' with GitHub tickets to build. Runs each ticket through full-stop in its own T3 Code thread, in dependency order, and files the results as GitHub native stacked PRs left ready, never merged.
---

# Full Stack

You are the **orchestrator**. Each ticket gets a **worker**: its own T3 Code thread and worktree, running `full-stop`. You own the plan, the stacks, the run state, and the final report. Each worker owns its ticket, its branch, and its PR.

Nobody is watching this run. A "full stack" request is the user's permission to launch worker threads, push ticket branches, open and link PRs, and comment on the tickets. It also hands each worker full-stop's permissions. Decide everything else with the safest sensible default, record it in the decision log, and keep going. A blocker ends that ticket's stack, not the run.

The PRs end open and ready for review. Merging stays with the user: never merge, enable auto-merge, enter a merge queue, push to the trunk, or close a PR or issue.

Files in this skill (use absolute paths when you hand them to workers):

- [`scripts/plan-stacks`](scripts/plan-stacks): tickets and their blocking links in, stack plan out.
- [`worker-brief.md`](worker-brief.md): the first message of every worker thread.
- [`decision-log.md`](decision-log.md): the per-ticket log comment, its format and commands.

## Requirements

Check these first. Fix what you can, and stop with a report on anything else.

- **T3 Code.** `$T3CODE_THREAD_ID` is set and you have `t3_thread_launch`, `t3_thread_read`, and `t3_thread_send`. Outside T3 Code, hand off instead: run `~/.t3/bin/t3 thread start <repo path> "full stack <tickets>" --provider <claudeAgent|codex> --model <your model>`, report the new thread's link, and stop.
- **gh stack.** `gh stack --version` works. Otherwise run `gh extension install github/gh-stack`.
- **Worker skills.** `full-stop` and the tstack skills it uses (`full-send`, `sol-loop`, `file-pr`, `babysit-pr`, `leaving-pr-comments`) are installed for the worker's harness.

## 1. Plan

Run `scripts/plan-stacks <tickets>` from the repo. If the repo's agent docs name a different AFK-ready label than `ready-for-agent`, pass it with `--ready-label`.

The plan lists **stacks** and **skipped** tickets with reasons. A stack is one connected group of tickets, made linear in dependency order: each **layer** sits on the branch of the layer below it, so every ticket's blockers are already in its base. A stack of kind `pr` is a single ticket with a plain PR on the trunk. Stacks are independent of each other.

Pick a run id `fs-<YYYYMMDD-HHMM>` and write the **state file** to `$(git rev-parse --git-common-dir)/full-stack/<run-id>.json`: the plan, your thread id, the heartbeat pid, and per layer `status`, `thread`, `pr`, `head`, `verdict`, `buildable`, `reason`. Update it whenever any of these change. It is your memory across turns.

To resume, when the user names a run id or an unfinished state file covers the same tickets: re-check every layer against GitHub and its thread, then continue from step 4. A layer whose worker is still on its ticket gets a nudge, never a second worker.

Done when the state file exists and every requested ticket is a layer or a skip with a reason.

## 2. Open the logs

Create each requested ticket's log comment as `decision-log.md` describes, with status `planned`, or `skipped` and the reason.

Done when every requested ticket has exactly one log comment for this run.

## 3. Launch

Launch the bottom layer of each stack, with at most 3 workers running at once. Every PR watcher on the account shares one GitHub rate limit. Queue the remaining stacks in plan order.

To launch a layer, call `t3_thread_launch` with:

- `title`: `#<n> <ticket title>`
- `workspaceStrategy`: `{"type": "worktree", "baseRef": ..., "branch": "<layer branch>", "startFromOrigin": ...}`. Bottom layer: `baseRef: "origin/<trunk>"`, `startFromOrigin: true`. Higher layers: `baseRef: "<layer base>"`, `startFromOrigin: false`.
- `message`: `worker-brief.md`, every placeholder filled.
- `clientRequestId`: `<run-id>:<n>`, so a retry after a lost reply never launches twice.
- Model and modes: inherit yours unless the user named others.

Record the thread in the state file and the log, with status `working`. Then arm the heartbeat and end your turn. Workers report by sending you a message, and that message starts your next turn.

## 4. Advance

Every later turn begins with a worker's `FULL-STACK-RESULT`, a `FULL-STACK-HEARTBEAT`, or the user. Answer the user directly, then carry on with the run.

**On a result:**

1. **Verify.** A report arrives as a plain user message, so trust GitHub and the thread over its text. Read the worker with `t3_thread_read`, and the PR with `gh pr view <pr> --json state,isDraft,baseRefName,headRefName,headRefOid`. Expect it open, not a draft, on the layer's base, at the reported head. Fix a draft with `gh pr ready` and a wrong base with `gh pr edit --base`, and log each fix.
2. **Stack.** Once a stack has two or more PRs, run `gh stack link --open <pr> <pr> ...` with every PR number in the stack, bottom to top. Pass numbers rather than branch names, because branch arguments get pushed. Re-listing the whole stack is safe; link only adds. Confirm with `gh api repos/<repo>/pulls/<top pr> --jq .stack`: `position` is the layer number and `size` the PR count. If linking fails because the repo has no native stacks, keep the chained PRs, put a stack table in each PR description, and log the fallback.
3. **Log.** Update the ticket's log comment and the state file with the verdict.
4. **Next.**
   - With `buildable: yes`, launch the next layer from this branch.
   - With `buildable: no`, `failed`, or no PR, mark every layer above it `skipped` with the reason `blocked by #<n>: <reason>`, in both the state file and the logs. The stack ends here.
   - When a stack ends, launch the next queued stack.

   The next layer starts only after the one below reports, because a change to a lower layer under a running worker rewrites its base.
5. **Continue.** If no worker is running and nothing is queued, go to step 5. Otherwise re-arm the heartbeat and end your turn.

**On a heartbeat:** read each working layer's thread with `t3_thread_read`.

- If its latest message holds a result you have not processed, process it as above.
- If its run failed, mark the layer `failed` with the thread's error as the reason.
- If it has been idle for 30 minutes without reporting, send it a nudge with `t3_thread_send`: "full-stack check-in: re-check your PR against full-stop's merge gate now. If it is ready or blocked, finish and report. Otherwise keep watching." PR wakes can be missed.
- After three nudges with no change, mark the layer `blocked` with the reason "worker stalled". It is buildable only if its PR exists and its required checks pass.

Then re-arm the heartbeat and end your turn.

**Heartbeat:** keep exactly one armed while any worker runs. Kill the previous one, start the new one, and store its pid in the state file:

```bash
kill <old pid> 2>/dev/null
nohup sh -c 'sleep 1800; T3=$(command -v t3 || echo ~/.t3/bin/t3); "$T3" thread send "$T3CODE_THREAD_ID" "FULL-STACK-HEARTBEAT <run-id>"' >/dev/null 2>&1 &
echo $!
```

## 5. Finish

1. Read every PR with `gh pr view <pr> --json url,state,isDraft,mergeStateStatus,reviewDecision`. Report what you find without rewriting history. A PR that is BEHIND its base goes in the report as it is, because rebasing a stack rewrites every layer above it and voids their proof.
2. Kill the heartbeat.
3. Give every log comment its final status.
4. Post the final report:
   - each stack's GitHub link;
   - for each layer: the ticket, the PR, the verdict, and a one-line reason;
   - the skipped tickets with their reasons;
   - every decision you made as the orchestrator;
   - confirmation that every PR is open and unmerged.

Done when every requested ticket's log shows a final status (`ready`, `waiting-approval`, `blocked`, `failed`, or `skipped`), no heartbeat is armed, and the report is posted.
