"""FastAPI app: drafting, sample drafts, the figure check, PDF download, and the static UI at /."""

from datetime import date
from pathlib import Path
from typing import Any

import openai
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from . import drafting
from .document import agreement_date, render_document, sample_clauses
from .examples import EXAMPLE_FORM
from .facts import DISCLAIMER, check_document
from .models import AgreementForm, CheckRequest, DraftResponse, PdfRequest
from .pdf import make_pdf

PROJECT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = PROJECT_DIR / "frontend"

load_dotenv(PROJECT_DIR / ".env")


def get_llm_client() -> Any:
    try:
        return drafting.make_client()
    except drafting.DraftingUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


def _finish(form: AgreementForm, clauses) -> dict:
    document = render_document(form, clauses)
    return {"document": document, "warnings": check_document(form, document, agreement_date(form))}


def create_app() -> FastAPI:
    app = FastAPI(title="Legal Assistant")

    @app.get("/api/health")
    def health() -> dict:
        return {
            "status": "ok",
            "drafting": "on" if drafting.drafting_enabled() else "off",
            "disclaimer": DISCLAIMER,
        }

    @app.get("/api/example")
    def example() -> dict:
        return EXAMPLE_FORM

    @app.post("/api/draft", response_model=DraftResponse)
    def draft(form: AgreementForm, client: Any = Depends(get_llm_client)) -> dict:
        try:
            clauses = drafting.draft_clauses(client, form)
        except openai.APITimeoutError as exc:
            raise HTTPException(status_code=504, detail="The model took too long. Try again.") from exc
        except openai.APIError as exc:
            raise HTTPException(status_code=502, detail=f"Model call failed: {exc}") from exc
        except drafting.DraftingError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        return _finish(form, clauses)

    @app.post("/api/sample", response_model=DraftResponse)
    def sample(form: AgreementForm) -> dict:
        result = _finish(form, sample_clauses(form))
        if form.extra_instructions:
            result["warnings"].append("The sample draft does not apply the extra instructions.")
        return result

    @app.post("/api/check")
    def check(body: CheckRequest) -> dict:
        return {"warnings": check_document(body.form, body.document, agreement_date(body.form))}

    @app.post("/api/pdf")
    def pdf(body: PdfRequest) -> Response:
        return Response(
            content=make_pdf(body.document),
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="consulting-agreement-draft.pdf"'},
        )

    # Last, so the /api routes above win.
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    return app


app = create_app()
