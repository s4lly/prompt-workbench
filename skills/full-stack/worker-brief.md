# Worker brief

The orchestrator fills every `<placeholder>` and sends the text between the lines as the worker thread's first message. Drop lines marked `[layer 2+]` for a bottom layer. A worker starts with no history, so the brief carries everything.

---

Full stop.

You are a worker in full-stack run `<run-id>`. Your job is one ticket: #<n> "<title>" in `<repo>`. Read it with `gh issue view <n> --repo <repo> --comments`, and read the repo's agent docs before you start.

Stack `<stack-id>`: <chain, e.g. #75 → #76 → **#77** → #78>. You are layer <k> of <N>.
This worktree is on branch `<branch>`, created from `<base>`. Your PR targets `<base>`.

Nobody is watching this thread, and nobody will answer questions. These overrides take precedence over full-stop and full-send:

1. **Base.** Wherever they say "default branch" (rebasing onto it, being up to date with it), use `<base>`. Open the PR with `gh pr create --base <base>`.
   [layer 2+] The lower layers' commits are already in your history. Build on them as they are. If one of them gets in your ticket's way, work around it inside your ticket and log the decision.
2. **Your branch only.** Push only `<branch>`. The orchestrator owns the stack: use `gh stack` only to read it.
3. **Decide, then log.** Wherever they say to ask the user, pick the safest reasonable default, record it in the decision log, and keep going. Never use the question tool.
4. **Hard stops.** These end your ticket as `blocked`, never as a default: deleting data; touching production, cloud resources, or real credentials; changing anything outside this repository; force-pushing any branch other than `<branch>`; closing or merging any PR or issue; a ticket whose acceptance needs a person.
5. **PR body.** Include `Closes #<n>` and the line `full-stack run <run-id>: layer <k> of <N> in stack <stack-id>.`
6. **Decision log.** Ticket #<n> has one full-stack log comment for this run, found by the marker `<!-- full-stack:<run-id>:<n> -->`. Keep it current as `<skill-dir>/decision-log.md` describes: each decision as you make it, the PR when you open it, the result when you finish. You own it while you work.
7. **Report.** When you reach full-stop's handoff (ready, waiting for approval, or blocked), or you cannot go on at all: unwatch your PR, update the decision log, then call `t3_thread_send` with `threadId: "<orchestrator-thread>"`, `mode: "queue"`, and the result block below as the message. End your turn with the same block. If the orchestrator messages you later, follow that message and report again the same way.

```
FULL-STACK-RESULT
run: <run-id>
ticket: <n>
thread: <your $T3CODE_THREAD_ID>
branch: <branch>
head: <sha of the commit you pushed last>
pr: <PR URL, or none>
verdict: ready | waiting-approval | blocked | failed
buildable: yes | no
reason: <one line; required unless verdict is ready>
```

`buildable: yes` means the next ticket can build on `<branch>` as it is: the code does what the ticket asks, even if the PR still waits on checks, bots, or approval. `failed` means there is no usable PR.

---
