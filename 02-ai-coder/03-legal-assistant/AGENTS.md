# AGENTS.md

Context for coding agents working in this folder. Read this first, then `TICKETS.md`.

## What this is

A legal assistant that drafts consulting agreements. The user fills in a form, a fast model
writes the clause wording as JSON, code puts it into a fixed document template with the facts
from the form, a check flags any figure that doesn't match the form, and the user edits the text
and downloads a PDF. One FastAPI process serves the API and the static UI.

Every page and every PDF page says **"Draft for review — not legal advice."** Keep it that way.

## Stack

- Python 3.12, managed with **uv** (this folder has its own `pyproject.toml` and `.venv`)
- FastAPI + uvicorn, Pydantic v2 for the form and the model's JSON
- `openai` SDK pointed at an OpenAI-compatible endpoint: Cerebras by default
  (`https://api.cerebras.ai/v1`), OpenRouter or anything else through `LLM_BASE_URL`
- fpdf2 for the PDF (pure Python, built-in Helvetica, Windows-1252)
- Front end: plain HTML, CSS and JavaScript in `frontend/`. No framework, no build step
- pytest + FastAPI `TestClient`; pypdf in tests only, to read the PDFs back

## Layout

```
backend/models.py     AgreementForm (every length cap), Clause / ClauseList (the model's JSON shape)
backend/facts.py      placeholders, how facts are formatted, fill(), check_document()
backend/prompt.py     system prompt, the <form_data> block, the retry message
backend/drafting.py   client config (Cerebras / LLM_BASE_URL), the call, JSON parse + one retry
backend/document.py   the fixed template (title, parties, numbered clauses, signatures) + sample clauses
backend/pdf.py        document text -> PDF bytes, footer on every page
backend/examples.py   placeholder example form (UI "Fill example" button and tests)
backend/main.py       FastAPI app factory (create_app), routes, static mount
frontend/             index.html, app.js, styles.css
tests/                pytest; conftest.py has the form fixture, FakeClient and clauses_json()
TICKETS.md            the V1 backlog as tickets, LEGAL-1 to LEGAL-8
```

## Commands

```bash
uv sync                                         # install, including dev deps
uv run pytest -q                                # all tests, no network, no key
uv run uvicorn backend.main:app --reload        # http://127.0.0.1:8000
docker compose up --build                       # same app on port 8000
```

## Conventions

- **The model never writes a fact.** Names, addresses, amounts, currencies, dates, day counts
  and month counts are not even sent to it. It writes placeholders (`{{FEE}}`,
  `{{PAYMENT_DAYS}}`, … listed in `facts.PLACEHOLDERS`) and `facts.fill` replaces them with
  values formatted from the form. A new fact means a new placeholder, not new prompt text.
- **Every figure is checked.** `facts.check_document` runs on every draft and on
  `POST /api/check` after edits. It masks names and addresses, matches money, day counts, month
  counts and dates against the form, and flags any other number that isn't a clause number or
  in the user's own free text. Warnings are returned, never raised: the user decides.
- **User text stays in the data block.** Everything typed into the form goes into one
  `<form_data>` JSON block in the user message, with `<` and `>` escaped. Rules live only in the
  system prompt. Don't add "injection detection"; keep the block and keep facts out of the
  model's hands.
- **Model output is validated JSON.** `{"clauses": [{"heading", "text"}]}`, 3–20 clauses,
  checked by `ClauseList`. One retry with the error message, then 502.
- **The template is code.** Title, disclaimer, parties block, clause numbering and signature
  block come from `document.render_document`. The model only supplies headings and wording.
- Limits: `MAX_TOKENS = 4000`, `TIMEOUT_SECONDS = 60`, `max_retries=1` on the client, field caps
  in `models.py`, document cap 60,000 characters.
- Errors: validation → 422, no key → 503, model timeout → 504, other model failure or two
  unusable replies → 502.
- Config is environment only: `CEREBRAS_API_KEY`, `LEGAL_MODEL`, `LLM_BASE_URL`, `LLM_API_KEY`.
  `.env` is loaded from this folder. A Cerebras key is never sent to a different base URL.
- Front end builds DOM with `textContent`, never `innerHTML` with user or model text.

## Testing rules

- Tests never hit the network. Drafting tests replace the client with `FakeClient` via
  `app.dependency_overrides[get_llm_client]` and replay scripted replies.
- An autouse fixture clears the model env vars, so a real `.env` can't leak into a test.
- Every new form option gets a test that the draft changes and that the sample draft still
  passes its own figure check (`test_sample_drafts_pass_their_own_check`).

## Don'ts

- Don't let model text decide a name, amount, date or period.
- Don't remove or reword the disclaimer.
- Don't call a real model from tests or add a paid call to any default path.
- Don't add a front-end build step or framework.
- Don't write files to disk: drafts live in the browser, PDFs are built in memory.
