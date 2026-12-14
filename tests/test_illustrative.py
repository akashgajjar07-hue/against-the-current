"""Tests for the deterministic "Two slots, five boxes" teaching export (site/data/teaching/illustrative_k5.json).

The hand calculation below is deliberately independent of ``atc.evaluate``: it re-derives the weekly net stock, holding and
shortage penalties from ``site/data/model/cases.json`` (the frozen Case B definition) with plain Python.
"""
import itertools
import json
from pathlib import Path

import pytest

from atc import illustrative
from atc.config import PROTOCOL_PATH, SITE_MODEL_DIR

OUT = illustrative.OUT_PATH
DOC = json.loads(OUT.read_text())
D = DOC["data"]
CASE = json.loads((SITE_MODEL_DIR / "cases.json").read_text())["data"]["cases"]["B"]
CONT = {c["id"]: c for c in CASE["containers"]}
SKUS = {s["id"]: s for s in CASE["skus"]}
DECIDABLE = ["K1", "K2", "K3", "K4", "K5"]
LANE_WEEK = CASE["plan_weeks"]


def hand(diverted, refused_groups=()):
    """Plain-python weekly net stock for one choice. Returns (total, transport, holding, penalty, short_uw, stock)."""
    transport = hold = pen = 0.0
    arrivals = {s: {t: 0 for t in range(1, 9)} for s in SKUS}
    for cid, c in CONT.items():
        if not c["decidable"]:
            opt = c["options_allowed"][0]
        else:
            opt = "KF" if cid in diverted and c["refusal_group"] not in refused_groups else "WAIT"
        lane = c["arrival_lane"][opt]
        transport += c["option_costs"][opt]
        for s, q in c["contents"].items():
            arrivals[s][LANE_WEEK[lane]] += q
    short, stock_out = {}, {}
    for s, v in SKUS.items():
        stock, short[s], stock_out[s] = v["on_hand"], 0, []
        for t in range(1, 9):
            stock += arrivals[s][t] - v["weekly_demand"]
            hold += v["holding"] * max(stock, 0)
            pen += v["penalty"] * max(-stock, 0)
            short[s] += max(-stock, 0)
            stock_out[s].append(stock)
    return transport + hold + pen, transport, hold, pen, short, stock_out


BASE_TOTAL = hand(())[0]
REFERENCE_AVOIDED = {  # Atlas / Claude hand check (AED of MODELLED objective avoided vs no discretionary diversion)
    ("K2", "K5"): 64208, ("K3", "K5"): 64208, ("K1", "K4"): 60852, ("K1", "K5"): 60228,
    ("K1", "K2"): 57492, ("K1", "K3"): 57492, ("K4", "K5"): 55376, ("K2", "K4"): 16032, ("K3", "K4"): 16032,
    ("K2", "K3"): 4512,
}


def test_scope_two_discretionary_slots_and_fixed_boxes():
    assert D["assumptions"]["truck_slots"] == dict(total=3, used_by_fixed=1, discretionary=2)
    fixed = {c["id"]: c for c in D["containers"] if c["status"] == "fixed"}
    assert set(fixed) == {"K6", "K7"} and fixed["K6"]["fixed_option"] == "WAIT" and fixed["K7"]["fixed_option"] == "KF"
    assert [c["id"] for c in D["containers"] if c["status"] == "selectable"] == DECIDABLE
    k5 = next(c for c in D["containers"] if c["id"] == "K5")
    assert k5["contents"] == {"A_drill": 400, "C_LED": 800} and k5["vessel"] == "VSL-N1"


def test_all_ten_pairs_present_once():
    got = sorted(tuple(p["ids"]) for p in D["pairs"])
    assert got == sorted(itertools.combinations(DECIDABLE, 2)) and len(got) == 10
    assert sorted(tuple(s["ids"]) for s in D["singles"]) == sorted((c,) for c in DECIDABLE)


@pytest.mark.parametrize("pair", list(itertools.combinations(DECIDABLE, 2)), ids="+".join)
def test_pair_matches_independent_hand_calculation(pair):
    e = next(p for p in D["pairs"] if tuple(p["ids"]) == pair)
    total, tr, h, p, short, stock = hand(pair)
    assert e["modelled_cost"] == round(total)
    assert e["modelled_cost_avoided"] == round(BASE_TOTAL - total)
    assert e["components"] == dict(transport=round(tr), holding=round(h), shortage_penalty=round(p))
    assert e["components"]["transport"] + e["components"]["holding"] + e["components"]["shortage_penalty"] == e["modelled_cost"]
    assert e["backlog_unit_weeks"] == {s: round(v) for s, v in short.items()}
    assert e["end_of_week_net_stock"] == {s: [round(x) for x in v] for s, v in stock.items()}


@pytest.mark.parametrize("pair,avoided", sorted(REFERENCE_AVOIDED.items()), ids=lambda x: "+".join(x) if isinstance(x, tuple) else str(x))
def test_regression_references(pair, avoided):
    assert next(p for p in D["pairs"] if tuple(p["ids"]) == pair)["modelled_cost_avoided"] == avoided


def test_single_k5_and_k5_backlog_hand_check():
    k5 = next(s for s in D["singles"] if s["ids"] == ["K5"])
    assert k5["modelled_cost_avoided"] == 57872
    base = D["baseline_no_discretionary_diversion"]["backlog_unit_weeks"]
    assert base["A_drill"] == 1000 and base["C_LED"] == 1000 and base["B_adhes"] == 2500
    assert k5["backlog_unit_weeks"]["A_drill"] == 200 and k5["backlog_unit_weeks"]["C_LED"] == 200
    assert k5["backlog_unit_weeks"]["B_adhes"] == 2500  # adhesive unchanged


def test_best_pair_and_days_of_cover_gap():
    assert D["best_pairs"]["ids"] == [["K2", "K5"], ["K3", "K5"]]
    assert D["best_pairs"]["modelled_cost_avoided"] == 64208
    assert D["best_pairs"]["extra_vs_days_of_cover_pair"] == 3980 == 64208 - 60228


def test_named_plans_are_equivalent_adhesive_choices_not_an_optimiser_only_result():
    n = {p["policy_id"]: p for p in D["named_plans"]}
    assert n["P2"]["pair"] == ["K1", "K5"] and n["P2"]["modelled_cost_avoided_in_exercise"] == 60228
    assert n["P2+"]["pair"] == ["K2", "K5"] and n["P2+"]["modelled_cost_avoided_in_exercise"] == 64208  # stronger RULE
    assert n["P3"]["pair"] == ["K3", "K5"] and n["P5"]["pair"] == ["K3", "K5"]
    assert n["P5r(0.3,independent)"]["pair"] == ["K2", "K5"]
    assert {n[k]["modelled_cost_avoided_in_exercise"] for k in ("P2+", "P3", "P5", "P5r(0.3,independent)")} == {64208}


def test_shared_vessel_flags_and_refusal_what_ifs():
    flags = {tuple(p["ids"]): p["shared_refusal_group"] for p in D["pairs"]}
    assert flags[("K1", "K5")] and flags[("K2", "K3")]
    assert [k for k, v in flags.items() if v] == [("K1", "K5"), ("K2", "K3")] or set(k for k, v in flags.items() if v) == {("K1", "K5"), ("K2", "K3")}
    # one vessel-level refusal cancels both K1 and K5 requests -> no benefit at all
    k15 = next(p for p in D["pairs"] if p["ids"] == ["K1", "K5"])
    assert len(k15["if_requests_refused"]) == 1 and k15["if_requests_refused"][0]["modelled_cost_avoided"] == 0
    assert k15["if_requests_refused"][0]["requests_cancelled"] == ["K1", "K5"]
    # K5 + K2 sit on different vessels: either refusal leaves the other request standing
    k25 = {r["refused_group"]: r for r in next(p for p in D["pairs"] if p["ids"] == ["K2", "K5"])["if_requests_refused"]}
    assert k25["VSL-S1"]["modelled_cost_avoided"] == 57872 and k25["VSL-N1"]["modelled_cost_avoided"] == 6336
    for p in D["pairs"] + D["singles"]:
        for r in p.get("if_requests_refused", []):
            total = hand(p["ids"], (r["refused_group"],))[0]
            assert r["modelled_cost"] == round(total)


def test_provenance_and_unfrozen_inputs():
    m = DOC["meta"]
    assert m["id"] == "illustrative_k5" and m["provenance"] == "DERIVED" and m["generator"] == "engine/atc/illustrative.py"
    assert m["protocol_sha256"] == illustrative._sha(PROTOCOL_PATH)
    assert m["source_cases_json_sha256"] == illustrative._sha(SITE_MODEL_DIR / "cases.json")
    assert "NOT a published stochastic result" in " ".join(m["notes"]) and "not money saved" in " ".join(m["notes"])
    assert not OUT.parent == SITE_MODEL_DIR  # teaching export never lives among the frozen model exports


def test_export_is_deterministic_and_current():
    fresh = illustrative.build(generated_at=DOC["meta"]["generated_at"])
    assert fresh == DOC, "illustrative_k5.json is stale: run `uv run python -m atc.illustrative`"


def hand_receipts(diverted, refused_groups=()):
    """Units landing each week per SKU, straight from container contents and planned lane weeks (no evaluator)."""
    arr = {s: [0] * 8 for s in SKUS}
    for cid, c in CONT.items():
        if not c["decidable"]:
            opt = c["options_allowed"][0]
        else:
            opt = "KF" if cid in diverted and c["refusal_group"] not in refused_groups else "WAIT"
        wk = LANE_WEEK[c["arrival_lane"][opt]]
        for s, q in c["contents"].items():
            arr[s][wk - 1] += q
    return arr


_hand_receipts = hand_receipts


def test_receipts_by_week_match_independent_hand_calculation_everywhere():
    assert D["baseline_no_discretionary_diversion"]["receipts_by_week"] == hand_receipts(())
    n = 0
    for e in D["singles"] + D["pairs"]:
        assert e["receipts_by_week"] == hand_receipts(e["ids"]), e["ids"]
        for w in e["if_requests_refused"]:
            assert w["receipts_by_week"] == hand_receipts(e["ids"], (w["refused_group"],)), (e["ids"], w["refused_group"])
            n += 1
    assert n > 10


def test_receipts_reconcile_with_net_stock():
    for e in [D["baseline_no_discretionary_diversion"]] + D["singles"] + D["pairs"]:
        for s, v in SKUS.items():
            net = v["on_hand"]
            for t in range(8):
                net += e["receipts_by_week"][s][t] - v["weekly_demand"]
                assert net == e["end_of_week_net_stock"][s][t]


def _all_scenarios():
    yield (), (), D["baseline_no_discretionary_diversion"]
    for e in D["singles"] + D["pairs"]:
        yield tuple(e["ids"]), (), e
        for r in e["if_requests_refused"]:
            yield tuple(e["ids"]), (r["refused_group"],), r
        if "if_all_requests_refused" in e:
            yield tuple(e["ids"]), tuple(e["if_all_requests_refused"]["refused_group"].split("+")), e["if_all_requests_refused"]


def test_receipts_and_arrivals_match_independent_manifest_derivation():
    """Added 2026-12-12 for the warehouse view: receipts restate arrival weeks; no evaluated number changes."""
    n = 0
    for div, refused, e in _all_scenarios():
        assert e["receipts_by_week"] == _hand_receipts(div, refused), (div, refused)
        # stock identity with the evaluator's own end-of-week net stock (arrivals land before demand)
        for s, v in SKUS.items():
            prev = v["on_hand"]
            for w in range(8):
                prev = prev + e["receipts_by_week"][s][w] - v["weekly_demand"]
                assert prev == e["end_of_week_net_stock"][s][w], (div, refused, s, w)
        st = {a["id"]: a["status"] for a in e["arrivals"]}
        assert len(st) == 7 and st["K6"] == st["K7"] == "fixed"
        for c in div:
            want = "requested_refused" if CONT[c]["refusal_group"] in refused else "requested_accepted"
            assert st[c] == want
        n += 1
    # baseline 1, singles 5, pairs 10, one-ship refusals (5 singles + 2 shared pairs + 8 x 2), both-ships refusals 8
    assert n == 1 + 5 + 10 + (5 + 2 + 16) + 8


def test_all_requests_refused_equals_baseline():
    base = D["baseline_no_discretionary_diversion"]
    for e in D["pairs"]:
        a = e.get("if_all_requests_refused")
        assert (a is None) == e["shared_refusal_group"]
        if a:
            assert a["modelled_cost_avoided"] == 0 and a["end_of_week_net_stock"] == base["end_of_week_net_stock"]
