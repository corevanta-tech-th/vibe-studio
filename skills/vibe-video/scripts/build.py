"""Inline assets/kit.js (and the Kanit caption font) into a page.

Usage: python3 build.py page.src.html out.html [--voices voices.js]
Markers in the page:
  /*@KIT*/    inside the module script — replaced by assets/kit.js (defines createKit); its /*@MODELS*/ gets assets/models/*.glb
  /*@VOICES*/ inside build() (optional) — replaced by the kit.voice(...) calls in --voices (scripts/voices.py), else nothing
  /*@FONTS*/  inside <style> (optional) — replaced by @font-face rules for Kanit 800 (Thai + Latin)
              embedded as data URIs, so captions and signs render the same offline and in MP4 renders.
"""
import base64, pathlib, sys

root = pathlib.Path(__file__).resolve().parent.parent / 'assets'
args = sys.argv[1:]; voices = ''
if '--voices' in args: i = args.index('--voices'); voices = pathlib.Path(args[i + 1]).read_text(); del args[i:i + 2]
src = pathlib.Path(args[0]).read_text()
if '/*@KIT*/' not in src:
    sys.exit('no /*@KIT*/ marker in ' + args[0])
out = src.replace('/*@KIT*/', (root / 'kit.js').read_text()).replace('/*@VOICES*/', voices)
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
pathlib.Path(args[1]).write_text(out)
print('built', args[1], f'({len(out)//1024} KB)')
