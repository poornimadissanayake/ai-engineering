---
name: add-clause-option
description: Add a new form option that changes the drafted consulting agreement end to end — form field, prompt, template or placeholder, figure check, tests, UI and README. Use when asked to let the user choose something new about the agreement (non-solicitation, liability cap, late-payment interest, expenses policy, deposit, remote/on-site work).
---

# Add a clause option

The agreement is built in four layers: the form (`models.py`), what the model is told
(`prompt.py`), what code inserts (`facts.py` / `document.py`), and the check
(`facts.check_document`). A new option usually touches all four. Follow these steps in order
and run `uv run pytest -q` at each one.

## 0. Decide what kind of option it is

- **A fact** (a number, amount, date, period, name): the model must never write it. It gets a
  placeholder that code fills, and the figure check must know it.
- **A choice** (yes/no, one of a few options): the model is told the choice in words in the data
  block; the sample draft gets a matching clause.
- **Free text**: goes only inside the `<form_data>` block, with a length cap.

Many options are both, e.g. "liability cap: yes/no + amount".

## 1. Form field — `backend/models.py`

- Add the field to `AgreementForm` with a type and limits: `Literal[...]` for choices,
  `Field(ge=..., le=...)` for numbers, `max_length` for text (add a `*_MAX` constant).
- Give it a default if old requests should keep working.
- Cross-field rules go in a `model_validator`.

## 2. Test the form first — `tests/test_validation.py`

- A valid value passes, each bad value is a 422. Red until step 1 is right.

## 3. Prompt — `backend/prompt.py` (and `facts.py` for facts)

- Choice or free text: add it to `form_data()` in words the model understands
  (`"include"` / `"leave out"`, a sentence for each option). Never put the raw number there.
- Fact: add a placeholder to `facts.PLACEHOLDERS` with a one-line meaning, and its value to
  `facts.placeholder_values()` using the existing formatters (`format_money`, `format_date`).
  If the clause must always appear, add it to rule 5 of `SYSTEM_PROMPT`.
- Test in `tests/test_prompt.py`: the value reaches the data block, and a fact does **not**
  appear anywhere in the messages.

## 4. Template and sample — `backend/document.py`

- Add or change the clause in `sample_clauses()` so a draft without a model reflects the
  option, using the placeholder for any fact.
- Only touch `render_document()` if the option changes the fixed parts (parties, signatures).

## 5. Figure check — `backend/facts.py`

- A new fact must be recognised by `check_document`: add it to the allowed set it belongs to
  (days, months, money, dates) or add a new matcher, and warn if it's missing from the text.
- Without this, the "anything else with a digit" pass will flag the new figure.

## 6. Tests — `tests/`

- `test_factcheck.py`: add the option to `test_sample_drafts_pass_their_own_check`; add a case
  to `test_edits_that_break_a_figure_are_flagged` that changes the new figure.
- `test_drafting.py`: a `FakeClient` reply (`clauses_json(...)`) using the new placeholder
  renders the form's value; a reply that writes a wrong value is flagged.
- `test_api.py`: the option switches the sample draft (like the confidentiality test).
- No network, no key.

## 7. UI — `frontend/index.html` and `frontend/app.js`

- Add the input to the right `<fieldset>` with the same limits as the model.
- Read it in `readForm()` and set it in `fillForm()`; add it to `backend/examples.py` if the
  example should show it.
- Build any new DOM with `textContent`.

## 8. Docs

- `README.md`: add the option to the form table.
- `TICKETS.md`: add a ticket for it (next `LEGAL-n`), acceptance criteria, mark it Done.

## Done when

- `uv run pytest -q` is green.
- The sample draft for the example form still has no warnings.
- README and TICKETS mention it.
- One PR titled `LEGAL-<n>: <summary>`.
