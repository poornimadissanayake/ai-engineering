"""The fixed document template, and the deterministic sample clauses used without a model.

The template (title, parties, numbered clauses, signature block, date) is code. Only the clause
headings and wording can come from the model, and the facts inside them come from `facts.fill`.
"""

from datetime import date

from .facts import DISCLAIMER, fill, format_date, one_line, placeholder_values
from .models import AgreementForm, Clause

TITLE = "CONSULTING AGREEMENT"
SIGNATURE_LINE = "______________________________"


def agreement_date(form: AgreementForm) -> date:
    return form.agreement_date or date.today()


def render_document(form: AgreementForm, clauses: list[Clause]) -> str:
    values = placeholder_values(form)
    client, consultant = form.client, form.consultant
    lines = [
        TITLE,
        DISCLAIMER,
        "",
        f'This Consulting Agreement (the "Agreement") is dated {format_date(agreement_date(form))}.',
        "",
        "BETWEEN",
        "",
        f'{client.name}, of {one_line(client.address)} (the "Client")',
        "",
        "AND",
        "",
        f'{consultant.name}, of {one_line(consultant.address)} (the "Consultant").',
        "",
        "The parties agree as follows.",
        "",
    ]
    for number, clause in enumerate(clauses, start=1):
        heading = fill(one_line(clause.heading), values).upper()
        lines.append(f"{number}. {heading}")
        for paragraph in clause.text.split("\n"):
            if paragraph.strip():
                lines.append(fill(paragraph.strip(), values))
        lines.append("")

    lines += ["SIGNATURES", ""]
    for role, party in (("the Client", client), ("the Consultant", consultant)):
        lines += [
            f"Signed by or on behalf of {role}",
            f"Name: {party.name}",
            f"Signature: {SIGNATURE_LINE}",
            f"Date: {SIGNATURE_LINE}",
            "",
        ]
    return "\n".join(lines).rstrip() + "\n"


def sample_clauses(form: AgreementForm) -> list[Clause]:
    """A plain, deterministic set of clauses built from the form. No model involved."""
    fee_detail = {
        "hourly": "The Consultant shall invoice monthly in arrears, showing the hours worked.",
        "fixed": (
            "The Consultant may invoice the fixed fee when the Services are complete, or in "
            "instalments if the parties agree them in writing."
        ),
        "retainer": "The Consultant shall invoice the retainer monthly in advance.",
    }[form.fee_model]
    ip_text = {
        "client": (
            "All intellectual property rights in work product the Consultant creates for the "
            "Client under this Agreement belong to the Client on creation. The Consultant shall "
            "sign any document reasonably needed to confirm this. The Consultant keeps its "
            "pre-existing materials and general know-how."
        ),
        "consultant": (
            "The Consultant owns all intellectual property rights in work product it creates "
            "under this Agreement. The Client may use the deliverables it has paid for only for "
            "the purpose for which they were supplied."
        ),
        "licensed": (
            "The Consultant owns all intellectual property rights in work product it creates "
            "under this Agreement and grants the Client a non-exclusive, perpetual, "
            "royalty-free licence to use that work product for the Client's own business. The "
            "licence starts when the related fees have been paid."
        ),
    }[form.ip_ownership]

    clauses = [
        Clause(
            heading="Services",
            text=(
                'The Consultant shall provide the following services to the Client (the "Services"): '
                "{{SERVICES}}\nThe Consultant shall perform the Services with reasonable skill, "
                "care and diligence, and shall decide how the Services are carried out."
            ),
        ),
        Clause(
            heading="Term",
            text=(
                "This Agreement starts on {{START_DATE}} and continues {{TERM}}, unless it is "
                "ended earlier under the Termination clause."
            ),
        ),
        Clause(
            heading="Fees and payment",
            text=(
                "In return for the Services, the Client shall pay the Consultant {{FEE}}. "
                f"{fee_detail}\nThe Client shall pay each valid invoice within {{{{PAYMENT_DAYS}}}} "
                "days of receiving it. Fees are exclusive of any applicable sales tax or VAT, "
                "which the Client shall pay in addition."
            ),
        ),
        Clause(
            heading="Expenses",
            text=(
                "The Client shall reimburse reasonable expenses the Consultant incurs in "
                "providing the Services, if the Client approved them in writing in advance and "
                "the Consultant provides receipts."
            ),
        ),
        Clause(
            heading="Independent contractor",
            text=(
                "The Consultant is an independent contractor and not an employee, worker, agent "
                "or partner of the Client. The Consultant is responsible for its own tax and "
                "social security contributions."
            ),
        ),
    ]
    if form.confidentiality:
        clauses.append(
            Clause(
                heading="Confidentiality",
                text=(
                    "Each party shall keep confidential all information about the other party's "
                    "business that it receives under this Agreement, and shall use it only to "
                    "perform this Agreement. This does not apply to information that is public "
                    "through no fault of the receiving party, or that the law requires to be "
                    "disclosed. This clause continues after this Agreement ends."
                ),
            )
        )
    clauses += [
        Clause(heading="Intellectual property", text=ip_text),
        Clause(
            heading="Termination",
            text=(
                "Either party may end this Agreement by giving the other at least "
                "{{NOTICE_DAYS}} days' written notice. Either party may end it immediately by "
                "written notice if the other commits a material breach and does not put it "
                "right within a reasonable time of being asked to.\nOn termination the Client "
                "shall pay for Services properly performed up to the date it ends."
            ),
        ),
        Clause(
            heading="Liability",
            text=(
                "Neither party is liable to the other for indirect or consequential loss. "
                "Nothing in this Agreement limits liability that cannot be limited by law."
            ),
        ),
        Clause(
            heading="Governing law",
            text=(
                "This Agreement and any dispute arising out of it are governed by the law of "
                "{{GOVERNING_LAW}}. The courts of {{GOVERNING_LAW}} have exclusive jurisdiction."
            ),
        ),
        Clause(
            heading="Entire agreement",
            text=(
                "This Agreement is the entire agreement between the parties about its subject "
                "and replaces any earlier understanding. A change to it is valid only if it is "
                "in writing and signed by both parties."
            ),
        ),
    ]
    return clauses
