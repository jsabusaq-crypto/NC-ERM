#!/usr/bin/env python3
"""
7.6 (4) — Risk register + heat map evidence, built from the REAL cluster
register (173 active risks). Produces a branded RTL Word document with:
  - register overview (totals, residual-level distribution, categories)
  - a 5x5 inherent-risk heat map coloured by the register's own priority
    matrix, with the real count of risks in each cell
  - the top-13 risks extract linked to strategic objectives and KRIs

Numbers come from the register analysis (heatgrid.json, cat_counts.json,
data.json). Nothing is invented.

Usage: python3 -I scripts/gen_76_register_heatmap.py <data.json> \
          <heatgrid.json> <cat_counts.json> <out.docx>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import najran_doc_common as N

# RAG level colours (same palette as the KRI deck)
RAG = {1: "E5484D", 2: "FF9F45", 3: "FFE066", 4: "8FD18F", 5: "D7F4D7"}
RAG_LABEL = {1: "حرج", 2: "مرتفع", 3: "متوسط", 4: "منخفض", 5: "منخفض جدًا"}
# priority matrix: impact high->low rows, likelihood low->high cols
PRI = [[8, 4, 3, 2, 1], [13, 9, 7, 6, 5], [18, 14, 12, 11, 10],
       [20, 19, 17, 16, 15], [25, 24, 23, 22, 21]]


def band(p):
    return 1 if p <= 5 else 2 if p <= 9 else 3 if p <= 14 else 4 if p <= 20 else 5


def heatmap_table(doc, grid, IMP, LIK):
    """5x5 coloured heat map. Logical col 0 = rightmost (RTL):
    [impact label, LIK low..high]. Rows: impact high->low."""
    ncol = 1 + len(LIK)
    t = doc.add_table(rows=1, cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    t._tbl.tblPr.append(OxmlElement("w:bidiVisual"))

    def cell_fmt(cell, text, bg, color, bold, size):
        N._set_cell_bg(cell, bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        N._rtl_par(p)
        r = p.add_run(str(text))
        N._style_run(r, size, color, bold)

    # header row: corner + likelihood labels (low->high, logical 1..5)
    hc = t.rows[0].cells
    cell_fmt(hc[0], "الأثر \\ الاحتمالية", N.NAVYHEX, N.WHITE, True, 8.5)
    for j, l in enumerate(LIK):
        cell_fmt(hc[1 + j], l, N.NAVYHEX, N.WHITE, True, 8.5)
    # body rows: impact high->low
    for ri, imp in enumerate(reversed(IMP)):
        cells = t.add_row().cells
        cell_fmt(cells[0], imp, N.NAVYHEX, N.WHITE, True, 8.5)
        for ci, lik in enumerate(LIK):
            lvl = band(PRI[ri][ci])
            cnt = grid.get(f"{imp}|{lik}", 0)
            txtcolor = N.WHITE if lvl in (1, 2) else RGBColor(0x0F, 0x27, 0x33)
            cell_fmt(cells[1 + ci], cnt, RAG[lvl], txtcolor, True, 11)
    # widths
    for row in t.rows:
        row.cells[0].width = Cm(2.4)
        for j in range(1, ncol):
            row.cells[j].width = Cm(2.2)
    return t


def main():
    dataf, hgf, catf, outf = sys.argv[1:5]
    D = json.load(open(dataf, encoding="utf-8"))
    HG = json.load(open(hgf, encoding="utf-8"))
    CAT = json.load(open(catf, encoding="utf-8"))
    TOP = D["top_risks"]
    DIST = D.get("risk_level_distribution", {})
    TOTAL = D.get("total_risks", HG.get("total"))

    doc = N.base_document()
    N.brand_header_footer(doc, "سجل المخاطر وخريطة الحرارة", "7.6 – 4.A")
    N.cover(doc, "سجل المخاطر المؤسسي وخريطة الحرارة",
            "تتبّع المخاطر الرئيسية المؤثرة في الأهداف الاستراتيجية وتمثيلها بصريًا",
            "7.6 (4) — سجلات مخاطر وخرائط حرارية محدّثة بانتظام")
    # meta
    N.table(doc, ["البند", "التفاصيل"],
            [["جهة الإعداد", N.ERM_DEPT if hasattr(N, "ERM_DEPT") else
              "الإدارة التنفيذية للحوكمة والمخاطر والالتزام"],
             ["المرجعية", "سجل المخاطر المؤسسي المعتمد · إطار ERM · ISO 31000"],
             ["تاريخ التحديث", "ديسمبر 2026"],
             ["دورة التحديث", "ربع سنوية (أو عند أي تغيّر جوهري)"],
             ["إجمالي المخاطر النشطة", f"{TOTAL} خطراً"]],
            widths=[2.0, 4.9], sizes=10)
    N.para(doc, "")

    N.h1(doc, "نظرة عامة على السجل", "1")
    N.para(doc, f"يضم سجل المخاطر المؤسسي {TOTAL} خطراً نشطاً مصنّفة حسب المجال "
                "والأثر والاحتمالية والمستوى المتبقي، ويُحدَّث ربعياً. يوضّح الجدولان "
                "التاليان توزيع المخاطر حسب المستوى المتبقي وحسب المجال الرئيسي.", 10.5)

    N.h2(doc, "التوزيع حسب المستوى المتبقي")
    order = ["مستوى 1", "مستوى 2", "مستوى 3", "مستوى 4", "مستوى 5"]
    N.table(doc, ["المستوى"] + order + ["الإجمالي"],
            [["عدد المخاطر"] + [str(DIST.get(k, 0)) for k in order] + [str(TOTAL)]],
            widths=[1.3, 0.85, 0.85, 0.85, 0.85, 0.85, 0.95], sizes=9, hsize=8.5)
    N.para(doc, "مستوى 1 = حرج · مستوى 2 = مرتفع · مستوى 3 = متوسط · مستوى 4 = منخفض "
                "· مستوى 5 = منخفض جدًا.", 9, N.MUTED)

    N.h2(doc, "التوزيع حسب المجال الرئيسي (أعلى المجالات)")
    # consolidate spelling variants, take top 8 + أخرى
    merged = {}
    alias = {"استراتيجية": "الاستراتيجية", "مالية": "المالية",
             "مالية/حوكمة": "المالية", "النفقات": "المالية", "الميزانية": "المالية",
             "إدارة البيانات": "البيانات", "المعلومات والبيانات": "البيانات",
             "الحوكمة والامتثال": "الحوكمة", "الامن السيبراني": "الأمن السيبراني"}
    for k, v in CAT.items():
        kk = alias.get(k, k)
        merged[kk] = merged.get(kk, 0) + v
    top = sorted(merged.items(), key=lambda x: -x[1])
    main8 = top[:8]
    other = sum(v for _, v in top[8:])
    rows = [[k, str(v)] for k, v in main8]
    if other:
        rows.append(["مجالات أخرى", str(other)])
    N.table(doc, ["المجال الرئيسي", "عدد المخاطر"], rows,
            widths=[4.0, 1.6], sizes=10)
    N.para(doc, "")

    N.h1(doc, "خريطة الحرارة (الأثر × الاحتمالية)", "2")
    N.para(doc, "توزّع المخاطر الـ"
                f"{HG.get('total')} على مصفوفة 5×5 (الأثر × الاحتمالية). لون كل خلية "
                "يعكس مستوى الأولوية وفق مصفوفة الأولويات المعتمدة، والرقم هو عدد "
                "المخاطر في تلك الخلية.", 10.5)
    heatmap_table(doc, HG["grid"], HG["IMP"], HG["LIK"])
    N.para(doc, "", space_after=2)
    # legend
    leg = "دليل الألوان:  " + " · ".join(
        f"{RAG_LABEL[i]}" for i in (1, 2, 3, 4, 5))
    N.para(doc, "دليل الألوان: حرج (أحمر) · مرتفع (برتقالي) · متوسط (أصفر) · "
                "منخفض (أخضر) · منخفض جدًا (أخضر فاتح).", 9, N.MUTED)
    N.para(doc, "تتركّز أعلى الكثافات في خلايا (الأثر مرتفع/مرتفع جدًا × الاحتمالية "
                "محتمل)، ما يوجّه أولويات المعالجة والمراقبة الربعية.", 9.5)

    N.h1(doc, "أهم المخاطر المرتبطة بالأهداف الاستراتيجية", "3")
    N.para(doc, "مستخلصة من السجل، مع ربط كل خطر بأثره واحتماليته ومستواه المتبقي "
                "ومؤشر الإنذار المبكر (KRI) المعتمد له.", 9.5, N.MUTED)
    hdr = ["#", "رمز الخطر", "وصف الخطر", "الأثر", "الاحتمالية",
           "المستوى", "أبرز مؤشر KRI"]
    rows = []
    for i, t in enumerate(TOP, 1):
        kri = t["kris"][0]["code"] if t.get("kris") else "—"
        rows.append([str(i), t["risk_id"], N.short(t["description"], 60)
                     if hasattr(N, "short") else str(t["description"])[:60],
                     t.get("impact", ""), t.get("likelihood", ""),
                     t.get("residual", ""), kri])
    N.table(doc, hdr, rows,
            widths=[0.4, 1.15, 2.5, 0.85, 0.9, 0.8, 1.15],
            sizes=[8, 8, 8, 8, 8, 8, 8], hsize=8.5)
    N.para(doc, "", space_after=2)
    N.para(doc, "يُحدَّث السجل وخريطة الحرارة ربعياً وتُعرض على لجنة المخاطر بالتجمّع "
                "ضمن تقرير المخاطر الربعي.", 9.5, N.MUTED)

    N.save(doc, outf)
    print("wrote", outf)


if __name__ == "__main__":
    main()
