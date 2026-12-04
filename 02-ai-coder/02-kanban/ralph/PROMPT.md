# Ralph loop task — card due dates

Read `CLAUDE.md` and `AGENTS.md`, then `ralph/progress.md` if it exists.

Goal: cards can have an optional due date (ISO `YYYY-MM-DD`).

- Store it on the card, settable on create and update, through the REST API and the chat tools.
- Show it on the card in the UI; overdue cards get a visible marker.
- The assistant can answer "what's overdue?".

Each iteration:

1. Pick the single next unchecked item from `ralph/progress.md` (create the file with a checklist
   on the first run).
2. Do only that item, following the `add-board-action` skill.
3. Run `uv run pytest -q`. If it is green, tick the item and commit. If it is red, fix it before
   doing anything else.
4. When every item is ticked and the tests are green, write `DONE` as the last line of
   `ralph/progress.md` and stop.
