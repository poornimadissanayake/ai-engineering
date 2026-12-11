"""Health, the static UI, the example and sample endpoints, and the PDF download."""

import io

from pypdf import PdfReader

DISCLAIMER = "Draft for review — not legal advice."


def test_health(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["disclaimer"] == DISCLAIMER


def test_ui_is_served_with_the_disclaimer(client):
    response = client.get("/")
    assert response.status_code == 200
    assert DISCLAIMER in response.text
    assert client.get("/app.js").status_code == 200
    assert client.get("/styles.css").status_code == 200


def test_example_form_round_trips_through_the_sample(client):
    example = client.get("/api/example").json()
    response = client.post("/api/sample", json=example)
    assert response.status_code == 200
    assert response.json()["document"].startswith("CONSULTING AGREEMENT\n" + DISCLAIMER)


def test_sample_is_deterministic_and_needs_no_key(client, form):
    first = client.post("/api/sample", json=form).json()
    second = client.post("/api/sample", json=form).json()
    assert first == second
    assert "is dated 11 December 2026" in first["document"]


def test_sample_says_it_ignores_extra_instructions(client, form):
    body = client.post("/api/sample", json={**form, "extra_instructions": "Make it formal."}).json()
    assert body["warnings"] == ["The sample draft does not apply the extra instructions."]


def test_confidentiality_switch_changes_the_draft(client, form):
    on = client.post("/api/sample", json=form).json()["document"]
    off = client.post("/api/sample", json={**form, "confidentiality": False}).json()["document"]
    assert "CONFIDENTIALITY" in on and "CONFIDENTIALITY" not in off


def test_pdf_download(client, form):
    document = client.post("/api/sample", json=form).json()["document"]
    response = client.post("/api/pdf", json={"document": document})
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    text = PdfReader(io.BytesIO(response.content)).pages[0].extract_text()
    assert "CONSULTING AGREEMENT" in text
    assert "GBP 150.00 per hour" in text


def test_every_pdf_page_has_the_footer(client, form):
    document = client.post("/api/sample", json=form).json()["document"]
    long_document = document + ("\nAn extra paragraph to push the document over several pages." * 200)
    reader = PdfReader(io.BytesIO(client.post("/api/pdf", json={"document": long_document}).content))
    assert len(reader.pages) > 2
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        assert DISCLAIMER in text
        assert f"Page {number} of {len(reader.pages)}" in text


def test_pdf_survives_characters_outside_the_font(client):
    response = client.post("/api/pdf", json={"document": "CONSULTING AGREEMENT\n契約 — “quotes” €5"})
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF")
