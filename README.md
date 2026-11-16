# Prompt Workbench

Reusable prompt kits for practical tasks. Each kit includes instructions and, where useful, templates, examples, and helper scripts.

## Kits

- [Anki Paper decks](anki-paper-decks/README.md): create programming flashcards, add cards to an existing deck, or update formatting while preserving study progress. Includes mobile-friendly layouts and offline syntax highlighting.
- [Trip day planner](trip-day-planner/README.md): plan a trip in a shared doc, then turn it into an interactive page with a timed plan, maps, photos and travel steps for each day. Update both when plans change.

## Use a kit

Open its README, choose the workflow, and give your agent the prompt file along with your content or source files. Adjust example paths to your local checkout. Follow the kit's setup and validation instructions when using its scripts.

## Skills

Agent skills live in `skills/`. Each folder has a `SKILL.md` and works in Claude Code, Codex, and Cursor.

- [full-stack](skills/full-stack/SKILL.md): say "full stack #12 #13 #14" in a T3 Code thread. Each ticket runs through tstack's `full-stop` in its own thread, in dependency order. The results become GitHub native stacked PRs, left open and ready for review and never merged. Decisions made without you go in a comment on each ticket. Needs [T3 Code](https://github.com/pingdotgg/t3code), the [tstack](https://github.com/t3dotgg/tstack) skills, and `gh extension install github/gh-stack`.

Install by linking each skill into every harness's skills folder, so a `git pull` here updates them all:

```bash
for d in ~/.claude/skills ~/.codex/skills ~/.cursor/skills; do
  mkdir -p "$d" && ln -sfn "$PWD/skills/full-stack" "$d/full-stack"
done
```

Test the planner with `python3 -m unittest discover -s skills/full-stack/scripts -p 'test_*.py'`.
