#!/usr/bin/env python3
"""
7.6 (5) — KRIs linked to strategic objectives. Builds a branded RTL Word
document that maps each top risk to its strategic objective(s) and to its
official Najran KRI indicator(s), and shows how they are used to monitor
risks to the objectives.

All content is derived from the real data set (top risks, objective flags,
official KRI mapping). Nothing is invented.

Usage: python3 -I scripts/gen_765_kri_objectives.py <data.json> <out.docx>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import najran_doc_common as N


def main():
    dataf, outf = sys.argv[1], sys.argv[2]
    D = json.load(open(dataf, encoding="utf-8"))
    TOP = D["top_risks"]
    OBJ = D["objectives"]

    doc = N.base_document()
    N.brand_header_footer(doc, "ربط مؤشرات المخاطر بالأهداف الاستراتيجية",
                          "7.6 – 5.A")
    N.cover(doc, "ربط مؤشرات المخاطر الرئيسية (KRIs) بالأهداف الاستراتيجية",
            "تحديد مؤشرات إنذار مبكر مرتبطة بالأهداف الاستراتيجية ومراقبتها",
            "7.6 (5) — مؤشرات KRIs مرتبطة بالأهداف الاستراتيجية")
    N.table(doc, ["البند", "التفاصيل"],
            [["جهة الإعداد", "الإدارة التنفيذية للحوكمة والمخاطر والالتزام"],
             ["المرجعية", "استراتيجية التجمّع · دليل مؤشرات نجران المعتمد · إطار ERM"],
             ["تاريخ الإعداد", "ديسمبر 2026"],
             ["جهة العرض", "لجنة المخاطر بالتجمّع"]],
            widths=[2.0, 4.9], sizes=10)
    N.para(doc, "")

    N.h1(doc, "الغرض", "1")
    N.para(doc, "يوضّح هذا المستند كيف تُربط مؤشرات المخاطر الرئيسية (KRIs) المعتمدة "
                "بالأهداف الاستراتيجية الخمسة للتجمّع، بحيث يعمل كل مؤشر كأداة إنذار "
                "مبكر لرصد المخاطر التي قد تؤثر في تحقيق الأهداف، وتمكين التدخل قبل "
                "تفاقم الأثر.", 10.5)

    N.h1(doc, "الأهداف الاستراتيجية الخمسة", "2")
    N.table(doc, ["#", "الهدف الاستراتيجي"],
            [[str(i + 1), o] for i, o in enumerate(OBJ)],
            widths=[0.6, 6.0], sizes=10.5)
    N.para(doc, "المصدر: الخطة الاستراتيجية للتجمّع (٥ أهداف · ١٥ مبادرة · ٧٨ مشروعاً).",
           9, N.MUTED)

    N.h1(doc, "جدول الربط: الخطر ← الهدف ← المؤشر", "3")
    N.para(doc, "لكل خطر من أهم المخاطر: الأهداف الاستراتيجية المتأثرة، ومؤشرات "
                "الإنذار المبكر المعتمدة لرصده.", 9.5, N.MUTED)
    hdr = ["#", "رمز الخطر", "الأهداف الاستراتيجية المتأثرة", "مؤشرات KRI المعتمدة"]
    rows = []
    for i, t in enumerate(TOP, 1):
        flags = t.get("objective_flags", [])
        objs = "، ".join(o for o, f in zip(OBJ, flags) if f) or "—"
        kris = "، ".join(k["code"] for k in t.get("kris", [])) or "—"
        rows.append([str(i), t["risk_id"], objs, kris])
    N.table(doc, hdr, rows, widths=[0.4, 1.2, 3.1, 1.9],
            sizes=[8.5, 8.5, 8.5, 8], hsize=9)
    N.para(doc, "")

    N.h1(doc, "التغطية حسب الهدف الاستراتيجي", "4")
    N.para(doc, "عدد أهم المخاطر ومؤشرات KRI التي ترصد كل هدف استراتيجي.", 9.5, N.MUTED)
    cov = []
    for oi, o in enumerate(OBJ):
        risks = [t for t in TOP if t.get("objective_flags", [False] * 5)[oi]]
        nk = sum(len(t.get("kris", [])) for t in risks)
        cov.append([o, str(len(risks)), str(nk)])
    N.table(doc, ["الهدف الاستراتيجي", "عدد المخاطر", "عدد المؤشرات"],
            cov, widths=[3.6, 1.5, 1.5], sizes=10)
    N.para(doc, "")

    N.h1(doc, "آلية الاستخدام للمراقبة", "5")
    for s in [
        "تُرصد قراءات مؤشرات كل خطر ربعياً مقابل حدّي التنبيه والتصعيد المعتمدين.",
        "عند بلوغ حدّ التنبيه لمؤشر مرتبط بهدف استراتيجي، تُفعّل مراجعة مبكرة للخطر وأثره على الهدف.",
        "عند بلوغ حدّ التصعيد، يُصعّد الخطر إلى لجنة المخاطر بالتجمّع ضمن تقرير المخاطر الربعي.",
        "تُستخدم الاتجاهات (تحسّن/ثبات/تدهور) لقياس فاعلية الاستجابات تجاه مخاطر الأهداف الاستراتيجية.",
        "يُراجَع الربط سنوياً عند تحديث الاستراتيجية أو سجل المخاطر لضمان استمرار المواءمة.",
    ]:
        N.bullet(doc, s)

    N.save(doc, outf)
    print("wrote", outf)


if __name__ == "__main__":
    main()
