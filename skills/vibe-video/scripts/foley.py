#!/usr/bin/env python3
"""Synthesized footsteps that sound like a shoe landing on a floor, for when no recorded steps are available.

A real step is two hits, not one burst of noise: the heel lands (a low thump with a sharp click from the sole),
then the foot rolls and the toe slaps down a moment later, quieter and brighter. Walking leaves about a tenth of a
second between the two, running about half that and lands harder. Some steps scuff a little. The surface adds its
own texture: a hard click on stone, a hollow knock on wood, grit on gravel, a soft crunch in grass or snow, a splash
when wet. A short room tail glues it together. numpy only, so it works without scipy.

    python3 foley.py demo out.wav            # a walk then a run on every surface, to listen to
"""
import numpy as np

SR = 44100


def _noise(rng, n, lo, hi, sr):
    """White noise kept between lo and hi Hz. Filtered before it is shaped, so the cut adds no pre-echo."""
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / sr)
    X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)          # gentle 4th-order slopes, no brick wall
    x = np.fft.irfft(X, n); return x / (np.std(x) or 1)


def _env(n, sr, att, dec, at=0):
    t = np.arange(n) / sr - at; e = np.where(t < 0, 0, np.minimum(1, t / max(att, 1e-4)) * np.exp(-np.maximum(t, 0) * dec))
    return e


def _knock(n, sr, hz, dec, at=0, sweep=0.):
    """A decaying tone: the floor or the body of the shoe ringing for a moment."""
    t = np.arange(n) / sr - at; ph = 2 * np.pi * hz * (t - sweep * t * t / 2)
    return np.where(t < 0, 0, np.sin(ph) * np.exp(-np.maximum(t, 0) * dec))


def _grains(rng, n, sr, at, length, rate, lo, hi):
    """Many tiny clicks close together: grit under the sole, gravel, crunching snow."""
    imp = np.zeros(n); a = int(at * sr); m = int(length * sr)
    k = rng.poisson(rate * length); pos = a + (rng.beta(1.2, 3, k) * m).astype(int)
    pos = pos[pos < n]; imp[pos] = rng.uniform(.3, 1, len(pos)) * rng.choice([-1, 1], len(pos))
    X = np.fft.rfft(imp); f = np.fft.rfftfreq(n, 1 / sr); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X, n)


SURFACES = ('stone', 'wood', 'gravel', 'grass', 'snow')


def footstep(surface='stone', gait='walk', wet=False, rng=None, sr=SR, weight=.5):
    """One step: heel, roll, toe, a scuff now and then, the surface's texture and a short room tail."""
    rng = rng or np.random.default_rng()
    run = gait == 'run'
    n = int(.42 * sr)
    heel_at = .004
    toe_at = heel_at + (rng.uniform(.035, .055) if run else rng.uniform(.075, .115))
    hard = (1.35 if run else 1.0) * (.8 + .4 * weight) * rng.uniform(.9, 1.1)
    soft = surface in ('grass', 'snow')

    # heel: a low thump of the body's weight, a mid "tock" of the sole, and the sharp click of contact
    thump = _knock(n, sr, rng.uniform(70, 95) + 15 * run, 45 + 12 * run, heel_at, sweep=60)
    tock = _noise(rng, n, 300, 1400, sr) * _env(n, sr, .0008, 75, heel_at)
    click = _noise(rng, n, 1800, 9000, sr) * _env(n, sr, .0002, 260, heel_at)
    heel = thump * (.9 if soft else .7) + tock * .55 + click * (.12 if soft else .5)
    # toe: lighter and brighter, after the foot rolls forward
    toe = (_noise(rng, n, 600, 2600, sr) * _env(n, sr, .0008, 95, toe_at) * .5
           + _noise(rng, n, 2500, 10000, sr) * _env(n, sr, .0002, 300, toe_at) * (.06 if soft else .35)
           + _knock(n, sr, rng.uniform(110, 140), 55, toe_at) * .25)
    x = heel * hard + toe * rng.uniform(.45, .7) * hard
    # a scuff of the sole on some steps, more often when running
    if rng.random() < (.45 if run else .3):
        s_at = toe_at + rng.uniform(.01, .03)
        x += _noise(rng, n, 1500, 6000, sr) * _env(n, sr, .012, 28, s_at) * rng.uniform(.05, .1)

    if surface == 'wood':                                                    # hollow boards ring a little
        x += (_knock(n, sr, rng.uniform(190, 240), 22, heel_at) * .35 + _knock(n, sr, rng.uniform(430, 520), 35, heel_at) * .15) * hard
    elif surface == 'gravel':
        x += _grains(rng, n, sr, heel_at, .16, 900, 1500, 8000) * .5 * hard
    elif surface == 'grass':
        x += _noise(rng, n, 400, 3500, sr) * _env(n, sr, .01, 22, heel_at) * .2 + _grains(rng, n, sr, heel_at, .12, 500, 2000, 7000) * .15
    elif surface == 'snow':
        x += _grains(rng, n, sr, heel_at + .005, .2, 2200, 500, 4500) * .6 * hard
    else:                                                                    # stone / concrete: a little grit under the sole
        x += _grains(rng, n, sr, heel_at, .05, 300, 3000, 9000) * .08

    if wet:                                                                  # water splashing out from under the shoe
        x += _noise(rng, n, 900, 7000, sr) * _env(n, sr, .004, 16, heel_at + .003) * .28 * hard
        x += _noise(rng, n, 1200, 8000, sr) * _env(n, sr, .003, 22, toe_at) * .14 * hard
        for _ in range(rng.integers(2, 5)):                                  # a few droplets
            b_at = heel_at + rng.uniform(.02, .16)
            x += _knock(n, sr, rng.uniform(900, 2200), 70, b_at, sweep=-rng.uniform(3000, 8000)) * rng.uniform(.04, .1)

    tail = _noise(rng, int(.15 * sr), 200, 6000, sr) * np.exp(-np.arange(int(.15 * sr)) / sr * 38)
    x = x + np.convolve(x, tail)[:n] * .012                                  # a short room, so it sits in a space
    fade = np.ones(n); fade[-int(.03 * sr):] = np.linspace(1, 0, int(.03 * sr))
    x *= fade
    return x / (np.max(np.abs(x)) or 1) * .8


def rattle(dur=.7, seed=0, sr=SR):
    """Small hard things (cups, tools, tiles) chattering after a jolt: dense, loud knocks first, then sparser and softer."""
    rng = np.random.default_rng(seed); n = int(dur * sr); out = np.zeros(n + sr // 4); at = 0.0
    voices = rng.uniform(1400, 4200, 4)                                        # four things, each with its own pitch
    while at < dur:
        k = at / dur; m = int(.12 * sr); hz = voices[rng.integers(4)] * rng.uniform(.97, 1.03); t = np.arange(m) / sr
        x = (np.sin(2 * np.pi * hz * t) + .5 * np.sin(2 * np.pi * hz * 2.71 * t)) * np.exp(-t * 55) + rng.standard_normal(m) * np.exp(-t * 400) * .4
        i = int(at * sr); out[i:i + m] += x * (1 - k) ** 1.6 * rng.uniform(.5, 1)
        at += rng.uniform(.012, .035) + .07 * k
    return out / (np.max(np.abs(out)) or 1)


def takes(surface='stone', gait='walk', wet=False, count=8, seed=5, sr=SR):
    rng = np.random.default_rng(seed)
    return [footstep(surface, gait, wet, rng, sr) for _ in range(count)]


if __name__ == '__main__':
    import sys, wave
    if len(sys.argv) != 3 or sys.argv[1] != 'demo': print(__doc__); sys.exit(1)
    rng = np.random.default_rng(1); out = np.zeros(int((len(SURFACES) * 7 + 1) * SR))
    for i, s in enumerate(SURFACES):
        t = i * 7 + .3
        for k in range(8): x = footstep(s, 'walk', rng=rng); a = int((t + k * .52) * SR); out[a:a + len(x)] += x * .6
        for k in range(8): x = footstep(s, 'run', rng=rng); a = int((t + 4.4 + k * .33) * SR); out[a:a + len(x)] += x * .6
    out = np.clip(out, -1, 1)
    with wave.open(sys.argv[2], 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
