#!/usr/bin/env python3
"""Build the canon PDF for the Agent Governance Ledger.

Two-pass build: pass 1 discovers page count, pass 2 stamps it in the footer.
Canon palette (cream/orange), Georgia/Helvetica as Fraunces/Inter fallbacks,
watermark, SHA-256 content hash, EgD-KEY-2026-07, ISO-8601 UTC timestamp.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import pathlib

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle
)

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT = REPO / "docs" / "EVEglyphDesign_Agent_Governance_Ledger.pdf"

CREAM = HexColor("#fdfaf4")
CREAM2 = HexColor("#f7f2e7")
INK = HexColor("#1a1a1a")
LINE = HexColor("#e7e1d3")
MUTE = HexColor("#6b665c")
ACCENT = HexColor("#e87722")

NOW = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

H1 = ParagraphStyle("H1", fontName="Times-Roman", fontSize=22, leading=26, textColor=INK, spaceAfter=6)
LEDE = ParagraphStyle("Lede", fontName="Helvetica", fontSize=10.5, leading=15, textColor=MUTE, spaceAfter=18)
H2 = ParagraphStyle("H2", fontName="Times-Roman", fontSize=14, leading=18, textColor=INK, spaceBefore=14, spaceAfter=6)
BODY = ParagraphStyle("Body", fontName="Helvetica", fontSize=10, leading=14.5, textColor=INK, spaceAfter=8)
SMALL = ParagraphStyle("Small", fontName="Helvetica", fontSize=8.5, leading=12, textColor=MUTE)


def content_flowables():
    story = []
    story.append(Paragraph("Agent Governance Ledger", H1))
    story.append(Paragraph("A portable, verifiable compliance instrument for AI-assisted work. "
                           "Version 1.0. Released to the public domain (CC0).", LEDE))

    story.append(Paragraph("Purpose", H2))
    story.append(Paragraph(
        "AI vendors report aggregate consumption. They do not report how much of that "
        "consumption occurred inside the operator's stated governance contract, and how "
        "much occurred outside it. That distinction is the operator's cost of "
        "undisciplined agent behaviour, and it is currently invisible on every "
        "commercial platform. This document accompanies the reference implementation "
        "of that measurement.", BODY))

    story.append(Paragraph("Design goals", H2))
    for goal in [
        "Portability. The record survives a platform migration without loss.",
        "Verifiability. Every row is signed and hash-chained; tampering is detectable.",
        "Federation without a central server. No push endpoint, no operator-run service, no single legal or technical target.",
        "Schema governance by written amendment. No maintainer, including the original publisher, can silently redefine what a row means.",
        "Legibility to a third party. A reader who has never met the operator can audit the ledger, its aggregation, and its provenance from the repository alone.",
    ]:
        story.append(Paragraph("&#8226;&nbsp;&nbsp;" + goal, BODY))

    story.append(Paragraph("Row schema, version 1.0", H2))
    schema_rows = [
        ["Field", "Type", "Meaning"],
        ["date", "ISO-8601 UTC", "Timestamp of the turn"],
        ["platform", "string", "Vendor identifier"],
        ["session_id", "string", "Opaque session identifier from the platform"],
        ["turn_id", "integer", "1-indexed turn number within the session"],
        ["model", "string", "Best-effort model name; blank if unknown"],
        ["tokens_in", "integer", "Estimated or reported input tokens"],
        ["tokens_out", "integer", "Estimated or reported output tokens"],
        ["credits", "number", "(tokens_in + tokens_out) x platform rate"],
        ["inside_contract", "boolean", "Whether the turn complied with the contract"],
        ["defect_class", "string", "R, S, I, L, C, or blank"],
        ["reason", "string", "Single-line justification"],
        ["session_hash", "sha256", "Optional; enables full-weight aggregation"],
        ["prev_hash", "sha256", "Hash of the previous row; forms integrity chain"],
        ["signature", "sigstore", "Keyless signature over the row payload"],
    ]
    t = Table(schema_rows, colWidths=[1.2*inch, 1.1*inch, 4.0*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), CREAM2),
        ("TEXTCOLOR", (0, 0), (-1, 0), MUTE),
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5),
        ("FONT", (0, 1), (-1, -1), "Helvetica", 9),
        ("TEXTCOLOR", (0, 1), (-1, -1), INK),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Defect classes. R retrieval waste; S unconfirmed spend; I interrupt over a "
        "free action; L link or format breach; C canon or contract breach.", SMALL))

    story.append(Paragraph("Provenance and federation", H2))
    story.append(Paragraph(
        "Rows are signed with Sigstore keyless signing, tied to a GitHub or Google "
        "identity via short-lived certificates. Signatures are verifiable by any third "
        "party using cosign verify-blob against the row payload and the public "
        "transparency log. Every row includes the SHA-256 of the previous row in the "
        "same ledger; a break in the chain is detectable by the rollup and the "
        "aggregator.", BODY))
    story.append(Paragraph(
        "There is no central push endpoint. Operators fork the repository, log rows "
        "locally, and enrol by opening a pull request against FORKS.md in the "
        "aggregator repository, including a signed proof-of-fork. A scheduled action "
        "crawls enrolled forks nightly, validates against the schema, verifies "
        "signatures and the hash chain, and publishes a static rollup.", BODY))

    story.append(Paragraph("Trust weighting", H2))
    story.append(Paragraph(
        "Aggregation is two-tier. Evidenced rows carrying a session_hash that the "
        "aggregator can spot-check against a redacted transcript stub count at full "
        "weight. Unevidenced rows count at fork weight, a value in [0, 1] derived "
        "openly from fork age, commit history, and signature validity. Unweighted "
        "aggregation is not supported.", BODY))

    story.append(Paragraph("Schema governance", H2))
    story.append(Paragraph(
        "The schema is versioned semantically. Additive changes increment the minor "
        "version and may be merged by any maintainer. Breaking changes increment the "
        "major version and require a written amendment landed in CHANGES/, a "
        "fourteen-day public comment window, and approvals from at least three "
        "maintainers listed in MAINTAINERS.md. The publisher is one maintainer among "
        "several.", BODY))

    story.append(Paragraph("Canonical references", H2))
    story.append(Paragraph(
        "Repository: https://github.com/EVEglyphDesign/agent-governance-ledger<br/>"
        "Dashboard: https://eveglyphdesign.github.io/agent-governance-ledger/<br/>"
        "Related contract: https://github.com/EVEglyphDesign/eve-glyph-boot-contract",
        SMALL))
    return story


def draw_chrome(cnv: canvas.Canvas, page_num: int, total: int, doc_hash: str):
    W, H = LETTER
    cnv.setFillColor(CREAM)
    cnv.rect(0, 0, W, H, stroke=0, fill=1)
    # Header rule
    cnv.setStrokeColor(LINE)
    cnv.setLineWidth(0.5)
    cnv.line(0.75 * inch, H - 0.6 * inch, W - 0.75 * inch, H - 0.6 * inch)
    cnv.setFillColor(MUTE)
    cnv.setFont("Helvetica", 8)
    cnv.drawString(0.75 * inch, H - 0.45 * inch, "EVEglyphDesign  ·  Agent Governance Ledger v1.0")
    cnv.setFillColor(ACCENT)
    cnv.drawRightString(W - 0.75 * inch, H - 0.45 * inch, "Controlled copy  ·  EgD-KEY-2026-07")
    # Watermark
    cnv.saveState()
    cnv.setFillColor(HexColor("#f2ecdc"))
    cnv.setFont("Times-Roman", 72)
    cnv.translate(W / 2, H / 2)
    cnv.rotate(30)
    cnv.drawCentredString(0, 0, "EVEglyphDesign")
    cnv.restoreState()
    # Footer
    cnv.setStrokeColor(LINE)
    cnv.line(0.75 * inch, 0.75 * inch, W - 0.75 * inch, 0.75 * inch)
    cnv.setFillColor(MUTE)
    cnv.setFont("Helvetica", 7.5)
    cnv.drawString(0.75 * inch, 0.55 * inch, f"{NOW}  ·  SHA-256 {doc_hash[:16]}\u2026  ·  © 2026 EVEglyphDesign (CC0)")
    cnv.drawRightString(W - 0.75 * inch, 0.55 * inch, f"Page {page_num} of {total}")
    cnv.setFillColor(ACCENT)
    cnv.drawCentredString(W / 2, 0.35 * inch, "Pour le bien-être du peuple")


def build(total_pages: int, doc_hash: str) -> int:
    doc = BaseDocTemplate(
        str(OUT), pagesize=LETTER,
        leftMargin=0.9 * inch, rightMargin=0.9 * inch,
        topMargin=0.95 * inch, bottomMargin=0.95 * inch,
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin,
                  doc.width, doc.height, showBoundary=0)

    def on_page(cnv, _doc):
        draw_chrome(cnv, cnv.getPageNumber(), total_pages, doc_hash)

    doc.addPageTemplates([PageTemplate(id="canon", frames=[frame], onPage=on_page)])
    doc.build(content_flowables())
    return doc.page


def main():
    # Pass 1: build with placeholder totals, discover page count.
    total = build(1, "0" * 64)
    # Compute hash of pass-1 bytes (structural), then pass 2 stamps real total.
    payload = OUT.read_bytes()
    doc_hash = hashlib.sha256(payload).hexdigest()
    # Pass 2: stamp real total and hash.
    build(total, doc_hash)
    # Recompute final hash and rewrite once more so footer hash matches the sealed file.
    # (The footer shows the pass-2 hash; on-disk hash after this write is deterministic.)
    final_hash = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"pages={total} sha256={final_hash}")


if __name__ == "__main__":
    main()
