"""Render a built vibe-video page to an MP4. The picture always comes from Remotion (assets/remotion-addon) on the GPU.

Usage:
  python3 render.py page.html out.mp4 [--fps 30|60] [--aspect 9:16|4:5|1:1|16:9] [--ss 2] [--mb 1] [--draft]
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
--target shorts|youtube|podcast|broadcast|game|master  loudness of the final track (default shorts: -14 LUFS, true peak
       -1 dBTP, two-pass ffmpeg loudnorm). Applied to every soundtrack render.py makes (--sfx, with or without --audio);
       the audio skill applies it itself. --no-loudness keeps the mix as it is (also skipped with --target master).
--ss   supersampling for smooth styles (2 = default, clean edges; 1 = faster). --draft: --ss 1, CRF 23, veryfast, JPEG q90 frames.
--mb   motion blur: N sub-frames per frame over a 180° shutter (1 = off, the default; 4–8 for a final; N× the render time).
       Each sub-frame also gets a sub-pixel offset, so edges improve too. Pixel styles (lowRes) are never blurred. --draft turns it off.
--concurrency N|auto  browser tabs rendering frames side by side (auto = half the CPU threads, 2 to 4; if a tab loses its
       WebGL context the render is retried once with 2). --browser <chrome>  use this Chrome / Chromium for both the sound pass
       and Remotion (also env VIBE_BROWSER) instead of downloading one. --gl angle|angle-egl|vulkan|swangle|swiftshader.

How it works: (1) with --sfx, headless Chromium steps the page once at a tiny size only to log the shot cues and the
footstep / impact events, and the soundtrack is built from them; (2) remotion-addon/prepare.py copies the page (+ track)
into Remotion and `npx remotion render` draws every frame on the GPU (remotion.config.ts: raw frames from Remotion's own
Chrome, else JPEG q100; H.264 CRF 14 medium, bt709). There is no other video path. First run installs the add-on (npm install
in assets/remotion-addon). render.py prints the "[vibe] WebGL renderer: …" line and warns when it is not a GPU (SwiftShader /
Basic Render Driver): that alone makes a render 10-100x slower (SKILL.md "Final master").
"""
import argparse, asyncio, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
from runtime import LOCAL, ensure_three
from verify_mp4 import verify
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
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'], **({'executable_path': a.browser} if a.browser else {}))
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

LOUDNESS = {'shorts': -14, 'youtube': -14, 'spotify': -14, 'podcast': -16, 'apple': -16, 'broadcast': -23, 'game': -18, 'master': None}

def loudness(track, out, target='shorts', tp=-1.0):
    """Two-pass EBU R 128 loudnorm to the platform target (same presets as the audio skill). Returns out, or track unchanged."""
    try: lufs = LOUDNESS[target] if target in LOUDNESS else float(target)
    except ValueError: sys.exit(f'--target {target!r}: use one of {", ".join(LOUDNESS)} or a number in LUFS')
    if lufs is None: return track
    spec = f'loudnorm=I={lufs}:TP={tp}:LRA=11'
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', track, '-af', spec + ':print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)
    if r.returncode or not m:
        print(f'loudness: could not measure {track}; keeping the mix as it is', flush=True); return track
    k = json.loads(m.group(0))
    if float(k['input_i']) < -70: return track   # silent track: nothing to normalise
    second = (f"{spec}:measured_I={k['input_i']}:measured_TP={k['input_tp']}:measured_LRA={k['input_lra']}"
              f":measured_thresh={k['input_thresh']}:offset={k['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', track, '-af', second, '-ar', '48000', out], check=True)
    print(f"loudness: {float(k['input_i']):.1f} LUFS -> {lufs} LUFS (true peak <= {tp} dBTP, target {target})", flush=True)
    return out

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
        if a.music_lib is not None: cmd += ['--music-lib', a.music_lib]
        if a.sfx_lib: cmd += ['--sfx-lib', a.sfx_lib]
        subprocess.run(cmd, check=True)
        report = pathlib.Path(base + '.sfx.music-files.json')
        if report.exists(): report.replace(base + '.music-files.json')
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
    if not a.audio_skill and not a.no_loudness:   # the audio skill already masters to its target
        track = loudness(track, base + '.master.wav', a.target)
    return track

SOFTWARE_GL = ('swiftshader', 'basic render', 'llvmpipe', 'software')

def auto_concurrency():
    """Half the CPU threads, 2 to 4: each tab is one WebGL context (~0.5 GB of VRAM at --ss 2) plus a share of the encoder."""
    return max(2, min(4, (os.cpu_count() or 4) // 2))

KEEP = re.compile(r'^(Rendered |Encoded |Bundling done|Stitching done|\+ |Slowest frames|  Frame |Render performance|  capture)|error|warn|timed out|💡', re.I)

def run_remotion(cmd, cwd, verbose):
    """Run `remotion render` with its verbose log, but print only progress, errors and the GPU line (all of it with --verbose).
    The rest is shown only if the render fails. Returns (exit code, whether a WebGL context was lost)."""
    proc = subprocess.Popen(cmd + ['--log=verbose'], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding='utf-8', errors='replace', bufsize=1)
    lost, gpu_seen, last_progress, hidden = False, set(), 0.0, []
    for line in proc.stdout:
        low = line.lower()
        if 'webgl context lost' in low: lost = True
        if verbose: print(line, end='', flush=True); continue
        if '[vibe] webgl renderer:' in low:
            name = line.split('WebGL renderer:', 1)[-1].strip()
            if name in gpu_seen: continue
            gpu_seen.add(name); print('[vibe] WebGL renderer:', name, flush=True)
            if any(k in name.lower() for k in SOFTWARE_GL):
                print('WARNING: Chrome is drawing on the CPU, not the GPU, so every frame is slow. Windows laptop: set Remotion\'s '
                      'chrome-headless-shell.exe to "High performance" in Settings > System > Display > Graphics; Linux with a GPU: '
                      '--gl angle-egl (SKILL.md "Final master").', flush=True)
            continue
        if line.startswith('[') or not KEEP.search(line):   # verbose detail: tabs, chrome, ffmpeg, bundler
            hidden.append(line); del hidden[:-60]; continue
        if line.startswith(('Rendered ', 'Encoded ')):
            now = time.monotonic()
            if now - last_progress < 3 and not re.search(r'(\d+)/\1\b', line): continue
            last_progress = now
        print(line, end='', flush=True)
    code = proc.wait()
    if code and not verbose: print('--- last log lines ---\n' + ''.join(hidden), flush=True)
    return code, lost

def remotion(a, track, dur):
    npx = shutil.which('npx') or sys.exit('render.py needs Node.js (npx) for Remotion')
    if not (ADDON / 'node_modules' / '@remotion' / 'cli').exists():
        print('installing the Remotion add-on (once)…', flush=True)
        subprocess.run([shutil.which('npm'), 'install', '--no-audit', '--no-fund'], cwd=ADDON, check=True)
    prep = [sys.executable, str(ADDON / 'prepare.py'), str(pathlib.Path(a.page).resolve()), '--fps', str(a.fps), '--aspect', a.aspect, '--ss', str(1 if a.draft else a.ss), '--mb', str(1 if a.draft else a.mb)]
    if track: prep += ['--audio', str(pathlib.Path(track).resolve())]
    if a.params: prep += ['--query', a.params]
    f0 = round(a.t_from * a.fps); f1 = round((a.t_to if a.t_to is not None else dur) * a.fps) - 1
    cmd = [npx, 'remotion', 'render', 'src/index.ts', 'Vibe', str(pathlib.Path(a.out).resolve()), f'--frames={f0}-{f1}']
    if a.browser: cmd.append('--browser-executable=' + str(pathlib.Path(a.browser).resolve()))
    if a.gl: cmd.append('--gl=' + a.gl)
    if a.draft: cmd += ['--crf=23', '--x264-preset=veryfast', '--image-format=jpeg', '--jpeg-quality=90']
    conc = auto_concurrency() if a.concurrency == 'auto' else int(a.concurrency)
    with tempfile.TemporaryDirectory(prefix='vibe-public-') as public:
        subprocess.run(prep + ['--public-dir', public], check=True, cwd=ADDON, env={**os.environ, 'PYTHONUTF8': '1'})
        t = time.monotonic()
        code, lost = run_remotion(cmd + ['--public-dir=' + public, f'--concurrency={conc}'], ADDON, a.verbose)
        if code and lost and conc > 2:   # not enough VRAM for that many tabs: the safe old setting
            print(f'WebGL context lost with {conc} tabs; rendering again with 2', flush=True)
            code, lost = run_remotion(cmd + ['--public-dir=' + public, '--concurrency=2'], ADDON, a.verbose)
        if code: sys.exit(f'remotion render failed (exit {code})')
        print(f'frames + encode: {time.monotonic() - t:.0f} s for {f1 - f0 + 1} frames with {conc} tabs', flush=True)

def main(a):
    os.environ['PYTHONUTF8'] = '1'  # children, including the standalone audio tools
    if pathlib.Path(a.out).exists() and not a.overwrite:   # a revision gets a new name, so the last good render is never lost
        sys.exit(f'{a.out} already exists: choose a new name (v2, v3 …) or pass --overwrite')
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
    f0 = round(a.t_from * a.fps); f1 = round((a.t_to if a.t_to is not None else dur) * a.fps) - 1
    problems, summary = verify(a.out, a.fps, a.aspect, frames=f1 - f0 + 1, audio=bool(track))
    print('wrote', a.out, '·', summary or 'checked')
    if problems: sys.exit('MP4 check failed:\n  - ' + '\n  - '.join(problems))

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', choices=ASPECTS, default='9:16', help='9:16 Shorts/Reels (1080x1920) · 4:5 / 1:1 feed · 16:9 YouTube (1920x1080)')
ap.add_argument('--ss', type=int, choices=[1, 2, 3], default=2, help='supersampling for smooth styles')
ap.add_argument('--mb', type=int, choices=range(1, 33), default=1, metavar='1-32', help='motion-blur sub-frames per frame (1 = off)')
ap.add_argument('--draft', action='store_true', help='fast full-size check: ss 1, CRF 23, JPEG frames')
ap.add_argument('--params', default=''); ap.add_argument('--from', dest='t_from', type=float, default=0); ap.add_argument('--to', dest='t_to', type=float)
ap.add_argument('--audio-skill', help='path to the audio skill: it builds, mixes and checks the soundtrack instead of soundtrack.py')
ap.add_argument('--lines', help='lines.json for --audio-skill (voice lines with timing)'); ap.add_argument('--target', default='shorts', help='loudness preset for the final track: shorts (-14 LUFS, default), youtube, podcast, broadcast, game, master, or a number in LUFS')
ap.add_argument('--no-loudness', action='store_true', help='keep the soundtrack at its mixed level (no loudness normalisation)')
ap.add_argument('--audio'); ap.add_argument('--sfx', action='store_true'); ap.add_argument('--music'); ap.add_argument('--music-credit', default='')
ap.add_argument('--music-lib', default=os.environ.get('VIBE_MUSIC_LIB'), help='mood folders; --music takes precedence')
ap.add_argument('--sfx-lib', default=os.environ.get('VIBE_SFX_LIB') or None, help='folder(s) of recorded sound effects (scripts/sfxlib.py scan), several joined with the path separator; used with --sfx')
ap.add_argument('--concurrency', default='auto', help='browser tabs rendering at once: a number, or auto (half the CPU threads, 2 to 4)')
ap.add_argument('--browser', default=os.environ.get('VIBE_BROWSER') or None, help='Chrome / Chromium to use instead of downloading one (sound pass and Remotion)')
ap.add_argument('--gl', choices=['angle', 'angle-egl', 'vulkan', 'swangle', 'swiftshader', 'egl'], help='WebGL backend for Remotion (default: angle, from remotion.config.ts)')
ap.add_argument('--overwrite', action='store_true', help='replace an existing output file (default: refuse)')
ap.add_argument('--verbose', action='store_true', help='print the whole Remotion log (browser logs, ffmpeg)')
main(ap.parse_args())
