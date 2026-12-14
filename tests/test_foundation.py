"""Local checks. Run from the repository root with python -m unittest discover -s tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'


def run(*args, success=True):
    env = dict(os.environ, PYTHONUTF8='0', PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, *args], env=env, capture_output=True, timeout=90)
    output = (proc.stdout + proc.stderr).decode('utf-8', errors='replace')
    if (proc.returncode == 0) != success:
        raise AssertionError(output)
    return output


class Foundation(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.page = self.tmp / 'ออฟฟิศ.html'
        run(SCRIPTS / 'build.py', ASSETS / 'example-office.src.html', self.page)

    def test_build_and_staging(self):
        text = self.page.read_text(encoding='utf-8')
        self.assertIn('ทำงานมา 8 ชั่วโมง', text)
        self.assertFalse('/*@KIT*/' in text.splitlines())
        for fps in (30, 60):
            run(ASSETS / 'remotion-addon/prepare.py', self.page, '--fps', str(fps),
                '--public-dir', self.tmp / str(fps))
        for fps in (30, 60):
            cfg = json.loads((self.tmp / str(fps) / 'vibe.json').read_text())
            self.assertEqual((cfg['fps'], cfg['duration']), (fps, 22))

    def test_blank_and_page_errors(self):
        self.page.write_text('<canvas></canvas><script>throw Error("probe")</script>', encoding='utf-8')
        log = run(SCRIPTS / 'check.py', self.page, self.tmp, success=False)
        self.assertIn('blank picture', log)
        self.assertIn('PAGEERROR', log)

    def test_lost_context(self):
        self.page.write_text("""<canvas></canvas><script>
          const gl = document.querySelector('canvas').getContext('webgl2');
          gl.getExtension('WEBGL_lose_context').loseContext();
        </script>""", encoding='utf-8')
        log = run(SCRIPTS / 'check.py', self.page, self.tmp, '--allow-blank', success=False)
        self.assertIn('WebGL context lost', log)

    def test_preview(self):
        run(SCRIPTS / 'check.py', self.page, self.tmp, '--views', 't=1|t=10')
        self.assertTrue((self.tmp / 'sheet.png').exists())
