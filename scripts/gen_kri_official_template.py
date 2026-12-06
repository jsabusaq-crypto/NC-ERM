#!/usr/bin/env python3
"""
Populate the OFFICIAL HHC standardized quarterly KRI reporting template
(3GOV7.9.3A) with the cluster's top-13 risks, scoped to their official
Najran KRI catalog indicators (Nj-KRI-*) and linked to the real risk
register codes.

This does NOT invent indicators or formats: it fills the official template
sheet "القالب الموحد" using the official catalog sheet in the same file, and
the top-risk -> indicator mapping already derived from the real register.

Quarterly-entry cells (actual reading, status, trend, escalation, action
tracking) are intentionally left blank — they are filled each quarter by the
indicator owners. That is exactly how 7.9.3 "standardized template" is defined.

Usage:
  python3 -I scripts/gen_kri_official_template.py <official_template.xlsx> \
      <data.json> <out.xlsx>
"""
import sys, json
from copy import copy
import openpyxl


def build_catalog(wb):
    ws = wb["المرجع - دليل المؤشرات الكامل"]
    cat = {}
    for r in range(3, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not code:
            continue
        cat[str(code).strip()] = {
            "main": ws.cell(r, 2).value, "sub": ws.cell(r, 3).value,
            "num": ws.cell(r, 4).value, "desc": ws.cell(r, 5).value,
            "method": ws.cell(r, 6).value, "freq": ws.cell(r, 7).value,
            "warn": ws.cell(r, 8).value, "esc": ws.cell(r, 9).value,
        }
    return cat


def main():
    tpl, dataf, outf = sys.argv[1], sys.argv[2], sys.argv[3]
    wb = openpyxl.load_workbook(tpl)
    cat = build_catalog(wb)
    D = json.load(open(dataf, encoding="utf-8"))
    tops = D["top_risks"]

    ws = wb["القالب الموحد"]
    # Row 9 holds the official worked example. Capture its styles, then
    # overwrite from row 9 so the report starts clean with the real rows.
    DATA0 = 9
    style_src = {c: ws.cell(DATA0, c) for c in range(2, 22)}  # cols B..U

    # Capture + release the merged footer note (B31:U31) so we can rewrite rows.
    footer_txt = ws.cell(31, 2).value
    for m in list(ws.merged_cells.ranges):
        if m.min_row >= 7:  # only data/footer merges, keep header merges 1..6
            ws.unmerge_cells(str(m))

    # Clear all pre-existing data/example rows (9..max)
    for r in range(DATA0, ws.max_row + 1):
        for c in range(2, 22):
            try:
                ws.cell(r, c).value = None
            except AttributeError:
                pass

    def put(r, c, val):
        cell = ws.cell(r, c)
        cell.value = val
        src = style_src.get(c)
        if src is not None:
            cell._style = copy(src._style)
        return cell

    row = DATA0
    for t in tops:
        rid = t["risk_id"]
        for k in t.get("kris", []):
            code = k["code"]
            info = cat.get(code, {})
            put(row, 2, code)                     # B كود المؤشر
            put(row, 3, info.get("main"))         # C المجال الرئيسي
            put(row, 4, info.get("sub"))          # D المجال الفرعي
            put(row, 5, info.get("num"))          # E رقم المؤشر
            put(row, 6, info.get("desc"))         # F وصف المؤشر
            put(row, 7, info.get("method"))       # G طريقة القياس
            put(row, 8, info.get("freq"))         # H الدورية
            put(row, 9, info.get("warn"))         # I حد التنبيه
            put(row, 10, info.get("esc"))         # J حد التصعيد
            put(row, 11, rid)                     # K رمز الخطر (من سجل المخاطر)
            # L..U are quarterly-entry input cells — left blank by design
            for c in range(12, 22):
                put(row, c, None)
            row += 1

    # Re-place the footer note on a fresh merged row after the last data row.
    if footer_txt:
        frow = row + 1
        fc = put(frow, 2, footer_txt)
        try:
            fc._style = copy(ws.cell(31, 2)._style)
        except Exception:
            pass
        ws.merge_cells(start_row=frow, start_column=2, end_row=frow, end_column=21)

    wb.save(outf)
    print(f"wrote {row-10} indicator rows for {len(tops)} top risks -> {outf}")


if __name__ == "__main__":
    main()
