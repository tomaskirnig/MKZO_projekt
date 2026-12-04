"""Build the submitted PDF from docs/REPORT.md (requires reportlab and Pillow).

Usage: python scripts/build_report.py
Optional font directory: MKZO_REPORT_FONT_DIR (Arial regular/bold and Consolas).
"""
import html
import os
import re
from pathlib import Path

from PIL import Image as PILImage
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, Table,
    TableStyle, Image,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/REPORT.md"
OUTPUT = ROOT / "output/pdf/MKZO_report.pdf"
FONT_DIR = Path(os.environ.get("MKZO_REPORT_FONT_DIR", "C:/Windows/Fonts"))
for name, filename in (("Body", "arial.ttf"), ("BodyBold", "arialbd.ttf"), ("Mono", "consola.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold", italic="Body", boldItalic="BodyBold")

INK = colors.HexColor("#183047")
BLUE = colors.HexColor("#146A88")
LIGHT = colors.HexColor("#EEF4F7")
WIDTH = 481
STYLES = {
    "body": ParagraphStyle("body", fontName="Body", fontSize=9.4, leading=14, spaceAfter=8, textColor=INK),
    "h1": ParagraphStyle("title", fontName="BodyBold", fontSize=25, leading=30, spaceAfter=18, textColor=INK),
    "h2": ParagraphStyle("section", fontName="BodyBold", fontSize=16, leading=21, spaceBefore=10, spaceAfter=12, textColor=BLUE, keepWithNext=True),
    "h3": ParagraphStyle("subsection", fontName="BodyBold", fontSize=12, leading=16, spaceBefore=8, spaceAfter=10, textColor=BLUE, keepWithNext=True),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8.2, leading=11.2, textColor=INK),
    "caption": ParagraphStyle("caption", fontName="Body", fontSize=8, leading=11, spaceAfter=10, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.1, leading=10.4, leftIndent=9,
                           rightIndent=6, spaceBefore=5, spaceAfter=12, backColor=LIGHT,
                           borderPadding=8, textColor=INK),
}


def inline(text):
    text = html.escape(text)
    def link(match):
        label, target = match.groups()
        if not target.startswith(("https://", "http://")):
            path = (SOURCE.parent / html.unescape(target)).resolve()
            target = "https://github.com/tomaskirnig/MKZO_projekt/blob/main/" + path.relative_to(ROOT).as_posix()
        return f'<link href="{target}" color="#146A88">{label}</link>'
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Mono">\1</font>', text)
    if text.startswith("*") and text.endswith("*"):
        text = text[1:-1]
    return text


def architecture():
    d = Drawing(WIDTH, 174)
    def box(x, y, w, h, title, detail):
        d.add(Rect(x, y, w, h, rx=4, fillColor=LIGHT, strokeColor=BLUE))
        d.add(String(x+w/2, y+h-18, title, fontName="BodyBold", fontSize=10,
                     textAnchor="middle", fillColor=INK))
        d.add(String(x+w/2, y+10, detail, fontName="Body", fontSize=8,
                     textAnchor="middle", fillColor=INK))
    def arrow(x1, y1, x2, y2, color=BLUE):
        d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.3))
        d.add(Polygon([x2, y2, x2-5, y2+3, x2-5, y2-3], fillColor=color, strokeColor=color))
        d.add(Polygon([x1, y1, x1+5, y1+3, x1+5, y1-3], fillColor=color, strokeColor=color))
    box(0, 116, 113, 48, "Alice", "JsSIP / WebRTC")
    box(184, 116, 113, 48, "Kamailio", "WSS 4443 / Oracle")
    box(368, 116, 113, 48, "Bob", "JsSIP / WebRTC")
    arrow(113, 140, 184, 140)
    arrow(297, 140, 368, 140)
    d.add(String(148, 148, "SIP / WSS", fontName="Body", fontSize=8, textAnchor="middle"))
    d.add(String(332, 148, "SIP / WSS", fontName="Body", fontSize=8, textAnchor="middle"))
    box(184, 48, 113, 43, "MariaDB", "privátní síť Compose")
    d.add(Line(241, 116, 241, 91, strokeColor=BLUE))
    d.add(Line(56, 116, 56, 24, strokeColor=colors.HexColor("#19806D")))
    d.add(Line(56, 24, 170, 24, strokeColor=colors.HexColor("#19806D")))
    box(170, 0, 141, 43, "coturn / relay", "šifrovaná média")
    arrow(311, 24, 424, 24, colors.HexColor("#19806D"))
    d.add(Line(424, 24, 424, 116, strokeColor=colors.HexColor("#19806D")))
    d.add(String(56, 65, "DTLS-SRTP", fontName="Body", fontSize=8))
    d.add(String(359, 65, "DTLS-SRTP", fontName="Body", fontSize=8))
    return d


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#CBD8E0"))
    canvas.line(57, 48, 538, 48)
    canvas.setFont("Body", 8)
    canvas.setFillColor(INK)
    canvas.drawString(57, 33, "MKZO | Kalus, Kirnig | WebSockets v Kamailiu")
    canvas.drawRightString(538, 33, str(doc.page))
    canvas.restoreState()


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    story = []
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line == "<!-- pagebreak -->":
            story.append(PageBreak())
        elif line == "<!-- architecture -->":
            story.extend([architecture(), Spacer(1, 10)])
        elif line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            story.append(Preformatted("\n".join(code), STYLES["code"]))
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [x.strip() for x in lines[i].strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", x) for x in cells):
                    rows.append([Paragraph(inline(x), STYLES["cell"]) for x in cells])
                i += 1
            widths = [110, 150, 221] if len(rows[0]) == 3 else [145, 336]
            table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDEBF1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, BLUE),
            ]))
            story.extend([table, Spacer(1, 11)])
            continue
        elif line.startswith("!["):
            match = re.match(r"!\[(.*?)\]\((.*?)\)", line)
            path = (SOURCE.parent / match[2]).resolve()
            with PILImage.open(path) as im:
                w, h = im.size
            story.extend([Image(str(path), width=320, height=320*h/w), Spacer(1, 8)])
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            story.append(Paragraph(inline(line[level:].strip()), STYLES[f"h{min(level,3)}"]))
        elif re.match(r"^\d+\. ", line):
            story.append(Paragraph(inline(line), STYLES["body"]))
        else:
            paragraph = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "```", "<!--", "![")):
                paragraph.append(lines[i])
                i += 1
            text = ""
            for entry in paragraph:
                text += inline(entry.strip())
                text += "<br/>" if entry.endswith("  ") else " "
            story.append(Paragraph(text, STYLES["caption" if line.startswith(("Obrázek", "*Obrázek")) else "body"]))
            continue
        i += 1
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=(595.28, 841.89), leftMargin=57,
                            rightMargin=57, topMargin=46, bottomMargin=65,
                            title="Configuration of the Websockets in Kamailio",
                            author="Martin Kalus; Tomáš Kirnig")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == "__main__":
    build()
