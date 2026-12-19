"""Inline assets/kit.js (and the Kanit caption font) into a page.

Usage: python3 build.py page.src.html out.html [--voices voices.js] [--copy copy.json] [--offline]
Markers in the page:
  /*@KIT*/    inside the module script — replaced by assets/kit.js (defines createKit); its /*@MODELS*/ gets assets/models/*.glb
  /*@VOICES*/ inside build() (optional) — replaced by the kit.voice(...) calls in --voices (scripts/voices.py), else nothing
  /*@COPY*/{…}/*@END*/  the clip's words as JSON (scripts/copydeck.py); --copy replaces them after checking keys, types and list lengths
  /*@FONTS*/  inside <style> (optional) — replaced by @font-face rules for Kanit 800 (Thai + Latin)
              embedded as data URIs, so captions and signs render the same offline and in MP4 renders.
  /*@ASSETS*/{"sky": "hdri:<id>", "road": "tex:<id>", "bench": "model:<id>"}   (optional) — CC0 assets from Poly Haven /
              ambientCG (or local files), downloaded once into the asset cache (scripts/cc0.py), processed and embedded.
              An asset that can't be fetched becomes null: the page warns and keeps the kit's own look.
              Credits go to <out>.credits.txt.
"""
import argparse, base64, hashlib, json, pathlib, re, sys
from runtime import ROOT
import copydeck

root = ROOT / 'assets'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=pathlib.Path)
parser.add_argument('output', type=pathlib.Path)
parser.add_argument('--voices', type=pathlib.Path)
parser.add_argument('--copy', type=pathlib.Path, help='JSON with replacement words for the page\'s /*@COPY*/ block')
parser.add_argument('--plan', type=pathlib.Path, help='selected opening JSON')
parser.add_argument('--offline', action='store_true', help='use only cached assets for /*@ASSETS*/, no downloads')
args = parser.parse_args()
voices = args.voices.read_text(encoding='utf-8-sig') if args.voices else ''
src = args.source.read_text(encoding='utf-8-sig')
if args.plan:
    if '/*@PLAN*/null' not in src:
        parser.error('missing /*@PLAN*/null in template')
    plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
    if not plan.get('hook', {}).get('text'):
        parser.error('plan needs a selected hook with text')
    src = src.replace('/*@PLAN*/null', json.dumps(plan).replace('<', r'\u003c'))
if args.copy:
    src = copydeck.apply(src, json.loads(args.copy.read_text(encoding='utf-8-sig')))
if voices and '/*@VOICES*/' not in src:
    sys.exit('missing /*@VOICES*/ inside build()')
m = re.search(r'/\*@ASSETS\*/\s*(\{[^{}]*\})', src)
if m:
    import cc0
    try:
        specs = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        sys.exit(f'/*@ASSETS*/ must be strict JSON {{"name": "hdri:<id>", ...}}: {e}')
    payloads, credits = {}, []
    for name, spec in specs.items():
        try:
            p = cc0.resolve(spec, base=args.source.parent, offline=args.offline)
            print('asset', name, '←', cc0.summary(p))
            payloads[name] = p; credits.append(p['credit'])
        except Exception as e:                       # offline-safe: keep building, the page falls back to the kit look
            print(f'warning: asset {name} ({spec}) not embedded: {e}', file=sys.stderr)
            payloads[name] = None
    blob = json.dumps(payloads, separators=(',', ':')).replace('<', r'\u003c')
    src = src[:m.start()] + blob + src[m.end():]
    if credits:
        all_cc0 = all('CC0' in p.get('licence', 'CC0') for p in payloads.values() if p)
        lines = ['Assets used in this clip' + (' (CC0, free for any use):' if all_cc0 else ' (keep this list with the clip: not all are CC0):')] + ['- ' + c for c in credits]
        if any('Poly Haven' in c for c in credits):
            lines.append('Powered by Poly Haven (polyhaven.com)')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.with_name(args.output.name + '.credits.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
if '/*@KIT*/' not in src:
    sys.exit('no /*@KIT*/ marker in ' + str(args.source))
kit = (root / 'kit.js').read_text(encoding='utf-8')
revision = hashlib.sha256(kit.encode()).hexdigest()[:16]
out = src.replace('/*@KIT*/', f'// vibe-kit {revision}\n' + kit).replace('/*@VOICES*/', voices)
# skinned GLB base meshes for rig 'psx' (assets/models/<name>.glb), embedded as base64 so the page works offline
models = {f.stem: base64.b64encode(f.read_bytes()).decode() for f in sorted((root / 'models').glob('*.glb'))}
out = out.replace('/*@MODELS*/{}', '{' + ','.join(f'"{k}":"{v}"' for k, v in models.items()) + '}')
if '/*@FONTS*/' in out:
    def face(file, rng):
        b64 = base64.b64encode((root / 'fonts' / file).read_bytes()).decode()
        return ("@font-face{font-family:'Kanit';font-style:normal;font-weight:700 900;font-display:block;"
                f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{rng}}}")
    css = face('kanit-thai-800-normal.woff2', 'U+0E01-0E5B,U+200C-200D,U+25CC') + \
          face('kanit-latin-800-normal.woff2', 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
    out = out.replace('/*@FONTS*/', css)
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(out, encoding='utf-8')
print('built', args.output, f'({len(out.encode())//1024} KB, kit {revision})')
