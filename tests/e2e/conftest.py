"""E2E fixtures: each test session serves site/ itself (no external server needed, works in CI)."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from serve import start_background  # noqa: E402

SITE = ROOT / "site"


@pytest.fixture(scope="session")
def site_url():
    srv, url = start_background(0, SITE)
    yield url
    srv.shutdown()


@pytest.fixture(scope="session")
def nodata_url(tmp_path_factory):
    """Temp copy of site/ whose signal files are in the NOT_FETCHED state. The real files are never touched."""
    tmp = tmp_path_factory.mktemp("site_nodata") / "site"
    shutil.copytree(SITE, tmp)
    for name in ["chokepoints_daily", "ports_daily", "detection", "freshness"]:
        p = tmp / "data" / "signal" / f"{name}.json"
        meta = json.loads(p.read_text())["meta"]
        meta["status"] = "NOT_FETCHED"
        p.write_text(json.dumps({"meta": meta, "data": None}))
    srv, url = start_background(0, tmp)
    yield url
    srv.shutdown()


class Watch:
    """Collects console errors, page errors and failed/4xx/5xx requests."""

    def __init__(self, page):
        self.problems: list[str] = []
        page.on("console", lambda m: self.problems.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: self.problems.append(f"pageerror: {e}"))
        page.on("requestfailed", lambda r: self.problems.append(f"requestfailed: {r.url}"))
        page.on("response", lambda r: self.problems.append(f"HTTP {r.status}: {r.url}") if r.status >= 400 else None)


def with_mode(url, mode):
    base, _, frag = url.partition("#")
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}mode={mode}" + (f"#{frag}" if frag else "")


def open_ready(page, url, mode="expert"):
    """Existing tests exercise the full (Expert) layer; the Simple layer is covered in test_port_signal.py."""
    watch = Watch(page)
    page.goto(with_mode(url, mode) if mode else url)
    page.wait_for_function("document.documentElement.dataset.ready === 'true'", timeout=30000)
    if mode == "expert":  # evidence-library disclosures start closed; open them so their text is inspectable
        page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
    return watch
