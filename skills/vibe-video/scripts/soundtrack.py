"""Synthesize a soundtrack (music loop + scene ambience + cut/caption SFX) from a page's cues — no audio assets needed.

Usage:
  python3 soundtrack.py cues.json out.wav            # cues.json = window.vibe export (render.py --sfx writes it for you)
  python3 soundtrack.py cues.json out.wav --no-music  /  --music-vol 0.6  /  --seed 3

cues.json: {"duration": 20, "mood": "light|tense|sad", "scene": {"name": "soi", "variant": "golden"},
            "cues": [{"t": 0, "type": "start"}, {"t": 9.5, "type": "cut", "whip": true}, {"t": 4, "type": "caption", "who": null}, ...]}

Layers:
  music    --music track.mp3 (e.g. from scripts/openverse.py, credits kept) or a procedural lo-fi loop by mood
  ambience by scene: soi/city traffic hum, forest birds + leaves, office air-con, canyon/site wind
  sfx      swish on cuts, whoosh on whip cuts, hit on shake shots, pop on narration captions, footsteps on every step a
           character takes, impact when one falls, a sting under the last line
  master   follows fade-in/out cues, ends with a short fade; writes <out>.credits.txt

Recorded sound effects: --sfx-lib <folder> (or VIBE_SFX_LIB) uses real recordings from a local library first, role by
role (scripts/sfxlib.py scan <folder> maps file names to roles once); roles with no file use the engines below.

SFX engines (picked automatically, best first; --engine forces one):
  earshot    code-made SFX bank (pip install "earshot @ git+https://github.com/Leonxlnx/earshot") — whooshes, pops, hits, stings
  sfxwright  procedural footsteps by surface (git clone https://github.com/m4bwav/sfxwright; set SFXWRIGHT=<path to sfx.py>
             or keep the clone in ~/sfxwright) — also checks picture/sound sync: sfx.py avsync --video out.mp4
  builtin    numpy synthesis in this file (always available)
"""
import argparse, json, os, pathlib, sys
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
ap = argparse.ArgumentParser()
ap.add_argument('cues'); ap.add_argument('out')
ap.add_argument('--no-music', action='store_true'); ap.add_argument('--music-vol', type=float, default=1.0)
ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--music', help='audio file to use as the music bed instead of the procedural loop')
ap.add_argument('--music-credit', default='', help='attribution line for --music (openverse.py prints it)')
ap.add_argument('--engine', choices=['auto', 'earshot', 'sfxwright', 'builtin'], default='auto')
ap.add_argument('--music-lib', default=os.environ.get('VIBE_MUSIC_LIB'), help='mood folders; --music takes precedence')
ap.add_argument('--sfx-lib', default=os.environ.get('VIBE_SFX_LIB') or None,
                help='folder(s) with recorded sound effects, each scanned by sfxlib.py (join several with ";" on Windows, ":" elsewhere); recorded files win per role')
a = ap.parse_args()
C = json.loads(pathlib.Path(a.cues).read_text(encoding='utf-8-sig')); dur = float(C['duration']); N = int(dur * SR) + SR // 2
rng = np.random.default_rng(a.seed); t = np.arange(N) / SR
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sfxlib                                                              # numpy only: library picks and per-hit variation
import foley                                                               # numpy only: synthesized footsteps (heel, roll, toe, surface)
lib = None
if a.sfx_lib:
    lib = sfxlib.Library(a.sfx_lib, SR, seed=a.seed)
    if lib.missing: print(f'sfx-lib: {len(lib.missing)} file(s) in sfx-library.json are missing, skipped (first: {lib.missing[0]})')
mood = C.get('mood', 'light'); scene = (C.get('scene') or {}).get('name', 'city'); variant = (C.get('scene') or {}).get('variant', 'day')

def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)
def place(buf, snd, at, gain=1.0):
    i = int(at * SR); j = min(len(buf), i + len(snd))
    if i < len(buf) and j > i: buf[i:j] += snd[:j - i] * gain
def place_peak(buf, snd, at, gain=1.0):   # line the loudest moment of a sound up with the picture event
    pk = int(np.argmax(np.abs(snd))); place(buf, snd[max(0, pk - int(at * SR)):], max(0, at - pk / SR), gain)
def note(f, d, decay=3.0, harm=(1, .35, .12)):
    tt = np.arange(int(d * SR)) / SR; env = np.exp(-tt * decay) * np.minimum(1, tt / .008)
    return env * sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bell(f, d, decay=2.6):   # struck bell: inharmonic partials that die at different rates, brightened by a fast-fading FM attack
    tt = np.arange(int(d * SR)) / SR; fm = 1.8 * np.exp(-tt * 9) * np.sin(2 * np.pi * f * 3.5 * tt)
    body = sum(g * np.exp(-tt * decay * k) * np.sin(2 * np.pi * f * r * tt + fm) for r, g, k in ((1, 1, 1), (2.76, .5, 1.6), (5.4, .26, 2.4), (8.93, .12, 3.4)))
    return body * np.minimum(1, tt / .003) * .7

# ---------------- music ----------------
music = np.zeros(N)
credits = []
def load_audio(path):
    import subprocess as sp
    raw = sp.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
import musiclib
rows = musiclib.plan(a.music_lib, C.get('cues', []), mood, dur, a.seed) if a.music_lib and not a.music and not a.no_music else []
if rows:
    music = musiclib.mix(rows, load_audio, N, SR) * a.music_vol
    credits.extend('Music: ' + row['file'] + ' ' + row['credit'] for row in rows)
elif a.music and not a.no_music:
    m = load_audio(a.music); reps = int(np.ceil(N / max(1, len(m)))); m = np.tile(m, reps)[:N]
    music = m / (np.max(np.abs(m)) or 1) * .35 * a.music_vol
    credits.append('Music: ' + (a.music_credit or a.music))
elif not a.no_music:
    P = {'light': (96, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], True),
         'tense': (84, [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], True),
         'sad':   (72, [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], False)}[mood if mood in ('light', 'tense', 'sad') else 'light']
    bpm, prog, drums = P; beat = 60 / bpm; bar = beat * 4
    kick = note(55, .35, 14, (1,)) * np.linspace(1.6, .6, int(.35 * SR)) ** 2
    hat = hp(rng.standard_normal(int(.05 * SR)), 7000) * np.exp(-np.arange(int(.05 * SR)) / SR * 90)
    b = 0; tt0 = 0.0
    while tt0 < dur:
        ch = prog[b % len(prog)]
        for m in ch: place(music, note(hz(m), bar * 1.05, 1.1, (1, .5, .2, .08)), tt0, .1)          # soft keys
        place(music, note(hz(ch[0] - 24), beat * 1.8, 2.2, (1, .3)), tt0, .22)                          # bass
        place(music, note(hz(ch[0] - 24), beat * 1.8, 2.2, (1, .3)), tt0 + beat * 2, .18)
        for k in range(8):                                                                               # little melody blips
            if rng.random() < .35: place(music, note(hz(ch[k % len(ch)] + 12), beat * .6, 6, (1, .2)), tt0 + k * beat / 2, .045)
        if drums:
            for k in range(4):
                if k in (0, 2): place(music, kick, tt0 + k * beat, .16)
                place(music, hat, tt0 + k * beat + beat / 2, .18)
        tt0 += bar; b += 1
    music = lp(music, 6000) * a.music_vol

# ---------------- ambience ----------------
amb = np.zeros(N); white = rng.standard_normal(N)
if scene in ('soi', 'city'):
    amb += lp(np.cumsum(white) / 300, 400) * .5 + bp(white, 200, 900) * .015                              # traffic rumble
    for _ in range(int(dur / 6)):                                                                          # distant scooter pass
        s0 = rng.uniform(0, dur); L = 2.5; tt = np.arange(int(L * SR)) / SR
        place(amb, np.sin(2 * np.pi * (90 + 40 * np.sin(tt * 2)) * tt) * np.sin(np.pi * tt / L) ** 2 * .03, s0)
elif scene == 'forest':
    amb += bp(white, 1500, 6000) * .01 * (1 + .5 * np.sin(2 * np.pi * .2 * t))
    for _ in range(int(dur * 1.2)):
        s0 = rng.uniform(0, dur); f0 = rng.uniform(2500, 4200); L = rng.uniform(.08, .2); tt = np.arange(int(L * SR)) / SR
        place(amb, np.sin(2 * np.pi * (f0 + 1800 * tt / L) * tt) * np.sin(np.pi * tt / L) * .05, s0)
elif scene == 'office':
    amb += lp(white, 300) * .03 + np.sin(2 * np.pi * 100 * t) * .004
else:                                                                                                       # canyon, site: wind
    amb += bp(white, 250, 1400) * .02 * (1.2 + np.sin(2 * np.pi * .13 * t) + .5 * np.sin(2 * np.pi * .31 * t))
bed = lib.take('amb.rain' if variant == 'rain' and lib.has('amb.rain') else 'amb.' + scene, ('night',) if variant == 'night' else ()) if lib else None
if bed is not None and len(bed) > SR // 2:                                                                  # recorded ambience: loop with crossfades
    bed = np.roll(bed, -int(rng.integers(len(bed))))                                                         # start somewhere new in the loop
    xf = min(SR // 2, len(bed) // 4); out = np.zeros(N); i = 0; ramp = np.linspace(0, 1, xf)
    while i < N:
        seg = bed.copy(); seg[:xf] *= ramp if i else 1; seg[-xf:] *= ramp[::-1]
        j = min(N, i + len(seg)); out[i:j] += seg[:j - i]; i += len(seg) - xf
    amb = out / (np.sqrt(np.mean(out ** 2)) or 1) * .03
if variant == 'night': amb *= .6
amb = hp(amb, 30, 4)                                                                                        # no DC drift from the random-walk rumble

# ---------------- sfx ----------------
import shutil, subprocess, tempfile
from scipy.io import wavfile
from scipy.signal import resample_poly
cache = pathlib.Path(tempfile.gettempdir()) / 'vibe_sfx_cache'; cache.mkdir(exist_ok=True)
def read_wav(path):
    sr, x = wavfile.read(path)
    x = x.astype(np.float32) / (np.iinfo(x.dtype).max if np.issubdtype(x.dtype, np.integer) else 1.0)
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = resample_poly(x, SR, sr).astype(np.float32)
    return x
have_earshot = a.engine in ('auto', 'earshot') and shutil.which('earshot')
sfxw = os.environ.get('SFXWRIGHT') or next((str(p) for p in [pathlib.Path(__file__).resolve().parents[2] / 'sfxwright/scripts/sfx.py', pathlib.Path.home() / 'sfxwright/skills/sfxwright/scripts/sfx.py',
        pathlib.Path('/home/claude/ext/sfxwright/skills/sfxwright/scripts/sfx.py')] if p.exists()), None)
have_sfxw = a.engine in ('auto', 'sfxwright') and sfxw
def earshot(sid, extra=()):
    f = cache / (sid.replace('/', '_') + '_' + '_'.join(extra).replace('-', '') + '.wav')
    if not f.exists(): subprocess.run(['earshot', 'sfx', 'render', sid, '-o', str(f), *extra], check=True, capture_output=True)
    return read_wav(str(f))
L = int(.38 * SR); tt = np.arange(L) / SR
B = {'whoosh': np.concatenate([bp(rng.standard_normal(L), 300 + 2500 * k / 8, 900 + 4000 * k / 8)[k * L // 8:(k + 1) * L // 8] for k in range(8)]) * np.sin(np.pi * tt / tt[-1]) ** 1.5,
     'hit': note(60, .5, 9, (1, .4)) * 1.4, 'swish': bp(rng.standard_normal(int(.18 * SR)), 1500, 6000) * np.sin(np.pi * np.arange(int(.18 * SR)) / int(.18 * SR)) ** 2, 'pop': note(1320, .07, 55, (1, .3)), 'impact': note(48, .7, 6, (1, .5, .2)) * 1.5 + bp(rng.standard_normal(int(.7 * SR)), 80, 900) * np.exp(-np.arange(int(.7 * SR)) / SR * 8) * .6,
     'sting': bell(hz(72), 1.1) + np.pad(bell(hz(79), .9), (int(.12 * SR), int(1.1 * SR)))[:int(1.1 * SR)]}
EAR = {'swish': ('swish/soft', []), 'whoosh': ('whoosh_fast/whip', ['--dur', '0.6', '--apex', '0.3']), 'hit': ('cut_hit/punch', []), 'pop': ('ui_pop/soft', []),
       'impact': ('impact/punch', ['--dur', '1.2']), 'sting': ('mallet/flourish', [])}
used = set()
# Every hit sounds a little different: recorded files are picked at random among those that fit (lib.take), and each
# hit, recorded or synthesized, gets its own small pitch and level change. Stings stay in tune with the music.
# Kept small on purpose (a third of a semitone, about 1 dB): enough that no two hits are identical, never enough to
# change what the sound is.
SPREAD = {'sting': (0, .5), 'pop': (.2, 1), 'step': (.25, 1)}               # kind: (± semitones, ± dB); the rest get (.35, 1)
def vary(x, kind): return sfxlib.vary(x, rng, *SPREAD.get(kind, (.35, 1)))
def strength(pw=1.0, tier=None):                                            # which recorded files fit how hard the hit is
    return 'light' if tier == 'light' or pw < .8 else 'heavy' if tier == 'frame' or pw >= 1.3 else ''
def sfx(kind, want=()):
    x = lib.take(kind, want) if lib else None
    if x is not None: used.add('library'); return vary(x, kind)
    if have_earshot:
        try: x = earshot(EAR[kind][0], EAR[kind][1]); used.add('earshot'); return vary(x, kind)
        except Exception as e: print('earshot failed for', kind, '-', e)
    used.add('builtin'); return vary(B[kind], kind)
SURF = {'soi': 'stone', 'city': 'stone', 'office': 'wood', 'forest': 'grass', 'canyon': 'gravel', 'site': 'gravel'}
surface = 'snow' if variant == 'snow' else SURF.get(scene, 'stone')
# Game-style footsteps: each step comes from a shuffled pool of takes for this surface (wet in the rain, walk or run),
# every take plays before any repeats and never twice in a row, the left and right foot differ slightly in tone,
# running lands harder than walking, and each step still gets its own small pitch and level change.
FOOT = {'walk': 1.0, 'run': 1.2}                                            # running lands harder
def step_sound(gait, who=None, bags={}, feet={}):
    side = feet[who] = 1 - feet.get(who, 0)                                 # alternate left / right per character
    if lib:
        x = lib.pick(sfxlib.relax(['step.' + surface, 'step'], ('wet' if variant == 'rain' else '!wet', gait)))
        if x is not None: used.add('library'); x = x * .7                  # recordings are peak-normalized, louder than the synthesized takes
    else: x = None
    if x is None:
        takes = steps.setdefault(gait, footsteps(gait)); bag = bags.get(gait)
        if not bag:
            bag = bags[gait] = [int(j) for j in rng.permutation(len(takes))]
        x = takes[bag.pop()]
    x = sfxlib.vary(x, rng, .25, 1) * FOOT.get(gait, 1.0)
    return sfxlib.vary(x, rng, .12, .5) if side else x * .93               # right foot a touch brighter, left a touch softer
def footsteps(gait):
    if have_sfxw:
        d = cache / f'steps_{surface}_{gait}'
        if not d.exists():
            subprocess.run([sys.executable, sfxw, 'synth', 'footstep', '--out', str(d), '--takes', '8', '--seed', '5',
                            '--param', f'surface={surface}', '--param', f'state={gait}', '--param', 'weight=0.5'], check=True, capture_output=True)
        takes = [read_wav(str(f)) for f in sorted(d.glob('*.wav'))]
        if takes: used.add('sfxwright'); return takes
    used.add('builtin')                                                     # heel then toe on this surface, wet in the rain
    return [x * .5 for x in foley.takes(surface, gait, variant == 'rain', 8, int(rng.integers(1 << 30)), SR)]
fx = np.zeros(N)
cues = C.get('cues', []); events = C.get('events', [])
caps = [c for c in cues if c['type'] == 'caption']
for c in cues:
    if c['type'] == 'cut' and c.get('whip'): place_peak(fx, sfx('whoosh'), c['t'], .45)
    elif c['type'] == 'cut' and c.get('black'): pass                      # the picture goes out in silence
    elif c['type'] == 'cut': place_peak(fx, sfx('swish'), c['t'], .3)   # light swish on every plain cut, peak on the cut
    if c['type'] in ('cut', 'start') and c.get('shake'): place_peak(fx, sfx('hit'), c['t'] + .02, .5)
    if c['type'] == 'caption' and not c.get('who'): place(fx, sfx('pop'), c['t'], .12)
if caps: place(fx, sfx('sting'), caps[-1]['t'] + .15, .22)
# VFX → sound (kit.vfx / mark / textPop / screen cues)
def noise_env(d, lo, hi, att=.02, rel=.3, crackle=0):
    n = int(d * SR); x = bp(rng.standard_normal(n), lo, hi); tt = np.arange(n) / SR
    env = np.minimum(1, tt / att) * np.minimum(1, (d - tt) / rel)
    if crackle: env *= (rng.random(n) < crackle * 40 / SR) * 6 + .35
    return x * np.clip(env, 0, 1)
REC = {'explosion': 'explosion', 'sparks': 'sparks', 'fire': 'fire', 'smoke': 'steam', 'steam': 'steam', 'spray': 'spray',
       'dust': 'dust', 'rain': 'rain', 'lightning': 'thunder', 'charge': 'charge', 'release': 'release'}   # vfx cue → recorded role
for c in cues:
    if c['type'] != 'vfx': continue
    n, d = c['name'], max(.2, float(c.get('dur') or 1))
    if lib and n in REC and lib.has(REC[n]):                                  # a recording of the real thing beats the synthesized one
        pw = min(2.5, max(.4, float(c.get('power') or 1)))
        x = vary(lib.take(REC[n], (strength(pw, c.get('tier')),)), REC[n]); used.add('library')
        if n in ('fire', 'smoke', 'steam', 'rain', 'charge'):                 # lasts as long as the effect, fades out at its end
            x = x[:int(d * SR)].copy(); f = min(len(x), int(.25 * SR)); x[-f:] *= np.linspace(1, 0, f)
            place(fx, x, c['t'], {'charge': .35, 'rain': .15}.get(n, .25))
        else:
            place_peak(fx, x, c['t'] + (.15 if n == 'release' else .02), {'explosion': .85, 'thunder': .7}.get(REC[n], .45) * (.8 + .2 * min(pw, 1.6)))
        continue
    # impact / explosion cues come from kit.impact(); planImpacts() tags each with a tier
    # ('frame' = the hit the director gave an impact frame, 'heavy', 'light') and a power — the sound scales with both
    pw = min(2.5, max(.4, float(c.get('power') or 1))); tier = c.get('tier', 'heavy')
    tg = {'frame': 1.0, 'heavy': .85, 'light': .6}.get(tier, .85) * (.75 + .25 * min(pw, 1.6))
    def boom(dur, f, decay, g): place(fx, lp(rng.standard_normal(int(dur * SR)), f) * np.exp(-np.arange(int(dur * SR)) / SR * decay) * 2.5, c['t'], g)
    hard = strength(pw, tier)
    if n == 'hush': continue                                                  # a hole in the music and ambience, cut at the master
    if n == 'explosion': place_peak(fx, sfx('impact', ('heavy',)), c['t'] + .03, .8 * tg); boom(2, 140, 2.2, .6 * tg)
    elif n == 'impact':
        place_peak(fx, sfx('impact', (hard,)), c['t'] + .02, .7 * tg); place_peak(fx, sfx('hit', (hard,)), c['t'] + .02, .5 * tg)
        place(fx, noise_env(.6, 2500, 9000, .005, .4, crackle=1), c['t'], .22 * tg)
        if tier == 'frame': boom(1.4, 120, 3, .55)                            # low body under the impact frame
    elif n == 'prehit':                                                       # short rising swell that lands on the hit
        tt = np.arange(int(d * SR)) / SR; sw = noise_env(d, 800, 6000, d * .9, .02) * (tt / d) ** 2
        place(fx, sw, c['t'], .35)
    elif n == 'sparks': place(fx, noise_env(.6, 2500, 9000, .005, .4, crackle=1), c['t'], .25)
    elif n == 'fire': place(fx, noise_env(d, 200, 3000, .3, .5, crackle=.6), c['t'], .22)
    elif n in ('smoke', 'steam'): place(fx, noise_env(d, 900, 5000, .2, .6), c['t'], .1 if n == 'smoke' else .14)
    elif n == 'spray': place(fx, noise_env(d, 600, 4000, .03, .3), c['t'], .25)
    elif n == 'thud':                                                         # low and dull, no ring: something heavy comes to rest
        place_peak(fx, sfx('impact', ('heavy',)), c['t'] + .01, .55 * tg); boom(.7, 110, 7, .6 * tg)
    elif n == 'rattle': place(fx, foley.rattle(d, int(rng.integers(1 << 30)), SR), c['t'], .3 * tg)
    elif n == 'dust': place_peak(fx, sfx('hit'), c['t'] + .02, .35); place(fx, noise_env(.8, 150, 1500, .01, .6), c['t'], .2)
    elif n == 'rain': place(fx, noise_env(d, 1200, 8000, .5, .5), c['t'], .12)
    elif n == 'confetti': place(fx, sfx('pop'), c['t'], .25); place(fx, sfx('sting'), c['t'] + .05, .2)
    elif n in ('mark', 'dizzy', 'textpop'): place(fx, sfx('pop'), c['t'], .22)
    elif n in ('flash', 'punch'): place_peak(fx, sfx('hit'), c['t'] + .02, .45)
    elif n == 'speed': place_peak(fx, sfx('whoosh'), c['t'] + .2, .35)
    elif n == 'lightning':                                                    # crack at the strike, rolling thunder after
        place(fx, noise_env(.35, 1500, 12000, .002, .3, crackle=2), c['t'], .5); place_peak(fx, sfx('hit'), c['t'] + .01, .5)
        place(fx, lp(rng.standard_normal(int(3 * SR)), 110) * np.exp(-np.arange(int(3 * SR)) / SR * 1.3) * 3, c['t'] + .25, .55)
    elif n == 'charge':                                                       # rising shimmer while the spell gathers
        tt = np.arange(int(d * SR)) / SR; f = 300 + 900 * (tt / d) ** 2
        place(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) * .5 + noise_env(d, 3000, 9000, d * .8, .05) * .6, c['t'], .3)
    elif n == 'release': place_peak(fx, sfx('whoosh'), c['t'] + .15, .5)
steps = {}
for e in events:
    if e['type'] == 'step':
        place(fx, step_sound(e.get('gait', 'walk'), e.get('who')), e['t'], .55)
    if e['type'] == 'impact': place(fx, sfx('impact', ('body', 'heavy')), e['t'], .6)   # a character falling

# ---------------- master ----------------
bed = np.ones(N)                                                            # kit.sound('hush'): out in 40 ms, back in .3 s; past 1 s a floor stays, true silence would read as a fault
for c in cues:
    if c['type'] == 'vfx' and c['name'] == 'hush':
        d = float(c.get('dur') or .4); bed = np.minimum(bed, np.interp(t, [c['t'] - .04, c['t'], c['t'] + d, c['t'] + d + .3], [1, .0 if d <= 1 else .15, .0 if d <= 1 else .15, 1]))
mix = (music + amb) * bed + fx
gain = np.ones(N)
for c in C.get('cues', []):
    i = int(c['t'] * SR)
    if c['type'] == 'fadein': j = i + int(c['dur'] * SR); gain[i:j] *= np.linspace(0, 1, max(1, j - i))[:len(gain[i:j])]
    if c['type'] == 'fadeout': j = i + int(c['dur'] * SR); gain[i:j] *= np.linspace(1, 0, max(1, j - i))[:len(gain[i:j])]; gain[j:] = 0
end = int(dur * SR); gain[max(0, end - SR // 3):end] *= np.linspace(1, 0, min(end, SR // 3)); gain[end:] = 0
mix = mix * gain; peak = np.max(np.abs(mix)) or 1; mix = mix / peak * .5                                  # leave headroom for voices
pcm = (np.clip(mix[:end], -1, 1) * 32767).astype(np.int16)
import wave
with wave.open(a.out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
if 'earshot' in used: credits.append('Sound effects: earshot SFX bank (https://github.com/Leonxlnx/earshot), code-made')
if 'sfxwright' in used: credits.append('Footsteps: sfxwright footstep recipe (https://github.com/m4bwav/sfxwright), procedural')
if lib and lib.used:
    lines, sfx_rows = lib.credits(); credits.extend(lines)
    pathlib.Path(a.out).with_suffix('.sfx-files.json').write_text(json.dumps(sfx_rows, indent=1, ensure_ascii=False), encoding='utf-8')
pathlib.Path(a.out).with_suffix('.music-files.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding='utf-8')
if 'builtin' in used or (not rows and not a.music): credits.append('Other sound: vibe-video procedural synthesis')
pathlib.Path(a.out).with_suffix('.credits.txt').write_text('\n'.join(credits) + '\n', encoding='utf-8')
print(f'wrote {a.out}: {dur:.1f}s, mood={mood}, scene={scene}/{variant}, {len(cues)} cues, {len(events)} events, engines: {", ".join(sorted(used)) or "-"}')
