"""Case definitions for Against the Current.

EVERY input in this module is ASSUMED. The importer "Meridian Gulf Trading LLC" (KEZAD, Abu Dhabi)
is FICTIONAL; all containers, SKUs, costs, capacities and distributions are modelling assumptions.

Case A reproduces ``research/original/case.py`` exactly (3 SKUs, containers K1-K5, same costs,
caps and distributions). Case B (flagship) = Case A + shipment-eligibility states E0-E5,
carriers/vessels (refusal groups) + K6 (E4: already inside the Gulf, not decidable) + K7
(E3: carrier-imposed discharge at Khor Fakkan, must use one confirmed truck slot).
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path

# Repo root resolved from this file: engine/atc/config.py -> parents[2]
REPO_ROOT = Path(__file__).resolve().parents[2]
PROTOCOL_PATH = REPO_ROOT / "protocol" / "experiment_protocol_v2.yaml"
SITE_MODEL_DIR = REPO_ROOT / "site" / "data" / "model"
RESULTS_DIR = REPO_ROOT / "engine" / "results"

AED_PER_USD = 3.6725  # UAE dirham peg (REAL, fixed peg)
T = 8  # weekly buckets
WEEKS = tuple(range(1, T + 1))

# ---------------- SKUs (ASSUMED, identical to case.py) ----------------
H_RATE = 0.004  # holding cost per unit-week as share of unit value (~20%/yr)
_SKUS = {
    # demand/wk, on-hand, unit value AED, shortage penalty AED/unit-wk, air kg/unit (None = not air-able)
    "A_drill": dict(name="Cordless drill kit", d=200, oh=300, v=250, p=60, kg=3.0),
    "B_adhes": dict(name="Tile adhesive (bag)", d=1000, oh=2500, v=20, p=4, kg=None),
    "C_LED": dict(name="LED panel", d=400, oh=600, v=60, p=15, kg=2.0),
}
for _s in _SKUS.values():
    _s["h"] = H_RATE * _s["v"]

# ---------------- Options / costs (ASSUMED, identical to case.py) ----------------
# WAIT: keep contracted routing to Khalifa/KEZAD; 21 chargeable storage days x 2 TEU x USD 25 + drayage AED 600
WAIT_COST = round(21 * 2 * 25 * AED_PER_USD) + 600
# KF: change of destination to Khor Fakkan + bonded truck: COD fee 1800 + truck 2800 + handling/customs/docs 1200
KF_COST = 1800 + 2800 + 1200
KF_CAP = 3  # confirmed truck slots for THIS importer in the window
AIR_RATE = 18.0  # AED per chargeable kg
AIR_CAP_KG = 1200  # kg allotment
COMMON_PER_CONT_USD = 3000 + 1200  # excluded from comparison (common to all options)

WAIT_DIST = {4: .15, 5: .20, 6: .30, 7: .20, 8: .10, 9: .05}  # 9 = beyond horizon
KF_DIST = {3: .60, 4: .30, 5: .10}
AIR_DIST = {2: .85, 3: .15}
DEMAND_CV = 0.25

# Case B additions (ASSUMED)
# K6 (E4): inside the Gulf, en route to contracted port (Khalifa). "Deterministic-ish" arrival around week 3
#          (residual port-security/congestion risk). Normal drayage only (AED 600); no storage-in-transit.
INGULF_DIST = {3: .80, 4: .15, 5: .05}
K6_COST = 600
# K7 (E3): carrier-imposed discharge at Khor Fakkan. No COD fee (carrier imposed), but bonded truck 2800 +
#          handling/customs/docs 1200; arrival follows the Khor Fakkan truck lane (KF_DIST).
K7_COST = 2800 + 1200

# Eligibility states (review-response Section 4). Options available to the optimiser per state.
ELIGIBILITY_STATES = {
    "E0": dict(label="PO not shipped", options=[], refusal=False,
               note="Mode change / split / defer: not modelled in this case (no E0 containers)."),
    "E1": dict(label="Loaded; vessel not yet in the Gulf of Oman", options=["WAIT", "KF"], refusal=True,
               note="COD request to an east-coast port; carrier may refuse."),
    "E2": dict(label="Vessel waiting outside the strait", options=["WAIT", "KF"], refusal=True,
               note="COD request to Khor Fakkan/Fujairah; carrier may refuse."),
    "E3": dict(label="Carrier-imposed discharge at an east-coast port", options=["KF"], refusal=False,
               note="Must be hauled inland; consumes one confirmed truck slot; keep-routing not available."),
    "E4": dict(label="Inside the Gulf, en route to contracted port", options=["WAIT"], refusal=False,
               note="No decision; COD to the east coast normally not practical once inside."),
    "E5": dict(label="Discharged, awaiting clearance/haul", options=["WAIT"], refusal=False,
               note="Prioritise release; not modelled as a decision here."),
}

OPTION_LABELS = {"WAIT": "Keep contracted routing (Khalifa)", "KF": "Khor Fakkan + bonded truck"}


@dataclass
class Case:
    id: str
    label: str
    skus: dict
    containers: dict  # id -> dict(contents, state, carrier, vessel, group, lanes{opt:lane}, cost{opt:AED})
    lanes: dict  # lane -> {week: prob}
    plan_weeks: dict  # lane -> planning week
    kf_cap: int = KF_CAP
    air_rate: float = AIR_RATE
    air_cap_kg: float = AIR_CAP_KG
    demand_cv: float = DEMAND_CV
    notes: list = field(default_factory=list)

    # ---- helpers ----
    @property
    def sku_ids(self):
        return list(self.skus)

    @property
    def air_skus(self):
        return [s for s, v in self.skus.items() if v["kg"]]

    def allowed(self, c):
        return list(self.containers[c]["lanes"])

    def decidable(self, c):
        return len(self.allowed(c)) > 1

    def refusable(self, c):
        return ELIGIBILITY_STATES[self.containers[c]["state"]]["refusal"]

    def forced(self):
        """Containers whose single allowed option is imposed by the eligibility gate."""
        return {c: self.allowed(c)[0] for c in self.containers if not self.decidable(c)}

    def forced_kf_slots(self):
        return sum(1 for c, o in self.forced().items() if o == "KF")

    def kf_slots_for_decisions(self):
        return self.kf_cap - self.forced_kf_slots()

    def groups(self):
        g = {}
        for c, v in self.containers.items():
            g.setdefault(v["group"], []).append(c)
        return g

    def scaled_penalties(self, mult):
        """Copy with shortage penalties scaled (mult: float or {sku: float})."""
        c2 = copy.deepcopy(self)
        for s in c2.skus:
            m = mult[s] if isinstance(mult, dict) else mult
            c2.skus[s]["p"] = self.skus[s]["p"] * m
        return c2

    def with_dists(self, lanes=None, demand_cv=None):
        c2 = copy.deepcopy(self)
        if lanes:
            for k, v in lanes.items():
                c2.lanes[k] = dict(v)
        if demand_cv is not None:
            c2.demand_cv = demand_cv
        return c2


def _base_containers():
    # Carriers/vessels are FICTIONAL codes (ASSUMED). Refusal groups = vessel (one COD decision per vessel call).
    # Grouping rationale (ASSUMED, fixed before any Case B / correlated-refusal run): drill-bearing boxes K1, K5
    # from the same supplier region share a vessel; the two adhesive boxes K2, K3 share a vessel; LED box K4 alone.
    return {
        "K1": dict(contents={"A_drill": 800}, state="E2", carrier="CARRIER-N", vessel="VSL-N1", group="VSL-N1",
                   lanes={"WAIT": "WAIT", "KF": "KF"}, cost={"WAIT": WAIT_COST, "KF": KF_COST}),
        "K2": dict(contents={"B_adhes": 2000}, state="E1", carrier="CARRIER-S", vessel="VSL-S1", group="VSL-S1",
                   lanes={"WAIT": "WAIT", "KF": "KF"}, cost={"WAIT": WAIT_COST, "KF": KF_COST}),
        "K3": dict(contents={"B_adhes": 2000}, state="E1", carrier="CARRIER-S", vessel="VSL-S1", group="VSL-S1",
                   lanes={"WAIT": "WAIT", "KF": "KF"}, cost={"WAIT": WAIT_COST, "KF": KF_COST}),
        "K4": dict(contents={"C_LED": 1600}, state="E2", carrier="CARRIER-S", vessel="VSL-S2", group="VSL-S2",
                   lanes={"WAIT": "WAIT", "KF": "KF"}, cost={"WAIT": WAIT_COST, "KF": KF_COST}),
        "K5": dict(contents={"A_drill": 400, "C_LED": 800}, state="E2", carrier="CARRIER-N", vessel="VSL-N1",
                   group="VSL-N1", lanes={"WAIT": "WAIT", "KF": "KF"}, cost={"WAIT": WAIT_COST, "KF": KF_COST}),
    }


def case_a() -> Case:
    return Case(
        id="A", label="Case A - reproduction (3 SKUs, K1-K5, exactly as research/original/case.py)",
        skus=copy.deepcopy(_SKUS), containers=_base_containers(),
        lanes={"WAIT": dict(WAIT_DIST), "KF": dict(KF_DIST), "AIR": dict(AIR_DIST)},
        plan_weeks={"WAIT": 6, "KF": 3, "AIR": 2},
        notes=["All inputs ASSUMED; fictional importer Meridian Gulf Trading LLC (KEZAD).",
               "Eligibility states / carriers / vessels on K1-K5 are only used by refusal models; with q=0 Case A "
               "is numerically identical to research/original/case.py."],
    )


def case_b() -> Case:
    cont = _base_containers()
    # K6 contents ASSUMED: a mixed consolidation box (adhesive + LED) already past Hormuz.
    cont["K6"] = dict(contents={"B_adhes": 1000, "C_LED": 400}, state="E4", carrier="CARRIER-S", vessel="VSL-S3",
                      group="VSL-S3", lanes={"WAIT": "INGULF"}, cost={"WAIT": K6_COST})
    # K7 contents ASSUMED: a mixed drill + LED box discharged by the carrier at Khor Fakkan.
    cont["K7"] = dict(contents={"A_drill": 200, "C_LED": 400}, state="E3", carrier="CARRIER-N", vessel="VSL-N2",
                      group="VSL-N2", lanes={"KF": "KF"}, cost={"KF": K7_COST})
    return Case(
        id="B", label="Case B - flagship (Case A + eligibility gate E0-E5, K6 inside Gulf, K7 carrier-imposed KF)",
        skus=copy.deepcopy(_SKUS), containers=cont,
        lanes={"WAIT": dict(WAIT_DIST), "KF": dict(KF_DIST), "AIR": dict(AIR_DIST), "INGULF": dict(INGULF_DIST)},
        plan_weeks={"WAIT": 6, "KF": 3, "AIR": 2, "INGULF": 3},
        notes=["All inputs ASSUMED; fictional importer Meridian Gulf Trading LLC (KEZAD).",
               "K6 (E4) contents {B_adhes:1000, C_LED:400}, arrival {3:.80,4:.15,5:.05}, cost AED 600 drayage: ASSUMED.",
               "K7 (E3) contents {A_drill:200, C_LED:400}, arrival = Khor Fakkan truck lane, cost AED 4,000 "
               "(truck 2,800 + handling 1,200, no COD fee): ASSUMED. K7 consumes 1 of 3 truck slots -> 2 left.",
               "Refusal groups = vessel: {K1,K5} VSL-N1, {K2,K3} VSL-S1, {K4} VSL-S2 (ASSUMED). Refusal applies to "
               "E1/E2 only."],
    )


CASES = {"A": case_a, "B": case_b}


def get_case(cid: str) -> Case:
    return CASES[cid]()
