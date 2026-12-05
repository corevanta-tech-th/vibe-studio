"""Put a built vibe-video page into this Remotion project (offline: three.js is served locally).

Usage: python3 prepare.py ../path/page.html [--audio track.wav] [--fps 30] [--aspect 9:16|4:5|1:1|16:9]
Then:  npm install && npx remotion studio src/index.ts      (preview)   ·   npx remotion render src/index.ts Vibe out/video.mp4
Tip: a ready soundtrack from the core pipeline (render.py --sfx writes <out>.sfx.wav / .mix.wav) can be passed as --audio.
"""
import argparse, json, pathlib, re, shutil, sys
here = pathlib.Path(__file__).resolve().parent; pub = here / 'public'; pub.mkdir(exist_ok=True)
ap = argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('--audio'); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', choices=['9:16', '4:5', '1:1', '16:9'], default='9:16')
a = ap.parse_args()
html = pathlib.Path(a.page).read_text()
m = re.search(r'const DUR = ([0-9.]+)', html) or re.search(r'duration:\s*([0-9.]+)', html)
if not m: sys.exit('prepare: could not find the clip duration (const DUR = …) in the page')
html = re.sub(r'https://cdn\.jsdelivr\.net/npm/three@[^"]+/build/three\.module\.js', './three.module.js', html)
(pub / 'page.html').write_text(html)
three = here / 'node_modules/three/build/three.module.js'
if three.exists(): shutil.copy(three, pub / 'three.module.js')
else: print('prepare: run npm install first so three.js can be served offline (the page will use the CDN otherwise)')
W, H = {'9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080), '16:9': (1920, 1080)}[a.aspect]
audio = None
if a.audio: audio = 'audio' + pathlib.Path(a.audio).suffix; shutil.copy(a.audio, pub / audio)
(pub / 'vibe.json').write_text(json.dumps({'page': 'page.html', 'duration': float(m.group(1)), 'fps': a.fps, 'audio': audio, 'width': W, 'height': H}))
print(f'ready: {float(m.group(1))} s at {a.fps} fps, {W}x{H}' + (f', audio {audio}' if audio else ''))
