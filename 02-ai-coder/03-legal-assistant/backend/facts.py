"""Facts from the form: how they are written, how they get into the text, and the check afterwards.

The model never writes a name, amount, date or day count. It writes placeholders such as
{{FEE}} and this module replaces them with values formatted from the form. `check_document`
then scans the finished text (including any hand edits) and flags every figure that does not
match the form.
"""

import re
from datetime import date
from decimal import Decimal, InvalidOperation

from .models import AgreementForm

DISCLAIMER = "Draft for review — not legal advice."

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

FEE_BASIS = {
    "hourly": "an hourly rate",
    "fixed": "a fixed fee for the whole engagement",
    "retainer": "a monthly retainer",
}

IP_OWNERSHIP = {
    "client": "the Client owns all work product created for it under this Agreement",
    "consultant": "the Consultant keeps ownership of all work product and the Client gets no licence beyond what is written",
    "licensed": (
        "the Consultant keeps ownership of the work product and grants the Client a "
        "non-exclusive, perpetual licence to use it for the Client's own business"
    ),
}

# The placeholders the model may use. Anything else in {{...}} is left visible and flagged.
PLACEHOLDERS = {
    "SERVICES": "the services description from the form, word for word",
    "START_DATE": "the start date",
    "TERM": "how long it runs, e.g. 'until <end date>' or 'for <n> months'",
    "FEE": "the fee with its basis, e.g. 'USD 150.00 per hour'",
    "PAYMENT_DAYS": "the number of days to pay an invoice (write it as '{{PAYMENT_DAYS}} days')",
    "NOTICE_DAYS": "the termination notice period in days (write it as '{{NOTICE_DAYS}} days')",
    "GOVERNING_LAW": "the governing law, e.g. 'England and Wales'",
}

PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z_]+)\s*\}\}")

# Currencies the check recognises in text, on top of whatever the form uses.
KNOWN_CURRENCIES = {
    "USD", "EUR", "GBP", "AUD", "CAD", "NZD", "CHF", "JPY", "INR", "SGD", "HKD",
    "LKR", "ZAR", "SEK", "NOK", "DKK", "AED", "CNY",
}
SYMBOLS = {"$": {"USD", "AUD", "CAD", "NZD", "SGD", "HKD"}, "£": {"GBP"}, "€": {"EUR"}, "¥": {"JPY", "CNY"}}


# ---------- formatting ----------

def format_date(value: date) -> str:
    return f"{value.day} {MONTHS[value.month - 1]} {value.year}"


def format_money(amount: Decimal, currency: str) -> str:
    return f"{currency} {amount:,.2f}"


def fee_phrase(form: AgreementForm) -> str:
    money = format_money(form.fee_amount, form.currency)
    if form.fee_model == "hourly":
        return f"{money} per hour"
    if form.fee_model == "retainer":
        return f"{money} per month"
    return f"a fixed fee of {money}"


def term_phrase(form: AgreementForm) -> str:
    if form.end_date is not None:
        return f"until {format_date(form.end_date)}"
    months = form.term_months
    return f"for {months} month{'s' if months != 1 else ''}"


def one_line(text: str) -> str:
    return " ".join(text.split())


def placeholder_values(form: AgreementForm) -> dict[str, str]:
    return {
        "SERVICES": one_line(form.services),
        "START_DATE": format_date(form.start_date),
        "TERM": term_phrase(form),
        "FEE": fee_phrase(form),
        "PAYMENT_DAYS": str(form.payment_days),
        "NOTICE_DAYS": str(form.termination_notice_days),
        "GOVERNING_LAW": one_line(form.governing_law),
    }


def fill(text: str, values: dict[str, str]) -> str:
    """Replace known {{PLACEHOLDERS}}; leave unknown ones as they are so the check flags them."""

    def _sub(match: re.Match) -> str:
        return values.get(match.group(1).upper(), match.group(0))

    return PLACEHOLDER_RE.sub(_sub, text)


# ---------- the check ----------

SEP = "[ \u00a0]"  # a space, not a line break
AMOUNT = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
MONEY_PATTERNS = [
    re.compile(rf"\b(?P<code>[A-Z]{{3}}){SEP}?(?P<amount>{AMOUNT})"),
    re.compile(rf"(?P<amount>{AMOUNT}){SEP}?(?P<code>[A-Z]{{3}})\b"),
    re.compile(rf"(?P<symbol>[$£€¥]){SEP}?(?P<amount>{AMOUNT})"),
]
DAYS_RE = re.compile(r"\b(\d+)\)?[\s-]*(?:calendar\s+|business\s+|working\s+)?days?\b", re.I)
MONTHS_RE = re.compile(r"\b(\d+)\)?[\s-]*(?:calendar\s+)?months?\b", re.I)
_MONTH_NAMES = "|".join(MONTHS)
DATE_PATTERNS = [
    ("dmy", re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MONTH_NAMES}),?\s+(\d{{4}})\b")),
    ("mdy", re.compile(rf"\b({_MONTH_NAMES})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b")),
    ("iso", re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")),
]
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")
HEADING_NUMBER_RE = re.compile(r"^\d+\.\s", re.M)
CLAUSE_REF_RE = re.compile(r"\bclauses?\s+$", re.I)


def _to_decimal(text: str) -> Decimal | None:
    try:
        return Decimal(text.replace(",", ""))
    except InvalidOperation:
        return None


def _parse_date(kind: str, groups: tuple[str, ...]) -> date | None:
    try:
        if kind == "dmy":
            return date(int(groups[2]), MONTHS.index(groups[1]) + 1, int(groups[0]))
        if kind == "mdy":
            return date(int(groups[2]), MONTHS.index(groups[0]) + 1, int(groups[1]))
        return date(int(groups[0]), int(groups[1]), int(groups[2]))
    except ValueError:
        return None


def _numbers_in(text: str) -> set[Decimal]:
    return {d for d in (_to_decimal(m.group(0)) for m in NUMBER_RE.finditer(text)) if d is not None}


def check_document(form: AgreementForm, document: str, agreement_date: date | None = None) -> list[str]:
    """Return one warning per figure that doesn't match the form, plus anything missing.

    Names and addresses are masked out first (house numbers and postcodes are the user's own
    text), then money, day counts, month counts and dates are matched against the form. Any
    number left over that isn't a clause number and isn't in the user's own free text is
    flagged too, so a model that invents a liability cap or an interest rate gets caught.
    """
    warnings: list[str] = []
    warn = warnings.append

    masked = document
    for text in (
        form.client.name, form.consultant.name,
        form.client.address, form.consultant.address,
        one_line(form.client.address), one_line(form.consultant.address),
    ):
        if text:
            masked = masked.replace(text, " " * len(text))
    covered: list[tuple[int, int]] = []

    def is_covered(start: int, end: int) -> bool:
        return any(s < end and start < e for s, e in covered)

    for match in PLACEHOLDER_RE.finditer(document):
        warn(f"Unfilled placeholder {match.group(0)}.")

    for label, name in (("client", form.client.name), ("consultant", form.consultant.name)):
        if name not in document:
            warn(f"The {label} name '{name}' does not appear in the document.")

    # Money
    fee_text = format_money(form.fee_amount, form.currency)
    fee_seen = False
    for pattern in MONEY_PATTERNS:
        for match in pattern.finditer(masked):
            groups = match.groupdict()
            code = groups.get("code")
            if code is not None and code not in KNOWN_CURRENCIES | {form.currency}:
                continue
            if is_covered(*match.span()):
                continue
            covered.append(match.span())
            amount = _to_decimal(groups["amount"])
            currencies = {code} if code else SYMBOLS[groups["symbol"]]
            if amount == form.fee_amount and form.currency in currencies:
                fee_seen = True
            else:
                warn(f"Amount '{match.group(0)}' does not match the fee in the form ({fee_text}).")
    if not fee_seen:
        warn(f"The fee from the form ({fee_text}) does not appear in the document.")

    # Day counts
    allowed_days = {form.payment_days: "payment terms", form.termination_notice_days: "notice period"}
    days_seen: set[int] = set()
    for match in DAYS_RE.finditer(masked):
        covered.append(match.span())
        value = int(match.group(1))
        days_seen.add(value)
        if value not in allowed_days:
            expected = ", ".join(f"{d} ({what})" for d, what in allowed_days.items())
            warn(f"'{match.group(0)}' is not a day count from the form (expected {expected}).")
    if form.payment_days not in days_seen:
        warn(f"The payment terms ({form.payment_days} days) do not appear in the document.")
    if form.termination_notice_days not in days_seen:
        warn(f"The notice period ({form.termination_notice_days} days) does not appear in the document.")

    # Month counts
    for match in MONTHS_RE.finditer(masked):
        covered.append(match.span())
        if int(match.group(1)) != form.term_months:
            expected = f"{form.term_months} months" if form.term_months else "none; the form gives an end date"
            warn(f"'{match.group(0)}' does not match the term in the form ({expected}).")
    if form.term_months and not any(int(m.group(1)) == form.term_months for m in MONTHS_RE.finditer(masked)):
        warn(f"The term ({form.term_months} months) does not appear in the document.")

    # Dates
    allowed_dates = {form.start_date, form.end_date, agreement_date or form.agreement_date} - {None}
    dates_seen: set[date] = set()
    for kind, pattern in DATE_PATTERNS:
        for match in pattern.finditer(masked):
            if is_covered(*match.span()):
                continue
            covered.append(match.span())
            parsed = _parse_date(kind, match.groups())
            if parsed is None:
                warn(f"'{match.group(0)}' is not a real date.")
                continue
            dates_seen.add(parsed)
            if parsed not in allowed_dates:
                warn(f"Date '{match.group(0)}' is not a date from the form.")
    if form.start_date not in dates_seen:
        warn(f"The start date ({format_date(form.start_date)}) does not appear in the document.")
    if form.end_date and form.end_date not in dates_seen:
        warn(f"The end date ({format_date(form.end_date)}) does not appear in the document.")

    # Anything else with a digit in it.
    heading_starts = {m.start() for m in HEADING_NUMBER_RE.finditer(masked)}
    free_numbers = _numbers_in(f"{form.services} {form.extra_instructions} {form.governing_law}")
    clause_count = len(heading_starts)
    for match in NUMBER_RE.finditer(masked):
        if is_covered(*match.span()) or match.start() in heading_starts:
            continue
        value = _to_decimal(match.group(0))
        if value in free_numbers:
            continue
        before = masked[max(0, match.start() - 10):match.start()]
        if CLAUSE_REF_RE.search(before) and value is not None and 1 <= value <= clause_count:
            continue
        warn(f"Figure '{match.group(0)}' is not from the form.")

    # Characters the PDF's built-in font can't draw.
    odd = sorted({ch for ch in document if not _pdf_can_draw(ch)})
    if odd:
        warn(f"These characters will show as '?' in the PDF: {' '.join(odd[:10])}")

    return list(dict.fromkeys(warnings))


def _pdf_can_draw(ch: str) -> bool:
    if ch in "\n\t":
        return True
    try:
        ch.encode("cp1252")
    except UnicodeEncodeError:
        return False
    return True
