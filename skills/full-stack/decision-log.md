# Decision log

Each requested ticket gets exactly one log comment per full-stack run. It is the human record of the run: the plan, the thread that worked the ticket, every decision made without a human, and how it ended.

## What counts as a decision

Log a choice when a reasonable reviewer could have chosen differently, or when full-stop or full-send would have asked the user. Typical entries: how an ambiguous acceptance criterion was read, scope that was cut or deferred, a declined review finding, a workaround for a lower layer, a test method, a fix the orchestrator made to a PR. Routine implementation detail belongs in the diff, not here.

## Ownership

The orchestrator writes the comment at plan time and after each result. The worker writes it in between. Only one of them is active on a ticket at a time, so edit by read-modify-write: fetch the current body, change it, write it back, and keep every existing entry.

## Format

Follow `leaving-pr-comments`: the callout comes first, with no headings or rules. The marker stays as the last line so the comment can be found again.

```md
> [!NOTE]
> 🤖 **<model> responding on behalf of <user>**

**full-stack run `<run-id>`: <status>**

- **Stack:** #75 → #76 → **#77** → #78 (layer 3 of 4)
- **Thread:** <thread link, or "not started">
- **Branch:** `<branch>` on `<base>`
- **PR:** <PR URL, or "not yet">

**Decisions**

1. <What was decided>. Chose <option> over <alternatives> because <reason>. <Easy to reverse | Hard to reverse: why>.

**Result**

<Proof in one line. Review outcome: sol-loop rounds and verdict. Remaining risks. For blocked, failed, or skipped: the reason and what would unblock it.>

<!-- full-stack:<run-id>:<n> -->
```

Status is one of `planned`, `working`, `ready`, `waiting-approval`, `blocked`, `failed`, `skipped`. Write "None yet." under an empty section.

## Commands

```bash
marker='<!-- full-stack:<run-id>:<n> -->'
id=$(gh api "repos/<repo>/issues/<n>/comments?per_page=100" --paginate \
  --jq ".[] | select(.body | contains(\"$marker\")) | .id" | head -n1)

gh api "repos/<repo>/issues/comments/$id" --jq .body > log.md   # read
gh api -X PATCH "repos/<repo>/issues/comments/$id" -F body=@log.md   # update
gh issue comment <n> --repo <repo> --body-file log.md   # create, only when $id is empty
```

Write `log.md` in a scratch directory outside the worktree, so it never ends up in a commit.
