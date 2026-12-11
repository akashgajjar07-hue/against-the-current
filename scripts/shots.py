"""Capture review screenshots of every chapter and the summary page at several widths (internal QA)."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).parent))
from serve import start_background

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".local" / "shots"
widths = [int(w) for w in sys.argv[2].split(",")] if len(sys.argv) > 2 else [1440, 390]
OUT.mkdir(parents=True, exist_ok=True)
srv, url = start_background(0, ROOT / "site")
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in widths:
        pg = b.new_page(viewport={"width": w, "height": 900})
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url)
        pg.wait_for_function("document.documentElement.dataset.ready === 'true'", timeout=30000)
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(600)
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(300)
        for ch in ["00", "01", "02", "03", "04"]:
            pg.locator(f'section[id="{ch}"]').screenshot(path=str(OUT / f"ch{ch}-{w}.png"))
        pg.goto(url + "summary/")
        pg.screenshot(path=str(OUT / f"summary-{w}.png"), full_page=True)
        print(w, "console errors:", errs[:3])
    b.close()
srv.shutdown()
