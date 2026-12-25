"""verify_mp4.py accepts a file that matches the request and names every mismatch."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'
sys.path.insert(0, str(SCRIPTS))
from verify_mp4 import verify, find_ffprobe


@unittest.skipUnless(shutil.which('ffmpeg') and find_ffprobe(), 'needs ffmpeg and ffprobe')
class VerifyMp4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.good = Path(cls.tmp.name) / 'good.mp4'
        cls.silent = Path(cls.tmp.name) / 'silent.mp4'
        base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc=size=1080x1920:rate=30:duration=1']
        enc = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
        subprocess.run(base + ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '1'] + enc + ['-c:a', 'aac', str(cls.good)], check=True)
        subprocess.run(base + enc + [str(cls.silent)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_matches(self):
        problems, summary = verify(self.good, 30, '9:16', frames=30, audio=True)
        self.assertEqual(problems, [])
        self.assertIn('1080x1920', summary)

    def test_names_every_mismatch(self):
        problems, _ = verify(self.silent, 60, '16:9', frames=381, audio=True)
        text = ' | '.join(problems)
        for word in ('size 1080x1920', '30.000 fps', '30 frames, expected 381', 'no audio stream'):
            self.assertIn(word, text)

    def test_unexpected_audio_and_missing_file(self):
        self.assertTrue(any('audio stream' in p for p in verify(self.good, 30, '9:16', audio=False)[0]))
        self.assertTrue(verify(Path(self.tmp.name) / 'nope.mp4', 30, '9:16')[0])


if __name__ == '__main__':
    unittest.main()
