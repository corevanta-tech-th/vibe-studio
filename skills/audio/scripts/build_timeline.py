"""Brief (or vibe-video cues) → a complete timeline.json with every asset rendered to a file and measured.

Usage:
  python3 build_timeline.py brief.json work/                 # → work/timeline.json, work/assets/*.wav, work/lipsync/*.json
  python3 build_timeline.py --from-vibe clip.cues.json work/ [--lines lines.json]   # adapter for vibe-video renders

A brief is sugar over the timeline schema (references/synchronization.md). Any key is optional:
  {"duration": 20, "target": "shorts",
   "music":    {"mood": "tense", "tempo": 90, "sections": [{"start": 0, "energy": .4}, {"start": 12, "energy": .9}], "gain_db": 0}
               or {"path": "track.mp3", "licence": "cc-by", "attribution": "...", "source": "..."} or {"openverse": {"query": "lofi", "category": "music"}},
   "ambience": {"type": "city|forest|office|rain|wind", "variant": "night", "gain_db": 0},
   "voice":    [{"speaker": "aunt", "text": "เข้ามาก่อนจ้า!", "language": "th", "start": 9.85, "audio": "rec/aunt1.wav"},
                {"speaker": "hero", "text": "...", "start": 3.7, "tts": {"engine": "command", "command": "mytts --text {text} --out {out}"}}],
   "sfx":      [{"kind": "whoosh", "start": 4.5, "align": "peak", "gain_db": -2, "pan": -.3}, {"path": "door.wav", "start": 7, "category": "foley"}],
   "footsteps":[{"start": 2.0, "gait": "walk", "surface": "gravel"}, ...],
   "fades":    [{"type": "in", "start": 0, "dur": .5}, {"type": "out", "start": 19, "dur": 1}],
   "mix":      {"target": "shorts", "ducking": {"amount_db": -10}}}
Assets that already have "path" are measured, not regenerated. Original files are never modified.
"""
import argparse, json, pathlib, shutil, subprocess, sys
import numpy as np
import audiolib as A, engines as E

HERE = pathlib.Path(__file__).resolve().parent

def build(brief, work, lines_file=None):
    work = pathlib.Path(work); (work / 'assets').mkdir(parents=True, exist_ok=True); (work / 'lipsync').mkdir(exist_ok=True)
    dur = float(brief['duration']); assets, events = dict(brief.get('assets', {})), list(brief.get('events', []))
    mix = dict(brief.get('mix', {})); mix.setdefault('target', brief.get('target', 'shorts'))
    T = {'version': 1, 'duration': dur, 'sample_rate': A.SR, 'assets': assets, 'events': events, 'voice': [], 'mix': mix, 'fades': brief.get('fades', [])}
    n = [0]
    def add_asset(spec, prefix):
        n[0] += 1; k = f'{prefix}{n[0]:03d}'; assets[k] = spec; return k
    m = brief.get('music')
    if m:
        spec = {k: v for k, v in m.items() if k in ('path', 'licence', 'attribution', 'source', 'openverse')} or {'generate': {'engine': 'builtin', 'kind': 'music', 'duration': dur, **{k: v for k, v in m.items() if k in ('mood', 'moods', 'tempo', 'sections', 'energy', 'seed')}}}
        events.append({'asset': add_asset(spec, 'music'), 'start': m.get('start', 0), 'end': m.get('end', dur), 'category': 'music', 'gain_db': m.get('gain_db', 0), 'loop': True, 'fade_out': m.get('fade_out', 1.0), 'fade_in': m.get('fade_in', 0)})
    amb = brief.get('ambience')
    if amb:
        k = add_asset({'generate': {'engine': 'builtin', 'kind': 'ambience', 'duration': dur, **{x: amb[x] for x in ('type', 'variant', 'seed') if x in amb}}} if 'path' not in amb else {x: amb[x] for x in ('path', 'licence', 'attribution', 'source')}, 'amb')
        events.append({'asset': k, 'start': 0, 'end': dur, 'category': 'ambience', 'gain_db': amb.get('gain_db', 0), 'loop': True, 'fade_in': .4, 'fade_out': .6})
    for s in brief.get('sfx', []):
        spec = {x: s[x] for x in ('path', 'licence', 'attribution', 'source') if x in s} or {'generate': {'engine': s.get('engine', 'auto'), 'kind': s['kind'], **{x: s[x] for x in ('duration', 'seed', 'id', 'args') if x in s}}}
        events.append({'asset': add_asset(spec, 'sfx'), 'start': s['start'], 'category': s.get('category', 'sfx'), 'gain_db': s.get('gain_db', 0), 'align': s.get('align', 'start'),
                       'pan': s.get('pan', 0), 'sync': s.get('sync', s.get('align', 'start') != 'start')})
    steps = brief.get('footsteps', [])
    if steps:
        groups = {}
        for st in steps: groups.setdefault((st.get('gait', 'walk'), st.get('surface', 'stone')), []).append(st)
        for (gait, surf), lst in groups.items():
            takes, meta = E.get({'engine': 'auto', 'kind': 'footsteps', 'gait': gait, 'surface': surf, 'takes': 8}, work / 'cache')
            keys = []
            for i, x in enumerate(takes):
                p = A.save(work / 'assets' / f'step_{gait}_{surf}_{i}.wav', x); k = add_asset({'path': str(p), **meta, 'generated_by': {'kind': 'footsteps', 'gait': gait, 'surface': surf}}, 'step'); keys.append(k)
            rng = np.random.default_rng(5)
            for st in lst: events.append({'asset': keys[int(rng.integers(len(keys)))], 'start': st['start'], 'category': 'foley', 'gain_db': st.get('gain_db', rng.uniform(-1.5, 1)), 'align': 'onset', 'sync': True})
    # voices: recordings win; otherwise TTS spec; otherwise eSpeak draft in the line's language
    lines = list(brief.get('voice', []))
    if lines_file: lines += [{'speaker': L['who'], 'text': L.get('text', ''), 'start': L['t'], 'audio': L.get('audio'), 'language': L.get('language', 'th'),
                              'tts': {'engine': 'espeak', 'pitch': L.get('pitch', 50), 'rate': L.get('rate', 150)}} for L in A.load_json(lines_file)]
    for i, v in enumerate(lines, 1):
        if v.get('audio'): spec = {'path': v['audio'], 'licence': v.get('licence', 'own'), 'source': v.get('source', 'recording')}
        else: spec = {'tts': {'engine': 'espeak', 'language': v.get('language', 'th'), **(v.get('tts') or {}), 'text': v['text']}}
        k = add_asset(spec, f'vo_{v["speaker"]}_'); T['voice'].append({**v, 'asset': k})
        events.append({'asset': k, 'start': v['start'], 'category': 'voice', 'gain_db': v.get('gain_db', 0), 'align': 'start', 'speaker': v['speaker'], 'sync': True})
    # render everything that is not a file yet, then measure every asset
    for k, a in assets.items():
        if 'path' not in a:
            if 'openverse' in a:
                od = work / 'openverse'; q = a['openverse']
                r = subprocess.run([sys.executable, str(HERE / 'openverse.py'), 'search', q['query'], '--category', q.get('category', 'music'), '-n', '5', '--download', str(od)], capture_output=True, text=True)
                got = [p for p in od.glob('*') if p.suffix.lower() in ('.mp3', '.wav', '.ogg', '.flac', '.m4a')] if od.exists() else []
                if r.returncode or not got:
                    raise SystemExit(f'openverse: no download for {q["query"]!r} — {(r.stderr or r.stdout).strip()[:300]}\n'
                                     'Use a local file ("path") or the builtin music generator instead.')
                f = got[0]; a.update({'path': str(f), 'licence': json.loads(pathlib.Path(str(f) + '.json').read_text()).get('license', 'unknown'),
                                      'attribution': pathlib.Path(str(f) + '.credit.txt').read_text().strip(), 'source': 'openverse'})
            else:
                spec = a.get('generate') or a.get('tts'); x, meta = E.get(spec, work / 'cache')
                if isinstance(x, list): x = x[0]
                p = A.save(work / 'assets' / f'{k}.wav', x); a.update({'path': str(p), **{kk: meta[kk] for kk in ('engine', 'source', 'licence')}})
        a.setdefault('licence', 'own'); a.setdefault('source', a['path'])
        a['info'] = A.info(a['path'])
    for v in T['voice']:   # lip-sync data for animation tools (vibe-video kit.voice, game blendshapes, …)
        env = work / 'lipsync' / f'{v["asset"]}.json'
        subprocess.run([sys.executable, str(HERE / 'lipsync_envelope.py'), assets[v['asset']]['path'], str(env)], check=True, capture_output=True)
        v['lipsync'] = str(env); v['audio'] = assets[v['asset']]['path']
    errs = A.validate_timeline(T)
    if errs: raise SystemExit('timeline problems:\n  ' + '\n  '.join(errs))
    out = work / 'timeline.json'; out.write_text(json.dumps(T, indent=1, ensure_ascii=False))
    used = sorted({a.get('engine', 'file') for a in assets.values()})
    print(f'wrote {out}: {dur:.1f}s, {len(assets)} assets, {len(events)} events, {len(T["voice"])} voice lines, engines: {", ".join(used)}')
    return T

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('brief'); ap.add_argument('work')
    ap.add_argument('--from-vibe', action='store_true', help='brief is a vibe-video <clip>.cues.json (render.py --sfx writes it)')
    ap.add_argument('--lines', help='vibe-video lines.json (who, t, text, audio?) → voice lines')
    ap.add_argument('--voice-track', help='an already-mixed dialogue file that starts at 0 s (added as one voice line)')
    ap.add_argument('--target', help='platform preset or LUFS number (overrides the brief)')
    a = ap.parse_args()
    B = A.load_json(a.brief)
    if a.from_vibe:
        import from_vibe; B = from_vibe.to_brief(B)
    if a.voice_track: B.setdefault('voice', []).append({'speaker': 'dialogue', 'start': 0, 'audio': a.voice_track})
    if a.target: B['target'] = a.target if a.target in A.PLATFORMS else {'lufs': float(a.target), 'true_peak': -1.0}; B.setdefault('mix', {})['target'] = B['target']
    build(B, a.work, a.lines)
