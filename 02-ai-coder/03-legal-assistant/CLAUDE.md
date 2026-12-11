# CLAUDE.md

@AGENTS.md

The file above is the project context and applies in full. This file only adds how I want
Claude Code to work in this folder.

## Workflow: one ticket, one branch, one PR

- **Start from a ticket.** Every change maps to a ticket in `TICKETS.md` (or a new one I add
  there first, next key in sequence). Branch name `legal-<n>-<short-slug>`, PR title
  `LEGAL-<n>: <summary>`, PR description lists the acceptance criteria with a tick per line.
- **Plan first for anything touching more than one file.** Use plan mode, list the files, then
  build one step at a time.
- **Run `uv run pytest -q` after every change** and say the result. A ticket is not done while a
  test is red.
- **New form option that changes the agreement?** Use the `add-clause-option` skill — it is the
  checklist for model field → prompt → template → fact check → tests → UI → README, in that order.
- **Commit at green.** Small commits, one behaviour each.

## Never

- Let the model write a name, amount, date or period that ends up in the document unchecked.
- Touch `.env`, or put a real name, address or key in an example or a test.
- Call Cerebras or OpenRouter from a test.
