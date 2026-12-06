#!/usr/bin/env python3
"""
Najran ERM — Risk Reporting Methodology deck (requirement 7.7.3).

Adapts the central (Health Holding) reporting-methodology template to Najran
Health Cluster: goals of risk reporting, the reporting process stages, report
types, the 5×5 priority matrix (from the platform's confirmed methodology),
the tolerance-breach reporting matrix, KRI-breach reporting, and the periodic
ERM reports table — all under the Najran identity.

Usage:
  python3 -I scripts/gen_reporting_methodology_deck.py <logo.png> <out.pptx> [--date "..."]
"""
import sys, argparse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from najran_deck_common import (
    PRIMARY, ACCENT, NAVY, NAVY2, TINT, TEXT, MUTED, TILE, WHITE, LINE,
    HEADERBG, L1, L2, L3, L4, L5, GREY, FONT,
    add_text, add_box, box_text, add_logo, table_rtl, rtl_col, set_cell,
    set_col_widths, set_row_height, set_bg,
)

W, H = 13.333, 7.5

# ── confirmed methodology (mirrors packages/core/src/methodology.ts) ──────────
# priority grid rows critical→very_low, cols excellent→weak (official order)
PRIORITY_GRID = [
    [8, 4, 3, 2, 1],      # حرج (critical)
    [13, 9, 7, 6, 5],     # عالي (high)
    [18, 14, 12, 11, 10], # متوسط (medium)
    [20, 19, 17, 16, 15], # منخفض (low)
    [25, 24, 23, 22, 21], # منخفض جداً (very low)
]
INHERENT_ROWS = ["حرج", "عالي", "متوسط", "منخفض", "منخفض جداً"]
CONTROL_COLS = ["ممتاز", "مقبول", "محايد", "غير مقبول", "ضعيف"]
# level ranges: L1 1-3, L2 4-7, L3 8-12, L4 13-17, L5 18-25
LEVELS = [(1, 3, L1), (4, 7, L2), (8, 12, L3), (13, 17, L4), (18, 25, L5)]


def level_color(p):
    for lo, hi, col in LEVELS:
        if lo <= p <= hi:
            return col
    return WHITE


def header(s, title, section=None):
    add_box(s, 0, 0, W, 1.0, WHITE)
    add_box(s, 0, 0.95, W, 0.05, PRIMARY)
    add_text(s, 0.5, 0.18, 12.3, 0.65, title, 24, NAVY, bold=True,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    if section:
        add_text(s, 0.5, 0.0, 6.0, 0.3, section, 11, PRIMARY,
                 align=PP_ALIGN.RIGHT)


def footer(s, prs, logo):
    add_logo(s, logo, prs, right=False, h=0.32)


def blank(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, WHITE)
    return s


# ─────────────────────────────────────────────────────────────────────────────
def s_cover(prs, logo, date):
    s = blank(prs); set_bg(s, PRIMARY)
    add_box(s, 0, 0, W, H, PRIMARY)
    add_box(s, 0, 3.05, W, 0.02, WHITE)
    add_text(s, 1.0, 1.55, 11.3, 1.5,
             "منهجية رفع التقارير الدورية وعمليات وأنشطة\nإدارة المخاطر المؤسسية لأصحاب العلاقة",
             32, WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 3.25, 11.3, 0.6, "تجمّع نجران الصحي", 24, WHITE,
             align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 4.1, 11.3, 0.5,
             "الإدارة التنفيذية للحوكمة والمخاطر والالتزام · إدارة المخاطر المؤسسية",
             14, WHITE, align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 6.0, 11.3, 0.4, date, 15, WHITE, bold=True,
             align=PP_ALIGN.CENTER)
    add_logo(s, logo, prs, right=False)


def s_toc(prs, logo):
    s = blank(prs)
    header(s, "جدول المحتويات")
    items = [("01", "المقدمة وغايات الإبلاغ عن المخاطر"),
             ("02", "آليات الإبلاغ عن المخاطر وتصعيدها"),
             ("03", "التقارير الدورية لإدارة المخاطر المؤسسية")]
    y = 1.9
    for num, lab in items:
        add_text(s, 9.7, y, 2.0, 0.9, num, 44, PRIMARY, bold=True,
                 align=PP_ALIGN.RIGHT)
        add_text(s, 2.0, y + 0.18, 7.4, 0.6, lab, 20, TEXT,
                 align=PP_ALIGN.RIGHT)
        add_box(s, 2.0, y + 0.95, 9.7, 0.015, LINE)
        y += 1.4
    footer(s, prs, logo)


def s_divider(prs, logo, num, title):
    s = blank(prs)
    add_box(s, 8.9, 0, 4.43, H, PRIMARY)
    add_text(s, 9.1, 2.3, 4.0, 1.3, num, 90, WHITE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, 0.6, 3.0, 8.0, 1.3, title, 30, NAVY, bold=True,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    add_logo(s, logo, prs, right=False)


def s_goals(prs, logo):
    s = blank(prs)
    header(s, "غايات الإبلاغ عن المخاطر وتصعيدها")
    goals = [
        ("دعم اتخاذ القرار وتحديد الأولويات",
         "توفير معلومات مبنية على المخاطر تدعم اتخاذ القرار وتخصيص الموارد وتركيز الجهود على المخاطر ذات الأهمية."),
        ("تحقيق الوعي والشفافية",
         "ضمان دراية جميع الأطراف من الموظفين إلى الإدارة العليا بالمخاطر المحتملة وخلق ثقافة من الشفافية والمساءلة."),
        ("دعم التخطيط الاستراتيجي وتحقيق الأهداف",
         "تحديد العواقب التي قد تعيق تحقيق الأهداف ومواءمة إدارة المخاطر مع التخطيط الاستراتيجي."),
        ("اتخاذ القرارات الاستباقية",
         "تعزيز المرونة والقدرة على تحقيق الأهداف من خلال الاستجابة للمخاطر بشكل استباقي."),
    ]
    y = 1.35
    for i, (t, d) in enumerate(goals):
        add_box(s, 6.5, y, 0.12, 1.15, PRIMARY if i % 2 == 0 else ACCENT)
        add_text(s, 6.8, y, 6.1, 0.4, t, 15, PRIMARY, bold=True,
                 align=PP_ALIGN.RIGHT)
        add_text(s, 6.8, y + 0.42, 6.1, 0.75, d, 12, TEXT,
                 align=PP_ALIGN.RIGHT)
        y += 1.32
    # right-side cycle
    cx, cyt = 0.9, 1.5
    add_box(s, cx, cyt, 5.1, 0.55, NAVY)
    add_text(s, cx, cyt + 0.03, 5.1, 0.5, "دورة إدارة المخاطر — ISO 31000", 15,
             WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    steps = ["السياق والنطاق والمعايير", "تحديد المخاطر (Identify)",
             "تحليل المخاطر (Analyze)", "تقييم المخاطر (Evaluate)",
             "التخفيف من المخاطر", "الإبلاغ عن المخاطر ورصدها ومراجعتها"]
    yy = cyt + 0.7
    for i, st in enumerate(steps):
        bg = PRIMARY if i in (1, 2, 3) else TILE
        fg = WHITE if i in (1, 2, 3) else TEXT
        box_text(s, cx, yy, 5.1, 0.52, st, 13, fg, bg=bg, bold=(i in (1, 2, 3)),
                 align=PP_ALIGN.CENTER)
        yy += 0.62
    footer(s, prs, logo)


def s_process(prs, logo):
    s = blank(prs)
    header(s, "مراحل عملية الإبلاغ عن المخاطر")
    stages = [
        ("1. تحديد المخاطر",
         "رصد المخاطر المحتملة التي قد تؤثر على التجمّع وتحديد مصادرها وأسبابها وآثارها، بهدف إنشاء قائمة شاملة بالمخاطر.", NAVY),
        ("2. تقييم المخاطر",
         "تحليل احتمالية الحدوث والأثر لفهم شدّة المخاطر وتحديد أولوياتها ومدى الحاجة لخطط التخفيف.", NAVY2),
        ("3. تسجيل المخاطر",
         "توثيق المخاطر بشكل منهجي في سجل تفصيلي يشمل الأثر والضوابط الحالية واستراتيجيات التخفيف.", PRIMARY),
        ("4. الإبلاغ والتصعيد",
         "رفع التقارير لأصحاب العلاقة بالمخاطر المقيّمة وتصعيد التجاوزات لاتخاذ الإجراءات المناسبة.", ACCENT),
    ]
    y = 1.35
    for t, d, col in stages:
        add_box(s, 8.9, y, 4.0, 1.25, col, round_=True)
        add_text(s, 9.0, y + 0.12, 3.8, 0.45, t, 16, WHITE, bold=True,
                 align=PP_ALIGN.CENTER)
        add_text(s, 0.6, y + 0.05, 8.1, 1.15, d, 13, TEXT, align=PP_ALIGN.RIGHT,
                 anchor=MSO_ANCHOR.MIDDLE)
        y += 1.4
    footer(s, prs, logo)


def s_types(prs, logo):
    s = blank(prs)
    header(s, "أنواع الإبلاغات والتقارير الدورية عن المخاطر")
    add_text(s, 0.5, 1.05, 12.3, 0.5,
             "يجب أن تكون عملية الإبلاغ مستمرة بهدف إدارة المخاطر بشكل ملائم وفعّال",
             15, PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    cards = [
        ("1", "الإبلاغ عن أهم المخاطر وحالة خطط التخفيف لأهم المخاطر", NAVY),
        ("2", "الإبلاغ عن تجاوزات حدود تقبّل وعدم تحمّل المخاطر", PRIMARY),
        ("3", "الإبلاغ عن نتائج مؤشرات المخاطر الرئيسية (KRIs)", ACCENT),
        ("4", "التقرير السنوي لأداء إدارة المخاطر المؤسسية", GREY),
    ]
    x = 0.6; cw = 2.95; gap = 0.12
    for num, lab, col in cards:
        add_box(s, x, 2.0, cw, 3.4, col, round_=True)
        add_text(s, x, 2.2, cw, 1.0, num, 54, WHITE, bold=True,
                 align=PP_ALIGN.CENTER)
        add_text(s, x + 0.2, 3.3, cw - 0.4, 2.0, lab, 15, WHITE, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)
        x += cw + gap
    footer(s, prs, logo)


def s_methodology(prs, logo):
    s = blank(prs)
    header(s, "المنهجية المتبعة في الإبلاغ عن المخاطر وتصعيدها")
    cols = [("المدخلات", "مجالات المخاطر ومعايير التقييم المعتمدة (مصفوفة الاحتمالية والأثر، كفاية البيئة الرقابية).", ACCENT),
            ("التحليل", "عملية تحديد وتقييم المخاطر وحساب الأولوية والمستوى المتبقي، وتحديد حدود التقبّل وعدم التحمّل.", NAVY),
            ("المخرجات", "تقارير التجاوزات، وحالة خطط التخفيف لأهم المخاطر، ونتائج مؤشرات المخاطر الرئيسية.", PRIMARY)]
    x = 0.6; cw = 3.95; gap = 0.2
    for title, body, col in cols:
        add_box(s, x, 1.4, cw, 0.7, col, round_=True)
        add_text(s, x, 1.5, cw, 0.5, title, 18, WHITE, bold=True,
                 align=PP_ALIGN.CENTER)
        add_box(s, x, 2.25, cw, 3.4, TILE, round_=True)
        add_text(s, x + 0.25, 2.5, cw - 0.5, 3.0, body, 14, TEXT,
                 align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.TOP)
        x += cw + gap
    footer(s, prs, logo)


def s_priority_matrix(prs, logo):
    s = blank(prs)
    header(s, "مصفوفة الأولويات ومستويات المخاطر (5×5)")
    # table: 1 corner + 5 control cols ; 1 header + 5 inherent rows
    ncols = 6
    nrows = 6
    gfx, tbl = table_rtl(s, 1.0, 1.5, 11.3, 4.4, nrows, ncols)
    # widths: logical col0 (rightmost) = inherent label wide
    logical_w = [2.1] + [1.84] * 5
    set_col_widths(tbl, list(reversed(logical_w)))
    # header row
    set_cell(tbl.cell(0, rtl_col(ncols, 0)), "تقييم المخاطر الكامنة", 12, WHITE,
             NAVY, bold=True, align=PP_ALIGN.CENTER)
    for j, cc in enumerate(CONTROL_COLS):
        set_cell(tbl.cell(0, rtl_col(ncols, j + 1)), cc, 12, WHITE, NAVY2,
                 bold=True, align=PP_ALIGN.CENTER)
    # body
    for i, rowlab in enumerate(INHERENT_ROWS):
        set_row_height(tbl, i + 1, 0.62)
        set_cell(tbl.cell(i + 1, rtl_col(ncols, 0)), rowlab, 12, WHITE, NAVY2,
                 bold=True, align=PP_ALIGN.CENTER)
        for j in range(5):
            p = PRIORITY_GRID[i][j]
            set_cell(tbl.cell(i + 1, rtl_col(ncols, j + 1)), f"أولوية {p}", 11.5,
                     TEXT, level_color(p), bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 0.98, 11.3, 0.35, "كفاية البيئة الرقابية ←", 12, PRIMARY,
             bold=True, align=PP_ALIGN.CENTER)
    # level legend
    y = 6.15
    labs = [("المستوى الأول (1–3)", L1), ("الثاني (4–7)", L2),
            ("الثالث (8–12)", L3), ("الرابع (13–17)", L4),
            ("الخامس (18–25)", L5)]
    x = 1.4
    for lab, col in labs:
        add_box(s, x, y, 0.3, 0.3, col)
        add_text(s, x + 0.35, y - 0.02, 1.9, 0.35, lab, 10.5, TEXT,
                 align=PP_ALIGN.RIGHT)
        x += 2.15
    footer(s, prs, logo)


# Najran reporting stakeholders (adapted from the cluster governance structure)
STAKEHOLDERS = ["مجلس الإدارة", "لجنة المراجعة والمخاطر", "الرئيس التنفيذي للتجمّع",
                "الإدارة التنفيذية للحوكمة والمخاطر", "ملّاك المخاطر"]


def s_tolerance_matrix(prs, logo):
    s = blank(prs)
    header(s, "مصفوفة الإبلاغ عن تجاوزات حدود تقبّل وعدم تحمّل المخاطر")
    rows_def = [
        ("الأول", "1 – 3", L1, "كل ربع سنة", "عدم تحمّل", [1, 1, 1, 1, 1]),
        ("الثاني", "4 – 7", L2, "كل ربع سنة", "عدم تحمّل", [0, 1, 1, 1, 1]),
        ("الثالث", "8 – 12", L3, "كل ربع سنة", "تقبّل", [0, 0, 1, 1, 1]),
        ("الرابع", "13 – 17", L4, "كل نصف سنة", "مقبول", [0, 0, 0, 1, 1]),
        ("الخامس", "18 – 25", L5, "كل نصف سنة", "مقبول", [0, 0, 0, 1, 1]),
    ]
    headers = ["مستوى الخطر", "أولوية الخطر", "التصنيف", "فترة الإبلاغ"] + \
              [sh for sh in STAKEHOLDERS]
    ncols = len(headers)  # 9
    nrows = len(rows_def) + 1
    logical_w = [1.2, 1.25, 1.2, 1.25, 1.55, 1.55, 1.55, 1.55, 1.2]
    gfx, tbl = table_rtl(s, 0.35, 1.35, 12.6, 4.9, nrows, ncols)
    set_col_widths(tbl, list(reversed(logical_w)))
    set_row_height(tbl, 0, 1.15)
    for lg, hd in enumerate(headers):
        set_cell(tbl.cell(0, rtl_col(ncols, lg)), hd, 10.5, WHITE, NAVY,
                 bold=True, align=PP_ALIGN.CENTER)
    for i, (lvl, pr, col, period, clas, chk) in enumerate(rows_def, start=1):
        set_row_height(tbl, i, 0.72)
        set_cell(tbl.cell(i, rtl_col(ncols, 0)), lvl, 12, WHITE, col, bold=True,
                 align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 1)), pr, 11, TEXT, TILE,
                 align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 2)), clas, 11, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 3)), period, 10.5, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.CENTER)
        for j, on in enumerate(chk):
            set_cell(tbl.cell(i, rtl_col(ncols, 4 + j)), "✓" if on else "—",
                     13 if on else 11, L4 if on else MUTED,
                     WHITE if i % 2 else TILE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 0.35, 6.45, 12.6, 0.35,
             "عدم التحمّل = المستويان الأول والثاني · تقبّل = الثالث · مقبول = الرابع والخامس. "
             "تُحدَّد الجهات المُبلَّغة وفق أثر الخطر على الجوانب الأساسية (المالية، السمعة، القوى العاملة، الإطار التنظيمي).",
             9.5, MUTED, align=PP_ALIGN.CENTER)
    footer(s, prs, logo)


def s_top_risk_matrix(prs, logo):
    s = blank(prs)
    header(s, "مصفوفة الإبلاغ عن أهم المخاطر وحالة خطط التخفيف")
    rows_def = [
        ("الأول", "1 – 3", L1, "خلال 15 يوم", "كل ربع سنة", [1, 1, 1, 1]),
        ("الثاني", "4 – 7", L2, "من 15 إلى 30 يوم", "كل ربع سنة", [1, 1, 1, 0]),
        ("الثالث", "8 – 12", L3, "الاكتفاء بالمراقبة", "كل ربع سنة", [1, 1, 1, 0]),
        ("الرابع", "13 – 17", L4, "الاكتفاء بالمراقبة", "كل نصف سنة", [1, 0, 0, 0]),
        ("الخامس", "18 – 25", L5, "الاكتفاء بالمراقبة", "كل نصف سنة", [1, 0, 0, 0]),
    ]
    recips = ["الإدارة التنفيذية", "الرئيس التنفيذي", "لجنة المراجعة والمخاطر",
              "مجلس الإدارة"]
    headers = ["مستوى الخطر", "الأولوية", "تحديد خطة التخفيف", "فترة الإبلاغ"] + recips
    ncols = len(headers)  # 8
    nrows = len(rows_def) + 1
    logical_w = [1.25, 1.1, 2.1, 1.35, 1.7, 1.7, 1.75, 1.65]
    gfx, tbl = table_rtl(s, 0.35, 1.35, 12.6, 4.6, nrows, ncols)
    set_col_widths(tbl, list(reversed(logical_w)))
    set_row_height(tbl, 0, 1.0)
    for lg, hd in enumerate(headers):
        set_cell(tbl.cell(0, rtl_col(ncols, lg)), hd, 10.5, WHITE, NAVY,
                 bold=True, align=PP_ALIGN.CENTER)
    for i, (lvl, pr, col, plan, period, chk) in enumerate(rows_def, start=1):
        set_row_height(tbl, i, 0.68)
        set_cell(tbl.cell(i, rtl_col(ncols, 0)), lvl, 12, WHITE, col, bold=True,
                 align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 1)), pr, 11, TEXT, TILE,
                 align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 2)), plan, 10.5, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 3)), period, 10, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.CENTER)
        for j, on in enumerate(chk):
            set_cell(tbl.cell(i, rtl_col(ncols, 4 + j)), "✓" if on else "—",
                     13 if on else 11, L4 if on else MUTED,
                     WHITE if i % 2 else TILE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 0.35, 6.1, 12.6, 0.5,
             "يجب الإبلاغ عن أهم المخاطر وحالة خطة التخفيف وإبلاغها لأصحاب المصلحة المعنيين. "
             "عند تجاوز المدة المحددة لتطبيق الخطة، تحصل إدارة المخاطر على المبررات التفصيلية من مالك الخطر "
             "وتعرضها على لجنة المراجعة والمخاطر لتمديد لا يتجاوز 3 أشهر.",
             10, MUTED, align=PP_ALIGN.CENTER)
    footer(s, prs, logo)


def s_kri_reporting(prs, logo):
    s = blank(prs)
    header(s, "الإبلاغ عن تجاوزات ونتائج مؤشرات المخاطر الرئيسية (KRIs)")
    add_text(s, 6.7, 1.3, 6.2, 1.2,
             "تعمل مؤشرات المخاطر الرئيسية كنظام إنذار مبكر للتحذير عن أهم المخاطر "
             "ولاتخاذ الإجراءات اللازمة لتخفيف أثرها. عند تجاوز حدود التنبيه أو التصعيد "
             "تُرفع النتائج وفق مستوى المؤشر إلى الجهة المعنية.",
             13, TEXT, align=PP_ALIGN.RIGHT)
    rows_def = [
        ("تصعيد", L1, "يشير إلى تجاوز حدّ التصعيد — يتطلب الإبلاغ إلى مجلس الإدارة.",
         [1, 1, 1, 1]),
        ("تنبيه", L3, "يشير إلى تجاوز حدّ التنبيه — يُكتفى بالإبلاغ إلى لجنة المراجعة والمخاطر.",
         [1, 1, 1, 0]),
        ("طبيعي", L4, "ضمن الحد — يُكتفى بالعرض على الرئيس التنفيذي والإدارة التنفيذية.",
         [1, 1, 0, 0]),
    ]
    recips = ["الإدارة التنفيذية", "الرئيس التنفيذي", "لجنة المراجعة والمخاطر",
              "مجلس الإدارة"]
    headers = ["النتيجة", "الوصف"] + recips
    ncols = len(headers)  # 6
    nrows = len(rows_def) + 1
    logical_w = [1.2, 5.0, 1.5, 1.5, 1.55, 1.45]
    gfx, tbl = table_rtl(s, 0.35, 2.9, 12.6, 3.0, nrows, ncols)
    set_col_widths(tbl, list(reversed(logical_w)))
    set_row_height(tbl, 0, 0.55)
    for lg, hd in enumerate(headers):
        set_cell(tbl.cell(0, rtl_col(ncols, lg)), hd, 11, WHITE, NAVY, bold=True,
                 align=PP_ALIGN.CENTER)
    for i, (res, col, desc, chk) in enumerate(rows_def, start=1):
        set_row_height(tbl, i, 0.78)
        set_cell(tbl.cell(i, rtl_col(ncols, 0)), res, 12, TEXT, col, bold=True,
                 align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 1)), desc, 11, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.RIGHT)
        for j, on in enumerate(chk):
            set_cell(tbl.cell(i, rtl_col(ncols, 2 + j)), "✓" if on else "—",
                     13 if on else 11, L4 if on else MUTED,
                     WHITE if i % 2 else TILE, bold=True, align=PP_ALIGN.CENTER)
    footer(s, prs, logo)


def s_reports_table(prs, logo):
    s = blank(prs)
    header(s, "التقارير الدورية لإدارة المخاطر المؤسسية")
    reports = [
        ("التقرير السنوي للإدارة\nAnnual Report", "سنوي",
         "أبرز الأنشطة والمنجزات السنوية ونبذة عن أهم المخاطر وخطط التخفيف والمؤشرات.",
         [1, 1, 1, 0, 0]),
        ("تقرير التجاوزات\nBreaches", "كل ربع سنة",
         "تحديثات بيان تقبّل المخاطر وحالات تجاوز حدود التقبّل.",
         [1, 1, 1, 1, 1]),
        ("تقرير أهم المخاطر\nTop Risks", "كل ربع سنة",
         "تفاصيل أهم المخاطر وحالتها وحالة تطبيق خطط التخفيف.",
         [1, 1, 1, 1, 1]),
        ("تقرير نتائج المؤشرات\nKRIs", "كل ربع سنة",
         "نتائج مؤشرات المخاطر الرئيسية ومستوياتها.",
         [1, 1, 1, 1, 1]),
        ("تقارير سجلات المخاطر\nRisk Registers", "دوري",
         "تقارير لحالة المخاطر لكل إدارة/قطاع وتشمل التحديثات.",
         [0, 0, 1, 1, 1]),
        ("تقارير خاصة\nAd-Hoc", "حسب الطلب",
         "تقارير أخرى ضمن اختصاص إدارة المخاطر المؤسسية.",
         [1, 1, 1, 1, 0]),
    ]
    recips = ["مجلس الإدارة", "لجنة المراجعة والمخاطر", "الرئيس التنفيذي",
              "الإدارة التنفيذية", "ملّاك/رواد المخاطر"]
    headers = ["التقرير", "الدورية", "المحتوى"] + recips
    ncols = len(headers)  # 8
    nrows = len(reports) + 1
    logical_w = [1.95, 1.1, 3.3, 1.25, 1.25, 1.2, 1.3, 1.3]
    gfx, tbl = table_rtl(s, 0.3, 1.3, 12.7, 5.1, nrows, ncols)
    set_col_widths(tbl, list(reversed(logical_w)))
    set_row_height(tbl, 0, 0.95)
    for lg, hd in enumerate(headers):
        set_cell(tbl.cell(0, rtl_col(ncols, lg)), hd, 10, WHITE, NAVY, bold=True,
                 align=PP_ALIGN.CENTER)
    for i, (name, period, content, chk) in enumerate(reports, start=1):
        set_row_height(tbl, i, 0.68)
        set_cell(tbl.cell(i, rtl_col(ncols, 0)), name, 10, WHITE, PRIMARY,
                 bold=True, align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 1)), period, 10, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.CENTER)
        set_cell(tbl.cell(i, rtl_col(ncols, 2)), content, 9.5, TEXT,
                 WHITE if i % 2 else TILE, align=PP_ALIGN.RIGHT)
        for j, on in enumerate(chk):
            set_cell(tbl.cell(i, rtl_col(ncols, 3 + j)), "✓" if on else "—",
                     12 if on else 10, L4 if on else MUTED,
                     WHITE if i % 2 else TILE, bold=True, align=PP_ALIGN.CENTER)
    footer(s, prs, logo)


def s_closing(prs, logo):
    s = blank(prs); set_bg(s, PRIMARY)
    add_box(s, 0, 0, W, H, PRIMARY)
    from PIL import Image
    iw, ih = Image.open(logo).size
    hh = 1.4; ww = hh * iw / ih
    s.shapes.add_picture(logo, Inches((W - ww) / 2), Inches(2.6), height=Inches(hh))
    add_text(s, 1.0, 4.4, 11.3, 0.6,
             "إدارة المخاطر المؤسسية — تجمّع نجران الصحي", 18, WHITE, bold=True,
             align=PP_ALIGN.CENTER)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logo")
    ap.add_argument("out")
    ap.add_argument("--date", default="ديسمبر 2026")
    a = ap.parse_args()
    prs = Presentation()
    prs.slide_width = Inches(W); prs.slide_height = Inches(H)
    s_cover(prs, a.logo, a.date)
    s_toc(prs, a.logo)
    s_divider(prs, a.logo, "01", "المقدمة")
    s_goals(prs, a.logo)
    s_process(prs, a.logo)
    s_types(prs, a.logo)
    s_methodology(prs, a.logo)
    s_divider(prs, a.logo, "02", "آليات الإبلاغ عن المخاطر")
    s_priority_matrix(prs, a.logo)
    s_tolerance_matrix(prs, a.logo)
    s_top_risk_matrix(prs, a.logo)
    s_kri_reporting(prs, a.logo)
    s_divider(prs, a.logo, "03", "التقارير الدورية")
    s_reports_table(prs, a.logo)
    s_closing(prs, a.logo)
    prs.save(a.out)
    print("wrote", a.out, "— slides:", len(prs.slides._sldIdLst))


if __name__ == "__main__":
    main()
