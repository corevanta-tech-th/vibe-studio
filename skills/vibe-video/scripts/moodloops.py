"""Built-in background music by mood, made in code: one looped groove for each mood, changed on the cut where a shot asks for another.

The same file sits in skills/vibe-video/scripts and skills/audio/scripts, because each skill also works on its own; tests/test_sound.py
fails when the two differ. numpy and scipy only.
"""
import numpy as np
from scipy.signal import butter, sosfilt

# mood: beats a minute, one chord a bar (MIDI notes), groove
MOODS = {'light':  (96, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], 'lofi'),
         'calm':   (68, [[60, 64, 67, 72], [65, 69, 72, 76], [62, 65, 69, 72], [55, 59, 62, 67]], None),
         'tense':  (84, [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], 'lofi'),
         'sad':    (72, [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], None),
         'epic':   (110, [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]], 'lofi'),
         'action': (132, [[57, 60, 64], [57, 60, 64], [53, 57, 60], [55, 59, 62]], 'drive'),
         'fun':    (118, [[60, 64, 67], [65, 69, 72], [62, 65, 69], [67, 71, 74]], 'bounce')}
ALIAS = {'tension': 'tense'}


def known(mood):
    """The mood to play. One that has no music is said aloud and becomes 'light', never swapped in silence."""
    m = ALIAS.get(str(mood).lower(), str(mood).lower())
    if m not in MOODS:
        print(f"no built-in music for mood '{mood}': playing 'light'. Moods: {', '.join(MOODS)}")
        m = 'light'
    return m


def runs(cues, default, seconds):
    """[(start, end, mood)] from the shot cues: a shot without a mood goes back to the clip's own, equal moods in a row are one run."""
    at = {0.0: default}
    for c in cues:
        if c.get('type') in ('start', 'cut') and 0 <= c['t'] < seconds:
            at[float(c['t'])] = c.get('mood') or default
    name = {mood: known(mood) for mood in dict.fromkeys(at.values())}
    out = []
    for t, mood in sorted(at.items()):
        if not out or name[mood] != out[-1][1]:
            out.append((t, name[mood]))
    return [(t, out[i + 1][0] if i + 1 < len(out) else seconds, m) for i, (t, m) in enumerate(out)]


def note(f, d, sr, decay=3.0, harm=(1, .35, .12)):
    t = np.arange(int(d * sr)) / sr
    return np.exp(-t * decay) * np.minimum(1, t / .008) * sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))


def loop(mood, seconds, rng, sr=44100, samples=None, tempo=None, energy=None):
    """The groove of one mood. `energy(t)` in 0..1 thins it out or fills it up; without it the level stays even."""
    n = samples or int(seconds * sr); out = np.zeros(n)
    bpm, prog, groove = MOODS[known(mood)]; beat = 60 / float(tempo or bpm); bar = beat * 4
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def play(m, at, d, gain, decay, harm):
        put(note(hz(m), d, sr, decay, harm), at, gain)
    def put(snd, at, gain):
        i = int(at * sr); j = min(n, i + len(snd))
        if j > i: out[i:j] += snd[:j - i] * gain
    burst = lambda d, cut, decay: sosfilt(butter(2, cut, btype='high', fs=sr, output='sos'), rng.standard_normal(int(d * sr))) * np.exp(-np.arange(int(d * sr)) / sr * decay)
    kick = note(55, .35, sr, 14, (1,)) * np.linspace(1.6, .6, int(.35 * sr)) ** 2
    hat = burst(.05, 7000, 90)
    snare = burst(.16, 1400, 26) + np.pad(note(190, .1, sr, 30, (1,)), (0, int(.16 * sr) - int(.1 * sr))) if groove in ('drive', 'bounce') else None
    b, t0 = 0, 0.0
    while t0 < seconds:
        ch = prog[b % len(prog)]; e = energy(t0) if energy else None
        full = e is None or e > .5; drums = e is None or e > .3; push = 1 if e is None else min(1.3, e + .4)
        if groove == 'drive':                                                  # running eighths in the bass, chords as stabs, a beat on every count
            for k in range(8):
                play(ch[0] - 24, t0 + k * beat / 2, beat * .45, .2 if k % 2 else .26, 5, (1, .5, .25))
                if full: put(hat, t0 + k * beat / 2, .16 if k % 2 else .09)
            for k in (0, 1.5, 3):
                for m in ch: play(m, t0 + k * beat, beat * .6, .085, 5, (1, .6, .35, .15))
            for k in range(8):
                if rng.random() < (.55 if e is None else .3 + .4 * e): play(ch[(k * 2) % len(ch)] + 12, t0 + k * beat / 2, beat * .35, .035, 8, (1, .4))
            if drums:
                for k in range(4):
                    put(kick, t0 + k * beat, .2 * push)
                    if k % 2: put(snare, t0 + k * beat, .11 * push)
        elif groove == 'bounce':                                               # bass on the count, short chords between, a skipping tune
            for k in range(4):
                play(ch[0] - 24 + (7 if k % 2 else 0), t0 + k * beat, beat * .5, .24, 5, (1, .3))
                for m in ch: play(m, t0 + (k + .5) * beat, beat * .3, .085, 9, (1, .4, .15))
            for k in range(8):
                if rng.random() < (.5 if e is None else .3 + .35 * e): play(ch[int(rng.integers(len(ch)))] + 12, t0 + k * beat / 2, beat * .45, .06, 7, (1, .1, .25))
            if drums:
                for k in range(4):
                    put(snare if k % 2 else kick, t0 + k * beat, (.07 if k % 2 else .16) * push)
                    if full: put(hat, t0 + (k + .5) * beat, .1)
        else:
            for m in ch: play(m, t0, bar * 1.05, .1, 1.1, (1, .5, .2, .08))    # soft keys
            for k, g in ((0, .22), (2, .18)): play(ch[0] - 24, t0 + k * beat, beat * 1.8, g, 2.2, (1, .3))
            for k in range(8):                                                 # little melody blips
                if rng.random() < (.35 if e is None else .2 + .35 * e): play(ch[k % len(ch)] + 12, t0 + k * beat / 2, beat * .6, .045, 6, (1, .2))
            if groove and drums:
                for k in range(4):
                    if k in (0, 2): put(kick, t0 + k * beat, .16 * push)
                    if full: put(hat, t0 + k * beat + beat / 2, .18)
        t0 += bar; b += 1
    if groove == 'drive': out *= .7                                            # as loud as the others: the running bass adds up
    return sosfilt(butter(2, 6000, btype='low', fs=sr, output='sos'), out)


def bed(plan, samples, rng, sr=44100, tempo=None, energy=None):
    """The whole clip's music from runs(): every run starts its groove on the cut, over the short tail of the one before."""
    if len(plan) == 1:
        a, b, mood = plan[0]
        return loop(mood, b - a, rng, sr, samples, tempo, energy)
    out = np.zeros(samples); tail = .3
    for i, (a, b, mood) in enumerate(plan):
        last = i + 1 == len(plan); start = int(a * sr); stop = samples if last else min(samples, int((b + tail) * sr))
        if stop <= start: continue
        x = loop(mood, (stop - start) / sr, rng, sr, stop - start, tempo, (lambda t, a=a: energy(t + a)) if energy else None)
        if not last:
            k = min(len(x), stop - int(b * sr)); x[len(x) - k:] *= np.linspace(1, 0, k)
        out[start:stop] += x
    return out
