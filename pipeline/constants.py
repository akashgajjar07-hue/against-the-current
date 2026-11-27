"""Fixed constants for the data pipeline.

Everything that changes a result lives here, so it can be frozen (pre-registered)
before the holdout is scored. Changing a DETECTION or PELT constant after the
holdout has been seen must be reported as a revision (keep both results).
"""
from __future__ import annotations

# --------------------------------------------------------------------------
# IMF PortWatch (ArcGIS FeatureServer). URLs confirmed 27 Nov 2026 via short
# metadata/query requests (see research/notes/04_datasets.md, Q1).
# --------------------------------------------------------------------------
ARCGIS_BASE = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services"
CHOKEPOINTS_LAYER_URL = f"{ARCGIS_BASE}/Daily_Chokepoints_Data/FeatureServer/0"
PORTS_LAYER_URL = f"{ARCGIS_BASE}/Daily_Ports_Data/FeatureServer/0"
PORTWATCH_ATTRIBUTION = "Source: International Monetary Fund, PortWatch, https://portwatch.imf.org (AIS data via the UN Global Platform)"
PORTWATCH_TRANSFORMATION = (
    "Material transformation: 7-day trailing means, robust z-scores against a fixed 2019\u20132022 baseline, "
    "and change-point detection computed by the author; raw daily values are unaltered."
)
PORTWATCH_TERMS_URL = "https://www.imf.org/en/about/copyright-and-terms"
PORTWATCH_TERMS = {
    "terms_url": PORTWATCH_TERMS_URL,
    "terms_section": "Special Terms for Statistical Data",
    "reviewed": "2026-11-27",
    "reuse": "Permitted with attribution; materially transformed data must be labelled as such.",
    "use": "Non-commercial portfolio use.",
    "commercial_reuse": "Would require permission from copyright@imf.org.",
    "automated_download": "The IMF prohibits bulk download by automated technology without explicit permission. "
                          "Refreshes are started manually by a human and are infrequent (no scheduled fetches).",
    "attribution": PORTWATCH_ATTRIBUTION,
}
PORTWATCH_TERMS_NOTE = (
    f"{PORTWATCH_ATTRIBUTION}. Terms: IMF Copyright and Usage, Special Terms for Statistical Data "
    f"({PORTWATCH_TERMS_URL}), reviewed 27 Nov 2026: reuse permitted with attribution; non-commercial portfolio use; "
    "commercial reuse would require permission from copyright@imf.org; no automated bulk download (refreshes are manual)."
)
PAGE_SIZE = 1000  # Daily_Ports_Data maxRecordCount is 1000; never exceed it
DEFAULT_SINCE = "2019-01-01"
USER_AGENT = "against-the-current-data-pipeline/1.0 (non-commercial portfolio research; python-requests)"

CHOKEPOINTS = {
    "chokepoint1": "Suez Canal",
    "chokepoint4": "Bab el-Mandeb Strait",
    "chokepoint6": "Strait of Hormuz",
    "chokepoint7": "Cape of Good Hope",
}
PORTS = {
    "port744": "Jebel Ali",
    "port2025": "Khalifa Port",
    "port362": "Fujairah",
    "port561": "Khor Fakkan",
}

CHOKEPOINT_FIELDS = [
    "date", "year", "month", "day", "portid", "portname",
    "n_container", "n_dry_bulk", "n_general_cargo", "n_roro", "n_tanker", "n_cargo", "n_total",
    "capacity_container", "capacity_dry_bulk", "capacity_general_cargo", "capacity_roro",
    "capacity_tanker", "capacity_cargo", "capacity", "ObjectId",
]
_VT = ["container", "dry_bulk", "general_cargo", "roro", "tanker", "cargo"]
PORT_FIELDS = (
    ["date", "year", "month", "day", "portid", "portname", "country", "ISO3"]
    + [f"portcalls_{v}" for v in _VT] + ["portcalls"]
    + [f"import_{v}" for v in _VT] + ["import"]
    + [f"export_{v}" for v in _VT] + ["export"]
    + ["ObjectId"]
)
CHOKEPOINT_NUMERIC = [f for f in CHOKEPOINT_FIELDS if f.startswith(("n_", "capacity"))]
PORT_NUMERIC = [f for f in PORT_FIELDS if f.startswith(("portcalls", "import", "export"))]

LAYERS = {
    "chokepoints": {
        "url": CHOKEPOINTS_LAYER_URL,
        "ids": CHOKEPOINTS,
        "fields": CHOKEPOINT_FIELDS,
        "numeric": CHOKEPOINT_NUMERIC,
        "primary": "n_total",
        "csv": "chokepoints.csv",
    },
    "ports": {
        "url": PORTS_LAYER_URL,
        "ids": PORTS,
        "fields": PORT_FIELDS,
        "numeric": PORT_NUMERIC,
        "primary": "portcalls",
        "csv": "ports.csv",
    },
}

# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------
COVERAGE_MIN = 0.95  # share of calendar days since DEFAULT_SINCE present, per series

# Golden checks: values recorded in research/notes/04_datasets.md (Q1, observed via
# short ArcGIS queries on 27 Nov 2026) and re-observed on 27 Nov 2026 by the data agent.
# A mismatch means PortWatch revised history OR the fetch is wrong: a human must inspect.
# severity: "FAIL" (blocks the build) or "WARN" (ambiguous; reported only).
GOLDEN_CHECKS = [
    # layer,        portid,        date,         field,       expected, severity
    ("chokepoints", "chokepoint6", "2025-10-10", "n_total", 69, "FAIL"),
    ("chokepoints", "chokepoint6", "2026-10-10", "n_total", 4, "FAIL"),
    ("chokepoints", "chokepoint4", "2025-10-10", "n_total", 34, "FAIL"),
    ("chokepoints", "chokepoint4", "2026-10-10", "n_total", 22, "FAIL"),
    ("chokepoints", "chokepoint7", "2025-10-10", "n_total", 110, "FAIL"),
    ("chokepoints", "chokepoint7", "2026-10-10", "n_total", 66, "FAIL"),
    ("ports", "port744", "2025-10-10", "portcalls", 26, "FAIL"),
    ("ports", "port744", "2026-10-10", "portcalls", 9, "FAIL"),
    ("ports", "port2025", "2025-10-10", "portcalls", 13, "FAIL"),
    ("ports", "port2025", "2026-10-10", "portcalls", 1, "FAIL"),
]

# --------------------------------------------------------------------------
# Detection (pre-registered; see research report section on the detection split)
# --------------------------------------------------------------------------
SMOOTH_WINDOW = 7            # trailing (causal) mean window, days
SMOOTH_MIN_PERIODS = 5       # need >=5 of the 7 days observed, else the smoothed value is missing
CALIBRATION_START = "2019-01-01"
CALIBRATION_END = "2022-12-31"
# 2020 Q2 (COVID shock) excluded from the seasonal baseline, as recommended in the notes.
CALIBRATION_EXCLUDE = [("2020-04-01", "2020-06-30")]
SEASONAL_HALF_WINDOW = 14    # baseline for day-of-year d pools calibration days within +/-14 days of d
SEASONAL_MIN_OBS = 30        # fewer pooled observations -> baseline missing (no z)
MAD_TO_SIGMA = 1.4826
SCALE_FLOOR_ABS = 1.0        # MAD==0 guard: robust scale never below 1 vessel/call per day ...
SCALE_FLOOR_REL = 0.05       # ... nor below 5% of the baseline median
Z_THRESHOLD = 3.0            # |z| >= 3
CONSECUTIVE_DAYS = 3         # alert needs 3 consecutive observed days beyond threshold
DIRECTIONS = ("drop", "surge")  # drop: z <= -3 ; surge: z >= +3
VALIDATION_START = "2023-01-01"
VALIDATION_END = "2023-11-16"   # day before the documented Red Sea onset (17 Nov 2023)

# Retrospective change points (labelling only, never ground truth)
PELT_MODEL = "l2"
PELT_MIN_SIZE_WEEKS = 4
PELT_JUMP = 1
PELT_PENALTY_BETA = 3.0      # penalty = beta * log(n) on a noise-standardised weekly series
PELT_PENALTY_SENSITIVITY = (0.5, 1.0, 2.0)  # multipliers reported for sensitivity

# Holdout: documented event matched to alerts (event ids live in data/evidence/events.yaml)
HOLDOUTS = [
    {
        "id": "red_sea_2023",
        "label": "Red Sea crisis (holdout 1)",
        "event_id": "red-sea-crisis-period-start",
        "primary_series": "chokepoint4",
        "secondary_series": ["chokepoint1", "chokepoint7"],
        "match_window_days": [-14, 120],
        "scoring": "formal holdout",
    },
    {
        "id": "hormuz_2026",
        "label": "Hormuz 2026 (live test, qualitative)",
        "event_id": "hormuz-strikes-closure",
        "primary_series": "chokepoint6",
        "secondary_series": ["port744", "port2025", "port362", "port561"],
        "match_window_days": [-14, 120],
        "scoring": "live qualitative test (AIS undercount likely; not a formal holdout)",
    },
]
