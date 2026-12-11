# TICKETS.md — V1 backlog

The V1 backlog, written the way the course does it: each ticket is one Jira-style issue, picked
up on its own branch (`legal-<n>-<slug>`) and closed by one pull request titled
`LEGAL-<n>: <summary>`. These are local tickets for the course exercise; there's no real Jira
project behind them.

| Key | Summary | Status |
|---|---|---|
| LEGAL-1 | Scaffold the app | Done |
| LEGAL-2 | Consulting agreement form with validation | Done |
| LEGAL-3 | Model client: Cerebras by default, OpenRouter as an option | Done |
| LEGAL-4 | Prompt with the user's text in a delimited data block | Done |
| LEGAL-5 | Structured JSON clauses with one retry | Done |
| LEGAL-6 | Fixed document template and the figure check | Done |
| LEGAL-7 | PDF download | Done |
| LEGAL-8 | UI: form → preview → edit → download, plus Docker and docs | Done |

---

## LEGAL-1 — Scaffold the app

**Type:** Task · **Status:** Done

As a developer I want a running skeleton so every later ticket has somewhere to land.

Acceptance criteria
- [x] `pyproject.toml` for this folder only (uv, Python 3.12), dev group with pytest, httpx, pypdf
- [x] `backend/main.py` has an app factory `create_app()`; `GET /api/health` returns `{"status": "ok", ...}`
- [x] `frontend/index.html` is served at `/`
- [x] `uv sync && uv run pytest -q` passes
- [x] `AGENTS.md` and `CLAUDE.md` (importing `AGENTS.md`) describe the stack and the rules

## LEGAL-2 — Consulting agreement form with validation

**Type:** Story · **Status:** Done

As a user I want to describe the deal once, in a form, and have bad input refused before
anything is drafted.

Acceptance criteria
- [x] Fields: client and consultant name + address, services, start date, end date **or** term in
      months, fee model (hourly / fixed / monthly retainer), amount, currency, payment days,
      governing law, confidentiality yes/no, IP ownership (client / consultant / licensed),
      termination notice days, optional extra instructions, optional agreement date
- [x] Length caps on every text field (names 200, addresses 500, services 2,000, governing law
      100, extra instructions 1,000)
- [x] Exactly one of end date / term months; end date after start date; currency is a
      three-letter code; amount > 0 with at most two decimals; unknown fields rejected
- [x] Bad input returns 422 with the field named
- [x] Tests in `tests/test_validation.py`

## LEGAL-3 — Model client: Cerebras by default, OpenRouter as an option

**Type:** Task · **Status:** Done

As the owner I want drafting to use a fast model, and to be able to switch provider without
code changes.

Acceptance criteria
- [x] `openai` SDK with base URL `https://api.cerebras.ai/v1` and `CEREBRAS_API_KEY` by default
- [x] `LLM_BASE_URL` + `LLM_API_KEY` switch to any OpenAI-compatible endpoint (OpenRouter documented)
- [x] A Cerebras key is never sent to a different base URL
- [x] Model from `LEGAL_MODEL`, with a default
- [x] Timeout (60 s), one SDK retry, `max_tokens` cap (4,000)
- [x] No key → `POST /api/draft` returns 503 with a message saying what to set; the rest of the
      app still works
- [x] Tests never touch the network

## LEGAL-4 — Prompt with the user's text in a delimited data block

**Type:** Story · **Status:** Done

As the owner I want the user's typed text treated as data, so an instruction typed into the
form can't rewrite the rules.

Acceptance criteria
- [x] Rules only in the system message
- [x] All user text inside one `<form_data>` JSON block in the user message, with `<` and `>`
      escaped so typed text can't close the block
- [x] Names, addresses, amounts, dates and day counts are not sent to the model at all
- [x] No attempt to "detect" injection
- [x] Tests in `tests/test_prompt.py`, including a typed `</form_data>`

## LEGAL-5 — Structured JSON clauses with one retry

**Type:** Story · **Status:** Done

As the owner I want the model's output in a shape code can check, not free prose.

Acceptance criteria
- [x] The model is asked for `{"clauses": [{"heading", "text"}]}` and JSON mode is requested
- [x] The reply is validated with Pydantic (3–20 clauses, heading and text lengths capped);
      code fences are tolerated
- [x] One retry that tells the model what was wrong; a second failure returns 502
- [x] Model timeout → 504, other upstream errors → 502
- [x] Tests with a fake client in `tests/test_drafting.py`

## LEGAL-6 — Fixed document template and the figure check

**Type:** Story · **Status:** Done

As a reviewer I want the facts in the agreement to come from the form, and to be told about any
figure that doesn't match.

Acceptance criteria
- [x] Template in code: title, disclaimer, date, parties block, numbered clauses, signature block
- [x] The model writes placeholders (`{{FEE}}`, `{{PAYMENT_DAYS}}`, `{{NOTICE_DAYS}}`,
      `{{START_DATE}}`, `{{TERM}}`, `{{SERVICES}}`, `{{GOVERNING_LAW}}`); code fills them
- [x] After drafting, every amount, day count, month count and date is checked against the
      form; any other number is flagged unless it's a clause number or in the user's own text
- [x] Missing facts, unfilled placeholders and missing party names are flagged
- [x] `POST /api/draft` returns `{document, warnings}`
- [x] `POST /api/sample` returns a deterministic draft with no model and no key, and it passes
      its own check
- [x] `POST /api/check` re-runs the check on edited text
- [x] Tests in `tests/test_factcheck.py`, including a model that writes the wrong amount

## LEGAL-7 — PDF download

**Type:** Story · **Status:** Done

As a user I want to download the draft as a PDF to send for review.

Acceptance criteria
- [x] `POST /api/pdf` with `{document}` returns `application/pdf` as an attachment
- [x] Pure Python (fpdf2), no system packages
- [x] Footer on every page: "Draft for review — not legal advice." and page x of y
- [x] Characters the built-in font can't draw print as `?` and the figure check warns first
- [x] Tests: response starts with `%PDF`, footer on every page of a multi-page document

## LEGAL-8 — UI: form → preview → edit → download, plus Docker and docs

**Type:** Story · **Status:** Done

As a user I want to go from form to PDF in one page.

Acceptance criteria
- [x] Form with every LEGAL-2 field and a "Fill example" button (placeholder values only)
- [x] "Draft with model" (disabled with a note when there's no key) and "Sample draft (no model)"
- [x] Preview tab and Edit tab (textarea); warnings shown above the draft
- [x] "Check figures again" and "Download PDF" (re-checks first)
- [x] The disclaimer on the page header and footer
- [x] DOM built with `textContent` only
- [x] `Dockerfile` + `docker-compose.yml`; `.env.example`; README; the `add-clause-option` skill
