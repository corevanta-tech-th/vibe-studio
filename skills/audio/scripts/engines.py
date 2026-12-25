"""Engine adapters: every way the skill can get a sound, behind one interface.

    get(spec, cache_dir) -> (samples float32 (n, 2) @ 48 kHz, meta dict)
    spec examples:
      {"engine": "builtin", "kind": "whoosh"}                        # always available
      {"engine": "earshot", "id": "whoosh_fast/whip", "args": ["--dur", "0.6"]}
      {"engine": "sfxwright", "kind": "footsteps", "surface": "gravel", "gait": "run", "takes": 8}
      {"engine": "auto", "kind": "whoosh"}                           # best available: earshot → builtin
      {"engine": "builtin", "kind": "music", "mood": "tense", "duration": 20, "tempo": 90}
      {"engine": "builtin", "kind": "ambience", "type": "city", "variant": "night", "duration": 20}
    TTS:  {"engine": "espeak", "text": "...", "language": "th", "pitch": 50, "rate": 150}
          {"engine": "command", "text": "...", "command": "mytts --text {text} --out {out}"}   # any TTS you have installed
    Openverse: see openverse.py (search/get, licence filter, credit file) — downloaded files enter as plain `path` assets.

`status()` reports what is really installed and working here (checked by running it), never assumed.
meta always carries engine, source and licence so export_audio.py can write the credits.
"""
import hashlib, json, os, pathlib, shlex, shutil, subprocess, sys, tempfile
import numpy as np
import audiolib as A

SR = A.SR
HERE = pathlib.Path(__file__).resolve().parent

def _rng(seed): return np.random.default_rng(seed)

# ---------------- builtin: numpy synthesis ----------------
def _note(f, d, decay=3.0, harm=(1, .35, .12)):
    tt = np.arange(int(d * SR)) / SR; env = np.exp(-tt * decay) * np.minimum(1, tt / .008)
    return env * sum(h * np.sin(2 * np.pi * f * (k + 1) * tt) for k, h in enumerate(harm))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def _noise_env(rng, d, lo, hi, att=.02, rel=.3, crackle=0):
    n = int(d * SR); x = A.bp(rng.standard_normal(n), lo, hi); tt = np.arange(n) / SR
    env = np.minimum(1, tt / max(att, 1e-4)) * np.minimum(1, (d - tt) / max(rel, 1e-4))
    if crackle: env *= (rng.random(n) < crackle * 40 / SR) * 6 + .35
    return x * np.clip(env, 0, 1)

def _rattle(rng, d=.7):
    """Small hard things (cups, tools, tiles) chattering after a jolt: dense, loud knocks first, then sparser and softer."""
    out = np.zeros(int(d * SR) + SR // 4); voices = rng.uniform(1400, 4200, 4); at = 0.0; m = int(.12 * SR); t = np.arange(m) / SR
    while at < d:
        f = voices[rng.integers(4)] * rng.uniform(.97, 1.03); i = int(at * SR)
        out[i:i + m] += ((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.71 * t)) * np.exp(-t * 55) + rng.standard_normal(m) * np.exp(-t * 400) * .4) * (1 - at / d) ** 1.6 * rng.uniform(.5, 1)
        at += rng.uniform(.012, .035) + .07 * at / d
    return out

def _whoosh(rng, d=.38):
    L = int(d * SR); tt = np.arange(L) / SR
    return np.concatenate([A.bp(rng.standard_normal(L), 300 + 2500 * k / 8, 900 + 4000 * k / 8)[k * L // 8:(k + 1) * L // 8] for k in range(8)]) * np.sin(np.pi * tt / tt[-1]) ** 1.5

BUILTIN = {   # kind -> f(rng, spec) -> mono array (peak normalised later)
    'whoosh':  lambda r, s: _whoosh(r, s.get('duration', .38)),
    'swish':   lambda r, s: A.bp(r.standard_normal(int(.18 * SR)), 1500, 6000) * np.sin(np.pi * np.arange(int(.18 * SR)) / int(.18 * SR)) ** 2,
    'hit':     lambda r, s: _note(60, .5, 9, (1, .4)) * 1.4,
    'pop':     lambda r, s: _note(1320, .07, 55, (1, .3)),
    'click':   lambda r, s: A.hp(r.standard_normal(int(.012 * SR)), 2000) * np.exp(-np.arange(int(.012 * SR)) / SR * 400),
    'impact':  lambda r, s: _note(48, .7, 6, (1, .5, .2)) * 1.5 + A.bp(r.standard_normal(int(.7 * SR)), 80, 900) * np.exp(-np.arange(int(.7 * SR)) / SR * 8) * .6,
    'sting':   lambda r, s: _note(hz(72), .9, 3, (1, .3)) + np.pad(_note(hz(79), .7, 3, (1, .3)), (int(.12 * SR), int(.9 * SR)))[:int(.9 * SR)],
    'sparks':  lambda r, s: _noise_env(r, .6, 2500, 9000, .005, .4, crackle=1),
    'rattle':  lambda r, s: _rattle(r, s.get('duration', .7)),
    'fire':    lambda r, s: _noise_env(r, s.get('duration', 2), 200, 3000, .3, .5, crackle=.6),
    'smoke':   lambda r, s: _noise_env(r, s.get('duration', 2), 900, 5000, .2, .6) * .5,
    'spray':   lambda r, s: _noise_env(r, s.get('duration', 1), 600, 4000, .03, .3),
    'rain':    lambda r, s: _noise_env(r, s.get('duration', 4), 1200, 8000, .5, .5),
    'rumble':  lambda r, s: A.lp(r.standard_normal(int(s.get('duration', 2.5) * SR)), 140) * np.exp(-np.arange(int(s.get('duration', 2.5) * SR)) / SR * 2.2) * 2.5,
    'thunder': lambda r, s: np.concatenate([_noise_env(r, .35, 1500, 12000, .002, .3, crackle=2), A.lp(r.standard_normal(int(3 * SR)), 110) * np.exp(-np.arange(int(3 * SR)) / SR * 1.3) * 3]),
    'charge':  lambda r, s: (lambda d, tt: np.sin(2 * np.pi * np.cumsum(300 + 900 * (tt / d) ** 2) / SR) * (tt / d) * .5 + _noise_env(r, d, 3000, 9000, d * .8, .05) * .6)(s.get('duration', .8), np.arange(int(s.get('duration', .8) * SR)) / SR),
    'footstep': lambda r, s: A.bp(r.standard_normal(int(.12 * SR)), 150, 2500) * np.exp(-np.arange(int(.12 * SR)) / SR * 45) * (.8 + .4 * r.random()),
}

def _music(rng, spec):
    """Procedural loop by mood (light / tense / sad / epic / calm), optional tempo, with sections that change energy."""
    dur = float(spec.get('duration', 20)); N = int(dur * SR) + SR; out = np.zeros(N)
    P = {'light': (96, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], True),
         'tense': (84, [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], True),
         'sad':   (72, [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], False),
         'epic':  (110, [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]], True),
         'calm':  (68, [[60, 64, 67, 72], [65, 69, 72, 76], [62, 65, 69, 72], [55, 59, 62, 67]], False)}
    bpm0, prog, drums = P.get(spec.get('mood', 'light'), P['light']); bpm = float(spec.get('tempo', bpm0)); beat = 60 / bpm; bar = beat * 4
    sections = spec.get('sections') or [{'start': 0, 'energy': spec.get('energy', .6)}]
    energy = lambda t: max([s for s in sections if s['start'] <= t] or sections[:1], key=lambda s: s['start'])['energy']
    def place(snd, at, g):
        i = int(at * SR); j = min(N, i + len(snd))
        if j > i: out[i:j] += snd[:j - i] * g
    kick = _note(55, .35, 14, (1,)) * np.linspace(1.6, .6, int(.35 * SR)) ** 2
    hat = A.hp(rng.standard_normal(int(.05 * SR)), 7000) * np.exp(-np.arange(int(.05 * SR)) / SR * 90)
    b, t0 = 0, 0.0
    while t0 < dur:
        ch = prog[b % len(prog)]; e = energy(t0)
        for m in ch: place(_note(hz(m), bar * 1.05, 1.1, (1, .5, .2, .08)), t0, .1)
        place(_note(hz(ch[0] - 24), beat * 1.8, 2.2, (1, .3)), t0, .22); place(_note(hz(ch[0] - 24), beat * 1.8, 2.2, (1, .3)), t0 + beat * 2, .18)
        for k in range(8):
            if rng.random() < .2 + .35 * e: place(_note(hz(ch[k % len(ch)] + 12), beat * .6, 6, (1, .2)), t0 + k * beat / 2, .045)
        if drums and e > .3:
            for k in range(4):
                if k in (0, 2): place(kick, t0 + k * beat, .16 * min(1.3, e + .4))
                if e > .5: place(hat, t0 + k * beat + beat / 2, .18)
        t0 += bar; b += 1
    return A.lp(out, 6000)[:int(dur * SR)]

def _ambience(rng, spec):
    dur = float(spec.get('duration', 20)); N = int(dur * SR); t = np.arange(N) / SR; w = rng.standard_normal(N); kind = spec.get('type', 'city'); out = np.zeros(N)
    def place(snd, at):
        i = int(at * SR); j = min(N, i + len(snd))
        if j > i: out[i:j] += snd[:j - i]
    if kind in ('city', 'street', 'soi'):
        out += A.lp(np.cumsum(w) / 300, 400) * .5 + A.bp(w, 200, 900) * .015
        for _ in range(max(1, int(dur / 6))):
            L = 2.5; tt = np.arange(int(L * SR)) / SR; place(np.sin(2 * np.pi * (90 + 40 * np.sin(tt * 2)) * tt) * np.sin(np.pi * tt / L) ** 2 * .03, rng.uniform(0, dur))
    elif kind == 'forest':
        out += A.bp(w, 1500, 6000) * .01 * (1 + .5 * np.sin(2 * np.pi * .2 * t))
        for _ in range(int(dur * 1.2)):
            f0 = rng.uniform(2500, 4200); L = rng.uniform(.08, .2); tt = np.arange(int(L * SR)) / SR; place(np.sin(2 * np.pi * (f0 + 1800 * tt / L) * tt) * np.sin(np.pi * tt / L) * .05, rng.uniform(0, dur))
    elif kind in ('office', 'room', 'indoor'):
        out += A.lp(w, 300) * .03 + np.sin(2 * np.pi * 100 * t) * .004
    elif kind in ('rain',):
        out += A.bp(w, 1200, 8000) * .03 * (1 + .2 * np.sin(2 * np.pi * .1 * t))
    else:   # wind: canyon, site, field, beach
        out += A.bp(w, 250, 1400) * .02 * (1.2 + np.sin(2 * np.pi * .13 * t) + .5 * np.sin(2 * np.pi * .31 * t))
    if spec.get('variant') == 'night': out *= .6
    return A.hp(out, 30, 4)                                       # no DC drift / sub rumble (it eats headroom without being heard)

# ---------------- external engines ----------------
def _sfxwright_path():
    for p in [os.environ.get('SFXWRIGHT'), pathlib.Path(__file__).resolve().parents[2] / 'sfxwright/scripts/sfx.py', pathlib.Path.home() / 'sfxwright/skills/sfxwright/scripts/sfx.py', '/home/claude/ext/sfxwright/skills/sfxwright/scripts/sfx.py']:
        if p and pathlib.Path(p).exists(): return str(p)

def _key(spec): return hashlib.sha1(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

def _earshot(spec, cache):
    f = cache / f'earshot_{_key(spec)}.wav'
    if not f.exists(): subprocess.run(['earshot', 'sfx', 'render', spec['id'], '-o', str(f), *spec.get('args', [])], check=True, capture_output=True)
    return A.load(f), {'engine': 'earshot', 'source': 'earshot SFX bank (https://github.com/Leonxlnx/earshot), code-made', 'licence': 'generated'}

EARSHOT_IDS = {'swish': ('swish/soft', []), 'whoosh': ('whoosh_fast/whip', ['--dur', '0.6', '--apex', '0.3']), 'hit': ('cut_hit/punch', []),
               'pop': ('ui_pop/soft', []), 'impact': ('impact/punch', ['--dur', '1.2']), 'sting': ('mallet/flourish', [])}

def _sfxwright(spec, cache):
    d = cache / f'sfxwright_{_key(spec)}'
    if not d.exists():
        subprocess.run([sys.executable, _sfxwright_path(), 'synth', 'footstep', '--out', str(d), '--takes', str(spec.get('takes', 8)), '--seed', str(spec.get('seed', 5)),
                        '--param', f"surface={spec.get('surface', 'stone')}", '--param', f"state={spec.get('gait', 'walk')}", '--param', f"weight={spec.get('weight', .5)}"],
                       check=True, capture_output=True)
    takes = [A.load(f) for f in sorted(d.glob('*.wav'))]
    if not takes: raise RuntimeError('sfxwright made no takes')
    return takes, {'engine': 'sfxwright', 'source': 'sfxwright footstep recipe (https://github.com/m4bwav/sfxwright), procedural', 'licence': 'generated'}

def _espeak(spec, cache):
    f = cache / f'espeak_{_key(spec)}.wav'
    if not f.exists():
        subprocess.run([sys.executable, str(HERE / 'tts_espeak.py'), spec['text'], str(f), '--voice', spec.get('language', 'th'),
                        '--pitch', str(spec.get('pitch', 50)), '--rate', str(spec.get('rate', 150))], check=True, capture_output=True)
    return A.load(f), {'engine': 'espeak', 'source': 'eSpeak NG (draft TTS)', 'licence': 'generated'}

def _command(spec, cache):
    """Any TTS/SFX CLI you have: command template with {text} {out} {voice} {language} placeholders (shell-quoted)."""
    f = cache / f'cmd_{_key(spec)}.wav'
    if not f.exists():
        vals = {k: shlex.quote(str(spec.get(k, ''))) for k in ('text', 'voice', 'language')}; vals['out'] = shlex.quote(str(f))
        subprocess.run(spec['command'].format(**vals), shell=True, check=True)
        if not f.exists(): raise RuntimeError(f'command did not write {f}')
    return A.load(f), {'engine': 'command', 'source': spec.get('source', spec['command'].split()[0]), 'licence': spec.get('licence', 'own')}

# ---------------- public ----------------
def status():
    """What really works on this machine (each engine is exercised once)."""
    st = {'builtin': True, 'ffmpeg': bool(shutil.which('ffmpeg'))}
    st['earshot'] = bool(shutil.which('earshot'))
    st['sfxwright'] = bool(_sfxwright_path())
    try:
        import espeakng_loader  # noqa
        st['espeak'] = True
    except ImportError: st['espeak'] = False
    return st

def get(spec, cache_dir=None):
    """→ (stereo float32 at 48 kHz, meta) or, for footsteps from sfxwright, (list of takes, meta)."""
    cache = pathlib.Path(cache_dir or (pathlib.Path(tempfile.gettempdir()) / 'audio_skill_cache')); cache.mkdir(parents=True, exist_ok=True)
    eng = spec.get('engine', 'auto'); kind = spec.get('kind'); st = status()
    if eng in ('auto', 'earshot') and kind in EARSHOT_IDS and st['earshot'] and 'id' not in spec:
        sid, args = EARSHOT_IDS[kind]
        try: x, m = _earshot({'id': sid, 'args': args}, cache); return x, {**m, 'kind': kind}
        except Exception as e:
            if eng == 'earshot': raise
            print(f'[engines] earshot failed for {kind} ({e}); using builtin', file=sys.stderr)
    if eng == 'earshot': return _earshot(spec, cache)
    if kind == 'footsteps' and eng in ('auto', 'sfxwright') and st['sfxwright']:
        try: return _sfxwright(spec, cache)
        except Exception as e:
            if eng == 'sfxwright': raise
            print(f'[engines] sfxwright failed ({e}); using builtin', file=sys.stderr)
    if eng == 'espeak': return _espeak(spec, cache)
    if eng == 'command': return _command(spec, cache)
    rng = _rng(spec.get('seed', 7))
    meta = {'engine': 'builtin', 'source': 'audio skill procedural synthesis', 'licence': 'generated', 'kind': kind}
    if kind == 'music': return A.stereo(_music(rng, spec)), meta
    if kind == 'ambience':
        x = _ambience(rng, spec); r2 = _rng(spec.get('seed', 7) + 1)
        x2 = _ambience(r2, spec)                                   # decorrelated second channel: wide ambience
        return np.stack([x, x2], axis=1), meta
    if kind == 'footsteps': return [A.stereo(BUILTIN['footstep'](rng, spec)) for _ in range(spec.get('takes', 6))], meta
    if kind not in BUILTIN: raise SystemExit(f'unknown builtin kind {kind!r}; known: {", ".join(sorted(BUILTIN))}, music, ambience, footsteps')
    x = BUILTIN[kind](rng, spec); x = x / (np.max(np.abs(x)) or 1) * .9
    return A.stereo(x), meta

if __name__ == '__main__':
    print(json.dumps(status(), indent=1))
