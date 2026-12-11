import copy
import json

import pytest
from fastapi.testclient import TestClient
from openai.types.chat import ChatCompletion

from backend.examples import EXAMPLE_FORM
from backend.main import create_app, get_llm_client

MODEL_ENV = ("CEREBRAS_API_KEY", "LLM_API_KEY", "LLM_BASE_URL", "LEGAL_MODEL")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    """Tests never see a real key, even if .env has one."""
    for name in MODEL_ENV:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def form() -> dict:
    """The example form with a fixed agreement date, so documents are reproducible."""
    return {**copy.deepcopy(EXAMPLE_FORM), "agreement_date": "2026-12-11"}


def completion(content: str | None) -> ChatCompletion:
    """Build a real ChatCompletion object, the same type the SDK returns."""
    return ChatCompletion.model_validate(
        {
            "id": "cmpl",
            "object": "chat.completion",
            "created": 0,
            "model": "fake",
            "choices": [
                {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}
            ],
        }
    )


def clauses_json(extra: list[dict] | None = None, **replace) -> str:
    """A well-formed model reply that uses the placeholders. replace={"Fees": "new text"}."""
    clauses = [
        {"heading": "Services", "text": "The Consultant shall provide these services: {{SERVICES}}"},
        {"heading": "Term", "text": "This Agreement starts on {{START_DATE}} and continues {{TERM}}."},
        {
            "heading": "Fees",
            "text": "The Client shall pay the Consultant {{FEE}}.\nInvoices are due within {{PAYMENT_DAYS}} days.",
        },
        {"heading": "Intellectual Property", "text": "The Client owns the work product."},
        {"heading": "Termination", "text": "Either party may terminate on {{NOTICE_DAYS}} days' written notice."},
        {"heading": "Governing Law", "text": "This Agreement is governed by the law of {{GOVERNING_LAW}}."},
        {"heading": "Entire Agreement", "text": "This is the entire agreement between the parties."},
    ]
    for clause in clauses:
        if clause["heading"] in replace:
            clause["text"] = replace[clause["heading"]]
    return json.dumps({"clauses": clauses + (extra or [])})


class FakeClient:
    """Mimics client.chat.completions.create, replaying scripted replies and recording calls."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.requests: list[dict] = []
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.requests.append({**kwargs, "messages": [dict(m) for m in kwargs["messages"]]})
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return completion(reply)


@pytest.fixture
def use_fake(app):
    def _use(*replies) -> FakeClient:
        fake = FakeClient(replies)
        app.dependency_overrides[get_llm_client] = lambda: fake
        return fake

    yield _use
    app.dependency_overrides.clear()
