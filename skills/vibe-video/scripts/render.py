"""Render a built vibe-video page to an MP4 (frame by frame, no screen recording, no Remotion needed).

Usage:
  python3 render.py page.html out.mp4 [--fps 30] [--aspect 9:16|4:5|1:1|16:9] [--size 720x1280] [--out-size 1080x1920]
                    [--params "style=soft&rig=paper"] [--from 0] [--to <duration>]
                    [--audio voices.mp3] [--sfx] [--filter lanczos|neighbor]

--sfx  builds a soundtrack (scripts/soundtrack.py): music (--music file or procedural), scene ambience, whooshes on whip
       cuts, pops on narration captions, footsteps on every logged step, impacts on falls, a closing sting; uses earshot /
       sfxwright when installed; ducks under --audio voices; writes <out>.credits.txt.
--audio-skill <path>  with --sfx: the separate audio skill makes the soundtrack instead (timeline → mix → loudness
       target → QC report); voices from --lines lines.json or --audio. Needs no Three.js on its side.

How it works: opens page.html?render=1 in headless Chromium (software WebGL), waits for window.vibe
(set up by kit.run), then for every frame calls vibe.setTime(t), screenshots the page (canvas + HTML
captions, HUD hidden by the .render class) and pipes the JPEGs into ffmpeg (H.264, yuv420p, +AAC if --audio).

Speed: software WebGL is slow — roughly 0.3–1 s per frame at 720x1280. A 20 s clip at 30 fps ≈ 3–10 min.
For a quick look use --fps 12 --size 540x960 (the MP4 stays 540x960; add --out-size 1080x1920 to upscale). Retro styles: pass --filter neighbor to keep pixels sharp.
"""
import argparse, asyncio, pathlib, subprocess, sys, time
ASPECTS = {'9:16': ('720x1280', '1080x1920'), '4:5': ('768x960', '1080x1350'), '1:1': ('720x720', '1080x1080'), '16:9': ('1280x720', '1920x1080')}
from playwright.async_api import async_playwright

LOCAL = pathlib.Path('/tmp/three-local/node_modules/three/build')

def ensure_three():
    if not (LOCAL / 'three.module.js').exists():
        pathlib.Path('/tmp/three-local').mkdir(exist_ok=True)
        subprocess.run(['npm', 'i', 'three@0.170.0', '--silent'], cwd='/tmp/three-local', check=True)

async def main(a):
    ensure_three()
    vs, fs = ASPECTS[a.aspect]
    w, h = map(int, (a.size or vs).split('x'))
    # --out-size wins; else an explicit --size keeps its own size (fast, small preview); else the aspect's full size
    ow, oh = map(int, (a.out_size or a.size or fs).split('x'))
    url = pathlib.Path(a.page).resolve().as_uri() + '?render=1' + ('&' + a.params if a.params else '')
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        async def route(r):
            u = r.request.url; name = u.split('/')[-1].split('?')[0]
            if '/three' in u and (LOCAL / name).exists(): await r.fulfill(path=str(LOCAL / name), content_type='text/javascript')
            elif u.startswith('file:') or u.startswith('data:'): await r.continue_()
            else: await r.abort()
        await pg.route('**/*', route)
        await pg.goto(url)
        try:
            await pg.wait_for_function('window.vibe && window.vibe.ready', timeout=60000)
        except Exception:
            sys.exit('page never exposed window.vibe (does it call kit.run?) ' + '; '.join(errs))
        await pg.evaluate('document.fonts.ready.then(() => 1)')
        dur = await pg.evaluate('vibe.duration'); t0 = a.t_from; t1 = a.t_to if a.t_to is not None else dur
        audio = a.audio
        out_video = str(pathlib.Path(a.out).with_suffix('')) + '.video.mp4' if a.sfx else a.out
        n = max(1, round((t1 - t0) * a.fps))
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(a.fps), '-i', '-']
        if audio and not a.sfx: cmd += ['-ss', str(t0), '-i', audio]
        cmd += ['-vf', f'scale={ow}:{oh}:flags={a.filter}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
        if audio and not a.sfx: cmd += ['-c:a', 'aac', '-b:a', '192k', '-shortest']
        cmd += [out_video]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        start = time.time()
        for i in range(n):
            t = t0 + i / a.fps
            await pg.evaluate(f'vibe.setTime({t:.5f})')
            ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
            if i % max(1, a.fps) == 0:
                el = time.time() - start; eta = el / (i + 1) * (n - i - 1)
                print(f'frame {i + 1}/{n}  t={t:.2f}s  eta {eta:.0f}s', flush=True)
        ff.stdin.close(); ff.wait()
        if a.sfx:   # soundtrack from the shot cues + the footstep/impact events logged while the frames were drawn
            here = pathlib.Path(__file__).resolve().parent; base = str(pathlib.Path(a.out).with_suffix(''))
            cues = await pg.evaluate('JSON.stringify({duration: vibe.duration, mood: vibe.mood, scene: vibe.scene, cues: vibe.cues || [], events: vibe.events || []})')
            pathlib.Path(base + '.cues.json').write_text(cues)
            sfx = base + '.sfx.wav'
            if a.audio_skill:   # hand the timing data to the separate audio skill: it builds, mixes, masters and checks
                ask = pathlib.Path(a.audio_skill).expanduser().resolve(); sk = ask / 'scripts' if (ask / 'scripts').exists() else ask
                work = base + '.audio'
                cmd2 = [sys.executable, str(sk / 'build_timeline.py'), base + '.cues.json', work, '--from-vibe', '--target', a.target]
                if a.lines: cmd2 += ['--lines', a.lines]
                elif audio: cmd2 += ['--voice-track', audio]
                subprocess.run(cmd2, check=True)
                if a.music:
                    T = __import__('json').loads(pathlib.Path(work, 'timeline.json').read_text())
                    for k, v in T['assets'].items():
                        if k.startswith('music'): v.clear(); v.update({'path': a.music, 'licence': 'cc-by' if a.music_credit else 'own', 'attribution': a.music_credit, 'source': a.music})
                    pathlib.Path(work, 'timeline.json').write_text(__import__('json').dumps(T, indent=1, ensure_ascii=False))
                subprocess.run([sys.executable, str(sk / 'mix_audio.py'), work + '/timeline.json', sfx], check=True)
                subprocess.run([sys.executable, str(sk / 'check_audio.py'), sfx, '--timeline', work + '/timeline.json'])
                audio = None
            else:
                cmd2 = [sys.executable, str(here / 'soundtrack.py'), base + '.cues.json', sfx]
                if a.music: cmd2 += ['--music', a.music, '--music-credit', a.music_credit]
                subprocess.run(cmd2, check=True)
            track = sfx
            if audio:   # voices on top, soundtrack ducked under them
                track = base + '.mix.wav'
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', audio, '-i', sfx, '-filter_complex',
                                '[0]dynaudnorm=f=150:g=7:p=0.9,volume=1.8[v];[1]volume=0.4[s];[v]asplit[v1][v2];[s][v1]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=350[d];[v2][d]amix=inputs=2:normalize=0,alimiter=limit=0.95[m]',
                                '-map', '[m]', track], check=True)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out_video, '-ss', str(t0), '-i', track, '-map', '0:v', '-map', '1:a',
                            '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.out], check=True)
            pathlib.Path(out_video).unlink(missing_ok=True)
            cr = pathlib.Path(base + '.sfx.credits.txt')
            if cr.exists(): cr.replace(base + '.credits.txt')
            if a.audio_skill:
                subprocess.run([sys.executable, str(sk / 'export_audio.py'), sfx, base + '.credits-only.wav', '--timeline', work + '/timeline.json'], check=True)
                pathlib.Path(base + '.credits-only.wav').unlink(missing_ok=True)
                c = pathlib.Path(base + '.credits-only.credits.txt')
                if c.exists(): c.replace(base + '.credits.txt')
        await b.close()
    if errs: print('page errors:', errs)
    print('wrote', a.out, f'{n} frames, {n / a.fps:.1f}s', 'with audio' if (a.audio or a.sfx) else '')

ap = argparse.ArgumentParser()
ap.add_argument('page'); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--aspect', choices=list(ASPECTS), default='9:16', help='9:16 Shorts/Reels · 4:5 / 1:1 feed · 16:9 YouTube; sets default --size and --out-size')
ap.add_argument('--size', help='render viewport, default from --aspect (9:16 → 720x1280)'); ap.add_argument('--out-size', help='encoded size; default from --aspect (9:16 → 1080x1920), or --size when only --size is given')
ap.add_argument('--params', default=''); ap.add_argument('--from', dest='t_from', type=float, default=0); ap.add_argument('--to', dest='t_to', type=float)
ap.add_argument('--audio-skill', help='path to the audio skill: it builds, mixes and checks the soundtrack instead of soundtrack.py')
ap.add_argument('--lines', help='lines.json for --audio-skill (voice lines with timing)'); ap.add_argument('--target', default='shorts', help='loudness preset for --audio-skill')
ap.add_argument('--audio'); ap.add_argument('--sfx', action='store_true'); ap.add_argument('--music'); ap.add_argument('--music-credit', default=''); ap.add_argument('--filter', default='lanczos')
asyncio.run(main(ap.parse_args()))
