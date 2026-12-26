"""Offline Thai (or any eSpeak NG language) text-to-speech for draft voices — no network, no model download.

Usage:
  python3 tts_espeak.py "เข้ามาก่อนจ้า!" out.wav [--voice th] [--rate 150] [--pitch 50] [--gap 0.15]
  python3 tts_espeak.py --lines lines.json outdir/        # [{"who":"aunt","text":"...","pitch":70}, ...] → outdir/01_aunt.wav ...

Setup: pip install espeakng-loader   (ships the eSpeak NG library and its data, Thai included)

It sounds robotic: use it for timing drafts, animatics and lip-sync tests; swap in a real recording or a neural TTS
(ElevenLabs, Azure th-TH, Google th-TH) for the final cut — the rest of the pipeline is the same:
  envelope.py voice.wav voice.json  →  kit.voice('aunt', json, start)  →  render.py --audio mix.wav --sfx
"""
import argparse, array, ctypes, json, pathlib, sys, wave

try:
    import espeakng_loader
except ImportError:
    sys.exit('tts_espeak: pip install espeakng-loader')

lib = ctypes.cdll.LoadLibrary(espeakng_loader.get_library_path())
CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
samples = []
@CB
def _cb(wav, n, events):
    if n > 0 and wav: samples.extend(wav[:n])
    return 0
SR = lib.espeak_Initialize(2, 0, str(pathlib.Path(espeakng_loader.get_data_path()).parent).encode(), 0)   # 2 = synchronous
if SR <= 0: sys.exit('tts_espeak: eSpeak NG failed to start')
lib.espeak_SetSynthCallback(_cb)

def say(text, out, voice='th', rate=150, pitch=50, gap=.15):
    samples.clear()
    if lib.espeak_SetVoiceByName(voice.encode()) != 0: sys.exit(f'tts_espeak: no voice "{voice}"')
    lib.espeak_SetParameter(1, int(rate), 0); lib.espeak_SetParameter(3, int(pitch), 0)   # 1 = rate (wpm), 3 = pitch 0..100
    b = text.encode('utf-8')
    lib.espeak_Synth(b, len(b) + 1, 0, 1, 0, 1, None, None)                             # POS_CHARACTER, espeakCHARS_UTF8
    lib.espeak_Synchronize()
    pad = [0] * int(gap * SR)
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(array.array('h', pad + samples + pad).tobytes())
    print(f'wrote {out}: {(len(samples) + 2 * len(pad)) / SR:.2f}s  "{text}"')

ap = argparse.ArgumentParser()
ap.add_argument('text', nargs='?'); ap.add_argument('out')
ap.add_argument('--lines'); ap.add_argument('--voice', default='th'); ap.add_argument('--rate', type=int, default=150)
ap.add_argument('--pitch', type=int, default=50); ap.add_argument('--gap', type=float, default=.15)
a = ap.parse_args()
if a.lines:
    od = pathlib.Path(a.out); od.mkdir(parents=True, exist_ok=True)
    for i, L in enumerate(json.loads(pathlib.Path(a.lines).read_text(encoding='utf-8-sig')), 1):
        say(L['text'], od / f"{i:02d}_{L.get('who', 'voice')}.wav", L.get('voice', a.voice), L.get('rate', a.rate), L.get('pitch', a.pitch), a.gap)
else:
    if not a.text: sys.exit('tts_espeak: give text or --lines')
    say(a.text, a.out, a.voice, a.rate, a.pitch, a.gap)
