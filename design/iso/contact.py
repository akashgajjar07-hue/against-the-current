"""Contact sheet of all illustrations -> design/illustrations-contact-sheet.png"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[2]
ILL = ROOT / "site/assets/img/illustrations"
FONTS = ROOT / "site/assets/fonts"
ORDER = ["hero-strait", "domino-chain", "container-ship", "gantry-crane", "container-yard", "truck", "rail-wagon",
         "warehouse", "intervention-point"]


def html():
    cells = []
    for n in ORDER:
        f = ILL / f"{n}.svg"
        kb = f.stat().st_size / 1024
        wide = n in ("hero-strait", "domino-chain")
        cells.append(f'<figure class="{"wide" if wide else ""}"><img src="{f.as_uri()}"><figcaption>{n}.svg · {kb:.1f} KB</figcaption></figure>')
    icons = (ROOT / "site/assets/img/icons.svg").read_text()
    uses = "".join(f'<svg width="96" height="96"><use href="#icon-{n}"/></svg>' for n in ["ship", "crane", "truck", "train", "warehouse", "plane"])
    return f"""<!doctype html><html><head><style>
@font-face{{font-family:"DM Mono";src:url("{(FONTS/'dm-mono-500.woff2').as_uri()}")}}
@font-face{{font-family:"Barlow Condensed";src:url("{(FONTS/'barlow-condensed-700.woff2').as_uri()}")}}
body{{margin:0;padding:48px;background:#F4F2EC;color:#181C20;width:2304px;box-sizing:border-box}}
h1{{font:700 56px/1 "Barlow Condensed";text-transform:uppercase;margin:0 0 8px}}
p{{font:500 14px/1.4 "DM Mono";margin:0 0 32px;letter-spacing:.06em;text-transform:uppercase}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
figure{{margin:0;background:#F4F2EC;border:1px solid #181C20;padding:12px}} figure.wide{{grid-column:span 3}}
img{{width:100%;display:block}} figcaption{{font:500 13px/1 "DM Mono";padding-top:10px}}
.icons{{display:flex;gap:24px;border:1px solid #181C20;padding:16px;margin-top:24px;align-items:center}}
</style></head><body><h1>Against the Current — illustrations</h1><p>Port Signal · 2:1 dimetric · light top-left · orange = the importer's box</p>
<div class="g">{''.join(cells)}</div><div class="icons">{icons}{uses}<figcaption>icons.svg · {(ROOT/'site/assets/img/icons.svg').stat().st_size/1024:.1f} KB</figcaption></div></body></html>"""


async def main():
    tmp = ROOT / "design/_contact.html"
    tmp.write_text(html())
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 2304, "height": 1000})
        await pg.goto(tmp.as_uri())
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=str(ROOT / "design/illustrations-contact-sheet.png"), full_page=True)
        await b.close()
    tmp.unlink()


asyncio.run(main())
