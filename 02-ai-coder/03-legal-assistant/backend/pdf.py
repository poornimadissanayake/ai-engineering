"""Turns the (possibly hand-edited) document text into a PDF with fpdf2. Pure Python.

The built-in Helvetica font covers Windows-1252 (Western European letters, curly quotes, dashes,
the euro sign). Anything outside that prints as '?'; `facts.check_document` warns about it first.
"""

import re

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from .facts import DISCLAIMER

HEADING_RE = re.compile(r"^\d+\.\s+\S")
ENCODING = "windows-1252"


def pdf_safe(text: str) -> str:
    text = text.replace("\t", "    ")
    return text.encode(ENCODING, errors="replace").decode(ENCODING)


class DraftPDF(FPDF):
    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(90, 90, 90)
        self.cell(0, 10, f"{DISCLAIMER}   Page {self.page_no()} of {{nb}}", align="C")
        self.set_text_color(0, 0, 0)


def make_pdf(document: str, title: str = "Consulting agreement (draft)") -> bytes:
    pdf = DraftPDF(format="A4")
    pdf.core_fonts_encoding = ENCODING
    pdf.set_title(title)
    pdf.set_creator("legal-assistant")
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(auto=True, margin=22)
    pdf.add_page()

    lines = pdf_safe(document).splitlines()
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    for i, line in enumerate(lines):
        if not line.strip():
            pdf.ln(3)
            continue
        if i == first:
            pdf.set_font("helvetica", "B", 15)
            pdf.multi_cell(0, 9, line.strip(), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        elif HEADING_RE.match(line):
            pdf.ln(1)
            pdf.set_font("helvetica", "B", 11)
            pdf.multi_cell(0, 6, line.strip(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        else:
            pdf.set_font("helvetica", "", 10.5)
            pdf.multi_cell(0, 5.5, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    return bytes(pdf.output())
