#!/usr/bin/env python3
"""
Shared Najran-branded Word (.docx) helpers for the ERM accreditation evidence
documents (policies, SOPs, templates, frameworks).

RTL Arabic + Najran brand palette (from tokens.css / logo). Janna LT font.
Presentation plumbing only — no risk content is invented here.
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ── Najran brand palette ──────────────────────────────────────────────────────
PRIMARY = RGBColor(0x00, 0x96, 0xDD)
ACCENT  = RGBColor(0x00, 0xAF, 0xEE)
NAVY    = RGBColor(0x0B, 0x2A, 0x45)
NAVY2   = RGBColor(0x12, 0x3A, 0x5C)
TEXT    = RGBColor(0x0F, 0x27, 0x33)
MUTED   = RGBColor(0x5B, 0x70, 0x83)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LINE    = RGBColor(0xD9, 0xE1, 0xEA)
HEADERBG= "EAF4FB"
TILEHEX = "F4F7FA"
NAVYHEX = "0B2A45"
PRIMHEX = "0096DD"

FONT = "Janna LT"
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "packages", "server", "public", "assets")
LOGO = os.path.join(ASSETS, "logo.png")
LOGO_WHITE = os.path.join(ASSETS, "logo-white.png")


def _shd(el, hexfill):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexfill)
    el.append(shd)


def _set_cell_bg(cell, hexfill):
    _shd(cell._tc.get_or_add_tcPr(), hexfill)


def _rtl_par(p):
    pPr = p._p.get_or_add_pPr()
    bidi = pPr.find(qn('w:bidi'))
    if bidi is None:
        bidi = OxmlElement('w:bidi'); pPr.append(bidi)
    bidi.set(qn('w:val'), '1')


def _style_run(r, size, color, bold, font=FONT):
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.name = font
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:cs'), font); rFonts.set(qn('w:ascii'), font)
    rFonts.set(qn('w:hAnsi'), font)
    rtl = OxmlElement('w:rtl'); rtl.set(qn('w:val'), '1'); rPr.append(rtl)


def base_document():
    doc = Document()
    # default style font
    st = doc.styles['Normal']
    st.font.name = FONT; st.font.size = Pt(11); st.font.color.rgb = TEXT
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    rf.set(qn('w:cs'), FONT); rf.set(qn('w:ascii'), FONT); rf.set(qn('w:hAnsi'), FONT)
    # section RTL + margins
    sec = doc.sections[0]
    sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0); sec.right_margin = Cm(2.0)
    sPr = sec._sectPr
    bidi = OxmlElement('w:bidi'); sPr.append(bidi)
    return doc


def para(doc, text, size=11, color=TEXT, bold=False, align=WD_ALIGN_PARAGRAPH.RIGHT,
         space_before=2, space_after=6, font=FONT):
    p = doc.add_paragraph()
    p.alignment = align
    _rtl_par(p)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        r = p.add_run(text); _style_run(r, size, color, bold, font)
    return p


def bullet(doc, text, size=11, color=TEXT, bold=False):
    p = doc.add_paragraph(style=None)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _rtl_par(p)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("•  " + text); _style_run(r, size, color, bold)
    return p


def h1(doc, text, number=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _rtl_par(p)
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(6)
    # bottom border
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '12')
    bottom.set(qn('w:space'), '4'); bottom.set(qn('w:color'), PRIMHEX)
    pbdr.append(bottom); pPr.append(pbdr)
    label = (f"{number}  " if number else "") + text
    r = p.add_run(label); _style_run(r, 15, NAVY, True)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _rtl_par(p)
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text); _style_run(r, 12.5, PRIMARY, True)
    return p


def table(doc, headers, rows, widths=None, header_bg=NAVYHEX, zebra=True,
          sizes=10, hsize=10.5):
    """RTL table. `headers` and each row are given in logical RTL order
    (index 0 = rightmost). Columns are physically reversed so Word shows them
    right-to-left."""
    n = len(headers)
    t = doc.add_table(rows=1, cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    # bidiVisual so column order is RTL
    tblPr = t._tbl.tblPr
    bidi = OxmlElement('w:bidiVisual'); tblPr.append(bidi)
    # header
    hc = t.rows[0].cells
    for lg, head in enumerate(headers):
        cell = hc[lg]
        _set_cell_bg(cell, header_bg)
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; _rtl_par(p)
        r = p.add_run(str(head)); _style_run(r, hsize, WHITE, True)
    # body
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for lg, val in enumerate(row):
            cell = cells[lg]
            if zebra and ri % 2 == 1:
                _set_cell_bg(cell, TILEHEX)
            p = cell.paragraphs[0]; _rtl_par(p)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            sz = sizes[lg] if isinstance(sizes, (list, tuple)) else sizes
            r = p.add_run(str(val)); _style_run(r, sz, TEXT, False)
    if widths:
        for lg, wv in enumerate(widths):
            for row in t.rows:
                row.cells[lg].width = Inches(wv)
    return t


def _hdr_para(container, text, size, color, bold, align):
    p = container.paragraphs[0] if container.paragraphs else container.add_paragraph()
    p.alignment = align; _rtl_par(p)
    r = p.add_run(text); _style_run(r, size, color, bold)
    return p


def brand_header_footer(doc, doc_title, req_code):
    """Running header with logo + cluster name; footer with confidentiality."""
    sec = doc.sections[0]
    sec.header_distance = Cm(1.0); sec.footer_distance = Cm(1.0)
    hdr = sec.header
    htbl = hdr.add_table(rows=1, cols=2, width=Inches(6.9))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = htbl.rows[0].cells
    # right cell: cluster name (RTL -> visually right). Put logo at left cell.
    pr = right.paragraphs[0]; pr.alignment = WD_ALIGN_PARAGRAPH.RIGHT; _rtl_par(pr)
    r = pr.add_run("تجمّع نجران الصحي"); _style_run(r, 11, NAVY, True)
    pr2 = right.add_paragraph(); pr2.alignment = WD_ALIGN_PARAGRAPH.RIGHT; _rtl_par(pr2)
    r2 = pr2.add_run("الإدارة التنفيذية للحوكمة والمخاطر والالتزام — إدارة المخاطر المؤسسية")
    _style_run(r2, 7.5, MUTED, False)
    pl = left.paragraphs[0]; pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    try:
        pl.add_run().add_picture(LOGO, height=Cm(0.9))
    except Exception:
        pass
    # footer
    ftr = sec.footer
    pf = ftr.paragraphs[0]; pf.alignment = WD_ALIGN_PARAGRAPH.CENTER; _rtl_par(pf)
    r = pf.add_run(f"مستند دليل اعتماد — متطلب {req_code}  ·  سري ومخصص لأغراض الاعتماد  ·  تجمّع نجران الصحي")
    _style_run(r, 8, MUTED, False)


def cover(doc, title, subtitle, req_code, meta=None):
    """Branded cover block at the top of the first page."""
    # colored title band via single-cell table
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]; _set_cell_bg(cell, NAVYHEX)
    cell.width = Inches(6.9)
    # white logo centered on the navy band
    plogo = cell.paragraphs[0]; plogo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    plogo.paragraph_format.space_before = Pt(10); plogo.paragraph_format.space_after = Pt(2)
    try:
        plogo.add_run().add_picture(LOGO_WHITE, height=Cm(1.15))
    except Exception:
        pass
    p = cell.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; _rtl_par(p)
    p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title); _style_run(r, 20, WHITE, True)
    p2 = cell.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; _rtl_par(p2)
    p2.paragraph_format.space_after = Pt(10)
    r2 = p2.add_run(subtitle); _style_run(r2, 12, RGBColor(0xB6,0xE0,0xF6), False)
    para(doc, "", space_after=2)
    # meta line
    code_p = para(doc, f"رمز المتطلب: {req_code}", 10.5, PRIMARY, True,
                  align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    if meta:
        para(doc, meta, 9.5, MUTED, False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)


def save(doc, path):
    doc.save(path)
    return path
