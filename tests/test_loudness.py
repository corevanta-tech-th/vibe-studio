"""render.py masters every soundtrack it makes to the Shorts loudness target (-14 LUFS, -1 dBTP) unless told not to."""
import json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'skills/vibe-video'


def load_loudness():
    src = (ROOT / 'scripts/render.py').read_text(encoding='utf-8')
    ns = {'re': re, 'json': json, 'subprocess': subprocess, 'sys': sys}
    exec(src[src.index('LOUDNESS = {'):src.index('\ndef soundtrack(')], ns)
    return ns['loudness']


def integrated(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])


@unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg not installed')
class Loudness(unittest.TestCase):
    def test_quiet_mix_reaches_shorts_target(self):
        loudness = load_loudness()
        with tempfile.TemporaryDirectory() as d:
            quiet = pathlib.Path(d, 'quiet.wav')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'sine=f=440:d=6', '-af', 'volume=-30dB', str(quiet)], check=True)
            out = loudness(str(quiet), str(pathlib.Path(d, 'master.wav')))
            self.assertAlmostEqual(integrated(out), -14, delta=1)
            self.assertEqual(loudness(str(quiet), str(pathlib.Path(d, 'm2.wav')), 'master'), str(quiet))

    def test_flags(self):
        out = subprocess.run([sys.executable, str(ROOT / 'scripts/render.py'), '--help'], capture_output=True, text=True,
                             encoding='utf-8', check=True).stdout
        self.assertIn('--no-loudness', out)
        self.assertIn('--target', out)


if __name__ == '__main__':
    unittest.main()
