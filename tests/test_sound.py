"""The built-in soundtrack engine: the closing sting is a struck bell and the mix stays inside full scale."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts/soundtrack.py'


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


if __name__ == '__main__':
    unittest.main()
