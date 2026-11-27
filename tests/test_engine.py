"""Engine tests (fast: small N/S). Run: pytest tests/test_engine*.py"""
import numpy as np
import pytest

from atc import policies as PL
from atc.config import REPO_ROOT, case_a, case_b
from atc.economics import Econ
from atc.eligibility import EligibilityError, allowed_options, apply_gate
from atc.evaluate import det_trajectory, evaluate
from atc.optimise import solve
from atc.scenarios import plan_scenario, sample

PUBLISHED_P5 = dict(route={"K1": "KF", "K2": "WAIT", "K3": "KF", "K4": "KF", "K5": "WAIT"},
                    air={"A_drill": 202.29, "C_LED": 62.91})


@pytest.fixture(scope="module")
def A():
    return case_a()


@pytest.fixture(scope="module")
def B():
    return case_b()


# ---------------- reproduction
def test_p5_published_mean_reproduces(A):
    ev = sample(A, 10000, 2026)  # original correlated sampler order
    m = evaluate(A, PUBLISHED_P5, ev)["total"].mean()
    assert abs(m - 79654) <= 1


def test_p0_deterministic_total(A):
    r, _ = det_trajectory(A, PL.p0(A))
    assert round(float(r["total"][0])) == 202220


def test_p4_deterministic_total(A):
    pol, _ = solve(A, plan_scenario(A), integer_air=False)
    assert PL.route_code(A, pol["route"]) == "K1,K3,K4"
    r, _ = det_trajectory(A, pol)
    assert round(float(r["total"][0])) == 50644


def test_p4_integer_same_total(A):
    pol, _ = PL.p4(A)
    r, _ = det_trajectory(A, pol)
    assert round(float(r["total"][0])) == 50644


# ---------------- heuristics
def test_p2_case_a(A):
    assert PL.p2(A) == {"route": {"K1": "KF", "K2": "WAIT", "K3": "WAIT", "K4": "KF", "K5": "KF"},
                        "air": {"A_drill": 200, "C_LED": 300}}


def test_p2plus_case_a(A):
    p = PL.p2plus(A)
    assert {k for k, v in p["route"].items() if v == "KF"} == {"K1", "K2", "K5"}
    assert p["air"] == {"A_drill": 100, "C_LED": 450}


def test_heuristics_respect_case_b_slots(B):
    for p in (PL.p2(B), PL.p2plus(B)):
        assert sum(1 for v in p["route"].values() if v == "KF") <= 3
        assert p["route"]["K7"] == "KF" and p["route"]["K6"] == "WAIT"


# ---------------- eligibility gate
def test_gate_forbids_kf_for_e4(B):
    assert B.containers["K6"]["state"] == "E4"
    assert allowed_options(B, "K6") == ["WAIT"]
    with pytest.raises(EligibilityError):
        apply_gate(B, {"K6": "KF"})


def test_gate_forces_handling_for_e3(B):
    assert B.containers["K7"]["state"] == "E3"
    assert allowed_options(B, "K7") == ["KF"]
    assert apply_gate(B, {})["K7"] == "KF"
    with pytest.raises(EligibilityError):
        apply_gate(B, {"K7": "WAIT"})
    assert B.kf_slots_for_decisions() == 2


def test_gate_slot_cap(B):
    with pytest.raises(EligibilityError):
        apply_gate(B, {"K1": "KF", "K2": "KF", "K3": "KF"})  # + forced K7 = 4 > 3


def test_optimiser_respects_gate(B):
    pol, info = solve(B, sample(B, 30, 7, q=0.3))
    assert pol["route"]["K6"] == "WAIT" and pol["route"]["K7"] == "KF"
    assert sum(1 for v in pol["route"].values() if v == "KF") <= 3
    assert info["status"] == "Optimal"


def test_refusal_only_e1_e2(B):
    sc = sample(B, 500, 1, q=1.0)
    assert sc["acc"]["K7"].all() and sc["acc"]["K6"].all()
    assert not sc["acc"]["K1"].any()


# ---------------- refusal
@pytest.mark.parametrize("model", ["independent", "correlated"])
def test_q0_equals_no_refusal_exactly(A, B, model):
    for case in (A, B):
        pol = PL.p2(case)
        base = evaluate(case, pol, sample(case, 2000, 11))["total"]
        q0 = evaluate(case, pol, sample(case, 2000, 11, q=0.0, refusal=model))["total"]
        assert np.array_equal(base, q0)


def test_correlated_refusal_shares_group(B):
    sc = sample(B, 2000, 3, q=0.5, refusal="correlated")
    assert np.array_equal(sc["acc"]["K1"], sc["acc"]["K5"])  # same vessel group
    assert np.array_equal(sc["acc"]["K2"], sc["acc"]["K3"])
    assert not np.array_equal(sc["acc"]["K1"], sc["acc"]["K4"])


def test_refused_box_pays_wait_and_arrives_wait(A):
    pol = dict(route={"K1": "KF", "K2": "WAIT", "K3": "WAIT", "K4": "WAIT", "K5": "WAIT"}, air={})
    sc = sample(A, 1000, 5, q=1.0)
    r = evaluate(A, pol, sc)
    r0 = evaluate(A, PL.p0(A), sc)
    assert np.allclose(r["total"], r0["total"])


# ---------------- optimiser outputs
def test_integer_air_outputs_are_ints(A):
    pol, _ = solve(A, sample(A, 30, 7), objective="mean")
    assert all(isinstance(v, int) for v in pol["air"].values())
    pol6, _ = solve(A, sample(A, 30, 7), objective="cvar")
    assert all(isinstance(v, int) for v in pol6["air"].values())


def test_economics_treatments_run_and_nonnegative(A):
    sc = sample(A, 25, 7)
    ev = sample(A, 1000, 9)
    for e in [Econ(acquisition=True), Econ(terminal_weeks=2), Econ(acquisition=True, phi=0.5),
              Econ(acquisition=True, residual=1.0), Econ(acquisition=True, phi=0.5, residual=0.5, terminal_weeks=2)]:
        pol, info = solve(A, sc, econ=e)
        assert info["status"] == "Optimal"
        r = evaluate(A, pol, ev, econ=e)
        assert np.isfinite(r["total"]).all()
        assert (r["total"] >= 0).all()


def test_costs_nonnegative_and_finite(A, B):
    for case in (A, B):
        sc = sample(case, 2000, 4, q=0.3, refusal="correlated")
        for pol in (PL.p0(case), PL.p2(case), PL.p2plus(case)):
            r = evaluate(case, pol, sc)
            for k in ("total", "hold", "pen", "short_uw", "fill"):
                assert np.isfinite(r[k]).all()
                assert (r[k] >= 0).all()
            assert ((r["fill"] >= 0) & (r["fill"] <= 1)).all()


def test_no_absolute_paths_in_engine():
    for p in (REPO_ROOT / "engine" / "atc").rglob("*.py"):
        assert "/home/claude" not in p.read_text(), p
