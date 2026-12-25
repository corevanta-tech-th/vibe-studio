"""Pack a built clip page into ONE offline HTML file with a timeline: send it to someone, open it in Chrome, press Play.

Usage: python3 pack_preview.py page.html preview.html [--audio track.wav|mp3] [--title "…"]
- Three.js is inlined (no CDN) and web-font links are dropped, so the file works with no network. Kanit and the models are already inside a built page.
- --audio is re-encoded to a small mono-or-stereo MP3 (ffmpeg) and embedded. The audio element is the clock: while it plays, the page
  is drawn at audio.currentTime, so picture and sound cannot drift; dragging the timeline seeks both. Without --audio a wall clock is used.
- Every frame is a pure function of time, so scrubbing backward shows exactly the frame you saw going forward.
"""
import argparse, base64, pathlib, re, shutil, subprocess, sys, tempfile
from runtime import ADDON

CDN = re.compile(r'https://cdn\.jsdelivr\.net/npm/three@[^"\']+/build/three\.module\.js')
UI = r"""
<style>
#pv{position:fixed;left:0;right:0;bottom:0;z-index:99;display:flex;gap:10px;align-items:center;padding:10px 14px max(10px,env(safe-area-inset-bottom));
 background:linear-gradient(transparent,rgba(0,0,0,.72));font:600 14px system-ui,sans-serif;color:#fff}
#pv button{min-width:72px;min-height:44px;border:0;border-radius:22px;background:#fff;color:#111;font:inherit;cursor:pointer}
#pv button:focus-visible,#pv input:focus-visible{outline:3px solid #ffd23f;outline-offset:2px}
#pv input{flex:1;min-width:0;height:44px;accent-color:#ffd23f}#pv output{min-width:84px;text-align:right;font-variant-numeric:tabular-nums}
</style>
<div id="pv" role="group" aria-label="Preview controls"><button id="pv-go" type="button">Play</button>
<input id="pv-t" type="range" min="0" max="1" step="0.01" value="0" aria-label="Timeline"><output id="pv-o" aria-live="off">0.00 s</output></div>
<script>
(() => {
  const AUDIO = window.__PREVIEW_AUDIO, go = document.getElementById('pv-go'), bar = document.getElementById('pv-t'), out = document.getElementById('pv-o');
  const audio = AUDIO ? new Audio(AUDIO) : null; let T = 0, playing = false, wall = 0, dur = 0, V = null;
  const show = () => { V.setTime(T); bar.value = T; out.textContent = T.toFixed(2) + ' / ' + dur.toFixed(2) + ' s'; };
  const stop = () => { playing = false; go.textContent = T >= dur - .02 ? 'Replay' : 'Play'; audio && audio.pause(); };
  const tick = () => {
    if (playing) { T = audio ? audio.currentTime : (performance.now() - wall) / 1000; if (T >= dur - .01 || (audio && audio.ended)) { T = dur - .001; show(); stop(); } else show(); }
    requestAnimationFrame(tick);
  };
  go.onclick = () => {
    if (playing) return stop();
    if (T >= dur - .02) T = 0;
    playing = true; go.textContent = 'Pause'; wall = performance.now() - T * 1000;
    if (audio) { audio.currentTime = T; audio.play().catch(() => {}); }
  };
  bar.oninput = () => { T = +bar.value; wall = performance.now() - T * 1000; if (audio) audio.currentTime = T; show(); };
  const wait = () => window.vibe && window.vibe.ready ? (V = window.vibe, dur = V.duration, bar.max = dur, show(), tick()) : setTimeout(wait, 50);
  wait();
})();
</script>
"""

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page', type=pathlib.Path); ap.add_argument('out', type=pathlib.Path); ap.add_argument('--audio', type=pathlib.Path); ap.add_argument('--title')
    a = ap.parse_args()
    html = a.page.read_text(encoding='utf-8-sig')
    if not CDN.search(html): sys.exit('no Three.js CDN import found: pass a page built by build.py')
    three = ADDON / 'node_modules/three/build/three.module.min.js'
    if not three.is_file(): sys.exit(f'{three} is missing: run npm ci in {ADDON}')
    js = 'data:text/javascript;base64,' + base64.b64encode(three.read_bytes()).decode()
    html = CDN.sub(lambda m: js, html)
    html, hud = re.subn(r'<link[^>]+(?:fonts\.googleapis\.com|fonts\.gstatic\.com)[^>]*>', '', html)   # web fonts for the page's own HUD, which this file hides
    head = '<script>history.replaceState(null,"","?t=0")</script>'   # frozen clock: this file drives time itself
    if a.audio:
        ffmpeg = shutil.which('ffmpeg') or sys.exit('--audio needs ffmpeg on PATH')
        with tempfile.TemporaryDirectory() as tmp:
            mp3 = pathlib.Path(tmp) / 'a.mp3'
            subprocess.run([ffmpeg, '-y', '-loglevel', 'error', '-i', str(a.audio), '-c:a', 'libmp3lame', '-b:a', '96k', str(mp3)], check=True)
            head += '<script>window.__PREVIEW_AUDIO="data:audio/mpeg;base64,' + base64.b64encode(mp3.read_bytes()).decode() + '"</script>'
    if a.title: html = re.sub(r'<title>.*?</title>', lambda m: f'<title>{a.title}</title>', html, count=1, flags=re.S)
    html = html.replace('<head>', '<head>' + head, 1) if '<head>' in html else sys.exit('page has no <head>')
    html = html.replace('</body>', '<script>document.documentElement.classList.add("render")</script>' + UI + '</body>', 1)   # .render hides the page's own HUD
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes(html.encode('utf-8'))
    print('packed', a.out, f'({a.out.stat().st_size // 1024} KB){" with audio" if a.audio else ""}' + (f', dropped {hud} web-font link(s)' if hud else ''))

main()
