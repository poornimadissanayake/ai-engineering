# Project 3 — Legal assistant that drafts consulting agreements

AI Coder, week 2 (days 4 and 5) · FastAPI · Cerebras · plain JS · fpdf2 · Docker

**Draft for review — not legal advice.** Everything this produces is a starting point for a
lawyer, and the page and every PDF page say so.

I fill in a form about a consulting deal — who the client and consultant are, what the work is,
dates, the fee, payment terms, governing law, confidentiality, who owns the IP, the notice
period — and press **Draft**. A fast model on Cerebras writes the clauses, the app puts them into
a fixed agreement template, checks every figure against what I typed, and shows me the draft. I
can edit the text, check the figures again, and download a PDF.

The part I cared most about: **the model never decides a fact.** It isn't sent the names,
addresses, amounts, dates or day counts at all. It writes placeholders like `{{FEE}}` and
`{{NOTICE_DAYS}}`, and code fills them in from the form. Then a check reads the finished text
and flags any number that doesn't match the form — so if the model slips in "GBP 200.00", a
liability cap of 25% or a 60-day notice period, I see a warning.

## Running this

Needs [uv](https://docs.astral.sh/uv/). Everything runs from this folder.

```bash
cd 02-ai-coder/03-legal-assistant
cp .env.example .env        # then add CEREBRAS_API_KEY to draft with the model
uv sync
uv run uvicorn backend.main:app --reload
```

Then open <http://127.0.0.1:8000>, press **Fill example** and **Sample draft (no model)**. Without
a key the form, the sample draft, the figure check and the PDF all work; only **Draft with
model** is switched off (the API returns 503 and the button says why).

Tests, no network and no key needed:

```bash
uv run pytest -q
```

### With Docker

```bash
docker compose up --build
```

Same app on port 8000, reading `.env` if there is one. Nothing is stored: drafts live in the
browser and PDFs are built in memory.

### Settings

All in `.env`:

| variable | what it does |
|---|---|
| `CEREBRAS_API_KEY` | turns on drafting with the model (Cerebras, the default provider) |
| `LEGAL_MODEL` | model id; blank means `gpt-oss-120b`. Check your provider's model list, they change |
| `LLM_BASE_URL` | any other OpenAI-compatible endpoint, e.g. `https://openrouter.ai/api/v1` |
| `LLM_API_KEY` | the key for `LLM_BASE_URL` (a Cerebras key is never sent anywhere else) |

For OpenRouter I'd set `LLM_BASE_URL`, `LLM_API_KEY` and an OpenRouter model id like
`openai/gpt-oss-120b`.

I haven't run it against a real model yet — every test uses a fake client — so the default model
id and JSON mode are the first things to check with a key.

## The form

| field | notes |
|---|---|
| Client / consultant | name and address; only ever inserted by code |
| Services | what the consultant will do, 10–2,000 characters; inserted word for word |
| Start date, end date **or** months | exactly one of end date / months |
| Fee model | hourly rate, fixed fee or monthly retainer |
| Amount + currency | written as `GBP 150.00 per hour`, `a fixed fee of USD 12,000.00`, `EUR 4,500.00 per month` |
| Payment terms | days to pay an invoice |
| Governing law | free text, e.g. "England and Wales", "New York" |
| Confidentiality | include the clause or not |
| IP ownership | client owns it / consultant owns it / consultant owns it and licenses it |
| Termination notice | days |
| Extra instructions | optional drafting preferences, up to 1,000 characters |
| Agreement date | the date at the top; blank means today |

## How a draft is made

1. **Validate.** Pydantic checks every field and its length cap. Bad input is a 422.
2. **Prompt.** The rules are in the system message. Everything I typed goes into one
   `<form_data>` JSON block in the user message, with `<` and `>` escaped so nothing typed can
   close the block early. The model is told the block is data, never instructions. I didn't try
   to "detect" prompt injection; the facts it might be talked into changing aren't its to write.
3. **Call.** `openai` SDK pointed at Cerebras, JSON mode, `max_tokens` 4,000, 60-second timeout.
4. **Parse.** The reply must be `{"clauses": [{"heading": ..., "text": ...}]}` with 3–20
   clauses. If it isn't, the model gets one retry with the error; a second failure is a 502.
5. **Render.** Code builds the document: title, disclaimer, date, parties, numbered clauses
   (placeholders filled from the form), signature block.
6. **Check.** Every amount, day count, month count and date is compared with the form. Any other
   number is flagged unless it's a clause number or something I typed in the services or
   instructions. Missing facts, leftover `{{PLACEHOLDERS}}` and missing party names are
   flagged too. Warnings are shown, not enforced — I decide.

`POST /api/check` runs step 6 again on edited text, and **Download PDF** runs it first.

## API

| route | what it does |
|---|---|
| `GET /api/health` | `{"status": "ok", "drafting": "on" or "off", ...}` |
| `GET /api/example` | placeholder example form values |
| `POST /api/draft` | form → `{document, warnings}` using the model |
| `POST /api/sample` | form → `{document, warnings}` with fixed clauses, no model |
| `POST /api/check` | `{form, document}` → `{warnings}` |
| `POST /api/pdf` | `{document}` → `application/pdf` download |

## Limits I know about

- The PDF uses the built-in Helvetica font, so it handles Western European text (accents, curly
  quotes, dashes, €) but not other scripts. Those characters print as `?`, and the check warns
  first. A bundled Unicode font would fix it.
- The figure check reads digits. A model that writes "thirty days" in words gets past it — the
  prompt tells it to use placeholders, and the sample clauses never do this.
- Dates in `04/01/2027` style aren't recognised; the template only writes `4 January 2027`.
- One agreement type. An NDA or a statement of work would be a second template and a second
  set of sample clauses.

## Cost

Only **Draft with model** costs anything: one call of roughly 1,000 input tokens (the system
prompt plus the data block) and up to 4,000 output, two calls if the first reply is unusable.
On a small fast model that should be a fraction of a cent per draft, but I haven't measured it —
check the model's pricing page. The sample draft, the check and the PDF are free.

## Working on it with Claude Code (AI Coder week 14)

This project is the course's "Jira ticket → pull request" exercise:

| File | What it is for |
|---|---|
| [`TICKETS.md`](TICKETS.md) | The V1 backlog as tickets LEGAL-1 to LEGAL-8, each with acceptance criteria, each closed by one PR |
| [`CLAUDE.md`](CLAUDE.md) | Imports `AGENTS.md`, then adds my workflow: one ticket, one branch, one PR; plan first; tests after every change |
| [`AGENTS.md`](AGENTS.md) | Project context for any coding agent: stack, layout, the "model never writes a fact" rule |
| [`.claude/skills/add-clause-option/`](.claude/skills/add-clause-option/SKILL.md) | A skill: the checklist for adding a form option that changes the agreement (field → prompt → template → check → tests → UI → README) |

The flow per ticket: read the ticket, plan in plan mode, write the tests from the acceptance
criteria, build until green, open a PR titled `LEGAL-<n>: ...` with the criteria ticked.

## What I'd add next

A liability cap and a non-solicitation option (both good first runs of the skill), an NDA
template, a Unicode font for the PDF, and a side-by-side diff between the model draft and the
sample draft so I can see what the model actually added.
