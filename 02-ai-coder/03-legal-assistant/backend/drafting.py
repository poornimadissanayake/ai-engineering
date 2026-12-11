"""The model call: an OpenAI-compatible client (Cerebras by default), JSON parsing and one retry."""

import json
import os
import re
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from .models import AgreementForm, Clause, ClauseList
from .prompt import build_messages, retry_message

CEREBRAS_BASE_URL = "https://api.cerebras.ai/v1"
DEFAULT_MODEL = "gpt-oss-120b"
MAX_TOKENS = 4000       # a full set of clauses is ~1,500 tokens; reasoning models need headroom
TIMEOUT_SECONDS = 60.0
TEMPERATURE = 0.2

FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.I)


class DraftingUnavailableError(RuntimeError):
    """No API key: drafting with the model is switched off."""


class DraftingError(RuntimeError):
    """The model's reply was unusable twice in a row."""


def base_url() -> str:
    return os.getenv("LLM_BASE_URL") or CEREBRAS_BASE_URL


def api_key() -> str | None:
    """LLM_API_KEY always wins. CEREBRAS_API_KEY is only used when talking to Cerebras, so a
    Cerebras key is never sent to some other provider set in LLM_BASE_URL."""
    if os.getenv("LLM_API_KEY"):
        return os.getenv("LLM_API_KEY")
    if base_url().rstrip("/") == CEREBRAS_BASE_URL:
        return os.getenv("CEREBRAS_API_KEY") or None
    return None


def model_name() -> str:
    return os.getenv("LEGAL_MODEL") or DEFAULT_MODEL


def drafting_enabled() -> bool:
    return api_key() is not None


def make_client() -> OpenAI:
    key = api_key()
    if not key:
        raise DraftingUnavailableError(
            "Drafting with the model is off: set CEREBRAS_API_KEY (or LLM_BASE_URL and "
            "LLM_API_KEY) in .env and restart. The form and the sample draft work without it."
        )
    return OpenAI(base_url=base_url(), api_key=key, timeout=TIMEOUT_SECONDS, max_retries=1)


def parse_clauses(content: str | None) -> list[Clause]:
    """Turn the model's reply into validated clauses, or raise ValueError saying what's wrong."""
    if not content or not content.strip():
        raise ValueError("the reply was empty")
    text = FENCE_RE.sub("", content.strip())
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"not valid JSON ({exc.msg} at line {exc.lineno})") from exc
    try:
        return ClauseList.model_validate(data).clauses
    except ValidationError as exc:
        problems = "; ".join(
            f"{'.'.join(str(p) for p in err['loc']) or 'root'}: {err['msg']}" for err in exc.errors()[:5]
        )
        raise ValueError(f"JSON did not match the schema ({problems})") from exc


def draft_clauses(client: Any, form: AgreementForm, model: str | None = None) -> list[Clause]:
    """Ask for the clauses; if the reply is unusable, say why and ask once more."""
    messages = build_messages(form)
    last_error = ""
    for attempt in range(2):
        response = client.chat.completions.create(
            model=model or model_name(),
            messages=messages,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        try:
            return parse_clauses(content)
        except ValueError as exc:
            last_error = str(exc)
            if attempt == 0:
                messages = messages + [
                    {"role": "assistant", "content": content or ""},
                    retry_message(last_error),
                ]
    raise DraftingError(f"The model's reply was unusable twice: {last_error}")
