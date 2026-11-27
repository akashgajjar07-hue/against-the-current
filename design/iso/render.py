"""Render SVGs to PNG with headless Chrome (Playwright). Usage:
python render.py out.png in.svg [width_px] [bg]"""
import sys, asyncio
from pathlib import Path
from playwright.async_api import async_playwright


async def render_many(jobs):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(device_scale_factor=1)
        for out, svg, width, bg in jobs:
            txt = Path(svg).read_text()
            import re
            m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', txt)
            vw, vh = float(m.group(1)), float(m.group(2))
            w = int(width or vw)
            h = int(round(w * vh / vw))
            await pg.set_viewport_size({"width": w, "height": h})
            uri = Path(svg).resolve().as_uri()
            tmp = Path(svg).resolve().parent / "_render_tmp.html"
            tmp.write_text(f'<html><body style="margin:0;background:{bg}"><img src="{uri}" style="width:{w}px;height:{h}px;display:block"></body></html>')
            await pg.goto(tmp.as_uri())
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
        await b.close()
        for out, svg, width, bg in jobs:
            t = Path(svg).resolve().parent / '_render_tmp.html'
            t.unlink(missing_ok=True)


def render(jobs):
    asyncio.run(render_many(jobs))


if __name__ == "__main__":
    out, svg = sys.argv[1], sys.argv[2]
    width = int(sys.argv[3]) if len(sys.argv) > 3 else None
    bg = sys.argv[4] if len(sys.argv) > 4 else "#F4F2EC"
    render([(out, svg, width, bg)])
