"""Shared core for the audio skill: file I/O, DSP helpers, loudness (ITU-R BS.1770), schema checks.

Pure numpy/scipy + ffmpeg. No video, Three.js or engine code here, so every script stays usable on its own.
Internal format: float32 numpy arrays, shape (n, 2) stereo at SR (48 kHz) unless a function says otherwise.
"""
import json, math, pathlib, shutil, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, resample_poly

SR = 48000
CATEGORIES = ('voice', 'music', 'ambience', 'sfx', 'foley', 'ui')
PLATFORMS = {                      # integrated loudness target (LUFS) and true-peak ceiling (dBTP)
    'shorts':    (-14, -1.0),      # YouTube / Shorts / TikTok / Reels: streaming normalisation around -14
    'youtube':   (-14, -1.0),
    'spotify':   (-14, -1.0),
    'podcast':   (-16, -1.0),      # Apple Podcasts recommendation
    'apple':     (-16, -1.0),
    'broadcast': (-23, -1.0),      # EBU R 128
    'game':      (-18, -1.0),      # in-engine mixes leave room for the game's own bus; adjust per project
    'master':    (None, -1.0),     # no loudness change, only the peak ceiling
}

# ---------------- I/O ----------------
def need_ffmpeg():
    if not shutil.which('ffmpeg'): raise SystemExit('ffmpeg is required (apt install ffmpeg / brew install ffmpeg)')

def load(path, sr=SR, channels=2):
    """Any format ffmpeg reads → float32 (n, channels) at sr."""
    need_ffmpeg()
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', str(channels), '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    return x.reshape(-1, channels) if channels > 1 else x

def save(path, x, sr=SR, bits=24):
    """Write WAV (16/24/32-bit). x: (n,) or (n, ch)."""
    import wave
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = x[:, None]
    path = pathlib.Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if bits == 32:
        from scipy.io import wavfile; wavfile.write(str(path), sr, x.astype(np.float32)); return path
    q = np.clip(x, -1, 1)
    if bits == 16: data = (q * 32767).astype('<i2').tobytes()
    else:
        v = np.ascontiguousarray((q * 8388607).astype('<i4')); b = v.view(np.uint8).reshape(-1, 4)[:, :3]; data = b.tobytes()
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(bits // 8); w.setframerate(sr); w.writeframes(data)
    return path

def info(path):
    """Asset metadata the schema asks for: format, duration, sample rate, channels, loudness, peak."""
    need_ffmpeg()
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=sample_rate,channels,codec_name:format=duration,format_name',
                        '-of', 'json', str(path)], capture_output=True, text=True, check=True)
    j = json.loads(p.stdout); st = (j.get('streams') or [{}])[0]; fm = j.get('format', {})
    x = load(path)
    return {'path': str(path), 'format': fm.get('format_name'), 'codec': st.get('codec_name'), 'duration': round(float(fm.get('duration') or len(x) / SR), 3),
            'sample_rate': int(st.get('sample_rate') or 0), 'channels': int(st.get('channels') or 0),
            'lufs': round(lufs(x), 2), 'peak_db': round(db(np.max(np.abs(x)) if len(x) else 0), 2), 'true_peak_db': round(true_peak_db(x), 2)}

# ---------------- small DSP ----------------
def db(v): return 20 * math.log10(max(float(v), 1e-12))
def undb(d): return 10 ** (d / 20)
def mono(x): return x if x.ndim == 1 else x.mean(axis=1)
def stereo(x): return np.repeat(x[:, None], 2, axis=1) if x.ndim == 1 else (x if x.shape[1] == 2 else np.repeat(x.mean(axis=1, keepdims=True), 2, axis=1))
def bp(x, lo, hi, order=2, sr=SR): return sosfilt(butter(order, [lo, hi], btype='band', fs=sr, output='sos'), x, axis=0)
def lp(x, f, order=2, sr=SR): return sosfilt(butter(order, f, btype='low', fs=sr, output='sos'), x, axis=0)
def hp(x, f, order=2, sr=SR): return sosfilt(butter(order, f, btype='high', fs=sr, output='sos'), x, axis=0)

def fade(x, fin=0.0, fout=0.0, sr=SR):
    x = x.copy(); n = len(x)
    a, b = min(n, int(fin * sr)), min(n, int(fout * sr))
    if a: x[:a] *= (np.sin(np.linspace(0, np.pi / 2, a)) ** 2)[:, None] if x.ndim > 1 else np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[n - b:] *= (np.cos(np.linspace(0, np.pi / 2, b)) ** 2)[:, None] if x.ndim > 1 else np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x

def pan(x, p):
    """Constant-power pan, p in -1 (left) … 1 (right). Mono or stereo in, stereo out."""
    s = stereo(x); a = (p + 1) * np.pi / 4
    return np.stack([s[:, 0] * np.cos(a) * math.sqrt(2), s[:, 1] * np.sin(a) * math.sqrt(2)], axis=1)

def peak_index(x): return int(np.argmax(np.abs(mono(x)))) if len(x) else 0

def onset_index(x, sr=SR, rel_db=-20):
    """First sample whose 5 ms envelope comes within rel_db of the sound's maximum (the audible start)."""
    m = np.abs(mono(x)); w = max(1, int(.005 * sr)); env = np.convolve(m, np.ones(w) / w, mode='same')
    thr = env.max() * undb(rel_db) if env.max() > 0 else 0
    idx = np.nonzero(env >= thr)[0]; return int(idx[0]) if len(idx) else 0

# ---------------- loudness: ITU-R BS.1770-4 / EBU R 128 ----------------
def _kweight(sr):
    # pre-filter (high shelf ~+4 dB above 1.5 kHz) and RLB high-pass (~38 Hz), coefficients by the standard's analog prototypes
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = math.tan(math.pi * f0 / sr); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    b1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
    a1 = [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, 0.5003270373238773; K = math.tan(math.pi * f0 / sr)
    b2 = [1, -2, 1]; a2 = [1, 2 * (K * K - 1) / (1 + K / Q + K * K), (1 - K / Q + K * K) / (1 + K / Q + K * K)]
    return (b1, a1), (b2, a2)

def _blocks(x, sr, T):
    (b1, a1), (b2, a2) = _kweight(sr); y = lfilter(b2, a2, lfilter(b1, a1, stereo(x), axis=0), axis=0)
    n, step = int(T * sr), int(T * sr * .25)
    if len(y) < n: return np.array([]), y
    starts = range(0, len(y) - n + 1, step)
    return np.array([np.mean(y[s:s + n] ** 2, axis=0).sum() for s in starts]), y

def lufs(x, sr=SR):
    """Integrated loudness (LUFS), gated: absolute -70 LUFS, relative -10 LU. -inf for silence."""
    z, _ = _blocks(x, sr, .4)
    if not len(z): return float('-inf')
    l = -0.691 + 10 * np.log10(np.maximum(z, 1e-20)); keep = z[l > -70]
    if not len(keep): return float('-inf')
    rel = -0.691 + 10 * np.log10(np.mean(keep)) - 10; keep = z[(l > -70) & (l > rel)]
    return float(-0.691 + 10 * np.log10(np.mean(keep))) if len(keep) else float('-inf')

def short_term(x, sr=SR):
    """3 s short-term loudness every 0.75 s (LUFS list) — for loudness range and section checks."""
    z, _ = _blocks(x, sr, 3.0); return [-0.691 + 10 * math.log10(max(v, 1e-20)) for v in z]

def lra(x, sr=SR):
    st = np.array([v for v in short_term(x, sr) if v > -70])
    if len(st) < 2: return 0.0
    rel = 10 * np.log10(np.mean(10 ** (st / 10))) - 20; st = st[st > rel]
    return float(np.percentile(st, 95) - np.percentile(st, 10)) if len(st) > 1 else 0.0

def true_peak_db(x, sr=SR):
    """4× oversampled peak (BS.1770 annex 2 style)."""
    if not len(x): return float('-inf')
    up = resample_poly(stereo(x), 4, 1, axis=0); return db(np.max(np.abs(up)))

def limit(x, ceiling_db=-1.0, sr=SR, release=.08):
    """Look-ahead peak limiter on the true-peak estimate: smooth gain so no oversampled peak passes the ceiling."""
    s = stereo(x); c = undb(ceiling_db) * .985
    up = np.max(np.abs(resample_poly(s, 4, 1, axis=0)), axis=1).reshape(-1, 4).max(axis=1) if len(s) else np.zeros(0)
    up = np.pad(up, (0, max(0, len(s) - len(up))))[:len(s)]
    need = np.minimum(1, c / np.maximum(up, 1e-12))
    la = max(1, int(.005 * sr))                                   # 5 ms look-ahead: gain reaches its floor before the peak
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(need, size=2 * la + 1, mode='nearest')
    a = math.exp(-1 / (release * sr))
    sm = lfilter([1 - a], [1, -a], g, zi=[g[0] * a] if len(g) else None)[0] if len(g) else g
    out = np.minimum(g, sm)                                       # instant attack (already looked ahead), smooth release
    return s * out[:, None]

def compress(x, threshold_db, ratio=3.0, attack=.005, release=.12, sr=SR):
    """Feed-forward compressor on the stereo-linked peak envelope (dB domain). Tames transients before the limiter."""
    s = stereo(x); m = np.max(np.abs(s), axis=1)
    aa, ar = math.exp(-1 / (attack * sr)), math.exp(-1 / (release * sr))
    up = lfilter([1 - aa], [1, -aa], m); env = np.maximum(up, lfilter([1 - ar], [1, -ar], up))
    over = 20 * np.log10(np.maximum(env, 1e-9)) - threshold_db
    gr = np.where(over > 0, over * (1 - 1 / ratio), 0.0)
    return s * (10 ** (-gr / 20))[:, None]

def normalize_loudness(x, target_lufs, ceiling_db=-1.0, sr=SR):
    l = lufs(x, sr); y = x * undb(target_lufs - l) if np.isfinite(l) and target_lufs is not None else x
    if target_lufs is not None and true_peak_db(y, sr) > ceiling_db + 3:      # very peaky mix: glue it first, limiter only shaves the rest
        y = compress(y, target_lufs + 7, 3.0); y = y * undb(target_lufs - lufs(y, sr))
    y = limit(y, ceiling_db, sr)
    for _ in range(12):                                           # limiting lowers loudness: nudge back, re-limit (converges in a few passes)
        l2 = lufs(y, sr)
        if target_lufs is None or not np.isfinite(l2) or abs(l2 - target_lufs) < .3: break
        y = limit(y * undb(target_lufs - l2), ceiling_db, sr)
    return y

# ---------------- schema ----------------
def load_json(p): return json.loads(pathlib.Path(p).read_text())

def validate_timeline(T):
    """Returns a list of problems (empty = valid). See references/synchronization.md for the schema."""
    errs = []
    if not isinstance(T.get('duration'), (int, float)) or T['duration'] <= 0: errs.append('duration must be a positive number of seconds')
    assets = T.get('assets', {})
    for k, a in assets.items():
        if not any(key in a for key in ('path', 'generate', 'tts', 'openverse')): errs.append(f'asset {k}: needs path, generate, tts or openverse')
        if a.get('licence') and a['licence'] not in ('own', 'generated', 'cc0', 'pdm') and not a.get('attribution'):
            errs.append(f'asset {k}: licence {a["licence"]} needs an attribution line')
    for i, e in enumerate(T.get('events', [])):
        if e.get('asset') not in assets: errs.append(f'event {i}: unknown asset {e.get("asset")!r}')
        if not isinstance(e.get('start'), (int, float)) or e['start'] < 0: errs.append(f'event {i}: start must be ≥ 0')
        if e.get('end') is not None and e['end'] <= e.get('start', 0): errs.append(f'event {i}: end must be after start')
        if e.get('category', 'sfx') not in CATEGORIES: errs.append(f'event {i}: category must be one of {", ".join(CATEGORIES)}')
        if e.get('align', 'start') not in ('start', 'peak', 'onset'): errs.append(f'event {i}: align must be start, peak or onset')
        if e.get('start', 0) > T.get('duration', 0): errs.append(f'event {i}: starts after the end of the timeline')
    for i, v in enumerate(T.get('voice', [])):
        for f in ('speaker', 'start'):
            if f not in v: errs.append(f'voice {i}: missing {f}')
        if not v.get('audio') and not v.get('text'): errs.append(f'voice {i}: needs audio or text (for TTS)')
    tgt = (T.get('mix') or {}).get('target', 'shorts')
    if isinstance(tgt, str) and tgt not in PLATFORMS: errs.append(f'mix.target must be one of {", ".join(PLATFORMS)} or {{"lufs": .., "true_peak": ..}}')
    return errs

def target_of(T):
    t = (T.get('mix') or {}).get('target', 'shorts')
    return (t.get('lufs'), t.get('true_peak', -1.0)) if isinstance(t, dict) else PLATFORMS[t]
