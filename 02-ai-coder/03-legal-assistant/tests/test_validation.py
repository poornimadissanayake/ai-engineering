"""The form model: caps and cross-field rules are enforced before any prompt is built."""

import pytest

from backend.models import ADDRESS_MAX, EXTRA_MAX, NAME_MAX, SERVICES_MAX


def sample(client, body):
    return client.post("/api/sample", json=body)


def test_example_form_is_valid(client, form):
    assert sample(client, form).status_code == 200


@pytest.mark.parametrize(
    "path, value",
    [
        (("client", "name"), "x" * (NAME_MAX + 1)),
        (("consultant", "address"), "x" * (ADDRESS_MAX + 1)),
        (("services",), "x" * (SERVICES_MAX + 1)),
        (("services",), "too short"),
        (("extra_instructions",), "x" * (EXTRA_MAX + 1)),
        (("governing_law",), "x" * 101),
        (("client", "name"), "   "),
    ],
)
def test_length_caps(client, form, path, value):
    target = form
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    assert sample(client, form).status_code == 422


@pytest.mark.parametrize(
    "change",
    [
        {"currency": "pounds"},
        {"currency": "gbp1"},
        {"fee_amount": "0"},
        {"fee_amount": "-5"},
        {"fee_amount": "150.555"},
        {"fee_model": "commission"},
        {"ip_ownership": "shared"},
        {"payment_days": 0},
        {"payment_days": 181},
        {"termination_notice_days": 0},
        {"term_months": 0},
        {"term_months": 121},
        {"start_date": "next week"},
        {"surprise": "field"},
    ],
)
def test_bad_values_are_rejected(client, form, change):
    assert sample(client, {**form, **change}).status_code == 422


def test_term_needs_exactly_one_of_end_date_and_months(client, form):
    both = {**form, "end_date": "2027-06-30", "term_months": 6}
    neither = {**form, "end_date": None, "term_months": None}
    for body in (both, neither):
        response = sample(client, body)
        assert response.status_code == 422
        assert "either an end date or a term in months" in response.text


def test_end_date_must_be_after_start(client, form):
    body = {**form, "term_months": None, "end_date": "2026-12-31"}
    response = sample(client, body)
    assert response.status_code == 422
    assert "after the start date" in response.text


def test_pdf_document_is_capped(client):
    assert client.post("/api/pdf", json={"document": ""}).status_code == 422
    assert client.post("/api/pdf", json={"document": "x" * 60_001}).status_code == 422
