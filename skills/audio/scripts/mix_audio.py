"""timeline.json → one mastered stereo mix (+ optional stems and a level report).

Usage:
  python3 mix_audio.py work/timeline.json out.wav [--stems work/stems] [--target shorts|podcast|broadcast|game|master|-16]
                                                  [--no-duck] [--no-autolevel]

What it does, in order:
  1. auto-level: every event's asset is brought to its category's reference level first (voice -17 LUFS, music -22,
     ambience -30; short sounds by peak: sfx -10 dBFS, foley -14, ui -16), then the event's gain_db is applied. So balance
     does not depend on how loud each source file happened to be. --no-autolevel uses files as they are.
  2. places events: start/end, align (start | peak | onset → that moment lands on `start`), loop, fades, constant-power pan
  3. buses per category; ducking: music, ambience (and sfx a little) dip under the voice bus (mix.ducking.amount_db,
     default -10 dB music / -6 ambience / -3 sfx; 15 ms attack, 350 ms release)
  4. master: timeline fades, then loudness to the platform target and a true-peak limiter at the ceiling
Writes out.wav (24-bit 48 kHz stereo) and out.mix.json (levels per bus, gain changes, target reached).
"""
import argparse, json, pathlib
import numpy as np
from scipy.signal import lfilter
import audiolib as A

SR = A.SR
REF = {'voice': ('lufs', -17), 'music': ('lufs', -22), 'ambience': ('lufs', -30), 'sfx': ('peak', -10), 'foley': ('peak', -14), 'ui': ('peak', -16)}
DUCK = {'music': -10, 'ambience': -6, 'sfx': -3, 'foley': 0, 'ui': 0}

def level_gain(x, cat):
    mode, ref = REF.get(cat, ('peak', -6))
    if mode == 'lufs':
        l = A.lufs(x)
        if np.isfinite(l): return A.undb(ref - l)
    pk = np.max(np.abs(x)) if len(x) else 0
    return A.undb(ref) / pk if pk > 0 else 1.0

def envelope(x, attack=.015, release=.35):
    """Smoothed level of a bus (0..1-ish), fast up, slow down."""
    m = np.abs(A.mono(x)); a_a, a_r = np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR))
    up = lfilter([1 - a_a], [1, -a_a], m); return np.maximum(up, lfilter([1 - a_r], [1, -a_r], up))

def mix(T, autolevel=True, duck=True, target=None):
    dur = T['duration']; N = int(round(dur * SR)); buses = {c: np.zeros((N, 2)) for c in A.CATEGORIES}; cache = {}; log = []
    for e in T['events']:
        a = T['assets'][e['asset']]; cat = e.get('category', 'sfx')
        if e['asset'] not in cache: cache[e['asset']] = A.load(a['path'])
        x = cache[e['asset']]
        g = (level_gain(x, cat) if autolevel and e.get('autolevel', True) else 1.0) * A.undb(e.get('gain_db', 0))
        start = int(round(e['start'] * SR)); end = int(round(e['end'] * SR)) if e.get('end') is not None else None
        if e.get('loop') and end is not None and len(x):
            reps = int(np.ceil((end - start) / len(x))) + 1; xf = 2048
            parts = [x] + [A.fade(x, fin=xf / SR) for _ in range(reps - 1)]   # small crossfade-in on each repeat
            x = np.concatenate(parts)
        if end is not None: x = x[:max(0, end - start)]
        x = A.fade(x, e.get('fade_in', 0), e.get('fade_out', 0))
        al = e.get('align', 'start'); off = A.peak_index(x) if al == 'peak' else A.onset_index(x) if al == 'onset' else 0
        i0 = start - off
        if i0 < 0: x = x[-i0:]; i0 = 0
        x = A.pan(x, e.get('pan', 0)) if e.get('pan') else A.stereo(x)
        j = min(N, i0 + len(x))
        if j > i0: buses[cat][i0:j] += x[:j - i0] * g
        log.append({'asset': e['asset'], 'category': cat, 'at': round(i0 / SR, 4), 'gain_db': round(A.db(g), 2)})
    report = {'buses': {}}
    if duck and np.any(buses['voice']):
        d = (T.get('mix') or {}).get('ducking', {}); env = envelope(buses['voice'], d.get('attack', .015), d.get('release', .35))
        thr = A.undb(d.get('threshold_db', -40)); amt = np.clip(env / max(thr * 4, 1e-9), 0, 1)   # 0 = silence … 1 = speaking
        for c, base in DUCK.items():
            depth = d.get('amount_db', base) if c == 'music' else base * (d.get('amount_db', -10) / -10)
            if depth: buses[c] *= A.undb(depth * amt)[:, None]
        report['ducking'] = {'music_db': d.get('amount_db', -10), 'speaking_pct': round(float(np.mean(amt > .5)) * 100, 1)}
    for f in T.get('fades', []):                             # 'hush': music and ambience drop out, effects and voices stay
        if f['type'] == 'hush':
            lo = 0 if f['dur'] <= 1 else .15                 # past 1 s a floor stays: true silence would read as a fault
            h = np.interp(np.arange(N) / SR, [f['start'] - .04, f['start'], f['start'] + f['dur'], f['start'] + f['dur'] + .3], [1, lo, lo, 1])[:, None]
            buses['music'] *= h; buses['ambience'] *= h
    out = sum(buses.values())
    g = np.ones(N)                                           # timeline fades (fade from / to silence)
    for f in T.get('fades', []):
        i = int(f['start'] * SR); j = min(N, i + int(f['dur'] * SR))
        if f['type'] == 'in': g[:i] = 0; g[i:j] *= np.linspace(0, 1, max(1, j - i))[:j - i]
        if f['type'] == 'out': g[i:j] *= np.linspace(1, 0, max(1, j - i))[:j - i]; g[j:] = 0
    tail = min(N, int(.25 * SR)); g[N - tail:] *= np.linspace(1, 0, tail)
    out = A.hp(out * g[:, None], 20, 2)                       # DC / infrasound block before loudness and limiting
    lt, tp = (target if target is not None else A.target_of(T))
    out = A.normalize_loudness(out, lt, tp) if lt is not None else A.limit(out, tp)
    for c, b in buses.items():
        if np.any(b): report['buses'][c] = {'lufs': round(A.lufs(b), 1), 'peak_db': round(A.db(np.max(np.abs(b))), 1)}
    report.update({'duration': dur, 'target_lufs': lt, 'ceiling_dbtp': tp, 'lufs': round(A.lufs(out), 2), 'true_peak_db': round(A.true_peak_db(out), 2), 'events': log})
    return out, buses, report

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('timeline'); ap.add_argument('out')
    ap.add_argument('--stems'); ap.add_argument('--target'); ap.add_argument('--no-duck', action='store_true'); ap.add_argument('--no-autolevel', action='store_true')
    a = ap.parse_args(); T = A.load_json(a.timeline)
    errs = A.validate_timeline(T)
    if errs: raise SystemExit('timeline problems:\n  ' + '\n  '.join(errs))
    tgt = None
    if a.target: tgt = A.PLATFORMS[a.target] if a.target in A.PLATFORMS else (float(a.target), -1.0)
    out, buses, rep = mix(T, not a.no_autolevel, not a.no_duck, tgt)
    A.save(a.out, out)
    if a.stems:
        for c, b in buses.items():
            if np.any(b): A.save(pathlib.Path(a.stems) / f'{c}.wav', b)
    pathlib.Path(a.out).with_suffix('.mix.json').write_text(json.dumps(rep, indent=1))
    print(f"wrote {a.out}: {rep['duration']:.1f}s  {rep['lufs']} LUFS (target {rep['target_lufs']})  true peak {rep['true_peak_db']} dBTP  "
          'buses: ' + ', '.join(k + ' ' + str(v['lufs']) for k, v in rep['buses'].items()) + (f"  voice {rep['ducking']['speaking_pct']}% of the time" if 'ducking' in rep else ''))
