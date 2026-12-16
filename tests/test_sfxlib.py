"""Recorded sound-effect library (scripts/sfxlib.py) and its use in soundtrack.py. Synthetic WAV files only, no network."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'
sys.path.insert(0, str(SCRIPTS))
import sfxlib  # noqa: E402


def tone(path, secs=.5, sr=48000, width=2, channels=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.sin(np.arange(int(sr * secs)) / sr * 2 * np.pi * 220) * .5
    v = np.repeat(x, channels)
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(channels); f.setsampwidth(width); f.setframerate(sr)
        if width == 3:
            i = (v * (2 ** 23 - 1)).astype(np.int32)
            f.writeframes(np.stack([i & 255, (i >> 8) & 255, (i >> 16) & 255], 1).astype(np.uint8).tobytes())
        else:
            f.writeframes((v * 32767).astype('<i2').tobytes())


class SfxLibrary(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.tmp = Path(d.name); self.lib = self.tmp / 'library'
        tone(self.lib / 'Whooshes/WHSHFast_Whoosh Pass 01.wav')
        tone(self.lib / 'Whooshes/Car Door Whoosh.wav')
        tone(self.lib / 'Footsteps/FEETConc_Footstep Concrete Walk 01.wav', width=3)
        tone(self.lib / 'Footsteps/FEETWood_Footsteps Wood 02.wav')
        tone(self.lib / 'Impacts/IMPTWood_Heavy Thud 03.wav', secs=5)
        tone(self.lib / 'AMB/AMBUrbn_Street Traffic Loop.wav', secs=3)
        (self.lib / 'readme.txt').write_text('not audio')

    def scan(self, *extra, ok=True):
        p = subprocess.run([sys.executable, SCRIPTS / 'sfxlib.py', 'scan', self.lib, *extra], capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def test_scan_matches_names_to_roles(self):
        self.scan('--source', 'Test bundle', '--licence', 'CC0')
        m = json.loads((self.lib / sfxlib.MANIFEST).read_text(encoding='utf-8'))
        self.assertEqual(m['roles']['whoosh'], ['Whooshes/WHSHFast_Whoosh Pass 01.wav'])   # the car door is ruled out
        self.assertEqual(m['roles']['impact'], ['Impacts/IMPTWood_Heavy Thud 03.wav'])
        self.assertEqual(m['roles']['step.stone'], ['Footsteps/FEETConc_Footstep Concrete Walk 01.wav'])
        self.assertEqual(m['roles']['step.wood'], ['Footsteps/FEETWood_Footsteps Wood 02.wav'])
        self.assertIn('AMB/AMBUrbn_Street Traffic Loop.wav', m['roles']['amb.soi'])
        self.assertNotIn('AMB/AMBUrbn_Street Traffic Loop.wav', m['roles'].get('whoosh', []))
        self.assertNotIn('pop', m['roles'])
        self.assertIn('exists', self.scan(ok=False))                       # never overwrites the user's edits by accident

    def test_library_takes_trims_and_credits(self):
        self.scan('--source', 'Test bundle')
        lib = sfxlib.Library(self.lib, 44100)
        x = lib.take('impact')
        self.assertLessEqual(len(x), sfxlib.ROLES['impact'][2] * 44100)
        self.assertAlmostEqual(float(np.max(np.abs(x))), .9, places=2)
        self.assertIsNone(lib.take('pop'))                                  # no file → caller falls back to synthesis
        lines, rows = lib.credits()
        self.assertEqual(rows, [{'file': 'Impacts/IMPTWood_Heavy Thud 03.wav', 'roles': ['impact'], 'source': 'Test bundle',
                                 'licence': 'LICENCE NOT SET'}])
        self.assertTrue(any('before a commercial release' in line for line in lines))

    def test_per_file_licence_and_missing_files(self):
        self.scan('--licence', 'Sonniss GDC licence')
        p = self.lib / sfxlib.MANIFEST
        m = json.loads(p.read_text(encoding='utf-8'))
        m['roles']['whoosh'].insert(0, 'gone.wav')
        m['files'] = {'Whooshes/WHSHFast_Whoosh Pass 01.wav': {'source': 'freesound.org/s/1', 'licence': 'CC0'}}
        p.write_text(json.dumps(m), encoding='utf-8')
        lib = sfxlib.Library(self.lib, 44100)
        self.assertEqual(lib.missing, ['gone.wav'])
        self.assertIsNotNone(lib.take('whoosh'))
        self.assertEqual(lib.credits()[1][0]['licence'], 'CC0')

    def test_pcm_reader_without_ffmpeg(self):
        x = sfxlib.read_pcm_wav(self.lib / 'Footsteps/FEETConc_Footstep Concrete Walk 01.wav', 44100)
        self.assertAlmostEqual(len(x) / 44100, .5, places=2)
        self.assertAlmostEqual(float(np.max(np.abs(x))), .5, places=2)

    @unittest.skipUnless(importlib.util.find_spec('scipy'), 'soundtrack.py needs scipy')
    def test_soundtrack_uses_recordings_and_falls_back(self):
        self.scan('--licence', 'CC0')
        cues = {'duration': 3, 'mood': 'light', 'scene': {'name': 'soi', 'variant': 'golden'},
                'cues': [{'t': 0, 'type': 'start'}, {'t': 1, 'type': 'cut', 'whip': True}, {'t': 1.5, 'type': 'caption', 'who': None}],
                'events': [{'t': .5, 'type': 'step', 'gait': 'walk'}, {'t': 2, 'type': 'impact'}]}
        cj = self.tmp / 'cues.json'; cj.write_text(json.dumps(cues), encoding='utf-8')
        for args, out in (([], 'plain.wav'), (['--sfx-lib', str(self.lib)], 'rec.wav')):
            p = subprocess.run([sys.executable, SCRIPTS / 'soundtrack.py', cj, self.tmp / out, '--engine', 'builtin', *args],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        credits = (self.tmp / 'rec.credits.txt').read_text(encoding='utf-8')
        self.assertIn('Recorded sound effects', credits)
        self.assertIn('procedural synthesis', credits)                      # the caption pop has no recording
        self.assertNotIn('Recorded', (self.tmp / 'plain.credits.txt').read_text(encoding='utf-8'))
        used = {r['file'] for r in json.loads((self.tmp / 'rec.sfx-files.json').read_text(encoding='utf-8'))}
        self.assertEqual(used, {'Whooshes/WHSHFast_Whoosh Pass 01.wav', 'Footsteps/FEETConc_Footstep Concrete Walk 01.wav',
                                'Impacts/IMPTWood_Heavy Thud 03.wav', 'AMB/AMBUrbn_Street Traffic Loop.wav'})
        with wave.open(str(self.tmp / 'rec.wav')) as w:
            self.assertEqual(w.getnframes(), 3 * 44100)


if __name__ == '__main__':
    unittest.main()
