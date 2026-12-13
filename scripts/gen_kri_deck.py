#!/usr/bin/env python3
"""
Najran ERM — KRI evidence deck (requirement 7.9.5).

One cover slide + one slide per TOP RISK. Each risk slide shows the approved
Key Risk Indicators (from the cluster's official KRI catalogue) that monitor
that risk, with the catalogue's measurement method, frequency and alert/
escalation thresholds. Actual quarterly readings (النتيجة/الحالة) are left
"pending / غير مُفعّل" because no quarterly reading data exists yet — exactly
how the reference deck shows not-yet-activated indicators.

Usage:
  python3 -I scripts/gen_kri_deck.py <data.json> <logo.png> <out.pptx> [--quarter "..."]
"""
import sys, json, argparse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from najran_deck_common import (
    PRIMARY, ACCENT, NAVY, NAVY2, TINT, TEXT, MUTED, TILE, WHITE, LINE,
    HEADERBG, L1, L2, L3, L4, L5, GREY, FONT,
    add_text, add_box, box_text, add_logo, table_rtl, rtl_col, set_cell,
    set_col_widths, set_row_height, set_bg,
)

W, H = 13.333, 7.5
LEVEL_COLOR = {"مستوى 1": L1, "مستوى 2": L2, "مستوى 3": L3}


def clean_thr(s):
    return (s or "—").replace("تنبيه:", "").replace("تصعيد:", "").strip() or "—"


def _white_logo(slide, logo, x, y, h):
    """Place the white Najran logo at (x, y) with height h inches."""
    from PIL import Image
    lw = os.path.join(os.path.dirname(logo), "logo-white.png")
    if not os.path.exists(lw):
        lw = logo
    iw, ih = Image.open(lw).size
    slide.shapes.add_picture(lw, Inches(x), Inches(y), height=Inches(h))


def cover(prs, logo, quarter):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, PRIMARY)
    add_box(s, 0, 0, W, H, PRIMARY)
    add_box(s, 0, 2.55, W, 0.02, WHITE)
    add_text(s, 1.0, 1.35, 11.3, 1.1,
             "مؤشرات المخاطر الرئيسية (KRIs)", 40, WHITE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 2.65, 11.3, 0.9,
             "لمراقبة أهم المخاطر — تجمّع نجران الصحي", 26, WHITE,
             align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 3.7, 11.3, 0.6,
             "الإدارة التنفيذية للحوكمة والمخاطر والالتزام · إدارة المخاطر المؤسسية",
             15, WHITE, align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 5.9, 11.3, 0.5, quarter, 16, WHITE, bold=True,
             align=PP_ALIGN.CENTER)
    _white_logo(s, logo, 0.45, 0.4, 0.62)


def legend(s):
    y = 7.02
    items = [("مرتفع", L1), ("متوسط", L3), ("منخفض", L4), ("غير مُفعّل", GREY)]
    x = 3.6
    box_text(s, 10.9, y, 1.4, 0.34, "الحالة", 11, WHITE, bg=NAVY, bold=True,
             round_=True)
    for lab, col in items:
        add_box(s, x + 1.0, y + 0.07, 0.22, 0.22, col, round_=True)
        add_text(s, x - 0.35, y + 0.02, 1.3, 0.3, lab, 11, TEXT,
                 align=PP_ALIGN.RIGHT)
        x += 1.75


def risk_slide(prs, logo, idx, total, t, objectives):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, WHITE)
    # ── title band
    add_box(s, 0, 0, W, 0.92, NAVY)
    add_box(s, 0, 0.92, W, 0.06, PRIMARY)
    # white logo at top-left on the navy band
    _white_logo(s, logo, 0.4, 0.2, 0.52)
    add_text(s, 1.95, 0.12, 8.1, 0.7,
             f"مؤشرات المخاطر الرئيسية (KRIs) لمراقبة أهم المخاطر  |  {t['category']}",
             18, WHITE, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    box_text(s, 11.9, 0.22, 1.05, 0.5, f"{idx}/{total}", 16, WHITE, bg=PRIMARY,
             bold=True, round_=True)

    lvl = t["residual"]
    lvlcol = LEVEL_COLOR.get(lvl, L2)

    # ── info band
    top = 1.15
    box_text(s, 11.75, top, 1.2, 0.95, f"{idx:02d}", 30, WHITE, bg=NAVY,
             bold=True, round_=False)
    # risk code + category
    box_text(s, 9.75, top, 1.95, 0.45, t["risk_id"], 13, WHITE, bg=PRIMARY,
             bold=True)
    box_text(s, 9.75, top + 0.5, 1.95, 0.45, t["category"], 12, TEXT, bg=TILE)
    # risk theme / description
    box_text(s, 3.25, top, 6.4, 0.95, t["description"] or t["theme"], 12.5, TEXT,
             bg=HEADERBG, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    # residual assessment color
    box_text(s, 0.4, top, 2.75, 0.45, "تقييم الخطر المتبقي", 11.5, WHITE, bg=NAVY2,
             bold=True)
    box_text(s, 0.4, top + 0.5, 2.75, 0.45, lvl, 14, WHITE, bg=lvlcol, bold=True)

    # ── owner + objectives strip
    oy = top + 1.08
    box_text(s, 9.75, oy, 3.2, 0.5,
             f"مالك الخطر: {t['owner'] or '—'}", 11, TEXT, bg=TILE,
             align=PP_ALIGN.RIGHT)
    # strategic-objective pills (highlight the ones this risk serves)
    box_text(s, 8.15, oy, 1.5, 0.5, "الأهداف الاستراتيجية", 10, NAVY, bg=HEADERBG,
             bold=True, align=PP_ALIGN.CENTER)
    objs = objectives
    flags = t.get("objective_flags", [False] * len(objs))
    n_obj = max(len(objs), 1)
    pill_w = (8.05 - 0.4) / n_obj
    px = 8.05 - pill_w
    for i, name in enumerate(objs):
        on = flags[i] if i < len(flags) else False
        box_text(s, px, oy, pill_w - 0.05, 0.5, name, 7.8,
                 WHITE if on else MUTED, bg=PRIMARY if on else TILE,
                 bold=on, align=PP_ALIGN.CENTER)
        px -= pill_w

    # ── KRI table
    kris = t["kris"]
    n = len(kris)
    ty = oy + 0.68
    headers = ["#", "العنوان (المجال الفرعي)", "وصف المؤشر",
               "طريقة القياس / المعادلة", "الدورية", "حدّ التنبيه",
               "حدّ التصعيد", "النتيجة", "الحالة"]
    # logical widths rightmost-first
    logical_w = [0.42, 1.75, 3.15, 2.55, 0.92, 1.35, 1.35, 0.7, 0.86]
    ncols = len(headers)
    rows = n + 1
    th = 0.55 + n * 0.92
    th = min(th, 4.55)
    gfx, tbl = table_rtl(s, 0.4, ty, 12.55, th, rows, ncols)
    set_col_widths(tbl, list(reversed(logical_w)))
    set_row_height(tbl, 0, 0.5)
    # header
    for lg, head in enumerate(headers):
        c = tbl.cell(0, rtl_col(ncols, lg))
        set_cell(c, head, 10.5, WHITE, NAVY, bold=True, align=PP_ALIGN.CENTER)
    # rows
    for i, k in enumerate(kris, start=1):
        set_row_height(tbl, i, (th - 0.5) / max(n, 1))
        vals = [
            str(i),
            f"{k['sub']}",
            k["desc"],
            k["method"],
            k["freq"],
            clean_thr(k["warn"]),
            clean_thr(k["escalate"]),
            "—",
            "غير مُفعّل",
        ]
        rowbg = WHITE if i % 2 else TILE
        for lg, v in enumerate(vals):
            c = tbl.cell(i, rtl_col(ncols, lg))
            align = PP_ALIGN.CENTER if lg in (0, 4, 5, 6, 7, 8) else PP_ALIGN.RIGHT
            sz = 9.5 if lg in (2, 3) else 10
            if lg == 8:  # الحالة — actual status (grey = not-yet-activated)
                set_cell(c, v, 9.5, TEXT, GREY, bold=True, align=PP_ALIGN.CENTER)
            else:
                # Threshold columns (حد التنبيه / حد التصعيد) are DEFINITIONS, not
                # a current breach — keep them neutral so no indicator looks
                # exceeded unless an actual reading triggers escalation.
                set_cell(c, v, sz, TEXT, rowbg, align=align)

    legend(s)
    # source note
    add_text(s, 0.4, 6.62, 9.0, 0.3,
             "المصدر: دليل مؤشرات الخطر الرئيسية المعتمد للتجمّع · سجل المخاطر — الربع الحالي",
             8.5, MUTED, align=PP_ALIGN.RIGHT)


def RGB_warn():
    return L3  # yellow background for the alert threshold cell


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("logo")
    ap.add_argument("out")
    ap.add_argument("--quarter", default="الربع الرابع 2026")
    a = ap.parse_args()
    d = json.load(open(a.data, encoding="utf-8"))
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    cover(prs, a.logo, a.quarter)
    risks = d["top_risks"]
    objectives = d.get("objectives", [])
    for i, t in enumerate(risks, start=1):
        risk_slide(prs, a.logo, i, len(risks), t, objectives)
    prs.save(a.out)
    print("wrote", a.out, "— slides:", len(prs.slides._sldIdLst))


if __name__ == "__main__":
    main()
