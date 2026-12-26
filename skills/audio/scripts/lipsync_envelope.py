"""Turn a voice recording into a loudness envelope that drives a character's mouth (audio lip-sync).

Usage: python3 lipsync_envelope.py voice.mp3 out.json [--fps 30] [--gate 0.06]
Output: {"fps": 30, "duration": 4.2, "env": [0.0, 0.12, 0.55, ...]}   (0..1 per video frame)

In a vibe-video page:  kit.voice('hero', ENV_JSON, startSeconds)   — paste the JSON as a const, or fetch it.
Mouth: <.08 closed · <.25 small · <.5 open · else wide (+ occasional 'oo'); head nods while > .08.
One file per speaker (record or TTS each line separately, or split a mix by speaker), then mux all
audio into the MP4 with:  ffmpeg -i a.mp3 -i b.mp3 -filter_complex "[1]adelay=4200|4200[b];[0][b]amix=2" mix.mp3
and  render.py ... --audio mix.mp3
"""
import argparse, json, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('audio'); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--gate', type=float, default=.06)
a = ap.parse_args()
sr = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.audio, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
if not len(x): sys.exit('no audio decoded')
if not 1 <= a.fps <= sr: sys.exit('fps must be between 1 and 16000')
n = (len(x) * a.fps + sr - 1) // sr
rms = np.array([np.sqrt(np.mean(x[i * sr // a.fps:(i + 1) * sr // a.fps] ** 2)) for i in range(n)])
ref = max(np.percentile(rms, 95), .001)
env = np.clip(rms / ref, 0, 1)
env = np.convolve(np.pad(env, 1), [.25, .5, .25], mode='valid')
env[env < a.gate] = 0
with open(a.out, 'w', encoding='utf-8') as file:
    json.dump({'fps': a.fps, 'duration': round(len(x) / sr, 3), 'env': [round(float(v), 3) for v in env]}, file)
print(f'wrote {a.out}: {n} frames, {len(x) / sr:.2f}s, talking {np.mean(env > .08) * 100:.0f}% of the time')
