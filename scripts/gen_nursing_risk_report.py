#!/usr/bin/env python3
"""
Nursing Administration – central risks report 2026 (Najran Health Cluster),
rebuilt into the Najran brand template: consolidated risk table, charts (KPI
tiles + native bar chart from the real turnover figures), KRI measurement table
(mapped to the official Nj-KRI catalogue), and an approval table.

Content comes from the uploaded nursing report + the Nj-KRI catalogue; nothing
is invented. Usage: python3 -I scripts/gen_nursing_risk_report.py <out.docx>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import najran_doc_common as N

GREEN = "2E8B57"
RED = "E5484D"
AMBER = "E8891C"


def _bidi_tbl(t):
    t._tbl.tblPr.append(OxmlElement('w:bidiVisual'))


def rich_table(doc, headers, rows, widths, sizes=9, hsize=10,
               header_bg=N.NAVYHEX, aligns=None, grid=True, cell_bg=None):
    cell_bg = cell_bg or {}
    n = len(headers)
    t = doc.add_table(rows=1, cols=n)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if grid:
        t.style = 'Table Grid'
    _bidi_tbl(t)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        N._set_cell_bg(c, header_bg)
        p = c.paragraphs[0]; p.alignment = AL.CENTER; N._rtl_par(p)
        r = p.add_run(str(h)); N._style_run(r, hsize, N.WHITE, True)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            c = cells[i]
            if (ri, i) in cell_bg:
                N._set_cell_bg(c, cell_bg[(ri, i)])
            elif ri % 2 == 1:
                N._set_cell_bg(c, N.TILEHEX)
            al = aligns[i] if aligns else AL.RIGHT
            sz = sizes[i] if isinstance(sizes, (list, tuple)) else sizes
            for li, ln in enumerate(str(val).split("\n")):
                p = c.paragraphs[0] if li == 0 else c.add_paragraph()
                p.alignment = al; N._rtl_par(p)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(1)
                rr = p.add_run(ln); N._style_run(rr, sz, N.TEXT, False)
    for i, wv in enumerate(widths):
        for row in t.rows:
            row.cells[i].width = Inches(wv)
    return t


def kpi_tiles(doc, tiles):
    t = doc.add_table(rows=1, cols=len(tiles))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (big, label, color) in enumerate(tiles):
        c = t.rows[0].cells[i]
        N._set_cell_bg(c, color)
        c.width = Inches(6.9 / len(tiles))
        p = c.paragraphs[0]; p.alignment = AL.CENTER; N._rtl_par(p)
        p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(1)
        r = p.add_run(big); N._style_run(r, 26, N.WHITE, True)
        p2 = c.add_paragraph(); p2.alignment = AL.CENTER; N._rtl_par(p2)
        p2.paragraph_format.space_after = Pt(8)
        r2 = p2.add_run(label); N._style_run(r2, 9.5, N.WHITE, False)
    # spacer
    N.para(doc, "", space_after=2)
    return t


def _fixed(t, widths):
    t.autofit = False
    layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed')
    t._tbl.tblPr.append(layout)
    grid = t._tbl.find(qn('w:tblGrid'))
    gcs = grid.findall(qn('w:gridCol'))
    for i, gc in enumerate(gcs):
        gc.set(qn('w:w'), str(int(widths[i] * 1440)))
    for row in t.rows:
        for i, c in enumerate(row.cells):
            c.width = Inches(widths[i])


def _row_height(row, tw, rule='exact'):
    trPr = row._tr.get_or_add_trPr()
    trh = OxmlElement('w:trHeight'); trh.set(qn('w:val'), str(tw))
    trh.set(qn('w:hRule'), rule); trPr.append(trh)


def bar_chart(doc, items, maxval, total_w=6.4):
    for (label, value, color) in items:
        N.para(doc, f"{label}  —  {value}", 9.5, N.NAVY, bold=True,
               space_before=3, space_after=1)
        fillw = max(0.12, value / maxval * total_w)
        restw = max(0.02, total_w - fillw)
        t = doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _bidi_tbl(t)                      # logical idx0 (bar) = rightmost
        _fixed(t, [fillw, restw])
        N._set_cell_bg(t.rows[0].cells[0], color)
        _row_height(t.rows[0], 300)
        for c in t.rows[0].cells:
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
    # scale baseline note
    N.para(doc, f"المقياس: 0 إلى {maxval} حالة.", 8, N.MUTED, space_before=2)


def cover(doc, title, subtitle, metalines):
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]; N._set_cell_bg(cell, N.NAVYHEX); cell.width = Inches(6.9)
    pl = cell.paragraphs[0]; pl.alignment = AL.CENTER
    pl.paragraph_format.space_before = Pt(10); pl.paragraph_format.space_after = Pt(2)
    try:
        pl.add_run().add_picture(N.LOGO_WHITE, height=Cm(1.15))
    except Exception:
        pass
    p = cell.add_paragraph(); p.alignment = AL.CENTER; N._rtl_par(p)
    p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title); N._style_run(r, 19, N.WHITE, True)
    p2 = cell.add_paragraph(); p2.alignment = AL.CENTER; N._rtl_par(p2)
    p2.paragraph_format.space_after = Pt(10)
    r2 = p2.add_run(subtitle); N._style_run(r2, 12, RGBColor(0xB6, 0xE0, 0xF6), False)
    N.para(doc, "", space_after=2)
    for m in metalines:
        N.para(doc, m, 10, N.MUTED, False, align=AL.CENTER, space_after=2)


def header_footer(doc):
    sec = doc.sections[0]
    sec.header_distance = Cm(1.0); sec.footer_distance = Cm(1.0)
    hdr = sec.header
    ht = hdr.add_table(rows=1, cols=2, width=Inches(6.9))
    ht.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = ht.rows[0].cells
    pr = right.paragraphs[0]; pr.alignment = AL.RIGHT; N._rtl_par(pr)
    r = pr.add_run("تجمّع نجران الصحي — إدارة التمريض"); N._style_run(r, 11, N.NAVY, True)
    pl = left.paragraphs[0]; pl.alignment = AL.LEFT
    try:
        pl.add_run().add_picture(N.LOGO, height=Cm(0.9))
    except Exception:
        pass
    ftr = sec.footer
    pf = ftr.paragraphs[0]; pf.alignment = AL.CENTER; N._rtl_par(pf)
    r = pf.add_run("تقرير المخاطر المركزية 2026 · إدارة التمريض بتجمّع نجران الصحي · وثيقة داخلية")
    N._style_run(r, 8, N.MUTED, False)


# ─────────────────────────── content ───────────────────────────
RISK_HEAD = ["م", "الخطر والمسبب", "المجال", "الضوابط والإجراءات التصحيحية",
             "الأثر المتوقع / النتائج", "مستوى الخطر", "الحالة"]
RISK_W = [0.55, 1.4, 0.75, 1.6, 1.3, 0.65, 0.65]
RISK_ROWS = [
 ["1\nHS.R50",
  "غياب قاعدة بيانات محدّثة للكادر التمريضي لمعرفة بياناتهم وتوزيعهم في المنشآت.\n"
  "المسبب: عدم توفّر نظام إلكتروني موحّد لإدارة وتحديث بيانات الكوادر، والاعتماد على الإدخال والتعديل اليدوي.",
  "الرئيسي: الاستراتيجية\nالفرعي: التخطيط",
  "التحول الرقمي: التنسيق مع إدارة الصحة الرقمية لتصميم وتطوير منصة إلكترونية متخصصة لإدارة بيانات الكادر التمريضي كبديل آلي للملفات اليدوية.\n"
  "الوضع الحالي: المنصة في التشغيل التجريبي لاختبار الكفاءة ونقل ومطابقة البيانات ومعالجة الملاحظات الفنية قبل الاعتماد الكلي.",
  "• توفير الوقت والجهد وتقليل الخطأ البشري.\n• بيانات لحظية ودقيقة لتوزيع الكوادر.\n• رفع كفاءة التخطيط وسرعة اتخاذ القرار.",
  "مستوى 4\n(منخفض)", "قيد المعالجة\n(تشغيل تجريبي)"],
 ["2\nHS.R51",
  "ارتفاع معدل عدم تجديد عقود الكادر التمريضي النسائي الأجنبي وتسرّبهم الوظيفي نتيجة حصولهم على عروض عمل بديلة ذات مزايا مالية أعلى.\n"
  "المسبب: حدة المنافسة على الكوادر المؤهلة، ووجود فجوة في المزايا المالية مقارنة بالعروض المنافسة.",
  "الرئيسي: رأس المال البشري\nالفرعي: استقطاب الخبرات والكفاءات",
  "• تحسين بيئة العمل: مراجعة وإعادة تنظيم الجداول والمناوبات لتحقيق التوازن وتخفيف ضغط العمل.\n"
  "• دراسة الأسباب الجذرية لعدم تجديد العقود ومعالجتها مباشرة.\n"
  "• المرونة الوظيفية وإعادة التوزيع بين الأقسام والمستشفيات لتحسين الرضا.",
  "أثبتت الإجراءات فاعلية عالية في الحدّ من التسرّب:\n• عدم التجديد 2025: 207\n• بعد المعالجة: 97\n• نسبة التحسّن: انخفاض 53.1%",
  "مستوى 3\n(متوسط)", "قيد المعالجة\nنتائج فعّالة"],
 ["3\nHS.R52",
  "غياب منصة إلكترونية لتوثيق أعمال التمريض في المراكز الصحية، ما يسبب احتمالية تأخير أو نسيان أو عدم دقة في التنفيذ والتوثيق.\n"
  "المسبب: عدم توفّر منصة إلكترونية موحّدة لتوثيق أعمال التمريض في مراكز الرعاية الأولية.",
  "الرئيسي: التقنية\nالفرعي: التحول الرقمي / التواصل الإكلينيكي",
  "• إدخال وكتابة التعليمات والأوامر الطبية من الأطباء مباشرة عبر نظام (رقيم).\n"
  "• استلام الممرض التعليمات إلكترونياً وتوثيق الإنجاز فورياً داخل النظام.\n"
  "• ربط التنفيذ والتوثيق بالمتابعة الإشرافية عبر منصة (نمر).",
  "• رفع سلامة المرضى والقضاء على أخطاء التعليمات الشفهية.\n• وضوح المسؤوليات وتوقيت الأوامر والتنفيذ.\n• متابعة مؤشرات جودة التوثيق لحظياً عبر (نمر).",
  "مستوى 3\n(متوسط)", "قيد المعالجة\n(مطبّقة)"],
]
# RAG colour for the residual-level column (logical col index 5)
RISK_CELL_BG = {(0, 5): "8FD18F", (1, 5): "FFE066", (2, 5): "FFE066"}

KRI_HEAD = ["الخطر", "مؤشر قياس الخطر (الكود والوصف)", "معادلة القياس",
            "الدورية", "حدّ التنبيه / التصعيد"]
KRI_W = [1.1, 2.2, 1.9, 0.7, 1.0]
KRI_ROWS = [
 ["1 — قاعدة بيانات الكوادر",
  "Nj-KRI-36-K1\nنسبة مصادر البيانات الرئيسية ذات مالك بيانات (Data Owner) موثق ومعتمد",
  "عدد المصادر ذات المالك الموثق ÷ إجمالي المصادر الرئيسية × 100%",
  "سنوي", "تنبيه: دون 85%\nتصعيد: دون 70%"],
 ["2 — تسرّب الكادر التمريضي",
  "Nj-KRI-13-K1\nمعدل دوران الكوادر الحرجة/المتميزة",
  "عدد المغادرين من الكوادر الحرجة ÷ متوسط عددهم × 100%",
  "ربع سنوي", "تنبيه: ارتفاع عن المتوسط التاريخي\nتصعيد: ارتفاع حاد/متكرر"],
 ["3 — توثيق أعمال التمريض",
  "Nj-KRI-29-K1\nنسبة الالتزام بالمعايير والإرشادات الإكلينيكية المعتمدة (تدقيق سريري)",
  "عدد الحالات الملتزمة ÷ إجمالي الحالات المدققة × 100%",
  "ربع سنوي", "تنبيه: دون 85%\nتصعيد: دون 70%"],
]

APP_HEAD = ["الدور", "الاسم", "الجهة / المسمى", "التوقيع", "التاريخ"]
APP_W = [1.3, 1.8, 2.0, 1.0, 0.8]
APP_ROWS = [
 ["إعداد التقرير", "مسفر مانع اليامي", "إدارة التمريض بتجمّع نجران الصحي", "", ""],
 ["مالك المخاطر", "", "مدير إدارة التمريض", "", ""],
 ["مراجعة", "", "إدارة المخاطر المؤسسية", "", ""],
 ["اعتماد", "", "لجنة الحوكمة والمخاطر والالتزام", "", ""],
]


def main():
    out = sys.argv[1]
    doc = N.base_document()
    header_footer(doc)
    cover(doc,
          "تقرير إدارة التمريض — المخاطر المركزية 2026",
          "المخاطر والضوابط والإجراءات التصحيحية ومؤشرات القياس",
          ["مالك المخاطر: إدارة التمريض بتجمّع نجران الصحي",
           "إعداد: مسفر مانع اليامي  ·  ديسمبر 2026"])

    N.h1(doc, "مقدمة", "1")
    N.para(doc, "يعرض هذا التقرير المخاطر المركزية الثلاث التي رصدتها إدارة التمريض "
                "بتجمّع نجران الصحي لعام 2026، مع الضوابط والإجراءات التصحيحية المتخذة، "
                "والأثر المتوقع والنتائج المتحققة، ومؤشرات قياس كل خطر وفق دليل مؤشرات "
                "نجران المعتمد (KRIs). وقد أظهرت معالجة خطر تسرّب الكادر التمريضي نتائج "
                "قابلة للقياس (انخفاض حالات عدم التجديد بنسبة 53.1%).", 10.5)

    N.h1(doc, "جدول المخاطر الموحّد", "2")
    rich_table(doc, RISK_HEAD, RISK_ROWS, RISK_W,
               sizes=[8, 7.6, 7.8, 7.6, 7.6, 8, 8], hsize=8.5,
               aligns=[AL.CENTER, AL.RIGHT, AL.RIGHT, AL.RIGHT, AL.RIGHT,
                       AL.CENTER, AL.CENTER],
               cell_bg=RISK_CELL_BG)

    N.h1(doc, "الرسومات البيانية — نتائج معالجة تسرّب الكادر التمريضي", "3")
    N.para(doc, "المؤشرات الرقمية للخطر الثاني (رأس المال البشري) قبل وبعد تطبيق "
                "إجراءات المعالجة:", 9.5, N.MUTED)
    kpi_tiles(doc, [("207", "حالات عدم التجديد في 2025", RED),
                    ("97", "بعد المعالجة", N.PRIMHEX),
                    ("53.1%", "نسبة التحسّن (انخفاض)", GREEN)])
    N.h2(doc, "مقارنة حالات عدم تجديد العقود (قبل/بعد)")
    bar_chart(doc, [("عدم التجديد 2025", 207, RED),
                    ("بعد المعالجة", 97, GREEN)], maxval=207)
    N.para(doc, "المصدر: بيانات إدارة التمريض 2025 — بعد تطبيق إجراءات تحسين بيئة "
                "العمل والمرونة الوظيفية وإعادة التوزيع.", 8.5, N.MUTED)

    N.h1(doc, "مؤشرات قياس الخطر (KRIs)", "4")
    N.para(doc, "ربط كل خطر بمؤشر الإنذار المبكر المعتمد له من دليل مؤشرات نجران، "
                "مع معادلة القياس والدورية وحدّي التنبيه والتصعيد:", 9.5, N.MUTED)
    rich_table(doc, KRI_HEAD, KRI_ROWS, KRI_W,
               sizes=[8.5, 8.5, 8.3, 8.5, 8.3], hsize=9.5,
               aligns=[AL.RIGHT, AL.RIGHT, AL.RIGHT, AL.CENTER, AL.RIGHT])
    N.para(doc, "مؤشرات مساندة: نسبة الوظائف الحرجة الشاغرة لأكثر من 90 يوماً "
                "(Nj-KRI-11-K2) للخطر 2؛ ومعدل الأحداث الجسيمة (Nj-KRI-28-K1) للخطر 3؛ "
                "ونسبة حوكمة مجالات البيانات (Nj-KRI-35-K1) للخطر 1.", 8.5, N.MUTED)

    N.h1(doc, "الاعتماد", "5")
    rich_table(doc, APP_HEAD, APP_ROWS, APP_W,
               sizes=9, hsize=9.5,
               aligns=[AL.CENTER, AL.CENTER, AL.RIGHT, AL.CENTER, AL.CENTER])

    N.save(doc, out)
    print("wrote", out)


if __name__ == "__main__":
    main()
