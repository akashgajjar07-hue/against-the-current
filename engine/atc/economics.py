"""Economics treatments (review-2 Section 3.3: separate the effects). All treatments are ASSUMED modelling choices.

- acquisition:   each air-freighted unit is charged (1 - phi) * v (unit value). phi = share of the air unit that
                 replaces a future purchase order (phi=1 -> fully replaces a PO -> no extra acquisition cost).
- terminal:      backlog left at the horizon T is charged ``terminal_weeks`` extra weeks of shortage penalty.
- residual r:    only when acquisition is charged: units on hand at T beyond one week of nominal demand are
                 credited r * (1 - phi) * v each, capped at the air units of that SKU (only air units carry an
                 acquisition charge; container stock is common to all policies). With phi=0 (the only case in
                 E-D) this is exactly r * v. Scaling by (1 - phi) prevents buy-to-salvage arbitrage in E-E.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class Econ:
    acquisition: bool = False
    phi: float = 0.0
    terminal_weeks: float = 0.0
    residual: float = 0.0
    label: str = "base"

    @property
    def acq_rate(self) -> float:
        return (1.0 - self.phi) if self.acquisition else 0.0

    @property
    def residual_rate(self) -> float:
        return self.residual * self.acq_rate

    def as_dict(self):
        return asdict(self)


BASE = Econ()


def acquisition_cost(case, air: dict, econ: Econ) -> float:
    return sum(u * econ.acq_rate * case.skus[s]["v"] for s, u in air.items() if u)


def residual_credit(case, s: str, inv_T: np.ndarray, air_units: float, econ: Econ) -> np.ndarray:
    if econ.residual_rate <= 0 or not air_units:
        return np.zeros_like(inv_T)
    surplus = np.maximum(inv_T - case.skus[s]["d"], 0.0)
    return econ.residual_rate * case.skus[s]["v"] * np.minimum(surplus, air_units)


def treatments_from_protocol(proto_econ: dict) -> dict:
    """Expand the protocol's economics experiments into {experiment_id: [Econ, ...]}."""
    tw = proto_econ["terminal_weeks"]
    out = {}
    out["E-A"] = [Econ(acquisition=True, phi=0.0, label="E-A acquisition only (phi=0)")]
    out["E-B"] = [Econ(terminal_weeks=tw, label=f"E-B terminal backlog only (+{tw} wk)")]
    out["E-C"] = [Econ(acquisition=True, phi=float(p), label=f"E-C PO-replacement phi={p}")
                  for p in proto_econ["phi_grid"]]
    out["E-D"] = [Econ(acquisition=True, phi=0.0, residual=float(r), label=f"E-D residual r={r}")
                  for r in proto_econ["r_grid"]]
    out["E-E"] = [Econ(acquisition=True, phi=float(p), residual=float(r), terminal_weeks=tw,
                       label=f"E-E combined phi={p} r={r} +{tw}wk")
                  for p in proto_econ["phi_grid"] for r in proto_econ["r_grid"]]
    return out
