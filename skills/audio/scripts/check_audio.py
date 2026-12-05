"""Quality control before export: clipping, peaks, loudness vs target, silence, duration and sync offsets.

Usage:
  python3 check_audio.py mix.wav [--target shorts] [--timeline work/timeline.json] [--video final.mp4] [--json report.json]
Exit code 0 = pass, 1 = at least one FAIL (warnings do not fail).

Checks
  clipping      samples at or above 0 dBFS (FAIL if any)
  true peak     4× oversampled peak vs the target ceiling (FAIL above it)
  loudness      integrated LUFS vs target ±1 LU (FAIL outside ±2, WARN outside ±1); loudness range for information
  silence       leading / trailing silence and the longest gap inside (< -60 dBFS for > 2 s → WARN)
  duration      vs the timeline (FAIL if off by > 50 ms), vs the video's duration (FAIL if off by > 100 ms)
  sync          every timeline event marked sync (voice lines, aligned sfx, footsteps): cross-correlates the asset against
                the mix around its planned time and reports the offset (FAIL > 40 ms, WARN > 20 ms)
  av sync       with --video and sfxwright installed: sfxwright avsync on the final file (picture motion vs sound onsets)
"""
import argparse, json, pathlib, subprocess, sys
import numpy as np
import audiolib as A, engines as E
from scipy.signal import correlate

SR = A.SR

def silences(x, thr_db=-60, min_s=.0):
    m = np.abs(A.mono(x)); w = int(.05 * SR); env = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, mode='same'))
    quiet = env < A.undb(thr_db); runs = []; i = 0; n = len(quiet)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) / SR >= min_s: runs.append((i / SR, j / SR))
            i = j
        else: i += 1
    return runs

def sync_offset(mixx, asset, planned_i, align, search=.08):
    """Where does the asset's (aligned) content sit in the mix, relative to the plan? Returns seconds (+ = late)."""
    off = A.peak_index(asset) if align == 'peak' else A.onset_index(asset) if align == 'onset' else 0
    seg = A.mono(asset)[max(0, off - int(.05 * SR)): off + int(.25 * SR)]
    if not len(seg) or np.max(np.abs(seg)) == 0: return None
    c = planned_i - min(off, int(.05 * SR)); s = int(search * SR)
    a, b = max(0, c - s), min(len(mixx), c + s + len(seg))
    win = A.mono(mixx)[a:b]
    if len(win) < len(seg): return None
    r = correlate(win, seg, mode='valid')
    local = np.sqrt(np.convolve(win ** 2, np.ones(len(seg)), mode='valid')) * np.linalg.norm(seg)
    rn = np.abs(r) / np.maximum(local, 1e-12); k = int(np.argmax(rn))
    if rn[k] < .12: return None                    # masked by louder sounds at that moment: not measurable, not an error
    return (a + k - c) / SR

def check(path, target=None, timeline=None, video=None):
    x = A.load(path); res = []
    def add(name, status, value, note=''): res.append({'check': name, 'status': status, 'value': value, 'note': note})
    T = A.load_json(timeline) if timeline else None
    lt, tp = target if target else (A.target_of(T) if T else A.PLATFORMS['shorts'])
    clip = int(np.sum(np.abs(x) >= .9999)); add('clipping', 'FAIL' if clip else 'PASS', clip, 'samples at 0 dBFS')
    pk = A.db(np.max(np.abs(x))); tpk = A.true_peak_db(x)
    add('sample peak', 'PASS' if pk <= 0 else 'FAIL', round(pk, 2), 'dBFS')
    add('true peak', 'PASS' if tpk <= tp + .1 else 'FAIL', round(tpk, 2), f'ceiling {tp} dBTP')
    l = A.lufs(x)
    if lt is not None:
        d = abs(l - lt); add('loudness', 'PASS' if d <= 1 else 'WARN' if d <= 2 else 'FAIL', round(l, 2), f'target {lt} LUFS ±1')
    else: add('loudness', 'INFO', round(l, 2), 'no target (master)')
    add('loudness range', 'INFO', round(A.lra(x), 1), 'LU')
    dur = len(x) / SR; sil = silences(x)
    lead = sil[0][1] if sil and sil[0][0] == 0 else 0; trail = dur - sil[-1][0] if sil and sil[-1][1] >= dur - 1e-3 else 0
    inner = [b - a for a, b in sil if a > 0 and b < dur - 1e-3]
    add('leading silence', 'WARN' if lead > .5 else 'PASS', round(lead, 2), 's')
    add('trailing silence', 'WARN' if trail > 1.5 else 'PASS', round(trail, 2), 's (a short tail fade is normal)')
    add('longest gap', 'WARN' if inner and max(inner) > 2 else 'PASS', round(max(inner), 2) if inner else 0, 's below -60 dBFS')
    if T:
        dd = abs(dur - T['duration']); add('duration vs timeline', 'PASS' if dd <= .05 else 'FAIL', round(dur, 3), f'timeline {T["duration"]} s')
        offs = []
        short = [e for e in T['events'] if e.get('category') not in ('music', 'ambience')]
        for e in T['events']:
            if not e.get('sync'): continue
            if any(o is not e and abs(o['start'] - e['start']) < .1 for o in short): continue   # stacked sounds: offset not separable
            a = A.load(T['assets'][e['asset']]['path']); o = sync_offset(x, a, int(round(e['start'] * SR)), e.get('align', 'start'))
            if o is not None: offs.append((e, o))
        if offs:
            worst = max(offs, key=lambda p: abs(p[1])); w = abs(worst[1]) * 1000
            add('sync', 'PASS' if w <= 20 else 'WARN' if w <= 40 else 'FAIL', round(w, 1),
                f'worst of {len(offs)} measurable synced events: {worst[0]["asset"]} @ {worst[0]["start"]} s (ms off)')
    if video:
        p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,duration', '-of', 'json', video], capture_output=True, text=True)
        j = json.loads(p.stdout or '{}'); vd = [float(s['duration']) for s in j.get('streams', []) if s.get('codec_type') == 'video' and s.get('duration')]
        if vd: add('duration vs video', 'PASS' if abs(dur - vd[0]) <= .1 else 'FAIL', round(dur, 3), f'video {vd[0]:.3f} s')
        sw = E._sfxwright_path()
        if sw:
            r = subprocess.run([sys.executable, sw, 'avsync', '--video', video], capture_output=True, text=True)
            add('av sync (sfxwright)', 'INFO' if r.returncode == 0 else 'WARN', (r.stdout or r.stderr).strip().splitlines()[-1][:160] if (r.stdout or r.stderr) else '', 'picture vs sound onsets')
        else: add('av sync (sfxwright)', 'SKIP', '', 'sfxwright not installed')
    return res

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('audio'); ap.add_argument('--target'); ap.add_argument('--timeline'); ap.add_argument('--video'); ap.add_argument('--json')
    a = ap.parse_args()
    tgt = (A.PLATFORMS[a.target] if a.target in A.PLATFORMS else (float(a.target), -1.0)) if a.target else None
    res = check(a.audio, tgt, a.timeline, a.video)
    for r in res: print(f"{r['status']:5} {r['check']:22} {r['value']!s:>10}  {r['note']}")
    if a.json: pathlib.Path(a.json).write_text(json.dumps(res, indent=1))
    fails = [r for r in res if r['status'] == 'FAIL']
    print('RESULT:', 'FAIL (' + ', '.join(r['check'] for r in fails) + ')' if fails else 'PASS'); sys.exit(1 if fails else 0)
