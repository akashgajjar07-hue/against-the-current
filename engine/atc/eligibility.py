"""Shipment-eligibility gate (review-response Section 4). Applied BEFORE optimisation and to every policy.

The gate fixes the option for containers that have a single allowed action (E3 -> forced inland haul via a
Khor Fakkan truck slot; E4/E5 -> WAIT on contracted routing) and removes those slots from the decision budget.
Carrier refusal applies to E1/E2 change-of-destination requests only.
"""
from __future__ import annotations

from .config import ELIGIBILITY_STATES, Case


class EligibilityError(ValueError):
    pass


def allowed_options(case: Case, c: str) -> list:
    state = case.containers[c]["state"]
    allowed_by_state = ELIGIBILITY_STATES[state]["options"]
    opts = [o for o in case.containers[c]["lanes"] if o in allowed_by_state]
    if not opts:
        raise EligibilityError(f"{c} in state {state} has no modelled option")
    return opts


def gate_table(case: Case) -> dict:
    out = {}
    for c, v in case.containers.items():
        st = ELIGIBILITY_STATES[v["state"]]
        out[c] = dict(state=v["state"], state_label=st["label"], options=allowed_options(case, c),
                      decidable=len(allowed_options(case, c)) > 1, refusal_applies=st["refusal"],
                      consumes_truck_slot_if=["KF"], note=st["note"])
    return out


def apply_gate(case: Case, route: dict) -> dict:
    """Return a full route for every container: forced options filled in; raise if a choice is not allowed."""
    full = {}
    for c in case.containers:
        opts = allowed_options(case, c)
        if len(opts) == 1:
            if c in route and route[c] != opts[0]:
                raise EligibilityError(f"{c} ({case.containers[c]['state']}) must be {opts[0]}, got {route[c]}")
            full[c] = opts[0]
        else:
            o = route.get(c, "WAIT")
            if o not in opts:
                raise EligibilityError(f"{c} ({case.containers[c]['state']}) option {o} not in {opts}")
            full[c] = o
    n_kf = sum(1 for o in full.values() if o == "KF")
    if n_kf > case.kf_cap:
        raise EligibilityError(f"{n_kf} containers use Khor Fakkan truck slots > cap {case.kf_cap}")
    return full


def check_policy(case: Case, policy: dict) -> dict:
    route = apply_gate(case, policy["route"])
    kg = sum(u * case.skus[s]["kg"] for s, u in policy["air"].items() if u)
    if kg > case.air_cap_kg + 1e-6:
        raise EligibilityError(f"air {kg} kg > allotment {case.air_cap_kg}")
    for s, u in policy["air"].items():
        if u and not case.skus[s]["kg"]:
            raise EligibilityError(f"{s} is not air-able")
    return dict(route=route, air=dict(policy["air"]))
