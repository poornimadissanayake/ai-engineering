"""The agreement form and the clause JSON the model must return, as Pydantic models.

Every length cap lives here, so the API rejects oversized input (422) before any prompt is built.
"""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

NAME_MAX = 200
ADDRESS_MAX = 500
SERVICES_MAX = 2000
LAW_MAX = 100
EXTRA_MAX = 1000
DOCUMENT_MAX = 60_000

FeeModel = Literal["hourly", "fixed", "retainer"]
IpOwnership = Literal["client", "consultant", "licensed"]


class Party(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=1, max_length=NAME_MAX)
    address: str = Field(min_length=1, max_length=ADDRESS_MAX)


class AgreementForm(BaseModel):
    """Everything the user types into the form. These are the facts the document must match."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    client: Party
    consultant: Party
    services: str = Field(min_length=10, max_length=SERVICES_MAX)
    start_date: date
    # Exactly one of these two.
    end_date: date | None = None
    term_months: int | None = Field(default=None, ge=1, le=120)
    fee_model: FeeModel
    fee_amount: Decimal = Field(gt=0, le=Decimal("100000000"), max_digits=12, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    payment_days: int = Field(ge=1, le=180)
    governing_law: str = Field(min_length=2, max_length=LAW_MAX)
    confidentiality: bool = True
    ip_ownership: IpOwnership = "client"
    termination_notice_days: int = Field(ge=1, le=365)
    extra_instructions: str = Field(default="", max_length=EXTRA_MAX)
    # The date printed at the top. Blank means today.
    agreement_date: date | None = None

    @model_validator(mode="after")
    def _one_term(self) -> "AgreementForm":
        if (self.end_date is None) == (self.term_months is None):
            raise ValueError("Give either an end date or a term in months, not both and not neither.")
        if self.end_date is not None and self.end_date <= self.start_date:
            raise ValueError("The end date must be after the start date.")
        return self


class Clause(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    heading: str = Field(min_length=1, max_length=120)
    text: str = Field(min_length=1, max_length=4000)


class ClauseList(BaseModel):
    """The only shape accepted from the model: {"clauses": [{"heading", "text"}, ...]}."""

    clauses: list[Clause] = Field(min_length=3, max_length=20)


class DraftResponse(BaseModel):
    document: str
    warnings: list[str]


class CheckRequest(BaseModel):
    form: AgreementForm
    document: str = Field(min_length=1, max_length=DOCUMENT_MAX)


class PdfRequest(BaseModel):
    document: str = Field(min_length=1, max_length=DOCUMENT_MAX)
