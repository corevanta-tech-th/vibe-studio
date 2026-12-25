"""Realism kit: each technique changes the picture, and the page draws the same frame twice.

Run from the repository root: python -m unittest tests.test_realism -v   (needs Playwright Chromium, like test_examples)
"""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
SCRIPTS = ROOT / 'scripts'
PAGE = ROOT / 'assets/example-realism.src.html'


def run(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, *map(str, args)], env=env, capture_output=True, timeout=900)
    return proc.returncode, (proc.stdout + proc.stderr).decode('utf-8', errors='replace')


class Realism(unittest.TestCase):
    def test_each_technique_changes_the_picture(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            code, log = run(SCRIPTS / 'build.py', PAGE, tmp / 'page.html', '--offline')
            self.assertEqual(code, 0, log)
            techs = ['refraction', 'caustics', 'gi', 'sss', 'wind']
            views = [f't=3&clean=1&tech={t}{off}' for t in techs for off in ('&off=1', '')]
            code, log = run(SCRIPTS / 'check.py', tmp / 'page.html', tmp / 'out', '--views', '|'.join(views), '--size', '270x480', '--repeat')
            self.assertEqual(code, 0, log)
            shots = [np.asarray(Image.open(tmp / f'out/v{i}.png').convert('RGB'), dtype=float) for i in range(len(views))]
            for i, tech in enumerate(techs):
                with self.subTest(technique=tech):
                    changed = (np.abs(shots[i * 2] - shots[i * 2 + 1]).max(axis=2) > 12).mean()
                    self.assertGreater(changed, .004, f'{tech}: on and off look the same')


if __name__ == '__main__':
    unittest.main()
