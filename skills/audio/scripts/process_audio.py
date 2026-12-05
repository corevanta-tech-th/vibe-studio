"""Clean up one file without touching the original: trim, normalize, fade, denoise, resample, channels.

Usage:
  python3 process_audio.py in.wav out.wav [--trim-silence -50] [--start 1.2 --end 8.4] [--denoise 0.8]
                                          [--lufs -17 | --peak -3] [--fade-in .02 --fade-out .2]
                                          [--rate 48000] [--mono] [--highpass 80]
Steps run in this order: trim → high-pass → denoise → normalize → fade → channels/rate.
The output path must differ from the input (originals stay untouched; keep raw/ and processed/ folders apart).

denoise: spectral gate. The noise profile is taken from the quietest 0.5 s of the file (or --noise-from start,end);
         amount 0..1 sets how far noisy bins are pulled down. Good for hiss / room tone under speech; it is not a
         restoration tool for music or heavy noise. Listen to the result: too much makes speech watery.
"""
import argparse, json, pathlib
import numpy as np
from scipy.signal import stft, istft
import audiolib as A

SR = A.SR

def trim_silence(x, thr_db=-50, pad=.05):
    m = np.abs(A.mono(x)); w = int(.01 * SR); env = np.convolve(m, np.ones(w) / w, mode='same'); idx = np.nonzero(env > A.undb(thr_db))[0]
    if not len(idx): return x[:0]
    return x[max(0, idx[0] - int(pad * SR)): min(len(x), idx[-1] + int(pad * SR))]

def denoise(x, amount=.8, noise_from=None):
    n = 2048; out = []
    for ch in range(x.shape[1]):
        f, t, Z = stft(x[:, ch], SR, nperseg=n, noverlap=n * 3 // 4); mag = np.abs(Z)
        if noise_from: a, b = (int(v * SR / (n // 4)) for v in noise_from); prof = mag[:, a:b]
        else:
            fr = int(.5 * SR / (n // 4)); energy = mag.sum(axis=0); k = max(1, len(energy) - fr)
            s = int(np.argmin(np.convolve(energy, np.ones(fr), mode='valid'))) if len(energy) > fr else 0; prof = mag[:, s:s + fr]
        noise = np.mean(prof, axis=1, keepdims=True) * 1.5
        gain = np.clip((mag - noise) / np.maximum(mag, 1e-12), 0, 1); gain = 1 - amount * (1 - gain)
        from scipy.ndimage import uniform_filter
        gain = uniform_filter(gain, size=(3, 5))                     # smooth over time/frequency: fewer "musical noise" chirps
        _, y = istft(Z * gain, SR, nperseg=n, noverlap=n * 3 // 4); out.append(y[:len(x)])
    L = min(map(len, out)); return np.stack([o[:L] for o in out], axis=1)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--start', type=float); ap.add_argument('--end', type=float); ap.add_argument('--trim-silence', type=float)
    ap.add_argument('--highpass', type=float); ap.add_argument('--denoise', type=float); ap.add_argument('--noise-from')
    ap.add_argument('--lufs', type=float); ap.add_argument('--peak', type=float); ap.add_argument('--ceiling', type=float, default=-1.0)
    ap.add_argument('--fade-in', type=float, default=0); ap.add_argument('--fade-out', type=float, default=0)
    ap.add_argument('--rate', type=int, default=SR); ap.add_argument('--mono', action='store_true'); ap.add_argument('--bits', type=int, default=24)
    a = ap.parse_args()
    if pathlib.Path(a.inp).resolve() == pathlib.Path(a.out).resolve(): raise SystemExit('write to a new file: originals stay untouched')
    x = A.load(a.inp); before = A.info(a.inp); steps = []
    if a.start is not None or a.end is not None: x = x[int((a.start or 0) * SR): int(a.end * SR) if a.end else None]; steps.append(f'cut {a.start or 0}-{a.end or "end"} s')
    if a.trim_silence is not None: x = trim_silence(x, a.trim_silence); steps.append(f'trim silence < {a.trim_silence} dBFS')
    if a.highpass: x = A.hp(x, a.highpass); steps.append(f'high-pass {a.highpass} Hz')
    if a.denoise: x = denoise(x, a.denoise, tuple(map(float, a.noise_from.split(','))) if a.noise_from else None); steps.append(f'denoise {a.denoise}')
    if a.lufs is not None: x = A.normalize_loudness(x, a.lufs, a.ceiling); steps.append(f'loudness {a.lufs} LUFS, ceiling {a.ceiling} dBTP')
    elif a.peak is not None: x = x * A.undb(a.peak) / (np.max(np.abs(x)) or 1); steps.append(f'peak {a.peak} dBFS')
    if a.fade_in or a.fade_out: x = A.fade(x, a.fade_in, a.fade_out); steps.append(f'fades {a.fade_in}/{a.fade_out} s')
    if a.mono: x = A.mono(x)[:, None]
    if a.rate != SR:
        from scipy.signal import resample_poly
        from math import gcd
        g = gcd(a.rate, SR); x = resample_poly(x, a.rate // g, SR // g, axis=0)
    A.save(a.out, x, a.rate, a.bits)
    after = A.info(a.out); pathlib.Path(str(a.out) + '.json').write_text(json.dumps({'from': before, 'steps': steps, 'to': after}, indent=1, ensure_ascii=False))
    print(f"wrote {a.out}: {after['duration']} s, {after['lufs']} LUFS, peak {after['peak_db']} dBFS — {'; '.join(steps) or 'copy'}")
