"""
PersonaForge · Export Functions
Generates PDF persona cards and DOCX content briefs.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any


# ── PDF Export ────────────────────────────────────────────────────────────────

def export_personas_to_pdf(personas: list[dict[str, Any]]) -> bytes:
    """
    Generate a PDF document with one persona card per page.
    Returns bytes suitable for st.download_button.
    """
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
        Table, TableStyle, PageBreak,
    )
    from reportlab.lib.enums import TA_LEFT, TA_CENTER

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    # Color palette
    DARK = colors.HexColor("#0a0a0f")
    PURPLE = colors.HexColor("#7c6ff7")
    LIGHT_PURPLE = colors.HexColor("#a78bfa")
    TEXT = colors.HexColor("#2d2d3a")
    SUBTEXT = colors.HexColor("#6b6b85")
    RED = colors.HexColor("#f87171")
    GREEN = colors.HexColor("#4ade80")
    WHITE = colors.white

    styles = getSampleStyleSheet()

    def style(name, **kwargs):
        return ParagraphStyle(name, **kwargs)

    title_style = style("Title", fontSize=26, textColor=DARK, fontName="Helvetica-Bold",
                        leading=32, spaceAfter=4)
    archetype_style = style("Archetype", fontSize=12, textColor=PURPLE, fontName="Helvetica",
                            spaceAfter=12)
    section_style = style("Section", fontSize=10, textColor=PURPLE, fontName="Helvetica-Bold",
                          spaceBefore=12, spaceAfter=4, textTransform="uppercase")
    body_style = style("Body", fontSize=10, textColor=TEXT, fontName="Helvetica",
                       leading=15, spaceAfter=6)
    tag_style = style("Tag", fontSize=9, textColor=SUBTEXT, fontName="Helvetica", leading=14)
    quote_style = style("Quote", fontSize=11, textColor=PURPLE, fontName="Helvetica-Oblique",
                        leading=16, leftIndent=12, spaceAfter=6)

    story = []

    # Cover page
    story.append(Spacer(1, 60 * mm))
    story.append(Paragraph("🧬 PersonaForge", style("Cover", fontSize=32, fontName="Helvetica-Bold",
                                                      textColor=DARK, alignment=TA_CENTER)))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Buyer Persona Intelligence Report",
                            style("CoverSub", fontSize=14, textColor=SUBTEXT,
                                  fontName="Helvetica", alignment=TA_CENTER)))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y')} · {len(personas)} Personas",
        style("CoverDate", fontSize=10, textColor=SUBTEXT, fontName="Helvetica",
              alignment=TA_CENTER)
    ))
    story.append(PageBreak())

    for i, p in enumerate(personas):
        # Persona name + archetype
        story.append(Paragraph(p.get("name", f"Persona {i+1}"), title_style))
        story.append(Paragraph(p.get("archetype", ""), archetype_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LIGHT_PURPLE, spaceAfter=12))

        # Quote
        if p.get("quote"):
            story.append(Paragraph(f'"{p["quote"]}"', quote_style))
            story.append(Spacer(1, 6))

        # Bio
        story.append(Paragraph("Bio", section_style))
        story.append(Paragraph(p.get("bio", ""), body_style))

        # Demographics table
        story.append(Paragraph("Demographics", section_style))
        demo = p.get("demographics", {})
        demo_data = [[k.replace("_", " ").title(), v] for k, v in demo.items()]
        if demo_data:
            t = Table(demo_data, colWidths=[50 * mm, 100 * mm])
            t.setStyle(TableStyle([
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (0, -1), SUBTEXT),
                ("TEXTCOLOR", (1, 0), (1, -1), TEXT),
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.HexColor("#f8f7ff"), WHITE]),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(t)

        # Pain Points + Goals side by side
        pain = p.get("pain_points", [])
        goals = p.get("goals", [])
        col1 = [Paragraph("Pain Points", section_style)]
        col1 += [Paragraph(f"• {pt}", tag_style) for pt in pain]
        col2 = [Paragraph("Goals & Motivations", section_style)]
        col2 += [Paragraph(f"• {g}", tag_style) for g in goals]

        max_rows = max(len(col1), len(col2))
        while len(col1) < max_rows: col1.append(Paragraph("", tag_style))
        while len(col2) < max_rows: col2.append(Paragraph("", tag_style))

        paired = list(zip(col1, col2))
        t2 = Table(paired, colWidths=[85 * mm, 85 * mm])
        t2.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t2)
        story.append(Spacer(1, 4))

        # Objections
        story.append(Paragraph("Key Objections", section_style))
        for obj in p.get("objections", []):
            story.append(Paragraph(f"💬 {obj}", tag_style))

        # Channels + formats
        story.append(Paragraph("Channels & Content Formats", section_style))
        ch_str = "  ·  ".join(p.get("channels", []))
        fmt_str = "  ·  ".join(p.get("content_formats", []))
        story.append(Paragraph(f"Channels: {ch_str}", tag_style))
        story.append(Paragraph(f"Formats: {fmt_str}", tag_style))

        if i < len(personas) - 1:
            story.append(PageBreak())

    doc.build(story)
    return buffer.getvalue()


# ── DOCX Export ───────────────────────────────────────────────────────────────

def export_brief_to_docx(brief: dict[str, Any]) -> bytes:
    """
    Generate a formatted DOCX content brief.
    Returns bytes suitable for st.download_button.
    """
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    PURPLE = RGBColor(0x7C, 0x6F, 0xF7)
    DARK = RGBColor(0x0A, 0x0A, 0x0F)
    GREY = RGBColor(0x6B, 0x6B, 0x85)

    def heading(text: str, level: int = 1):
        p = doc.add_heading(text, level=level)
        run = p.runs[0] if p.runs else p.add_run(text)
        run.font.color.rgb = PURPLE if level == 1 else DARK
        run.font.bold = True
        return p

    def body(text: str, color: RGBColor = DARK):
        p = doc.add_paragraph()
        run = p.add_run(text)
        run.font.size = Pt(10.5)
        run.font.color.rgb = color
        return p

    def bullet(text: str):
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(text)
        run.font.size = Pt(10.5)
        run.font.color.rgb = DARK
        return p

    # Title block
    title_p = doc.add_paragraph()
    title_run = title_p.add_run("PersonaForge · Content Brief")
    title_run.font.size = Pt(22)
    title_run.font.bold = True
    title_run.font.color.rgb = PURPLE
    title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    date_p = doc.add_paragraph()
    date_run = date_p.add_run(f"Generated {datetime.now().strftime('%B %d, %Y')}")
    date_run.font.size = Pt(9)
    date_run.font.color.rgb = GREY

    doc.add_paragraph()

    # Overview
    heading("Strategic Overview")
    body(brief.get("overview", ""))
    doc.add_paragraph()

    # Objectives
    heading("Campaign Objectives")
    for obj in brief.get("objectives", []):
        bullet(obj)
    doc.add_paragraph()

    # Messaging Pillars
    heading("Messaging Pillars")
    for i, pillar in enumerate(brief.get("messaging_pillars", []), 1):
        p = doc.add_paragraph()
        run = p.add_run(f"Pillar {i}: {pillar.get('title', '')}")
        run.font.bold = True
        run.font.color.rgb = PURPLE
        run.font.size = Pt(11)
        body(pillar.get("description", ""), GREY)
    doc.add_paragraph()

    # Channel Strategy
    heading("Channel Strategy")
    for ch in brief.get("channel_strategy", []):
        p = doc.add_paragraph()
        run = p.add_run(ch.get("channel", ""))
        run.font.bold = True
        run.font.size = Pt(10.5)
        body(ch.get("rationale", ""), GREY)
    doc.add_paragraph()

    # Keywords
    heading("SEO & Topic Keywords")
    kws = brief.get("keywords", [])
    body("  ·  ".join(kws))
    doc.add_paragraph()

    # Content Calendar
    heading("Content Formats & Cadence")
    for item in brief.get("content_calendar", []):
        p = doc.add_paragraph()
        run = p.add_run(f"{item.get('format', '')}  —  {item.get('cadence', '')}")
        run.font.bold = True
        run.font.size = Pt(10.5)
        body(item.get("angle", ""), GREY)
    doc.add_paragraph()

    # KPIs
    heading("Success Metrics")
    for kpi in brief.get("kpis", []):
        bullet(f"{kpi.get('metric', '')}: {kpi.get('target', '')}")
    doc.add_paragraph()

    # Creative Direction
    heading("Creative Direction")
    body(brief.get("creative_direction", ""))
    doc.add_paragraph()

    # Budget Allocation
    heading("Recommended Budget Allocation")
    alloc = brief.get("budget_allocation", {})
    for k, v in alloc.items():
        bullet(f"{k.title()}: {v}")

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
