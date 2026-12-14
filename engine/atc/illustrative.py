"""Deterministic teaching export for the "Two slots, five boxes" exercise (Case B).

DERIVED, not a stochastic result. Every number is computed by the existing evaluator (``atc.evaluate.evaluate``) on the
existing deterministic planning scenario (``atc.scenarios.plan_scenario``): weekly mean demand, planned arrival weeks
(WAIT 6, KF 3, INGULF 3), no emergency air freight, every requested diversion accepted. K6 (inside the Gulf) and K7
(forced Khor Fakkan discharge) are fixed and keep their movements; K7 uses one of the three truck slots, so two remain.
No solver, no sampling, no frozen export is read for a number (``policies.json`` is read only to NAME the plans of the
modelled rules and optimisers). Output: ``site/data/teaching/illustrative_k5.json``.

Run:  uv run python -m atc.illustrative
"""
from __future__ import annotations

import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .config import ELIGIBILITY_STATES, PROTOCOL_PATH, REPO_ROOT, SITE_MODEL_DIR, get_case
from .evaluate import evaluate
from .scenarios import plan_scenario

GENERATOR = "engine/atc/illustrative.py"
OUT_PATH = REPO_ROOT / "site" / "data" / "teaching" / "illustrative_k5.json"
FOCUS = "K5"
NAMED_POLICIES = ("P2", "P2+", "P3", "P5", "P5r(0.3,independent)")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _eval(case, sc, diverted, refused_groups=()):
    """Evaluate one discretionary choice. ``refused_groups``: vessel groups whose request is refused (deterministic)."""
    dec = [c for c in case.containers if case.decidable(c)]
    route = {c: ("KF" if c in diverted else "WAIT") for c in dec}
    s2 = dict(sc)
    s2["acc"] = {c: np.array([case.containers[c]["group"] not in refused_groups]) for c in case.containers}
    res = evaluate(case, dict(route=route, air={}), s2, keep_traj=True)
    res["_arrivals"] = _arrivals(case, s2, route)
    return res


def _arrivals(case, sc, route):
    """Where each of the seven boxes is unloaded and in which week it reaches the warehouse, for this choice.

    Mirrors ``evaluate``: a box asked to go to Khor Fakkan goes there only if its request is accepted; a refused
    request (or no request) keeps the contracted route. Fixed boxes keep their forced movement."""
    forced = case.forced()
    out = []
    for c in case.containers:
        if c in forced:
            opt, why = forced[c], "fixed"
        elif route.get(c) == "KF":
            ok = bool(sc["acc"][c][0])
            opt, why = ("KF", "requested_accepted") if ok else ("WAIT", "requested_refused")
        else:
            opt, why = "WAIT", "not_requested"
        lane = case.containers[c]["lanes"][opt] if "lanes" in case.containers[c] else opt
        wk = int(sc["wk"][c][opt][0])
        out.append(dict(id=c, option=opt, lane=lane, status=why, arrival_week=wk))
    return out


def _receipts_from_arrivals(case, arrivals):
    """Units received per product in weeks 1-8 (derived from the arrival weeks above and the manifest contents).
    Used as an in-build cross-check of ``_receipts`` (which is recovered from the evaluator's trajectory)."""
    rec = {s: [0] * 8 for s in case.skus}
    for a in arrivals:
        if 1 <= a["arrival_week"] <= 8:
            for s, q in case.containers[a["id"]]["contents"].items():
                rec[s][a["arrival_week"] - 1] += int(q)
    return rec


def _receipts(case, traj):
    """Units received per week per SKU, recovered from the evaluator's own weekly net stock:
    net_t = net_(t-1) + receipts_t - demand (arrivals land first, then demand is served)."""
    out = {}
    for s, v in case.skus.items():
        prev, rec = float(v["oh"]), []
        for x in traj[s][0]:
            rec.append(round(float(x) - prev + v["d"]))
            prev = float(x)
        out[s] = rec
    return out


def _outcome(case, res):
    rec = _receipts(case, res["traj"])
    assert rec == _receipts_from_arrivals(case, res["_arrivals"]), "arrival weeks disagree with evaluator trajectory"
    return dict(
        arrivals=res["_arrivals"],
        modelled_cost=round(float(res["total"][0])),
        components=dict(transport=round(float(res["logistics"][0])), holding=round(float(res["hold"][0])),
                        shortage_penalty=round(float(res["pen"][0]))),
        backlog_unit_weeks={s: round(float(res["short_by_sku"][s][0])) for s in case.skus},
        end_of_week_net_stock={s: [round(float(x)) for x in res["traj"][s][0]] for s in case.skus},
        receipts_by_week=rec,
    )


def build(generated_at: str | None = None) -> dict:
    case = get_case("B")
    sc = plan_scenario(case)
    decidable = [c for c in case.containers if case.decidable(c)]
    forced = case.forced()
    assert decidable == ["K1", "K2", "K3", "K4", "K5"] and forced == {"K6": "WAIT", "K7": "KF"}
    slots = case.kf_slots_for_decisions()
    assert slots == 2

    base = _eval(case, sc, ())
    base_cost = float(base["total"][0])

    def entry(div):
        res = _eval(case, sc, div)
        groups = [case.containers[c]["group"] for c in div]
        e = dict(ids=list(div), **_outcome(case, res))
        e["modelled_cost_avoided"] = round(base_cost - float(res["total"][0]))
        e["shared_refusal_group"] = len(div) == 2 and groups[0] == groups[1]
        if div:
            # Deterministic what-if: one vessel group's request is refused, the other group's is accepted.
            e["if_requests_refused"] = []
            for g in dict.fromkeys(groups):
                r = _eval(case, sc, div, refused_groups=(g,))
                e["if_requests_refused"].append(dict(
                    refused_group=g, requests_cancelled=[c for c in div if case.containers[c]["group"] == g],
                    modelled_cost_avoided=round(base_cost - float(r["total"][0])), **_outcome(case, r)))
            if len(set(groups)) > 1:
                # Both ships' requests refused: every requested box keeps its contracted route (numbers = baseline).
                r = _eval(case, sc, div, refused_groups=tuple(dict.fromkeys(groups)))
                e["if_all_requests_refused"] = dict(
                    refused_group="+".join(dict.fromkeys(groups)), requests_cancelled=list(div),
                    modelled_cost_avoided=round(base_cost - float(r["total"][0])), **_outcome(case, r))
        return e

    singles = [entry((c,)) for c in decidable]
    pairs = [entry(p) for p in itertools.combinations(decidable, 2)]
    pairs.sort(key=lambda e: (-e["modelled_cost_avoided"], e["ids"]))

    # Named modelled plans (rules / optimisers): the discretionary pair they choose, and the same pair under the
    # teaching assumptions. The full policies also choose air freight, which this exercise excludes.
    pol = json.loads((SITE_MODEL_DIR / "policies.json").read_text())["data"]["cases"]["B"]
    by_id = {p["id"]: p for p in pol}
    named = []
    for pid in NAMED_POLICIES:
        p = by_id[pid]
        pair = tuple(sorted(p["diverted"]))
        assert len(pair) == 2, (pid, pair)
        named.append(dict(policy_id=pid, label=p["label"], family=p["family"], pair=list(pair),
                          modelled_cost_avoided_in_exercise=round(base_cost - float(_eval(case, sc, pair)["total"][0])),
                          also_air_freights_in_full_policy=p["air"]))

    containers = []
    for cid, c in case.containers.items():
        containers.append(dict(
            id=cid, contents=c["contents"], vessel=c["vessel"], carrier=c["carrier"], refusal_group=c["group"],
            eligibility_state=c["state"], state_label=ELIGIBILITY_STATES[c["state"]]["label"],
            status=("selectable" if case.decidable(cid) else "fixed"),
            fixed_option=(None if case.decidable(cid) else forced[cid]),
            uses_truck_slot_if_diverted=case.decidable(cid), consumes_truck_slot_now=(forced.get(cid) == "KF")))

    best = pairs[0]["modelled_cost_avoided"]
    cover_pair = next(n for n in named if n["policy_id"] == "P2")
    best_ids = [p["ids"] for p in pairs if p["modelled_cost_avoided"] == best]
    meta = dict(
        id="illustrative_k5", provenance="DERIVED", generated_at=generated_at or
        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        generator=GENERATOR, source="engine/atc/evaluate.py on engine/atc/scenarios.plan_scenario (Case B)",
        notes=["Fictional importer Meridian Gulf Trading LLC (KEZAD). All inputs ASSUMED; this is a deterministic "
               "illustration computed by the existing evaluator, NOT a published stochastic result and NOT cash savings.",
               "Modelled cost = transport + holding + assumed shortage penalty over 8 weeks. 'Avoided' is the drop in "
               "that modelled cost versus no discretionary diversion; it is not money saved."],
        protocol_sha256=_sha(PROTOCOL_PATH), case_config_sha256=_sha(Path(__file__).with_name("config.py")),
        source_cases_json_sha256=_sha(SITE_MODEL_DIR / "cases.json"))
    data = dict(
        case="B",
        assumptions=dict(
            demand="weekly mean demand (drill 200, adhesive 1000, LED 400 per week), no variability",
            arrivals=dict(planned_weeks=case.plan_weeks, note="WAIT 6, KF 3, INGULF 3; AIR 2 unused (no air freight)"),
            diversions="every requested diversion is accepted (unless a what-if block says otherwise)",
            air_freight="none",
            fixed_movements=dict(K6="stays on contracted routing, arrives planned week 3 (inside the Gulf)",
                                 K7="forced Khor Fakkan discharge, arrives planned week 3, uses 1 of 3 truck slots"),
            truck_slots=dict(total=case.kf_cap, used_by_fixed=case.forced_kf_slots(), discretionary=slots),
            week_order="arrivals land at the start of the week, then demand is served; holding cost on positive end-of-week "
                       "stock, shortage penalty on negative end-of-week stock (backorders)",
            backlog_unit_weeks="sum over weeks 1-8 of units short at week end (a unit short for 3 weeks counts 3); "
                               "not a count of orders or customers",
            costs=dict(transport_wait_per_box=case.containers["K1"]["cost"]["WAIT"],
                       transport_kf_per_box=case.containers["K1"]["cost"]["KF"],
                       k6_drayage=case.containers["K6"]["cost"]["WAIT"], k7_discharge_and_truck=case.containers["K7"]["cost"]["KF"]),
            skus={s: dict(name=v["name"], weekly_demand=v["d"], on_hand=v["oh"], holding_per_unit_week=round(v["h"], 4),
                          shortage_penalty_per_unit_week=v["p"]) for s, v in case.skus.items()}),
        containers=containers,
        baseline_no_discretionary_diversion=_outcome(case, base),
        singles=singles, pairs=pairs,
        named_plans=named,
        best_pairs=dict(ids=best_ids, modelled_cost_avoided=best,
                        extra_vs_days_of_cover_pair=best - cover_pair["modelled_cost_avoided_in_exercise"]),
        method="python -m atc.illustrative; evaluate(Case B, policy, plan_scenario) for 1 + 5 + 10 discretionary choices "
               "and for the one-group-refused what-ifs; no solver, no random draws. 'arrivals' and 'receipts_by_week' "
               "restate the scenario's planned arrival week for each box (added 2026-12-12 for the warehouse view; "
               "no evaluated number changed).")
    return dict(meta=meta, data=data)


def write(path: Path = OUT_PATH, generated_at: str | None = None) -> Path:
    doc = build(generated_at)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
    assert path.stat().st_size < 200_000
    return path


if __name__ == "__main__":
    print(f"wrote {write()}")
