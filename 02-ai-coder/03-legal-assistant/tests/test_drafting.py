"""POST /api/draft with the model replaced by a scripted fake. No network."""

import httpx
import openai
import pytest

from backend import drafting
from backend.drafting import parse_clauses
from tests.conftest import clauses_json


def draft(client, form):
    return client.post("/api/draft", json=form)


# ---------- configuration ----------

def test_no_key_gives_503_and_the_sample_still_works(client, form):
    response = draft(client, form)
    assert response.status_code == 503
    assert "CEREBRAS_API_KEY" in response.json()["detail"]
    assert client.post("/api/sample", json=form).status_code == 200


def test_default_client_is_cerebras(monkeypatch):
    monkeypatch.setenv("CEREBRAS_API_KEY", "test-key")
    made = drafting.make_client()
    assert str(made.base_url).startswith("https://api.cerebras.ai/v1")
    assert made.api_key == "test-key"
    assert made.timeout == drafting.TIMEOUT_SECONDS


def test_openrouter_via_llm_env(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
    monkeypatch.setenv("LLM_API_KEY", "router-key")
    made = drafting.make_client()
    assert str(made.base_url).startswith("https://openrouter.ai/api/v1")
    assert made.api_key == "router-key"


def test_cerebras_key_is_not_sent_to_another_provider(client, form, monkeypatch):
    monkeypatch.setenv("CEREBRAS_API_KEY", "cerebras-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
    assert drafting.api_key() is None
    assert draft(client, form).status_code == 503


def test_health_reports_drafting_on_and_off(client, monkeypatch):
    assert client.get("/api/health").json()["drafting"] == "off"
    monkeypatch.setenv("CEREBRAS_API_KEY", "test-key")
    assert client.get("/api/health").json()["drafting"] == "on"


# ---------- the request ----------

def test_request_is_capped_and_asks_for_json(client, form, use_fake, monkeypatch):
    monkeypatch.setenv("LEGAL_MODEL", "some-fast-model")
    fake = use_fake(clauses_json())
    assert draft(client, form).status_code == 200
    request = fake.requests[0]
    assert request["model"] == "some-fast-model"
    assert request["max_tokens"] == drafting.MAX_TOKENS
    assert request["response_format"] == {"type": "json_object"}
    assert [m["role"] for m in request["messages"]] == ["system", "user"]


def test_default_model(client, form, use_fake):
    fake = use_fake(clauses_json())
    draft(client, form)
    assert fake.requests[0]["model"] == drafting.DEFAULT_MODEL


# ---------- parsing and the retry ----------

def test_good_reply_becomes_a_document_with_facts_from_the_form(client, form, use_fake):
    use_fake(clauses_json())
    body = draft(client, form).json()
    assert set(body) == {"document", "warnings"}
    assert body["warnings"] == []
    doc = body["document"]
    assert doc.startswith("CONSULTING AGREEMENT\nDraft for review — not legal advice.")
    assert "3. FEES\nThe Client shall pay the Consultant GBP 150.00 per hour." in doc
    assert "within 30 days" in doc and "14 days' written notice" in doc
    assert "starts on 4 January 2027 and continues for 6 months" in doc
    assert "Name: Example Client Ltd" in doc and "Name: Sam Placeholder" in doc
    assert "{{" not in doc


def test_code_fences_are_tolerated():
    assert len(parse_clauses("```json\n" + clauses_json() + "\n```")) == 7


@pytest.mark.parametrize(
    "bad, reason",
    [
        ("Sure! Here is your agreement.", "not valid JSON"),
        ('{"clauses": [{"heading": "Only one", "text": "x"}]}', "did not match the schema"),
        ('{"sections": []}', "did not match the schema"),
        ("", "empty"),
    ],
)
def test_one_retry_after_an_unusable_reply(client, form, use_fake, bad, reason):
    fake = use_fake(bad, clauses_json())
    response = draft(client, form)
    assert response.status_code == 200
    assert len(fake.requests) == 2
    retry = fake.requests[1]["messages"]
    assert retry[-2] == {"role": "assistant", "content": bad}
    assert retry[-1]["role"] == "user" and reason in retry[-1]["content"]


def test_two_unusable_replies_give_502(client, form, use_fake):
    fake = use_fake("not json", "still not json")
    response = draft(client, form)
    assert response.status_code == 502
    assert "unusable twice" in response.json()["detail"]
    assert len(fake.requests) == 2


def test_upstream_errors(client, form, use_fake):
    request = httpx.Request("POST", "https://api.cerebras.ai/v1/chat/completions")
    use_fake(openai.APITimeoutError(request=request))
    assert draft(client, form).status_code == 504
    use_fake(openai.APIConnectionError(request=request))
    assert draft(client, form).status_code == 502
