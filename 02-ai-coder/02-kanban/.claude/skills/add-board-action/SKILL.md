---
name: add-board-action
description: Add a new operation to the Kanban board end to end — service function, REST route, chat tool, tests and README. Use when asked to let the board or the chat assistant do something new (archive a card, add labels, set a due date, clear a column).
---

# Add a board action

Every board operation has exactly one implementation, in `backend/service.py`. The REST route
and the chat tool are thin wrappers around it. Follow these steps in order and run the tests at
each one.

## 1. Service function — `backend/service.py`

- Takes `conn: sqlite3.Connection` first, then plain arguments.
- Resolve columns with `resolve_column`; raise `NotFoundError` for a missing card and
  `ValueError` for bad input. Never return an error value.
- If it adds, removes or moves cards, leave every column's positions as `0..n-1`.
- Schema change? Add it in `backend/db.py` only, and make it safe on an existing database.

## 2. Test the service first — `tests/`

- Use the `client`, `add` and `titles` fixtures from `tests/conftest.py`.
- Cover the happy path, the not-found path and, for anything positional, an edge (empty
  column, last position).
- `uv run pytest -q` — red is expected until step 1 is right, then green.

## 3. REST route — `backend/main.py`

- Wrap the service call; let the existing handlers turn `NotFoundError` → 404 and
  `ValueError` → 400.
- Add a route test with `TestClient`.

## 4. Chat tool — `backend/chat.py`

- Add a schema to `TOOLS` with `_function(name, description, properties, required)`. The
  description is what the model reads: say when to use it, in one sentence.
- Dispatch it in `run_tool`. If it changes the board, add its name to `MUTATING_TOOLS` so the UI
  refreshes.
- Add a chat test with `FakeClient` that calls the new tool and checks the board changed. No
  network.

## 5. Front end and docs

- Only if the UI needs it: `frontend/app.js`, building DOM with `textContent`.
- Add the new chat command to the examples in `README.md`.

## Done when

- `uv run pytest -q` is green.
- The README mentions it.
- One commit containing all of the above.
