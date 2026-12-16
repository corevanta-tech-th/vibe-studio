"""Smoke test: every example page and the playground build and play in a real browser.

For each assets/*.src.html: build it offline, then let scripts/check.py open it at about 20 %, 50 % and 80 % of the clip.
check.py fails on page errors, a lost WebGL context or a blank picture, so a change to kit.js that breaks any example
shows up here instead of in a long render. Framing warnings are printed but do not fail the test (they are a review
matter, see SKILL.md step 4).

Run from the repository root: python -m unittest tests.test_examples -v
Needs: Playwright Chromium (python -m playwright install chromium) and npm ci in skills/vibe-video/assets/remotion-addon.
"""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'
PAGES = sorted(ASSETS.glob('*.src.html'))
# same lookup as remotion-addon/prepare.py, so the test reads the duration the render would use
DURATION = [r'\bconst\s+DUR\s*=\s*([0-9.]+)', r'\.run\(\s*\{\s*duration\s*:\s*([0-9.]+)', r'duration:\s*([0-9.]+)']
PLAYER = re.compile(r'(?m)^[ \t]*(?:(?:const|let|var)\s+\w+\s*=\s*)?(?:await\s+)?kit\.run\s*\(')


def duration(text):
    for pattern in DURATION:
        m = re.search(pattern, text)
        if m:
            return float(m.group(1))
    return None


def run(*args, timeout=900):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, *map(str, args)], env=env, capture_output=True, timeout=timeout)
    return proc.returncode, (proc.stdout + proc.stderr).decode('utf-8', errors='replace')


class Examples(unittest.TestCase):
    def test_pages_found(self):
        names = {p.name for p in PAGES}
        for name in ('example-story.src.html', 'example-hdri.src.html', 'playground.src.html'):
            self.assertIn(name, names)

    def test_every_example_builds_and_plays(self):
        for src in PAGES:
            with self.subTest(page=src.name), tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp)
                page = tmp / src.name.replace('.src.html', '.html')
                code, log = run(SCRIPTS / 'build.py', src, page, '--offline')
                self.assertEqual(code, 0, log)
                text = src.read_text(encoding='utf-8')
                views = []
                if PLAYER.search(text):
                    dur = duration(text)
                    self.assertIsNotNone(dur, 'no clip duration (const DUR = …) found')
                    views = [f't={round(dur * f, 2)}' for f in (.2, .5, .8)]
                args = [SCRIPTS / 'check.py', page, tmp / 'out']
                if views:
                    args += ['--views', '|'.join(views)]
                code, log = run(*args)
                print(f'\n--- {src.name}\n{log.strip()}')
                self.assertEqual(code, 0, log)
                self.assertTrue((tmp / 'out/sheet.png').is_file(), log)


if __name__ == '__main__':
    unittest.main()
