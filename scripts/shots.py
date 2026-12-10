"""Capture review screenshots of every chapter and the summary page (Simple mode) at 1440 and 390 px."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
from serve import start_background

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "design" / "screens-port"
mode = sys.argv[2] if len(sys.argv) > 2 else "simple"
OUT.mkdir(parents=True, exist_ok=True)
srv, url = start_background(0, ROOT / "site")
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(1440, 900), (390, 844)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(f"{url}?mode={mode}")
        pg.wait_for_function("document.documentElement.dataset.ready === 'true'", timeout=30000)
        for ch in ["00", "01", "02", "03", "04"]:
            pg.locator(f"section[id=\"{ch}\"]").screenshot(path=str(OUT / f"{mode}-ch{ch}-{w}.png"))
        pg.goto(url + "summary/")
        pg.screenshot(path=str(OUT / f"summary-{w}.png"), full_page=True)
    b.close()
srv.shutdown()
print("shots in", OUT)
