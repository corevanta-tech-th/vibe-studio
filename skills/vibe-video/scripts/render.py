"""Render a built vibe-video page to an MP4. The picture always comes from Remotion (assets/remotion-addon) on the GPU.

Usage:
  python3 render.py page.html out.mp4 [--fps 30|60] [--aspect 9:16|4:5|1:1|16:9] [--ss 2] [--draft]
                    [--params "style=soft&rig=paper"] [--from 0] [--to <duration>]
                    [--audio voices.mp3] [--sfx] [--music track.mp3 --music-credit "…"]

--sfx  builds a soundtrack (scripts/soundtrack.py): music (--music file or procedural), scene ambience, whooshes on whip
       cuts, pops on narration captions, footsteps on every logged step, impacts on falls, a closing sting; uses earshot /
       sfxwright when installed; ducks under --audio voices; writes <out>.credits.txt.
--sfx-lib <folder>  with --sfx: real recorded sound effects from a local library (scripts/sfxlib.py), synthesized sound fills gaps;
       several folders joined with ';' (Windows) or ':' (macOS/Linux);
       writes <out>.sfx-files.json (file, role, source, licence) next to the credits.
--audio-skill <path>  with --sfx: the separate audio skill makes the soundtrack instead (timeline → mix → loudness
       target → QC report); voices from --lines lines.json or --audio.
--ss   supersampling for smooth styles (2 = default, clean edges; 1 = faster). --draft: --ss 1, CRF 23, veryfast, JPEG frames.

How it works: (1) with --sfx, headless Chromium steps the page once at a tiny size only to log the shot cues and the
footstep / impact events, and the soundtrack is built from them; (2) remotion-addon/prepare.py copies the page (+ track)
into Remotion and `npx remotion render` draws every frame on the GPU (remotion.config.ts: PNG frames, H.264 CRF 14 slow,
bt709). There is no other video path. First run installs the add-on (npm install in assets/remotion-addon).
The log line "[vibe] WebGL renderer: …" must name the GPU, not SwiftShader (SKILL.md "Final master").
"""
import argparse, asyncio, json, os, pathlib, re, shutil, subprocess, sys, tempfile
from runtime import LOCAL, ensure_three
ASPECTS = ['9:16', '4:5', '1:1', '16:9']
HERE = pathlib.Path(__file__).resolve().parent
ADDON = HERE.parent / 'assets' / 'remotion-addon'

async def collect_cues(a, t0, t1):
    """Step every frame of the page at a tiny size so poses log their footsteps and falls; no pixels are kept."""
    from playwright.async_api import async_playwright
    ensure_three()
    url = pathlib.Path(a.page).resolve().as_uri() + '?render=1&nodraw=1' + ('&' + a.params if a.params else '')
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 180, 'height': 320}, device_scale_factor=1)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        async def route(r):
            u = r.request.url; name = u.split('/')[-1].split('?')[0]
            if '/three' in u and (LOCAL / name).exists(): await r.fulfill(path=str(LOCAL / name), content_type='text/javascript')
            elif u.startswith('file:') or u.startswith('data:'): await r.continue_()
            else: await r.abort()
        await pg.route('**/*', route)
        await pg.add_init_script('window.__vibePreview = true')
        await pg.goto(url)
        try: await pg.wait_for_function('window.vibe && window.vibe.ready', timeout=60000)
        except Exception: sys.exit('page never exposed window.vibe (does it call kit.run?) ' + '; '.join(errs))
        dur = await pg.evaluate('vibe.duration'); t1 = dur if t1 is None else t1
        n = max(1, round((t1 - t0) * a.fps))
        await pg.evaluate(f'(() => {{ for (let i = 0; i < {n}; i++) vibe.setTime({t0} + i / {a.fps}); return 1; }})()')
        cues = await pg.evaluate('JSON.stringify({duration: vibe.duration, mood: vibe.mood, scene: vibe.scene, cues: vibe.cues || [], events: vibe.events || [], speech: vibe.speech || [], usesPsx: vibe.usesPsx})')
        if await pg.evaluate('!!vibe.contextLost'):
            sys.exit('WebGL context lost while collecting cues')
        await b.close()
    if errs: sys.exit('page errors: ' + '; '.join(errs))
    return cues, dur

def soundtrack(a, base, cues):
    pathlib.Path(base + '.cues.json').write_text(cues, encoding='utf-8')
    sfx = base + '.sfx.wav'; audio = a.audio; work = sk = None
    if a.audio_skill:   # hand the timing data to the separate audio skill: it builds, mixes, masters and checks
        ask = pathlib.Path(a.audio_skill).expanduser().resolve(); sk = ask / 'scripts' if (ask / 'scripts').exists() else ask
        work = base + '.audio'
        cmd = [sys.executable, str(sk / 'build_timeline.py'), base + '.cues.json', work, '--from-vibe', '--target', a.target]
        if a.lines: cmd += ['--lines', a.lines]
        elif audio: cmd += ['--voice-track', audio]
        subprocess.run(cmd, check=True)
        if a.music:
            T = json.loads(pathlib.Path(work, 'timeline.json').read_text(encoding='utf-8'))
            for k, v in T['assets'].items():
                if k.startswith('music'): v.clear(); v.update({'path': a.music, 'licence': 'cc-by' if a.music_credit else 'own', 'attribution': a.music_credit, 'source': a.music})
            pathlib.Path(work, 'timeline.json').write_text(json.dumps(T, indent=1, ensure_ascii=False), encoding='utf-8')
        subprocess.run([sys.executable, str(sk / 'mix_audio.py'), work + '/timeline.json', sfx], check=True)
        subprocess.run([sys.executable, str(sk / 'check_audio.py'), sfx, '--timeline', work + '/timeline.json'], check=True)
        audio = None
        if a.sfx_lib: print('note: --sfx-lib is used by soundtrack.py only; the audio skill picks its own sounds')
    else:
        cmd = [sys.executable, str(HERE / 'soundtrack.py'), base + '.cues.json', sfx]
        if a.music: cmd += ['--music', a.music, '--music-credit', a.music_credit]
        if a.sfx_lib: cmd += ['--sfx-lib', a.sfx_lib]
        subprocess.run(cmd, check=True)
        files = pathlib.Path(base + '.sfx.sfx-files.json')
        if files.exists(): files.replace(base + '.sfx-files.json')
    track = sfx
    if audio:   # voices on top, soundtrack ducked under them
        track = base + '.mix.wav'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', audio, '-i', sfx, '-filter_complex',
                        '[0]dynaudnorm=f=150:g=7:p=0.9,volume=1.8[v];[1]volume=0.4[s];[v]asplit[v1][v2];[s][v1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[d];[v2][d]amix=inputs=2:normalize=0,alimiter=limit=0.95[m]',
                        '-map', '[m]', track], check=True)
    cr = pathlib.Path(base + '.sfx.credits.txt')
    if cr.exists(): cr.replace(base + '.credits.txt')
    if a.audio_skill:
        subprocess.run([sys.executable, str(sk / 'export_audio.py'), sfx, base + '.credits-only.wav', '--timeline', work + '/timeline.json'], check=True)
        pathlib.Path(base + '.credits-only.wav').unlink(missing_ok=True)
        c = pathlib.Path(base + '.credits-only.credits.txt')
        if c.exists(): c.replace(base + '.credits.txt')
    metadata = json.loads(cues)
    if metadata.get('usesPsx'):
        with open(base + '.credits.txt', 'a', encoding='utf-8') as credits:
            credits.write('\n' + (HERE.parent / 'assets/models/LICENSE.txt').read_text(encoding='utf-8'))
    engines = sorted({s['engine'] for s in metadata.get('speech', [])})
    if engines:
        with open(base + '.credits.txt', 'a', encoding='utf-8') as credits:
            credits.write('\nDialogue tracks: ' + ', '.join(engines) + '\n')
    return track

def remotion(a, track, dur):
    npx = shutil.which('npx') or sys.exit('render.py needs Node.js (npx) for Remotion')
    if not (ADDON / 'node_modules' / '@remotion' / 'cli').exists():
        print('installing the Remotion add-on (once)…', flush=True)
        subprocess.run([shutil.which('npm'), 'install', '--no-audit', '--no-fund'], cwd=ADDON, check=True)
    prep = [sys.executable, str(ADDON / 'prepare.py'), str(pathlib.Path(a.page).resolve()), '--fps', str(a.fps), '--aspect', a.aspect, '--ss', str(1 if a.draft else a.ss)]
    if track: prep += ['--audio', str(pathlib.Path(track).resolve())]
    if a.params: prep += ['--query', a.params]
    f0 = round(a.t_from * a.fps); f1 = round((a.t_to if a.t_to is not None else dur) * a.fps) - 1
    cmd = [npx, 'remotion', 'render', 'src/index.ts', 'Vibe', str(pathlib.Path(a.out).resolve()), f'--frames={f0}-{f1}']
    if a.verbose: cmd.append('--log=verbose')
    if a.draft: cmd += ['--crf=23', '--x264-preset=veryfast', '--image-format=jpeg']
    with tempfile.TemporaryDirectory(prefix='vibe-public-') as public:
        subprocess.run(prep + ['--public-dir', public], check=True, cwd=ADDON, env={**os.environ, 'PYTHONUTF8': '1'})
        subprocess.run(cmd + ['--public-dir=' + public], check=True, cwd=ADDON)

def main(a):
    os.environ['PYTHONUTF8'] = '1'  # children, including the standalone audio tools
    pathlib.Path(a.out).resolve().parent.mkdir(parents=True, exist_ok=True)
    base = str(pathlib.Path(a.out).with_suffix('')); track, dur = a.audio, None
    if a.sfx:
        cues, dur = asyncio.run(collect_cues(a, a.t_from, a.t_to))
        track = soundtrack(a, base, cues)
    if dur is None:   # the clip length, for --frames
        html = pathlib.Path(a.page).read_text(encoding='utf-8')
        m = re.search(r'\bconst\s+DUR\s*=\s*([0-9.]+)', html) or re.search(r'\.run\(\s*\{\s*duration\s*:\s*([0-9.]+)', html) or re.search(r'duration:\s*([0-9.]+)', html)
        dur = float(m.group(1)) if m else sys.exit('could not find the clip duration (const DUR = …) in the page')
    remotion(a, track, dur)
    print('wrote', a.out, 'with audio' if track else '')

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', choices=ASPECTS, default='9:16', help='9:16 Shorts/Reels (1080x1920) · 4:5 / 1:1 feed · 16:9 YouTube (1920x1080)')
ap.add_argument('--ss', type=int, choices=[1, 2, 3], default=2, help='supersampling for smooth styles')
ap.add_argument('--draft', action='store_true', help='fast full-size check: ss 1, CRF 23, JPEG frames')
ap.add_argument('--params', default=''); ap.add_argument('--from', dest='t_from', type=float, default=0); ap.add_argument('--to', dest='t_to', type=float)
ap.add_argument('--audio-skill', help='path to the audio skill: it builds, mixes and checks the soundtrack instead of soundtrack.py')
ap.add_argument('--lines', help='lines.json for --audio-skill (voice lines with timing)'); ap.add_argument('--target', default='shorts', help='loudness preset for --audio-skill')
ap.add_argument('--audio'); ap.add_argument('--sfx', action='store_true'); ap.add_argument('--music'); ap.add_argument('--music-credit', default='')
ap.add_argument('--sfx-lib', default=os.environ.get('VIBE_SFX_LIB') or None, help='folder(s) of recorded sound effects (scripts/sfxlib.py scan), several joined with the path separator; used with --sfx')
ap.add_argument('--verbose', action='store_true', help='include browser logs and GPU name')
main(ap.parse_args())
