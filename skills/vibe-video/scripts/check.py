"""Render a built page headlessly and save screenshots + one contact sheet.

Usage:
  python3 check.py page.html out_dir [--views "t=2|t=5.5&style=toon"] [--clicks "#b-style,#b-cam"] [--aspect 9:16|4:5|1:1|16:9] [--size 360x640]

- --views: query strings, one screenshot each (pages read ?t= to freeze time, ?style=, ?scene=, ...).
- --clicks: CSS selectors clicked one after another on the first view, one screenshot after each.
- three.js is served from a local npm copy (sandboxes usually block CDNs); installed on first run.
- Prints page errors; WebGL "GPU stall" driver messages are harmless. Then Read out_dir/sheet.png.
"""
import argparse, asyncio, pathlib, subprocess
from playwright.async_api import async_playwright

LOCAL = pathlib.Path('/tmp/three-local/node_modules/three/build')

def ensure_three():
    if not (LOCAL / 'three.module.js').exists():
        pathlib.Path('/tmp/three-local').mkdir(exist_ok=True)
        subprocess.run(['npm', 'i', 'three@0.170.0', '--silent'], cwd='/tmp/three-local', check=True)

async def main(a):
    ensure_three()
    out = pathlib.Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    w, h = map(int, (a.size or {'9:16': '360x640', '4:5': '384x480', '1:1': '480x480', '16:9': '640x360'}[a.aspect]).split('x')); errs, shots, lint = [], [], []
    base = pathlib.Path(a.page).resolve().as_uri()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        async def open_page(q):
            pg = await b.new_page(viewport={'width': w, 'height': h})
            pg.on('pageerror', lambda e: errs.append(f'[{q}] PAGEERROR {e}'))
            pg.on('console', lambda m: errs.append(f'[{q}] {m.text}') if m.type == 'error' and 'GPU stall' not in m.text and 'Failed to load resource' not in m.text else
                  (lint.append(m.text[12:]) if m.text.startswith('[vibe-lint] ') and m.text[12:] not in lint else None))
            async def route(r):
                u = r.request.url; name = u.split('/')[-1].split('?')[0]
                if '/three' in u and (LOCAL / name).exists(): await r.fulfill(path=str(LOCAL / name), content_type='text/javascript')
                elif u.startswith('file:'): await r.continue_()
                else: await r.abort()
            await pg.route('**/*', route)
            await pg.goto(base + ('?' + q if q else '')); await pg.wait_for_timeout(1800)
            return pg
        views = [v for v in a.views.split('|')] if a.views else ['']
        for i, q in enumerate(views):
            pg = await open_page(q); f = out / f'v{i}.png'; await pg.screenshot(path=str(f)); shots.append(f)
            if i == 0:
                for j, sel in enumerate([c for c in a.clicks.split(',') if c]):
                    await pg.click(sel); await pg.wait_for_timeout(1200); f = out / f'c{j}.png'; await pg.screenshot(path=str(f)); shots.append(f)
            await pg.close()
        await b.close()
    try:
        from PIL import Image
        ims = [Image.open(s) for s in shots]; cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * w, rows * h))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        sheet.save(out / 'sheet.png')
    except ImportError:
        pass
    print('framing:', ('\n  - ' + '\n  - '.join(lint)) if lint else 'ok (30°, 180°, eyeline)')
    print('errors:', errs or 'none'); print('saved', len(shots), 'shots +', out / 'sheet.png')

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('out_dir')
ap.add_argument('--views', default=''); ap.add_argument('--clicks', default=''); ap.add_argument('--size'); ap.add_argument('--aspect', choices=['9:16', '4:5', '1:1', '16:9'], default='9:16')
asyncio.run(main(ap.parse_args()))
