#!/usr/bin/env python3
"""
Shared Najran-branded PowerPoint helpers for the ERM evidence decks.

Brand palette and RAG level colors are taken from the cluster logo / platform
theme tokens (packages/web/src/theme/tokens.css). Janna LT is the official font.

Everything here is presentation plumbing only — no risk content is invented.
"""
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.enum.shapes import MSO_SHAPE

# ── Najran brand palette (from tokens.css / logo) ─────────────────────────────
PRIMARY = RGBColor(0x00, 0x96, 0xDD)   # corporate blue
ACCENT  = RGBColor(0x00, 0xAF, 0xEE)   # light blue
NAVY    = RGBColor(0x0B, 0x2A, 0x45)   # deep navy (headers / bands)
NAVY2   = RGBColor(0x12, 0x3A, 0x5C)
TINT    = RGBColor(0xB6, 0xE0, 0xF6)   # soft tint
TEXT    = RGBColor(0x0F, 0x27, 0x33)
MUTED   = RGBColor(0x5B, 0x70, 0x83)
TILE    = RGBColor(0xF4, 0xF7, 0xFA)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LINE    = RGBColor(0xD9, 0xE1, 0xEA)
HEADERBG= RGBColor(0xEA, 0xF4, 0xFB)

# RAG / methodology level colors (§8.5)
L1 = RGBColor(0xE5, 0x48, 0x4D)  # red    — level 1 / مرتفع
L2 = RGBColor(0xFF, 0x9F, 0x45)  # orange — level 2
L3 = RGBColor(0xFF, 0xE0, 0x66)  # yellow — level 3 / متوسط
L4 = RGBColor(0x8F, 0xD1, 0x8F)  # green  — level 4 / منخفض
L5 = RGBColor(0xD7, 0xF4, 0xD7)  # light green — level 5
GREY = RGBColor(0xB8, 0xC2, 0xCC)  # غير مُفعّل

FONT = "Janna LT"
EMU = 914400


def rtl(p):
    pPr = p._p.get_or_add_pPr()
    pPr.set('rtl', '1')


def _set_cell_margins(cell, l=0.05, r=0.05, t=0.02, b=0.02):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag, val in (('marL', l), ('marR', r), ('marT', t), ('marB', b)):
        tcPr.set(tag, str(int(val * EMU)))


def fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def set_bg(slide, color):
    """Solid slide background."""
    from pptx.oxml.ns import qn as _qn
    cs = slide.background
    cs.fill.solid()
    cs.fill.fore_color.rgb = color


def txt(tf, text, size, color, bold=False, align=PP_ALIGN.RIGHT, font=FONT,
        anchor=None, wrap=True, space_after=0):
    tf.word_wrap = wrap
    if anchor is not None:
        tf.vertical_anchor = anchor
    tf.margin_left = Pt(2); tf.margin_right = Pt(2)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    first = True
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = align
        rtl(p)
        p.space_after = Pt(space_after)
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = font
        # Apply the font to the complex-script slot too so Arabic renders in Janna
        rPr = r._r.get_or_add_rPr()
        cs = rPr.find(qn('a:cs'))
        if cs is None:
            cs = rPr.makeelement(qn('a:cs'), {}); rPr.append(cs)
        cs.set('typeface', font)
    return tf


def add_text(slide, l, t, w, h, text, size, color, bold=False,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.TOP, font=FONT, wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txt(tb.text_frame, text, size, color, bold, align, font, anchor, wrap)
    return tb


def add_box(slide, l, t, w, h, color, line_color=None, line_w=0, round_=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE,
        Inches(l), Inches(t), Inches(w), Inches(h))
    shp.shadow.inherit = False
    shp.fill.solid(); shp.fill.fore_color.rgb = color
    if line_color is not None and line_w:
        shp.line.color.rgb = line_color; shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    if round_:
        try:
            shp.adjustments[0] = 0.12
        except Exception:
            pass
    return shp


def box_text(slide, l, t, w, h, text, size, color, bg=None, bold=False,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_color=None,
             line_w=0, round_=False, font=FONT):
    if bg is not None:
        shp = add_box(slide, l, t, w, h, bg, line_color, line_w, round_)
        tf = shp.text_frame
        txt(tf, text, size, color, bold, align, font, anchor)
        return shp
    return add_text(slide, l, t, w, h, text, size, color, bold, align, anchor, font)


def add_logo(slide, logo_path, prs, right=True, y=None, h=0.42):
    """Place the Najran logo near a bottom corner."""
    from PIL import Image
    iw, ih = Image.open(logo_path).size
    w = h * iw / ih
    sw = prs.slide_width / EMU
    sh = prs.slide_height / EMU
    x = (sw - w - 0.35) if right else 0.35
    yy = (sh - h - 0.28) if y is None else y
    slide.shapes.add_picture(logo_path, Inches(x), Inches(yy), height=Inches(h))


def table_rtl(slide, l, t, w, h, rows, cols):
    """Create a table; returns (gfx, table). Columns are addressed left→right;
    callers fill them in reversed (RTL) order via rtl_col()."""
    gfx = slide.shapes.add_table(rows, cols, Inches(l), Inches(t),
                                 Inches(w), Inches(h))
    tbl = gfx.table
    tbl.first_row = False
    tbl.horz_banding = False
    return gfx, tbl


def rtl_col(ncols, logical_index):
    """Map a logical RTL column index (0 = rightmost) to a pptx column index."""
    return ncols - 1 - logical_index


def set_cell(cell, text, size, color, bg, bold=False, align=PP_ALIGN.RIGHT,
             anchor=MSO_ANCHOR.MIDDLE, font=FONT):
    cell.fill.solid(); cell.fill.fore_color.rgb = bg
    _set_cell_margins(cell)
    cell.vertical_anchor = anchor
    tf = cell.text_frame
    txt(tf, text, size, color, bold, align, font, anchor)


def set_col_widths(tbl, widths_in):
    for i, wv in enumerate(widths_in):
        tbl.columns[i].width = Inches(wv)


def set_row_height(tbl, i, h_in):
    tbl.rows[i].height = Inches(h_in)
