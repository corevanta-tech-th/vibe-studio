"""Put a built vibe-video page into this Remotion project (offline: three.js is served locally).

Usage: python3 prepare.py ../path/page.html [--audio track.wav] [--fps 30|60] [--aspect 9:16|4:5|1:1|16:9] [--ss 2] [--mb 1] [--query 'style=soft&rig=psx']
  --query: extra page parameters (style, rig, ...) the page reads from its URL
  --ss: supersampling for smooth styles (2 = render 2x each way and average: clean edges; 1 = draft)
  --mb: motion-blur sub-frames per frame (1 = off; 4-8 for a final; a 180° shutter = half a frame; cost grows with N)
Then:  npm install && npx remotion studio src/index.ts      (preview)   ·   npx remotion render src/index.ts Vibe out/video.mp4
Tip: a ready soundtrack from the core pipeline (render.py --sfx writes <out>.sfx.wav / .mix.wav) can be passed as --audio.
"""
import argparse, json, pathlib, re, shutil, sys
here = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('--audio'); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', choices=['9:16', '4:5', '1:1', '16:9'], default='9:16'); ap.add_argument('--ss', type=int, choices=[1, 2, 3], default=2); ap.add_argument('--mb', type=int, choices=range(1, 33), default=1, metavar='1-32'); ap.add_argument('--query', default='')
ap.add_argument('--public-dir', type=pathlib.Path, default=here / 'public')
a = ap.parse_args()
pub = a.public_dir
pub.mkdir(exist_ok=True, parents=True)
html = pathlib.Path(a.page).read_text(encoding='utf-8')
m = re.search(r'\bconst\s+DUR\s*=\s*([0-9.]+)', html) or re.search(r'\.run\(\s*\{\s*duration\s*:\s*([0-9.]+)', html) or re.search(r'duration:\s*([0-9.]+)', html)
if not m: sys.exit('prepare: could not find the clip duration (const DUR = …) in the page')
html = re.sub(r'https://cdn\.jsdelivr\.net/npm/three@[^"]+/build/three\.module\.js', './three.module.js', html)
(pub / 'page.html').write_text(html, encoding='utf-8')
three = here / 'node_modules/three/build/three.module.js'
if three.exists(): shutil.copy(three, pub / 'three.module.js')
else: sys.exit('prepare: run npm ci in remotion-addon first')
W, H = {'9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080), '16:9': (1920, 1080)}[a.aspect]
audio = None
if a.audio: audio = 'audio' + pathlib.Path(a.audio).suffix; shutil.copy(a.audio, pub / audio)
(pub / 'vibe.json').write_text(json.dumps({'page': 'page.html', 'duration': float(m.group(1)), 'fps': a.fps, 'audio': audio, 'width': W, 'height': H, 'ss': a.ss, 'mb': a.mb, 'query': a.query.lstrip('?&')}))
print(f'ready: {float(m.group(1))} s at {a.fps} fps, {W}x{H}, supersampling {a.ss}x' + (f', motion blur {a.mb} sub-frames' if a.mb > 1 else '') + (f', audio {audio}' if audio else ''))
