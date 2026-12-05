"""Encode the mix for its destination, write the credits, optionally mux into a video.

Usage:
  python3 export_audio.py mix.wav out.m4a  [--timeline work/timeline.json]            # → out.m4a + out.credits.txt
  python3 export_audio.py mix.wav out.mp3  --bitrate 320k
  python3 export_audio.py mix.wav final.mp4 --video silent.mp4 [--timeline ...]       # replace/add the video's audio
Formats by extension: .wav (24-bit PCM) .flac .mp3 .m4a/.aac (AAC) .ogg/.opus (Opus) .mp4/.mov (with --video).
Credits: every asset in the timeline that is not your own or generated is listed with its licence and attribution line
(CC BY / BY-SA need it in the description or end card). Assets without attribution where the licence needs one stop the
export unless --allow-missing-credits.
"""
import argparse, json, pathlib, subprocess, sys
import audiolib as A

CODEC = {'.mp3': ['-c:a', 'libmp3lame'], '.m4a': ['-c:a', 'aac'], '.aac': ['-c:a', 'aac'], '.ogg': ['-c:a', 'libopus'], '.opus': ['-c:a', 'libopus'],
         '.flac': ['-c:a', 'flac'], '.wav': ['-c:a', 'pcm_s24le'], '.mp4': ['-c:a', 'aac'], '.mov': ['-c:a', 'aac']}

def credits(T, allow_missing=False):
    lines, missing, engines = [], [], set()
    for k, a in T.get('assets', {}).items():
        lic = str(a.get('licence', 'own')).lower()
        if lic in ('own',): continue
        if lic == 'generated': engines.add(a.get('source', a.get('engine', 'generated'))); continue
        if lic not in ('cc0', 'pdm') and not a.get('attribution'): missing.append(k); continue
        lines.append(f"{a.get('attribution') or a.get('source', k)}  [{lic.upper()}]")
    if missing and not allow_missing: raise SystemExit('no attribution for: ' + ', '.join(missing) + ' (add "attribution" to those assets, or --allow-missing-credits)')
    out = sorted(set(lines))
    if engines: out.append('Generated sound: ' + '; '.join(sorted(engines)))
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('mix'); ap.add_argument('out'); ap.add_argument('--timeline'); ap.add_argument('--video')
    ap.add_argument('--bitrate', default='256k'); ap.add_argument('--allow-missing-credits', action='store_true')
    a = ap.parse_args(); ext = pathlib.Path(a.out).suffix.lower()
    if ext not in CODEC: raise SystemExit(f'unknown format {ext}; use one of {", ".join(CODEC)}')
    if ext in ('.mp4', '.mov') and not a.video: raise SystemExit('a video container needs --video picture.mp4')
    A.need_ffmpeg()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    if a.video: cmd += ['-i', a.video, '-i', a.mix, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-shortest']
    else: cmd += ['-i', a.mix]
    cmd += CODEC[ext] + (['-b:a', a.bitrate] if ext not in ('.wav', '.flac') else []) + (['-ar', '48000'] if ext != '.wav' else []) + (['-movflags', '+faststart'] if ext in ('.mp4', '.mov', '.m4a') else [])
    subprocess.run(cmd + [a.out], check=True)
    if a.timeline:
        c = credits(A.load_json(a.timeline), a.allow_missing_credits)
        if c: pathlib.Path(a.out).with_suffix('.credits.txt').write_text('\n'.join(c) + '\n'); print('credits:', *c, sep='\n  ')
    i = A.info(a.out) if ext not in ('.mp4', '.mov') else None
    print(f'wrote {a.out}' + (f": {i['duration']} s, {i['lufs']} LUFS, true peak {i['true_peak_db']} dBTP" if i else ''))
