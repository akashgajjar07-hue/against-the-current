"""Build the Against the Current planning workbook (Case A).

ALL importer data is ASSUMED and FICTIONAL (Meridian Gulf Trading LLC, KEZAD, Abu Dhabi). Every cost and
inventory figure the workbook produces is SIMULATED. Nothing in it is a measure of savings.

The workbook mirrors ``engine/atc/evaluate.py::det_trajectory`` for Case A under the base economics
(``Econ()``: no acquisition charge, no terminal backlog charge, no residual credit):

    total = logistics (WAIT_COST or KF_COST per container)
          + air freight (units x AIR_RATE x kg/unit)
          + sum over SKU, week of  h * max(inv_t, 0) + p * max(-inv_t, 0)
    inv_t = inv_{t-1} + arrivals_t - demand_t,  inv_0 = on-hand
    arrivals: a container on WAIT lands in planning week 6, on KF in week 3; air units land in week 2.

Inputs are read from ``site/data/model/cases.json`` and plan definitions from ``policies.json`` (both written by
the engine). Inventory, Cost and Checks are live Excel formulas. After saving, the workbook is recalculated with
the ``formulas`` package and the Checks sheet must evaluate to the engine's deterministic plan totals
(P0 = 202,220 and P4 = 50,644, read from results_base.json), otherwise the build fails.

Run:  uv run python deliverables/excel/build_workbook.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL = REPO / "site" / "data" / "model"
OUT = HERE / "against-the-current-planning-workbook.xlsx"

BANNER = ("FICTIONAL importer (Meridian Gulf Trading LLC, KEZAD). All inputs ASSUMED; all outputs SIMULATED. "
          "Not a measure of savings.")

# WAIT / KF cost components (ASSUMED). These are the documented components of WAIT_COST and KF_COST in
# engine/atc/config.py; the build asserts that the formulas rebuilt from them equal the engine's exported costs.
WAIT_PARTS = [  # name, value, unit, note
    ("STORAGE_DAYS", 21, "days", "Chargeable storage-in-transit days beyond free time (ASSUMED)"),
    ("STORAGE_TEU", 2, "TEU", "One 40ft box = 2 TEU"),
    ("STORAGE_USD_TEU_DAY", 25, "USD/TEU/day", "Carrier advisory storage figure (ASSUMED applicable)"),
    ("AED_PER_USD", 3.6725, "AED/USD", "UAE dirham peg (REAL, fixed peg)"),
    ("DRAYAGE_AED", 600, "AED", "Khalifa -> KEZAD drayage (ASSUMED)"),
]
KF_PARTS = [
    ("COD_FEE_AED", 1800, "AED", "Change-of-destination fee (ASSUMED)"),
    ("TRUCK_AED", 2800, "AED", "Bonded truck Khor Fakkan -> KEZAD (ASSUMED)"),
    ("HANDLING_AED", 1200, "AED", "Extra handling / customs / docs (ASSUMED)"),
]

# ---------------------------------------------------------------- styling
GRAPHITE = "181C20"
CONCRETE = "F4F2EC"
BURNT = "A8320B"
F_TITLE = Font(name="Calibri", size=14, bold=True, color=GRAPHITE)
F_BANNER = Font(name="Calibri", size=10, bold=True, color=BURNT)
F_HEAD = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_BOLD = Font(name="Calibri", size=10, bold=True)
F_NOTE = Font(name="Calibri", size=9, italic=True, color="5E7686")
FILL_HEAD = PatternFill("solid", fgColor=GRAPHITE)
FILL_INPUT = PatternFill("solid", fgColor="FFF4D6")   # editable cells
FILL_CALC = PatternFill("solid", fgColor=CONCRETE)
THIN = Side(style="thin", color=GRAPHITE)
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
NUM = "#,##0"
NUM2 = "#,##0.00"


def load(name):
    with open(MODEL / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def header(ws, title, subtitle=None):
    ws["A1"] = title
    ws["A1"].font = F_TITLE
    ws["A2"] = BANNER
    ws["A2"].font = F_BANNER
    if subtitle:
        ws["A3"] = subtitle
        ws["A3"].font = F_NOTE


def head_row(ws, row, values, col=1):
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=col + i, value=v)
        c.font = F_HEAD
        c.fill = FILL_HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")


def widths(ws, mapping):
    for col, w in mapping.items():
        ws.column_dimensions[col].width = w


def define(wb, name, ref):
    dn = DefinedName(name, attr_text=ref)
    try:
        wb.defined_names[name] = dn  # openpyxl >= 3.1
    except TypeError:  # pragma: no cover - older openpyxl
        wb.defined_names.append(dn)


# ---------------------------------------------------------------- build
def build(path: Path = OUT) -> dict:
    cases = load("cases")
    pols = load("policies")
    res = load("results_base")
    front = load("frontier")
    case = cases["data"]["cases"]["A"]
    skus = case["skus"]
    conts = case["containers"]
    sku_ids = [s["id"] for s in skus]
    air_skus = [s["id"] for s in skus if s["air_able"]]
    cont_ids = [c["id"] for c in conts]
    wait_cost_engine = {c["option_costs"]["WAIT"] for c in conts}
    kf_cost_engine = {c["option_costs"]["KF"] for c in conts}
    assert len(wait_cost_engine) == 1 and len(kf_cost_engine) == 1
    wait_cost_engine, kf_cost_engine = wait_cost_engine.pop(), kf_cost_engine.pop()
    v = dict((n, x) for n, x, _, _ in WAIT_PARTS)
    assert round(v["STORAGE_DAYS"] * v["STORAGE_TEU"] * v["STORAGE_USD_TEU_DAY"] * v["AED_PER_USD"]) \
        + v["DRAYAGE_AED"] == wait_cost_engine, "WAIT cost components no longer match the engine export"
    assert sum(x for _, x, _, _ in KF_PARTS) == kf_cost_engine, "KF cost components no longer match the engine"

    a_pols = pols["data"]["cases"]["A"]
    a_res = res["data"]["cases"]["A"]["policies"]
    sha = pols["meta"].get("protocol_sha256", "")

    wb = Workbook()

    # ============================================================ README
    ws = wb.active
    ws.title = "README"
    header(ws, "Against the Current - planning workbook (Case A)")
    lines = [
        "",
        "WHAT THIS IS",
        "A transparent spreadsheet version of the deterministic plan evaluation used by the Against the Current engine",
        "(engine/atc/evaluate.py, det_trajectory) for Case A: 3 SKUs, five 40ft containers K1-K5, 8 weekly buckets.",
        "Each container either keeps contracted routing to Khalifa (WAIT, lands week 6) or is diverted to Khor Fakkan",
        "and trucked bonded to KEZAD (KF, lands week 3, uses one of 3 truck slots). Air freight lands in week 2.",
        "",
        "PROVENANCE",
        "The importer, Meridian Gulf Trading LLC (KEZAD, Abu Dhabi), is FICTIONAL. Every SKU, container, cost,",
        "capacity and planning week is ASSUMED. Every cost and inventory result is SIMULATED. Nothing here is a",
        "measure of achievable savings; it shows how the method behaves on an invented case.",
        "",
        "SHEETS",
        "Inputs     Case A assumptions, as named ranges (read from site/data/model/cases.json at build time).",
        "Plan       Plans to evaluate. 'Your plan' (WAIT/KF dropdowns + air units) and 'Solver plan' (0/1 cells)",
        "           are editable (yellow). The other columns are the engine's Case A policies (policies.json).",
        "Inventory  Live formulas: arrivals, demand, end-of-week net inventory, holding and shortage cost per week.",
        "Cost       Live formulas: logistics, air freight, holding, shortage and total plan cost per plan.",
        "Checks     Live formulas: workbook totals vs the engine's deterministic totals (P0 202,220; P4 50,644),",
        "           truck slots <= cap, air kg <= allotment, option costs vs engine export.",
        "Policies   Static Monte Carlo results per policy (SIMULATED, from results_base.json).",
        "Frontier   Static refusal-frontier table and chart (SIMULATED, from frontier.json).",
        "Solver     How to let Excel Solver choose the plan.",
        "",
        "WHAT THE DETERMINISTIC TOTAL IS (and is not)",
        "It evaluates a plan on its planning dates with average demand. It ignores delay uncertainty, demand variation",
        "and carrier refusal of change-of-destination requests. The Monte Carlo means on the Policies sheet include",
        "delay and demand uncertainty; the Frontier sheet adds refusal. Use the Policies/Frontier numbers to compare",
        "policies; use this calculator to understand the mechanics of one plan.",
        "",
        "Costs common to all options (emergency freight surcharge, empty-return fee) are excluded, as in the engine.",
        "Shortage penalties are ASSUMED proxies for lost margin and goodwill, not cash flows.",
        "",
        f"Engine protocol SHA256: {sha}",
        "Rebuild: uv run python deliverables/excel/build_workbook.py (from the repo root).",
    ]
    for i, t in enumerate(lines, start=4):
        ws.cell(row=i, column=1, value=t)
        if t.isupper() and t:
            ws.cell(row=i, column=1).font = F_BOLD
    widths(ws, {"A": 120})

    # ============================================================ Inputs
    wi = wb.create_sheet("Inputs")
    header(wi, "Inputs - Case A (ALL ASSUMED)", "Source: site/data/model/cases.json (engine export). Named ranges in "
                                                "column A are used by every formula in the workbook.")
    head_row(wi, 5, ["Name", "Value", "Unit", "Provenance", "Note"])
    r = 6
    names = {}

    def scalar(name, value, unit, prov, note, fmt=None):
        nonlocal r
        wi.cell(row=r, column=1, value=name).font = F_BOLD
        c = wi.cell(row=r, column=2, value=value)
        c.fill = FILL_CALC if isinstance(value, str) and value.startswith("=") else FILL_INPUT
        if fmt:
            c.number_format = fmt
        wi.cell(row=r, column=3, value=unit)
        wi.cell(row=r, column=4, value=prov)
        wi.cell(row=r, column=5, value=note)
        define(wb, name, f"Inputs!$B${r}")
        names[name] = f"Inputs!$B${r}"
        r += 1

    for n, x, u, note in WAIT_PARTS:
        scalar(n, x, u, "REAL" if n == "AED_PER_USD" else "ASSUMED", note)
    scalar("WAIT_COST", "=ROUND(STORAGE_DAYS*STORAGE_TEU*STORAGE_USD_TEU_DAY*AED_PER_USD,0)+DRAYAGE_AED", "AED/container",
           "ASSUMED", "Keep contracted routing: storage-in-transit + drayage (formula)", NUM)
    for n, x, u, note in KF_PARTS:
        scalar(n, x, u, "ASSUMED", note)
    scalar("KF_COST", "=COD_FEE_AED+TRUCK_AED+HANDLING_AED", "AED/container", "ASSUMED",
           "Khor Fakkan change of destination + bonded truck (formula)", NUM)
    scalar("KF_CAP", case["truck_slots"], "containers", "ASSUMED", "Confirmed truck slots in the window")
    scalar("AIR_RATE", case["air"]["rate_aed_per_kg"], "AED/kg", "ASSUMED", "Disrupted air rate per chargeable kg")
    scalar("AIR_CAP_KG", case["air"]["allotment_kg"], "kg", "ASSUMED", "Air allotment")
    pw = case["plan_weeks"]
    scalar("WK_WAIT", pw["WAIT"], "week", "ASSUMED", "Planning arrival week at KEZAD, contracted routing")
    scalar("WK_KF", pw["KF"], "week", "ASSUMED", "Planning arrival week at KEZAD via Khor Fakkan + truck")
    scalar("WK_AIR", pw["AIR"], "week", "ASSUMED", "Planning arrival week of air freight")
    scalar("HORIZON", case["horizon_weeks"], "weeks", "ASSUMED", "Weekly buckets")

    # SKU table
    r += 1
    sku_top = r
    wi.cell(row=r, column=1, value="SKUs (ASSUMED)").font = F_BOLD
    r += 1
    head_row(wi, r, ["SKU", "Name", "Demand/wk", "On hand", "Unit value AED", "Shortage penalty AED/unit-wk",
                     "Holding AED/unit-wk", "Air kg/unit", "Air-able"])
    r += 1
    sku_row = {}
    h_rate = None
    for s in skus:
        sku_row[s["id"]] = r
        wi.cell(row=r, column=1, value=s["id"]).font = F_BOLD
        wi.cell(row=r, column=2, value=s["name"])
        for col, key in ((3, "weekly_demand"), (4, "on_hand"), (5, "unit_value"), (6, "penalty")):
            c = wi.cell(row=r, column=col, value=s[key])
            c.fill = FILL_INPUT
        # holding = H_RATE x unit value (engine: h = 0.004 * v). Kept as a formula on a named rate.
        rate = s["holding"] / s["unit_value"]
        h_rate = rate if h_rate is None else h_rate
        assert abs(rate - h_rate) < 1e-12
        wi.cell(row=r, column=7, value=f"=H_RATE*E{r}").fill = FILL_CALC
        wi.cell(row=r, column=8, value=s["air_kg_per_unit"] if s["air_able"] else 0).fill = FILL_INPUT
        wi.cell(row=r, column=9, value="yes" if s["air_able"] else "no")
        r += 1
    _ = sku_top
    r_hrate = r + 1
    wi.cell(row=r_hrate, column=1, value="H_RATE").font = F_BOLD
    wi.cell(row=r_hrate, column=2, value=round(h_rate, 6)).fill = FILL_INPUT
    wi.cell(row=r_hrate, column=3, value="share of unit value per week")
    wi.cell(row=r_hrate, column=4, value="ASSUMED")
    wi.cell(row=r_hrate, column=5, value="Holding cost rate (~20%/yr)")
    define(wb, "H_RATE", f"Inputs!$B${r_hrate}")
    r = r_hrate + 2

    # Container table
    wi.cell(row=r, column=1, value="Containers, 40ft (ASSUMED)").font = F_BOLD
    r += 1
    head_row(wi, r, ["Container"] + [f"{s} units" for s in sku_ids] +
             ["Eligibility state", "Carrier (fictional)", "Vessel (fictional)", "Note"])
    r += 1
    cont_row = {}
    for c in conts:
        cont_row[c["id"]] = r
        wi.cell(row=r, column=1, value=c["id"]).font = F_BOLD
        for j, s in enumerate(sku_ids):
            cell = wi.cell(row=r, column=2 + j, value=c["contents"].get(s, 0))
            cell.fill = FILL_INPUT
        wi.cell(row=r, column=2 + len(sku_ids), value=f'{c["eligibility_state"]} {c["state_label"]}')
        wi.cell(row=r, column=3 + len(sku_ids), value=c["carrier"])
        wi.cell(row=r, column=4 + len(sku_ids), value=c["vessel"])
        wi.cell(row=r, column=5 + len(sku_ids), value="Refusal not modelled in this deterministic calculator")
        r += 1
    widths(wi, {"A": 22, "B": 16, "C": 14, "D": 14, "E": 52, "F": 18, "G": 16, "H": 12, "I": 10})

    def qty(k, s):  # absolute ref to container k's units of SKU s
        return f"Inputs!${get_column_letter(2 + sku_ids.index(s))}${cont_row[k]}"

    def sku_ref(s, col):  # col letters: C demand, D on-hand, E value, F penalty, G holding, H kg
        return f"Inputs!${col}${sku_row[s]}"

    # ============================================================ Plan
    wp = wb.create_sheet("Plan")
    header(wp, "Plan - routing and air freight per plan",
           "Yellow = editable. 'Your plan' uses WAIT/KF dropdowns; 'Solver plan' uses 0/1 cells (1 = divert to KF) "
           "so Excel Solver can change them. Other columns: engine Case A policies (policies.json).")
    plans = [("YOUR", "Your plan", "editable (dropdowns)")]
    plans.append(("SOLVER", "Solver plan", "editable (0/1, for Solver)"))
    for p in a_pols:
        plans.append((p["id"], p["label"], "engine policy"))
    default = next(p for p in a_pols if p["id"] == "P4")  # editable plans start at the P4 plan
    pol_by_id = {p["id"]: p for p in a_pols}

    R_ID, R_LABEL, R_KIND = 5, 6, 7
    R_ROUTE0 = 9                                  # routes K1..K5
    R_AIR0 = R_ROUTE0 + len(cont_ids) + 1         # air units per air-able SKU
    R_FLAG0 = R_AIR0 + len(air_skus) + 2          # KF flags
    R_WK0 = R_FLAG0 + len(cont_ids) + 2           # arrival weeks
    wp.cell(row=R_ID, column=1, value="Plan id").font = F_BOLD
    wp.cell(row=R_LABEL, column=1, value="Label").font = F_BOLD
    wp.cell(row=R_KIND, column=1, value="Type").font = F_BOLD
    wp.cell(row=R_ROUTE0 - 1, column=1, value="Routing (WAIT = keep contracted routing; KF = Khor Fakkan + truck)").font = F_BOLD
    wp.cell(row=R_AIR0 - 1, column=1, value="Air freight units (lands week WK_AIR)").font = F_BOLD
    wp.cell(row=R_FLAG0 - 1, column=1, value="KF flag (1 = diverted)").font = F_BOLD
    wp.cell(row=R_WK0 - 1, column=1, value="Planning arrival week at KEZAD").font = F_BOLD
    for i, k in enumerate(cont_ids):
        wp.cell(row=R_ROUTE0 + i, column=1, value=k)
        wp.cell(row=R_FLAG0 + i, column=1, value=k)
        wp.cell(row=R_WK0 + i, column=1, value=k)
    for j, s in enumerate(air_skus):
        wp.cell(row=R_AIR0 + j, column=1, value=s)

    dv = DataValidation(type="list", formula1='"WAIT,KF"', allow_blank=False)
    dv01 = DataValidation(type="whole", operator="between", formula1="0", formula2="1")
    dvair = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0")
    wp.add_data_validation(dv)
    wp.add_data_validation(dv01)
    wp.add_data_validation(dvair)

    plan_col = {}
    for j, (pid, label, kind) in enumerate(plans):
        col = 2 + j
        L = get_column_letter(col)
        plan_col[pid] = L
        wp.cell(row=R_ID, column=col, value=pid).font = F_BOLD
        wp.cell(row=R_LABEL, column=col, value=label).alignment = Alignment(wrap_text=True)
        wp.cell(row=R_KIND, column=col, value=kind)
        src = default if pid in ("YOUR", "SOLVER") else pol_by_id[pid]
        for i, k in enumerate(cont_ids):
            rr, fr = R_ROUTE0 + i, R_FLAG0 + i
            if pid == "SOLVER":
                wp.cell(row=rr, column=col, value=f'=IF({L}{fr}=1,"KF","WAIT")').fill = FILL_CALC
                c = wp.cell(row=fr, column=col, value=1 if src["route"][k] == "KF" else 0)
                c.fill = FILL_INPUT
                dv01.add(c)
            else:
                c = wp.cell(row=rr, column=col, value=src["route"][k])
                if pid == "YOUR":
                    c.fill = FILL_INPUT
                    dv.add(c)
                wp.cell(row=fr, column=col, value=f'=IF({L}{rr}="KF",1,0)').fill = FILL_CALC
            wp.cell(row=R_WK0 + i, column=col, value=f'=IF({L}{rr}="KF",WK_KF,WK_WAIT)').fill = FILL_CALC
        for jj, s in enumerate(air_skus):
            c = wp.cell(row=R_AIR0 + jj, column=col, value=src["air"].get(s, 0))
            if pid in ("YOUR", "SOLVER"):
                c.fill = FILL_INPUT
                dvair.add(c)
        wp.column_dimensions[L].width = 16
    widths(wp, {"A": 44})
    wp.row_dimensions[R_LABEL].height = 42

    # ============================================================ Inventory
    wv = wb.create_sheet("Inventory")
    header(wv, "Inventory - end-of-week net inventory per plan (live formulas, SIMULATED)",
           "Negative net inventory = backlog (units short). Arrivals on planning dates; demand = average weekly "
           "demand. Mirrors engine det_trajectory.")
    weeks = list(range(1, case["horizon_weeks"] + 1))
    R_WEEKS = 5
    wv.cell(row=R_WEEKS, column=1, value="Week").font = F_BOLD
    for t in weeks:
        c = wv.cell(row=R_WEEKS, column=2 + t, value=t)
        c.font = F_HEAD
        c.fill = FILL_HEAD
    tcol = 3 + len(weeks)  # total column
    wv.cell(row=R_WEEKS, column=tcol, value="Total").font = F_HEAD
    wv.cell(row=R_WEEKS, column=tcol, value="Total").fill = FILL_HEAD
    TL = get_column_letter(tcol)
    WL = {t: get_column_letter(2 + t) for t in weeks}
    inv_refs = {}  # (pid, metric) -> list of total cells
    traj_cells = {}
    r = R_WEEKS + 2
    for pid, label, _ in plans:
        P = plan_col[pid]
        wv.cell(row=r, column=1, value=f"{pid} - {label}").font = F_TITLE
        r += 1
        for s in sku_ids:
            rows = {}
            for m in ("Arrivals", "Demand", "End net inventory", "Units short", "Holding cost AED",
                      "Shortage cost AED"):
                rows[m] = r
                wv.cell(row=r, column=1, value=s)
                wv.cell(row=r, column=2, value=m)
                r += 1
            for t in weeks:
                col = WL[t]
                terms = [f"IF(Plan!${P}${R_WK0 + i}={col}${R_WEEKS},{qty(k, s)},0)"
                         for i, k in enumerate(cont_ids) if any(c["id"] == k and c["contents"].get(s) for c in conts)]
                if s in air_skus:
                    terms.append(f"IF(WK_AIR={col}${R_WEEKS},Plan!${P}${R_AIR0 + air_skus.index(s)},0)")
                wv[f"{col}{rows['Arrivals']}"] = "=" + "+".join(terms) if terms else 0
                wv[f"{col}{rows['Demand']}"] = f"={sku_ref(s, 'C')}"
                prev = sku_ref(s, "D") if t == 1 else f"{WL[t - 1]}{rows['End net inventory']}"
                wv[f"{col}{rows['End net inventory']}"] = \
                    f"={prev}+{col}{rows['Arrivals']}-{col}{rows['Demand']}"
                inv = f"{col}{rows['End net inventory']}"
                wv[f"{col}{rows['Units short']}"] = f"=MAX(-{inv},0)"
                wv[f"{col}{rows['Holding cost AED']}"] = f"={sku_ref(s, 'G')}*MAX({inv},0)"
                wv[f"{col}{rows['Shortage cost AED']}"] = f"={sku_ref(s, 'F')}*MAX(-{inv},0)"
            for m, rr in rows.items():
                if m != "End net inventory":
                    wv[f"{TL}{rr}"] = f"=SUM({WL[1]}{rr}:{WL[weeks[-1]]}{rr})"
                    wv[f"{TL}{rr}"].fill = FILL_CALC
                for t in weeks:
                    wv[f"{WL[t]}{rr}"].number_format = NUM
                wv[f"{TL}{rr}"].number_format = NUM
            inv_refs.setdefault((pid, "hold"), []).append(f"Inventory!${TL}${rows['Holding cost AED']}")
            inv_refs.setdefault((pid, "pen"), []).append(f"Inventory!${TL}${rows['Shortage cost AED']}")
            inv_refs.setdefault((pid, "short"), []).append(f"Inventory!${TL}${rows['Units short']}")
            traj_cells[(pid, s)] = [f"{WL[t]}{rows['End net inventory']}" for t in weeks]
            for t in weeks:
                wv[f"{WL[t]}{rows['End net inventory']}"].font = F_BOLD
        r += 1
    widths(wv, {"A": 30, "B": 20})
    wv.freeze_panes = "C6"

    # ============================================================ Cost
    wc = wb.create_sheet("Cost")
    header(wc, "Cost - deterministic plan cost per plan (live formulas, SIMULATED)",
           "Excluded (common to all options): emergency freight surcharge and empty-return fee. Base economics: "
           "no acquisition charge for air units, no terminal backlog charge, no residual value.")
    R_H = 5
    head_row(wc, R_H, ["Metric"] + [pid for pid, _, _ in plans])
    metrics = ["Logistics AED", "Air freight AED", "Spend (logistics + air) AED", "Holding AED", "Shortage penalty AED",
               "Total plan cost AED", "Unit-weeks short", "Truck slots used", "Air kg"]
    cost_row = {m: R_H + 1 + i for i, m in enumerate(metrics)}
    for m, rr in cost_row.items():
        wc.cell(row=rr, column=1, value=m).font = F_BOLD
    cost_col = {}
    for j, (pid, _, _) in enumerate(plans):
        L = get_column_letter(2 + j)
        cost_col[pid] = L
        P = plan_col[pid]
        logi = "+".join(f'IF(Plan!${P}${R_ROUTE0 + i}="KF",KF_COST,WAIT_COST)' for i in range(len(cont_ids)))
        air = "+".join(f"Plan!${P}${R_AIR0 + jj}*AIR_RATE*{sku_ref(s, 'H')}" for jj, s in enumerate(air_skus))
        kg = "+".join(f"Plan!${P}${R_AIR0 + jj}*{sku_ref(s, 'H')}" for jj, s in enumerate(air_skus))
        slots = "+".join(f"Plan!${P}${R_FLAG0 + i}" for i in range(len(cont_ids)))
        wc[f"{L}{cost_row['Logistics AED']}"] = "=" + logi
        wc[f"{L}{cost_row['Air freight AED']}"] = "=" + air
        wc[f"{L}{cost_row['Spend (logistics + air) AED']}"] = \
            f"={L}{cost_row['Logistics AED']}+{L}{cost_row['Air freight AED']}"
        wc[f"{L}{cost_row['Holding AED']}"] = "=" + "+".join(inv_refs[(pid, "hold")])
        wc[f"{L}{cost_row['Shortage penalty AED']}"] = "=" + "+".join(inv_refs[(pid, "pen")])
        wc[f"{L}{cost_row['Total plan cost AED']}"] = (
            f"={L}{cost_row['Spend (logistics + air) AED']}+{L}{cost_row['Holding AED']}"
            f"+{L}{cost_row['Shortage penalty AED']}")
        wc[f"{L}{cost_row['Unit-weeks short']}"] = "=" + "+".join(inv_refs[(pid, "short")])
        wc[f"{L}{cost_row['Truck slots used']}"] = "=" + slots
        wc[f"{L}{cost_row['Air kg']}"] = "=" + kg
        for m, rr in cost_row.items():
            wc[f"{L}{rr}"].number_format = NUM
            wc[f"{L}{rr}"].fill = FILL_CALC
        wc[f"{L}{cost_row['Total plan cost AED']}"].font = F_BOLD
        wc.column_dimensions[L].width = 14
    widths(wc, {"A": 30})
    define(wb, "SOLVER_TOTAL", f"Cost!${cost_col['SOLVER']}${cost_row['Total plan cost AED']}")
    define(wb, "SOLVER_SLOTS", f"Cost!${cost_col['SOLVER']}${cost_row['Truck slots used']}")
    define(wb, "SOLVER_AIR_KG", f"Cost!${cost_col['SOLVER']}${cost_row['Air kg']}")

    # ============================================================ Checks
    wk = wb.create_sheet("Checks")
    header(wk, "Checks - workbook formulas vs the engine (live formulas)",
           "'Engine reference' values are read from site/data/model/results_base.json and cases.json at build time "
           "(SIMULATED / ASSUMED). The 'Workbook' column is computed by the formulas on the Cost sheet.")
    head_row(wk, 5, ["Check", "Plan", "Workbook", "Engine reference / limit", "Difference", "Result"])
    checks = []  # (row, kind, pid)
    r = 6

    def total_check(pid, label):
        nonlocal r
        exp = a_res[pid]["deterministic"]["total"]
        wk.cell(row=r, column=1, value=label)
        wk.cell(row=r, column=2, value=pid)
        wk.cell(row=r, column=3, value=f"=ROUND(Cost!${cost_col[pid]}${cost_row['Total plan cost AED']},0)")
        wk.cell(row=r, column=4, value=exp)
        wk.cell(row=r, column=5, value=f"=C{r}-D{r}")
        wk.cell(row=r, column=6, value=f'=IF(ABS(E{r})<0.5,"PASS","FAIL")')
        for cc in (3, 4, 5):
            wk.cell(row=r, column=cc).number_format = NUM
        checks.append((r, "total", pid))
        r += 1

    total_check("P0", "P0 deterministic plan total (fixed routing) = engine")
    total_check("P4", "P4 deterministic plan total (K1,K3,K4 to KF; drill air 100) = engine")
    r += 1
    wk.cell(row=r, column=1, value="Other engine policies (deterministic plan totals)").font = F_BOLD
    r += 1
    for pid, _, _ in plans:
        if pid in ("YOUR", "SOLVER", "P0", "P4"):
            continue
        total_check(pid, f"{pid} deterministic plan total = engine")
    r += 1
    wk.cell(row=r, column=1, value="Feasibility (every plan, incl. editable ones)").font = F_BOLD
    r += 1
    for pid, _, _ in plans:
        wk.cell(row=r, column=1, value="Truck slots used <= KF_CAP")
        wk.cell(row=r, column=2, value=pid)
        wk.cell(row=r, column=3, value=f"=Cost!${cost_col[pid]}${cost_row['Truck slots used']}")
        wk.cell(row=r, column=4, value="=KF_CAP")
        wk.cell(row=r, column=5, value=f"=C{r}-D{r}")
        wk.cell(row=r, column=6, value=f'=IF(C{r}<=D{r},"PASS","FAIL")')
        checks.append((r, "slots", pid))
        r += 1
        wk.cell(row=r, column=1, value="Air kg <= AIR_CAP_KG")
        wk.cell(row=r, column=2, value=pid)
        wk.cell(row=r, column=3, value=f"=Cost!${cost_col[pid]}${cost_row['Air kg']}")
        wk.cell(row=r, column=4, value="=AIR_CAP_KG")
        wk.cell(row=r, column=5, value=f"=C{r}-D{r}")
        wk.cell(row=r, column=6, value=f'=IF(C{r}<=D{r}+1E-9,"PASS","FAIL")')
        for cc in (3, 4, 5):
            wk.cell(row=r, column=cc).number_format = NUM
        checks.append((r, "air", pid))
        r += 1
    r += 1
    wk.cell(row=r, column=1, value="Inputs vs engine export").font = F_BOLD
    r += 1
    for nm, exp in (("WAIT_COST", wait_cost_engine), ("KF_COST", kf_cost_engine)):
        wk.cell(row=r, column=1, value=f"{nm} formula = cases.json option cost")
        wk.cell(row=r, column=3, value=f"={nm}")
        wk.cell(row=r, column=4, value=exp)
        wk.cell(row=r, column=5, value=f"=C{r}-D{r}")
        wk.cell(row=r, column=6, value=f'=IF(ABS(E{r})<0.5,"PASS","FAIL")')
        checks.append((r, "input", nm))
        r += 1
    r += 1
    first, last = 6, r - 2
    wk.cell(row=r, column=1, value="OVERALL").font = F_TITLE
    wk.cell(row=r, column=6, value=f'=IF(COUNTIF(F{first}:F{last},"FAIL")=0,"ALL PASS","CHECK FAILED")').font = F_TITLE
    overall_row = r
    widths(wk, {"A": 62, "B": 24, "C": 14, "D": 22, "E": 12, "F": 14})

    # ============================================================ Policies (static)
    wpo = wb.create_sheet("Policies")
    header(wpo, "Policies - Monte Carlo results (static values, SIMULATED)",
           f"Source: site/data/model/results_base.json. Scenario set: {json.dumps(res['data']['scenario_set'])}. "
           "Lower cost is better. Differences are simulated cost differences between policies, not savings.")
    cols = ["Case", "Policy", "Label", "Family", "Diverted", "Air units", "Mean AED", "SD", "CVaR95 AED", "Fill",
            "Fill A_drill", "Fill B_adhes", "Fill C_LED", "Deterministic plan total AED", "vs P2 mean diff",
            "vs P2 95% CI +/-", "vs P2+ mean diff", "vs P2+ 95% CI +/-"]
    head_row(wpo, 5, cols)
    r = 6
    for cid in ("A", "B"):
        for p in pols["data"]["cases"][cid]:
            m = res["data"]["cases"][cid]["policies"][p["id"]]
            air = ", ".join(f"{k} {int(u)}" for k, u in p["air"].items() if u) or "none"
            row = [cid, p["id"], p["label"], p["family"], ",".join(p["diverted"]) or "none", air, m["mean"], m["sd"],
                   m["cvar95"], m["fill"], m["fill_by_sku"].get("A_drill"), m["fill_by_sku"].get("B_adhes"),
                   m["fill_by_sku"].get("C_LED"), m["deterministic"]["total"], m["paired"]["P2"]["diff_mean"],
                   m["paired"]["P2"]["ci95_half"], m["paired"]["P2+"]["diff_mean"], m["paired"]["P2+"]["ci95_half"]]
            for j, x in enumerate(row):
                c = wpo.cell(row=r, column=1 + j, value=x)
                if isinstance(x, float) and x <= 1.0:
                    c.number_format = "0.0%"
                elif isinstance(x, (int, float)):
                    c.number_format = NUM
            r += 1
    widths(wpo, {"A": 6, "B": 22, "C": 44, "D": 10, "E": 12, "F": 22})

    # ============================================================ Frontier (static + chart)
    wf = wb.create_sheet("Frontier")
    header(wf, "Refusal frontier - mean simulated cost vs carrier refusal probability q (static, SIMULATED)",
           "Source: site/data/model/frontier.json. P5r(q) is re-optimised knowing q; P2/P2+ are fixed rules that do "
           "not know q (this flatters the optimiser at high q). Label: optimiser_material = CI excludes 0 and "
           "advantage >= 2%.")
    fcols = ["Case", "Refusal model", "q", "P2 mean", "P2+ mean", "P5 (fixed) mean", "P5r(q) mean", "P6r(q) mean",
             "Best heuristic", "P5r - best H", "95% CI +/-", "Rel. advantage", "Label", "P5r diverts", "P5r air"]
    r = 5
    chart_blocks = []
    for cid in ("A", "B"):
        for model in ("independent", "correlated"):
            fm = front["data"]["cases"][cid]["models"][model]
            wf.cell(row=r, column=1, value=f"Case {cid}, {model} refusal - q* (grid) = {fm['q_star_grid']}, "
                                          f"q* (interpolated) = {fm['q_star_interp']}").font = F_BOLD
            r += 1
            head_row(wf, r, fcols)
            r += 1
            top = r
            for pt in fm["points"]:
                ev = pt["eval"]
                pr = pt["paired_P5r_vs_best"]
                air = ", ".join(f"{k} {int(u)}" for k, u in pt["P5r"]["air"].items() if u) or "none"
                row = [cid, model, pt["q"], ev["P2"]["mean"], ev["P2+"]["mean"], ev["P5"]["mean"], ev["P5r"]["mean"],
                       ev["P6r"]["mean"], pt["best_heuristic"], pr["diff_mean"], pr["ci95_half"], pt["rel_advantage"],
                       pt["label"], pt["P5r"]["diverted"] or "none", air]
                for j, x in enumerate(row):
                    c = wf.cell(row=r, column=1 + j, value=x)
                    if j == 11:
                        c.number_format = "0.00%"
                    elif j == 2:
                        c.number_format = "0.0"
                    elif isinstance(x, (int, float)):
                        c.number_format = NUM
                r += 1
            chart_blocks.append((cid, model, top, r - 1))
            r += 1
    widths(wf, {"A": 6, "B": 14, "M": 24, "N": 12, "O": 20})
    anchor_row = 5
    for cid, model, top, bot in chart_blocks:
        if model != "independent":
            continue
        ch = LineChart()
        ch.title = f"Case {cid}, independent refusal: mean cost (SIMULATED, AED)"
        ch.y_axis.title = "Mean simulated cost, AED"
        ch.x_axis.title = "Refusal probability q"
        ch.height, ch.width = 8, 16
        data = Reference(wf, min_col=4, max_col=5, min_row=top - 1, max_row=bot)
        ch.add_data(data, titles_from_data=True)
        ch.add_data(Reference(wf, min_col=7, max_col=7, min_row=top - 1, max_row=bot), titles_from_data=True)
        ch.set_categories(Reference(wf, min_col=3, min_row=top, max_row=bot))
        wf.add_chart(ch, f"Q{anchor_row}")
        anchor_row += 18

    # ============================================================ Solver
    wsv = wb.create_sheet("Solver")
    header(wsv, "Solver - let Excel choose the plan (deterministic, planning dates)")
    steps = [
        "Excel: File > Options > Add-ins > Manage Excel Add-ins > tick 'Solver Add-in'. Then Data > Solver.",
        "",
        "Set Objective:        SOLVER_TOTAL   (Cost sheet, 'Solver plan' total)   -> To: Min",
        f"By Changing Cells:    Plan!{plan_col['SOLVER']}{R_FLAG0}:{plan_col['SOLVER']}{R_FLAG0 + len(cont_ids) - 1}"
        f"  (KF flags)  and  Plan!{plan_col['SOLVER']}{R_AIR0}:{plan_col['SOLVER']}{R_AIR0 + len(air_skus) - 1}"
        "  (air units)",
        "Subject to:",
        f"   Plan!{plan_col['SOLVER']}{R_FLAG0}:{plan_col['SOLVER']}{R_FLAG0 + len(cont_ids) - 1} = binary",
        f"   Plan!{plan_col['SOLVER']}{R_AIR0}:{plan_col['SOLVER']}{R_AIR0 + len(air_skus) - 1} = integer, >= 0",
        "   SOLVER_SLOTS <= KF_CAP",
        "   SOLVER_AIR_KG <= AIR_CAP_KG",
        "Solving method:       Evolutionary (the MAX() terms make the model non-smooth; Simplex LP does not apply",
        "                      to this formula layout). Increase 'Max time without improvement' to ~60 s.",
        "",
        "What to expect: the engine's deterministic MIP (P4) is the exact optimum of this same problem. Its total is",
        f"on the Checks sheet (P4 reference). The Solver plan starts at the P4 plan; reset it to all 0 and air 0, run",
        "Solver, and compare. Evolutionary search is heuristic and may stop above the optimum. This was not run in",
        "Excel when the workbook was built (built on macOS with openpyxl and checked with the Python 'formulas' engine).",
        "",
        "Caution: this optimises ONE scenario (planning dates, average demand, every diversion accepted). The engine's",
        "simulated comparisons (Policies, Frontier sheets) show that plans tuned to the planning scenario do worse",
        "once delays vary and carriers can refuse change-of-destination requests. Treat the Solver result as a",
        "teaching aid, not a recommendation.",
    ]
    for i, t in enumerate(steps, start=4):
        wsv.cell(row=i, column=1, value=t)
    widths(wsv, {"A": 120})

    for sheet in wb.worksheets:
        sheet.sheet_view.showGridLines = sheet.title not in ("README", "Solver")
    wb.active = 0
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return dict(path=path, checks=checks, overall_row=overall_row, cost_col=cost_col, cost_row=cost_row,
                expected={pid: a_res[pid]["deterministic"]["total"] for pid in pol_by_id},
                traj_cells=traj_cells, a_res=a_res, sku_ids=sku_ids)


# ---------------------------------------------------------------- verification
def evaluate_checks(path: Path = OUT) -> dict:
    """Recalculate the saved workbook with the `formulas` package; return {cell: value} for Checks and Cost."""
    import warnings  # noqa: PLC0415

    with warnings.catch_warnings():  # the formulas package emits SyntaxWarnings on import under Python 3.12
        warnings.simplefilter("ignore", SyntaxWarning)
        import formulas  # noqa: PLC0415  (heavy import, only needed here)

    xl = formulas.ExcelModel().loads(str(path)).finish()
    sol = xl.calculate()
    fname = path.name.upper()
    out = {}
    for key, val in sol.items():
        k = str(key).upper()
        if f"[{fname}]" not in k:
            continue
        sheet_cell = k.split("]", 1)[1]
        try:
            v = val.value[0, 0]
        except Exception:  # noqa: BLE001
            continue
        out[sheet_cell.replace("'", "")] = v.item() if hasattr(v, "item") else v
    return out


def verify(info: dict) -> dict:
    vals = evaluate_checks(info["path"])
    summary = {}
    failures = []
    for row, kind, pid in info["checks"]:
        res = vals.get(f"CHECKS!F{row}")
        got = vals.get(f"CHECKS!C{row}")
        summary[f"{kind}:{pid}"] = (got, res)
        if res != "PASS":
            failures.append((kind, pid, got, res))
    overall = vals.get(f"CHECKS!F{info['overall_row']}")
    # deterministic trajectories must equal the engine's trajectory export, cell by cell
    for (pid, s), cells in info["traj_cells"].items():
        if pid in ("YOUR", "SOLVER"):
            continue
        want = info["a_res"][pid]["deterministic"]["trajectory"][s]
        got = [vals.get(f"INVENTORY!{c}") for c in cells]
        if any(g is None or abs(float(g) - w) > 1e-6 for g, w in zip(got, want)):
            failures.append(("trajectory", f"{pid}/{s}", got, want))
    if failures or overall != "ALL PASS":
        raise SystemExit(f"Workbook checks FAILED: overall={overall!r} failures={failures}")
    return dict(overall=overall, P0=summary["total:P0"][0], P4=summary["total:P4"][0], summary=summary)


def main():
    info = build()
    res = verify(info)
    print(f"wrote {info['path'].relative_to(REPO)}")
    print(f"Checks (evaluated with the 'formulas' package): P0 plan total = {res['P0']:,.0f}; "
          f"P4 plan total = {res['P4']:,.0f}; overall = {res['overall']}")
    print(f"{len(res['summary'])} checks PASS; trajectories match engine export for all Case A policies.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
