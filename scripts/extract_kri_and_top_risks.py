#!/usr/bin/env python3
"""
Extract Najran top-risks + KRI catalogue into clean JSON for the ERM decks.

Usage:
  python3 -I scripts/extract_kri_and_top_risks.py \
      <risk_register.xlsx> <kri_template.xlsx> [out.json]

Expects the official cluster files:
  - risk register with an "أهم المخاطر" (Top Risks) sheet
  - standardized quarterly KRI template with a
    "المرجع - دليل المؤشرات الكامل" (full indicator catalogue) sheet
"""
import sys, json, openpyxl, warnings
warnings.filterwarnings("ignore")

REG = sys.argv[1] if len(sys.argv) > 1 else ""
KRI = sys.argv[2] if len(sys.argv) > 2 else ""
OUT = sys.argv[3] if len(sys.argv) > 3 else "deliverables/najran-kri-and-top-risks-data.json"
if not REG or not KRI:
    sys.exit("usage: extract_kri_and_top_risks.py <risk_register.xlsx> <kri_template.xlsx> [out.json]")

def s(v):
    return "" if v is None else str(v).strip()

# ---- Top Risks ----
wb = openpyxl.load_workbook(REG, data_only=True)
ws = wb["أهم المخاطر"]
# header row 7: A source, B primary src, C secondary, D date, E risk id, F root causes,
# G controls, H category, I residual level, J theme, K top-risk desc, L owner,
# M strategic objectives, N mitig type, O mitig desc, P mitig owner1, Q owner2,
# R impl date, S status, T %complete, U notes
top = []
for r in range(8, ws.max_row + 1):
    rid = s(ws.cell(r, 5).value)
    if not rid:
        continue
    top.append({
        "risk_id": rid,
        "source": s(ws.cell(r, 1).value),
        "src_primary": s(ws.cell(r, 2).value),
        "src_secondary": s(ws.cell(r, 3).value),
        "date": s(ws.cell(r, 4).value)[:10],
        "root_causes": s(ws.cell(r, 6).value),
        "controls": s(ws.cell(r, 7).value),
        "category": s(ws.cell(r, 8).value),
        "residual": s(ws.cell(r, 9).value).replace("مستوى2", "مستوى 2"),
        "theme": s(ws.cell(r, 10).value),
        "description": s(ws.cell(r, 11).value),
        "owner": s(ws.cell(r, 12).value),
        "objectives": s(ws.cell(r, 13).value),
        "mitig_type": s(ws.cell(r, 14).value),
        "mitig_desc": s(ws.cell(r, 15).value),
        "mitig_owner": s(ws.cell(r, 16).value),
        "impl_date": s(ws.cell(r, 18).value),
        "status": s(ws.cell(r, 19).value),
        "completion": s(ws.cell(r, 20).value),
        "notes": s(ws.cell(r, 21).value),
    })

# ---- KRI catalog ----
wb2 = openpyxl.load_workbook(KRI, data_only=True)
ws2 = wb2["المرجع - دليل المؤشرات الكامل"]
cat = []
for r in range(3, ws2.max_row + 1):
    code = s(ws2.cell(r, 1).value)
    if not code or code == "كود المؤشر":
        continue
    cat.append({
        "code": code,
        "domain": s(ws2.cell(r, 2).value),
        "sub": s(ws2.cell(r, 3).value),
        "num": s(ws2.cell(r, 4).value),
        "desc": s(ws2.cell(r, 5).value),
        "method": s(ws2.cell(r, 6).value),
        "freq": s(ws2.cell(r, 7).value),
        "warn": s(ws2.cell(r, 8).value),
        "escalate": s(ws2.cell(r, 9).value),
    })

# ---- Map each top risk -> catalog KRIs by domain alignment ----
DOMAIN_MAP = {
    "السريرية": ["السريرية"],
    "الاستراتيجية": ["الاستراتيجية"],
    "المعلومات والبيانات": ["إدارة البيانات"],
    "الحوكمة": ["الحوكمة"],
    "القانونية والالتزام": ["القانونية والالتزام"],
    "جاهزية انتقال التجمعات": ["الاستراتيجية"],  # sub: جاهزية التجمعات الصحية
    "التقنية": ["التقنية", "الأمن السيبراني"],
    "إدارة اصحاب المصلحة": ["إدارة أصحاب المصلحة"],
    "راس المال البشري": ["رأس المال البشري"],
}
SUB_HINT = {
    "جاهزية انتقال التجمعات": "جاهزية التجمعات الصحية",
}
import re
def toks(x):
    x = re.sub(r"[^؀-ۿ\s]", " ", x or "")
    return set(w for w in x.split() if len(w) >= 3)

STOP = toks("على من في عن مع التي الذي بما ذلك وضع عدم نسبة عدد خلال ضمن إلى الى أو")
for t in top:
    doms = DOMAIN_MAP.get(t["category"], [])
    hits = [k for k in cat if k["domain"] in doms]
    hint = SUB_HINT.get(t["category"])
    if hint:
        sub_hits = [k for k in hits if hint in k["sub"]]
        if sub_hits:
            hits = sub_hits
    # score by keyword overlap with risk theme+root_causes+description
    rt = (toks(t["theme"]) | toks(t["root_causes"]) | toks(t["description"])) - STOP
    for k in hits:
        kt = (toks(k["sub"]) | toks(k["desc"])) - STOP
        k["_score"] = len(rt & kt)
    hits.sort(key=lambda k: (-k["_score"], k["code"]))
    t["kris_all"] = hits
    # relevance-first selection, padded from the same domain up to 3 (min 3 when available)
    sel = [k for k in hits if k["_score"] > 0]
    for k in hits:
        if len(sel) >= 3:
            break
        if k not in sel:
            sel.append(k)
    t["kris"] = sel[:3]

# ---- Official strategic objectives (from the approved Najran Health Cluster
#      strategy: 5 objectives, 15 initiatives, 78 projects over 5 years) ----
#   0 الصحة السكانية        Population health
#   1 الوصول إلى الرعاية     Access to care
#   2 الرعاية القائمة على القيمة  Value based care
#   3 المواهب والبحث         Talent and research
#   4 التحوّل المؤسسي        Corporatization
OBJECTIVES = [
    "الصحة السكانية",
    "الوصول إلى الرعاية",
    "الرعاية القائمة على القيمة",
    "المواهب والبحث",
    "التحوّل المؤسسي",
]
# domain -> indices (0-based) of the strategic objectives the risk primarily serves.
# Analytical mapping by category against the official 5 objectives; to be
# confirmed by each risk owner.
OBJ_MAP = {
    "السريرية": [0, 1, 2],          # clinical → population health, access, value-based care
    "الاستراتيجية": [0, 4],          # strategic → population health + corporatization
    "المعلومات والبيانات": [2, 4],   # data/digitization → value-based care + corporatization
    "الحوكمة": [4],                  # governance → corporatization
    "القانونية والالتزام": [4],       # legal/compliance → corporatization
    "جاهزية انتقال التجمعات": [4],    # cluster transition readiness → corporatization
    "التقنية": [2, 4],               # IT/digitization → value-based care + corporatization
    "إدارة اصحاب المصلحة": [1, 2],   # stakeholder mgmt → access + value-based care
    "راس المال البشري": [3, 4],      # human capital → talent & research + corporatization
}
# innovation/IP risk (CEO.R3) serves value-based care + corporatization
RISK_OBJ_OVERRIDE = {"CL(NJ)CEO.R3": [2, 4]}
for t in top:
    idx = RISK_OBJ_OVERRIDE.get(t["risk_id"], OBJ_MAP.get(t["category"], [5]))
    t["objective_flags"] = [i in idx for i in range(len(OBJECTIVES))]

out = {"top_risks": top, "catalog": cat, "objectives": OBJECTIVES,
       "domains": sorted(set(k["domain"] for k in cat))}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print("top risks:", len(top))
print("catalog indicators:", len(cat))
print("domains:", len(out["domains"]))
print()
for t in top:
    print(f'{t["risk_id"]:16} | {t["category"]:22} | {t["residual"]:9} | KRIs matched: {len(t["kris"]):2} | {t["theme"]}')
