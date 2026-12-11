"""The figure check: every amount, day count, month count and date must come from the form."""

import pytest

from backend.facts import check_document
from backend.models import AgreementForm
from tests.conftest import clauses_json


def sample_doc(client, form) -> str:
    response = client.post("/api/sample", json=form)
    assert response.status_code == 200, response.text
    assert response.json()["warnings"] == []
    return response.json()["document"]


def check(client, form, document) -> list[str]:
    response = client.post("/api/check", json={"form": form, "document": document})
    assert response.status_code == 200, response.text
    return response.json()["warnings"]


@pytest.mark.parametrize(
    "change",
    [
        {},
        {"fee_model": "fixed", "fee_amount": "12000"},
        {"fee_model": "retainer", "fee_amount": "4500.50", "currency": "USD"},
        {"term_months": None, "end_date": "2027-08-31"},
        {"term_months": 1},
        {"confidentiality": False, "ip_ownership": "licensed"},
        {"ip_ownership": "consultant", "payment_days": 14, "termination_notice_days": 14},
        {"services": "Migrate 3 legacy systems to the new 2027 platform."},
    ],
)
def test_sample_drafts_pass_their_own_check(client, form, change):
    sample_doc(client, {**form, **change})


def test_model_writing_a_wrong_amount_is_flagged(client, form, use_fake):
    use_fake(clauses_json(Fees="The Client shall pay GBP 200.00 per hour, due within {{PAYMENT_DAYS}} days."))
    warnings = client.post("/api/draft", json=form).json()["warnings"]
    assert any("'GBP 200.00' does not match the fee in the form (GBP 150.00)" in w for w in warnings)
    assert any("The fee from the form (GBP 150.00) does not appear" in w for w in warnings)


def test_edited_amount_is_flagged(client, form):
    doc = sample_doc(client, form).replace("GBP 150.00 per hour", "GBP 1,500.00 per hour")
    warnings = check(client, form, doc)
    assert any("GBP 1,500.00" in w for w in warnings)


@pytest.mark.parametrize(
    "old, new, expected",
    [
        ("within 30 days", "within 60 days", "'60 days' is not a day count"),
        ("14 days' written notice", "7 days' written notice", "The notice period (14 days) does not appear"),
        ("for 6 months", "for 12 months", "'12 months' does not match the term"),
        ("starts on 4 January 2027", "starts on 5 January 2027", "Date '5 January 2027'"),
        ("GBP 150.00 per hour", "£150 per hour", None),
        ("GBP 150.00 per hour", "$150 per hour", "'$150' does not match"),
        ("GBP 150.00 per hour", "150.00 EUR per hour", "'150.00 EUR' does not match"),
        ("indirect or consequential loss.", "indirect loss, and liability is capped at 25%.", "Figure '25'"),
        ("Sam Placeholder", "Someone Else", "consultant name 'Sam Placeholder' does not appear"),
        ("4 January 2027", "{{START_DATE}}", "Unfilled placeholder {{START_DATE}}"),
        ("4 January 2027", "31 February 2027", "is not a real date"),
    ],
)
def test_edits_that_break_a_figure_are_flagged(client, form, old, new, expected):
    doc = sample_doc(client, form)
    assert old in doc
    warnings = check(client, form, doc.replace(old, new))
    if expected is None:
        assert warnings == []
    else:
        assert any(expected in w for w in warnings), warnings


def test_house_numbers_and_clause_references_are_not_flagged(client, form):
    doc = sample_doc(client, form).replace(
        "unless it is ended earlier under the Termination clause", "unless it is ended earlier under clause 8"
    )
    assert check(client, form, doc) == []


def test_clause_reference_past_the_last_clause_is_flagged(client, form):
    doc = sample_doc(client, form).replace("under the Termination clause", "under clause 40")
    assert any("Figure '40'" in w for w in check(client, form, doc))


def test_characters_the_pdf_cannot_draw_are_flagged(form):
    agreement = AgreementForm.model_validate(form)
    warnings = check_document(agreement, "Example Client Ltd Sam Placeholder 契約", None)
    assert any("will show as '?'" in w for w in warnings)
