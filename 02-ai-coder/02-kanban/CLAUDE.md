# CLAUDE.md

@AGENTS.md

The file above is the project context and applies in full. This file only adds how I want
Claude Code to work in this folder.

## Workflow

- **Plan first for anything touching more than one file.** Use plan mode, list the files, then
  build one step at a time.
- **Run `uv run pytest -q` after every change** and say the result. A change is not done while a
  test is red.
- **New board action?** Use the `add-board-action` skill — it is the checklist for service →
  route → tool → tests → README, in that order.
- **Library docs come from Context7** (configured in `.mcp.json`), not from memory: FastAPI,
  the `openai` SDK and pytest change between versions.
- **Commit at green.** Small commits, one behaviour each, so a checkpoint rewind and a git
  revert land in the same place.

## Never

- Run with permissions bypassed outside the Ralph loop in `ralph/`.
- Touch `data/`, `.env` or the Docker volume.
- Call OpenRouter from a test.
