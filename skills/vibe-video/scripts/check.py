"""Render a built page headlessly and save screenshots + one contact sheet.

Usage:
  python3 check.py page.html out_dir [--views "t=2|t=5.5&style=toon"] [--clicks "#b-style,#b-cam"] [--aspect 9:16|4:5|1:1|16:9] [--size 360x640]
                   [--passes wire,normals] [--repeat]

- --views: query strings, one screenshot each (pages read ?t= to freeze time, ?style=, ?scene=, ...).
- --clicks: CSS selectors clicked one after another on the first view, one screenshot after each.
- The Remotion add-on provides the local Three.js copy. Missing packages install on first run.
- --passes: also draw every view as bare structure (wire = wireframe, normals = smooth normals as colour) to judge shape apart from surface.
- --repeat: capture the first frozen view (it needs t=) a second time and fail if the two PNGs differ: a frame must be a pure function of time.
- Writes out_dir/measurements.json: per picture its SHA-256, size, luma mean / spread, % near-black and near-white, and the WebGL renderer, so a review cites
  numbers and two runs can be compared. The numbers do not judge exposure or composition: look at the frame.
- Exits nonzero on page errors, context loss or blank images. Inspect out_dir/sheet.png.
"""
import argparse, asyncio, hashlib, json, pathlib, re, sys, time
from PIL import Image, ImageStat
from runtime import LOCAL, ensure_three
from playwright.async_api import async_playwright

def stats(im):
    # Same crop as blank(): subtitles and player controls are ignored. Dark / white = all of the picture's luma at most 8 or at least 247.
    w, h = im.size; luma = im.crop((0, h // 10, w, h * 3 // 5)).convert('L'); hist = luma.histogram(); n = sum(hist) or 1; st = ImageStat.Stat(luma)
    return {'meanLuma': round(st.mean[0], 2), 'lumaDeviation': round(st.stddev[0], 2),
            'darkPct': round(100 * sum(hist[:9]) / n, 2), 'whitePct': round(100 * sum(hist[247:]) / n, 2)}

def blank(im):
    # Ignore subtitles and the player controls when checking the picture.
    w, h = im.size
    return ImageStat.Stat(im.crop((0, h // 10, w, h * 3 // 5)).convert('L')).stddev[0] < 2

SHOT_TIMEOUT_MS = 240_000
READY_TIMEOUT_MS = 90_000   # a dense set takes a while to build and draw once without a GPU, longer while another page is still drawing

async def main(a):
    ensure_three()
    out = pathlib.Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    w, h = map(int, (a.size or {'9:16': '360x640', '4:5': '384x480', '1:1': '480x480', '16:9': '640x360'}[a.aspect]).split('x')); errs, shots, lint, slow = [], [], [], []
    source = pathlib.Path(a.page).resolve()
    base = source.as_uri()
    # kit.js includes a commented usage example even on standalone canvas pages.
    player = re.search(r'(?m)^[ \t]*(?:(?:const|let|var)\s+\w+\s*=\s*)?(?:await\s+)?kit\.run\s*\(',
                       source.read_text(encoding='utf-8'))
    warnings, seen, plan, records = [], {}, [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        async def open_page(q):
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.add_init_script("""
                window.__vibePreview = true;
                addEventListener('webglcontextlost', () => window.__lost = true, true);
                // CSS animations (a caption's pop) run on the wall clock, not the clip's: end them at once, or a frozen view differs from shot to shot
                const still = new CSSStyleSheet(); still.replaceSync('*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important}');
                document.adoptedStyleSheets = [still];
            """)
            pg.on('pageerror', lambda e: errs.append(f'[{q}] PAGEERROR {e}'))
            pg.on('console', lambda m: errs.append(f'[{q}] {m.text}') if m.type == 'error' and 'GPU stall' not in m.text and 'Failed to load resource' not in m.text else
                  (lint.append(m.text[12:]) if m.text.startswith('[vibe-lint] ') and m.text[12:] not in lint else None))
            async def route(r):
                u = r.request.url; name = u.split('/')[-1].split('?')[0]
                if '/three' in u and (LOCAL / name).exists(): await r.fulfill(path=str(LOCAL / name), content_type='text/javascript')
                elif u.startswith('file:'): await r.continue_()
                else: await r.abort()
            await pg.route('**/*', route)
            await pg.goto(base + ('?' + q if q else ''), timeout=READY_TIMEOUT_MS)   # the first draw can hold up the load event
            await pg.wait_for_function('window.vibe?.ready' if player else 'document.querySelector("canvas")', timeout=READY_TIMEOUT_MS)
            await pg.evaluate('document.fonts.ready.then(()=>true)')
            await pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
            return pg
        async def capture(pg, q, path):
            # Software WebGL (SwiftShader, no GPU) draws heavy sets such as the rainy night slowly,
            # so allow far more than Playwright's 30 s default and say how long it took.
            t0 = time.monotonic()
            await pg.screenshot(path=str(path), timeout=SHOT_TIMEOUT_MS)
            took = time.monotonic() - t0
            if took > 10: slow.append(f'[{q}] screenshot took {took:.0f} s (software rendering?)')
            shots.append(path)
            renderer = await pg.evaluate("""() => { const gl = document.querySelector('canvas')?.getContext('webgl2'), x = gl && gl.getExtension('WEBGL_debug_renderer_info');
                return gl ? (x ? gl.getParameter(x.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER)) : 'none'; }""")
            lost, notes = await pg.evaluate("""() => [
                !!(window.__lost || window.vibe?.contextLost ||
                   document.querySelector('canvas')?.getContext('webgl2')?.isContextLost()),
                window.vibe?.inspectFrame?.() || []]""")
            if lost:
                errs.append(f'[{q}] WebGL context lost')
            with Image.open(path) as im:
                records.append({'view': q, 'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'size': list(im.size), 'renderer': renderer, **stats(im)})
                if blank(im) and not a.allow_blank:
                    errs.append(f'[{q}] blank picture (use --allow-blank for deliberate fades)')
                key = im.crop((0, h // 10, w, h * 3 // 5)).resize((64, 64)).tobytes()
                if key in seen and seen[key] != q:
                    warnings.append(f'[{q}] same picture as [{seen[key]}], check for freeze')
                seen[key] = q
            warnings.extend(f'[{q}] {note}' for note in notes)
        views = [v for v in a.views.split('|')] if a.views else ['']
        for i, q in enumerate(views):
            before = len(errs)
            pg = await open_page(q)
            if player and len(errs) == before and await pg.evaluate('!!(window.__lost || window.vibe.contextLost)'):
                print('WebGL context lost, retrying once:', q)
                await pg.close()
                pg = await open_page(q)
            await capture(pg, q, out / f'v{i}.png')
            if i == 0: plan = await pg.evaluate('window.vibe?.impactPlan?.() || []')
            if i == 0 and a.repeat:
                if 't=' not in q: warnings.append('--repeat needs a frozen view such as t=2: skipped')
                else:
                    first = records[-1]['sha256']; again = await open_page(q); await again.screenshot(path=str(out / 'repeat.png')); await again.close()
                    if hashlib.sha256((out / 'repeat.png').read_bytes()).hexdigest() != first: errs.append(f'[{q}] not deterministic: the same time gave two different pictures')
            if i == 0:
                for j, sel in enumerate([c for c in a.clicks.split(',') if c]):
                    await pg.click(sel)
                    await pg.wait_for_timeout(300)
                    await capture(pg, q + ' ' + sel, out / f'c{j}.png')
            await pg.close()
            for view in [v for v in a.passes.split(',') if v]:
                pass_q = (q + '&' if q else '') + 'view=' + view; pg = await open_page(pass_q); await capture(pg, pass_q, out / f'v{i}-{view}.png'); await pg.close()
        version = b.version
        await b.close()
    (out / 'measurements.json').write_text(json.dumps({'page': source.name, 'browser': version, 'pictures': records}, indent=1, ensure_ascii=False), encoding='utf-8')
    cols = min(4, len(shots))
    sheet = Image.new('RGB', (cols * w, ((len(shots) + cols - 1) // cols) * h))
    for i, shot in enumerate(shots):
        with Image.open(shot) as im:
            sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out / 'sheet.png')
    for note in slow:
        print('slow:', note)
    for warning in warnings:
        print('warning:', warning)
    for h in plan:   # which hits got the impact frame, and why (kit impact director)
        print(f"impact: t={h['t']} power={h['power']} beat={h['beat']} → {h['tier']} ({h['why']})")
    print('framing:', ('\n  - ' + '\n  - '.join(lint)) if lint else 'ok (30°, 180°, eyeline)')
    print('errors:', errs or 'none'); print('saved', len(shots), 'shots +', out / 'sheet.png')
    return int(bool(errs or (a.strict and (lint or warnings))))

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('out_dir')
ap.add_argument('--views', default=''); ap.add_argument('--clicks', default=''); ap.add_argument('--size'); ap.add_argument('--aspect', choices=['9:16', '4:5', '1:1', '16:9'], default='9:16')
ap.add_argument('--allow-blank', action='store_true')
ap.add_argument('--passes', default='', help='extra structure passes per view: wire, normals')
ap.add_argument('--repeat', action='store_true', help='draw the first frozen view twice and require identical pixels')
ap.add_argument('--strict', action='store_true', help='also fail on lint, frozen frames and layout warnings')
sys.exit(asyncio.run(main(ap.parse_args())))
