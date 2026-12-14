"""Inline assets/kit.js (and the Kanit caption font) into a page.

Usage: python3 build.py page.src.html out.html [--voices voices.js]
Markers in the page:
  /*@KIT*/    inside the module script — replaced by assets/kit.js (defines createKit); its /*@MODELS*/ gets assets/models/*.glb
  /*@VOICES*/ inside build() (optional) — replaced by the kit.voice(...) calls in --voices (scripts/voices.py), else nothing
  /*@FONTS*/  inside <style> (optional) — replaced by @font-face rules for Kanit 800 (Thai + Latin)
              embedded as data URIs, so captions and signs render the same offline and in MP4 renders.
"""
import argparse, base64, hashlib, json, pathlib, sys
from runtime import ROOT

root = ROOT / 'assets'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=pathlib.Path)
parser.add_argument('output', type=pathlib.Path)
parser.add_argument('--voices', type=pathlib.Path)
parser.add_argument('--plan', type=pathlib.Path, help='selected opening JSON')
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
if voices and '/*@VOICES*/' not in src:
    sys.exit('missing /*@VOICES*/ inside build()')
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
