"""Find and download openly licensed music / sound effects from Openverse (api.openverse.org), keeping the credit.

Usage:
  python3 openverse.py search "lofi chill" [--category music|sound_effect|podcast|audiobook] [--license cc0|by|by-sa|...]
                                           [--commercial] [--length short|medium|long] [-n 10]
  python3 openverse.py get <id> out_dir                  # downloads the file + <file>.credit.txt + <file>.json
  python3 openverse.py search ... --download out_dir     # take the first result

Then:  add it to a timeline as an asset: {"path": "out_dir/<file>.mp3", "licence": "<licence>", "attribution": "<credit line>", "source": "openverse"}
       (build_timeline.py --openverse does this for you and keeps the .credit.txt next to the file)
       In vibe-video: render.py page.html out.mp4 --sfx --music out_dir/<file>.mp3 --music-credit "$(cat out_dir/<file>.credit.txt)"

Rules this script follows:
  - Default filter is commercial-safe licences (--commercial): CC0, PDM, BY, BY-SA. Drop the flag only for personal use.
  - Every download writes the attribution line Openverse gives (title, creator, licence, link). Put it in the video
    description or end card for BY / BY-SA tracks. NC / ND licences are refused unless --allow-nc / --allow-nd.
  - Anonymous access is rate limited; set OPENVERSE_TOKEN for a registered token (docs.openverse.org).
Needs network access to api.openverse.org and the file host (freesound / jamendo / wikimedia). Standard library only.
"""
import argparse, json, os, pathlib, sys, urllib.parse, urllib.request

API = 'https://api.openverse.org/v1/audio/'

def call(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'vibe-studio/1.0 (+openverse.py)'})
    if os.environ.get('OPENVERSE_TOKEN'): req.add_header('Authorization', 'Bearer ' + os.environ['OPENVERSE_TOKEN'])
    with urllib.request.urlopen(req, timeout=30) as r: return r.read()

def credit(it):
    if it.get('attribution'): return it['attribution'].replace('\n', ' ').strip()
    lic = ('CC0' if it.get('license') == 'cc0' else f"CC {str(it.get('license', '')).upper()} {it.get('license_version', '')}").strip()
    return f"\"{it.get('title', 'Untitled')}\" by {it.get('creator', 'unknown')}, {lic} — {it.get('foreign_landing_url') or it.get('license_url', '')}"

def allowed(it, a):
    lic = str(it.get('license', '')).lower()
    if 'nc' in lic and not a.allow_nc: return False
    if 'nd' in lic and not a.allow_nd: return False
    return True

def search(a):
    q = {'q': a.query, 'page_size': max(1, min(a.n, 50))}
    if a.category: q['category'] = a.category
    if a.license: q['license'] = a.license
    elif a.commercial: q['license_type'] = 'commercial'
    if a.length: q['length'] = a.length
    url = API + '?' + urllib.parse.urlencode(q)
    if a.dry_run: print(url); return []
    data = json.loads(call(url)); res = [it for it in data.get('results', []) if allowed(it, a)]
    for i, it in enumerate(res):
        dur = (it.get('duration') or 0) / 1000
        print(f"{i + 1:2}. {it['id']}  {dur:6.1f}s  {it.get('license', '?'):6} {it.get('filetype') or '?':4}  {it.get('title', '')[:50]}  — {it.get('creator', '')}")
    if not res: print('no results (after licence filter)')
    return res

def get(it, out_dir):
    out = pathlib.Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    ext = (it.get('filetype') or pathlib.Path(urllib.parse.urlparse(it['url']).path).suffix.lstrip('.') or 'mp3').lower()
    safe = ''.join(c if c.isalnum() or c in ' -_' else '_' for c in (it.get('title') or it['id']))[:60].strip() or it['id']
    f = out / f'{safe}.{ext}'
    f.write_bytes(call(it['url']))
    pathlib.Path(str(f) + '.credit.txt').write_text(credit(it) + '\n')
    pathlib.Path(str(f) + '.json').write_text(json.dumps(it, indent=1, ensure_ascii=False))
    print('saved', f); print('credit:', credit(it))
    return f

ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
s = sub.add_parser('search'); s.add_argument('query'); s.add_argument('--category'); s.add_argument('--license'); s.add_argument('--commercial', action='store_true', default=True)
s.add_argument('--any-use', dest='commercial', action='store_false'); s.add_argument('--length'); s.add_argument('-n', type=int, default=10)
s.add_argument('--download'); s.add_argument('--dry-run', action='store_true'); s.add_argument('--allow-nc', action='store_true'); s.add_argument('--allow-nd', action='store_true')
g = sub.add_parser('get'); g.add_argument('id'); g.add_argument('out_dir'); g.add_argument('--allow-nc', action='store_true'); g.add_argument('--allow-nd', action='store_true')
a = ap.parse_args()
try:
    if a.cmd == 'search':
        res = search(a)
        if a.download and res: get(res[0], a.download)
    else:
        it = json.loads(call(API + urllib.parse.quote(a.id) + '/'))
        if not allowed(it, a): sys.exit(f"licence {it.get('license')} not allowed without --allow-nc/--allow-nd")
        get(it, a.out_dir)
except urllib.error.URLError as e:
    sys.exit(f'openverse: cannot reach the API or file host ({e}). This needs internet access to api.openverse.org.')
