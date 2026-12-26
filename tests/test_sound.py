"""The built-in soundtrack engine: the closing sting is a struck bell and the mix stays inside full scale."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/vibe-video/scripts/soundtrack.py'
sys.path.append(str(ROOT / 'skills/audio/scripts'))
import moodloops  # noqa: E402


class Sound(unittest.TestCase):
    def test_builtin_sting(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            cues = {'duration': 4, 'mood': 'light', 'scene': None, 'events': [],
                    'cues': [{'t': 0, 'type': 'start'}, {'t': 2.0, 'type': 'caption', 'who': None, 'len': 1.0}]}
            (tmp / 'cues.json').write_text(json.dumps(cues), encoding='utf-8')
            subprocess.run([sys.executable, SCRIPT, tmp / 'cues.json', tmp / 'out.wav', '--engine', 'builtin', '--no-music'], check=True, capture_output=True)
            with wave.open(str(tmp / 'out.wav')) as wav:
                rate = wav.getframerate(); data = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16).astype(float) / 32768
            self.assertLessEqual(np.abs(data).max(), 1.0)
            self.assertGreater(np.abs(data[int(2.1 * rate):int(2.6 * rate)]).max(), .01, 'the sting should ring after the last caption')

    def test_every_mood_has_its_own_music(self):
        heard = {m: moodloops.loop(m, 8, np.random.default_rng(3)) for m in moodloops.MOODS}
        for a, x in heard.items():
            self.assertGreater(np.sqrt((x ** 2).mean()), .05, a)
            self.assertLess(np.abs(x).max(), 1.2, a)
            for b, y in heard.items():
                if a < b:
                    self.assertLess(abs(np.corrcoef(x, y)[0, 1]), .9, f'{a} sounds like {b}')
        row = next(line for line in (ROOT / 'skills/director/SKILL.md').read_text(encoding='utf-8').splitlines() if "`kit.run`'s `mood`" in line)
        for mood in re.findall(r"'(\w+)'", row):                                # what the director may ask for, the built-in music can play
            self.assertIn(mood, moodloops.MOODS)

    def test_a_shot_changes_the_mood_on_its_cut(self):
        cues = [{'t': 0, 'type': 'start'}, {'t': 2, 'type': 'cut', 'mood': 'calm'}, {'t': 4, 'type': 'cut', 'mood': 'action'}, {'t': 6, 'type': 'cut'}]
        self.assertEqual(moodloops.runs(cues, 'calm', 8), [(0, 4, 'calm'), (4, 6, 'action'), (6, 8, 'calm')])
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            (tmp / 'cues.json').write_text(json.dumps({'duration': 8, 'mood': 'dreamy', 'scene': None, 'events': [], 'cues': cues}), encoding='utf-8')
            said = subprocess.run([sys.executable, SCRIPT, tmp / 'cues.json', tmp / 'out.wav', '--engine', 'builtin'], check=True, capture_output=True, text=True).stdout
            self.assertIn("no built-in music for mood 'dreamy'", said)          # never swapped in silence
            self.assertIn('mood=light > calm > action > light', said)

    def test_both_mixers_find_the_bundled_footsteps(self):
        env = {k: v for k, v in os.environ.items() if k != 'SFXWRIGHT'}
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            cues = {'duration': 2, 'mood': 'light', 'scene': None, 'cues': [{'t': 0, 'type': 'start'}], 'events': [{'t': .5, 'type': 'step', 'gait': 'walk'}]}
            (tmp / 'cues.json').write_text(json.dumps(cues), encoding='utf-8')
            subprocess.run([sys.executable, SCRIPT, tmp / 'cues.json', tmp / 'out.wav', '--engine', 'sfxwright', '--no-music'], check=True, capture_output=True, env=env)
            self.assertIn('sfxwright footstep recipe', ''.join(f.read_text(encoding='utf-8') for f in tmp.glob('*.credits.txt')))
        code = 'import engines; print(engines._sfxwright_path())'
        found = subprocess.run([sys.executable, '-c', code], cwd=ROOT / 'skills/audio/scripts', check=True, capture_output=True, text=True, env=env).stdout.strip()
        self.assertEqual(Path(found), ROOT / 'skills/audio/sfxwright/scripts/sfx.py')


if __name__ == '__main__':
    unittest.main()
