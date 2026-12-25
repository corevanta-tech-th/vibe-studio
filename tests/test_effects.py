"""Living effects: the old sprite effects are gone, each new one shows and moves, a late first frame is clean, and an impact frame only comes when the page asks.

The page tests need Playwright Chromium, like test_examples. Run from the repository root: python -m unittest tests.test_effects -v
"""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
VIDEO = SKILLS / 'vibe-video'
SCRIPTS = VIDEO / 'scripts'
sys.path.insert(0, str(SCRIPTS))

PLACE = """const PLACE = (variant, k) => { const M = k.parts.M, b = k.parts.builder(); k.plane(40, 40, M('soil', '#a08a6c'), 0, 0, 0, [1, 1], [20, 20]);
  b.put(k.parts.R(9, 3, .3, .06), M('plaster', '#8f9a8a'), 0, 1.5, -4); b.flush(); return { real: true, outdoor: true, fog: '#cfd6dc' }; };"""
BUILD = """kit.ambience(false); kit.buildScene(PLACE, VARIANT); kit.applyStyle(Q.get('style') || 'real');
const FX = Q.get('fx');
if (FX === 'impact') kit.impact({ t: 1, at: [0, .3, 0], power: 1.2, ...(Q.get('frame') ? { frame: Q.get('frame') === '1' ? true : Q.get('frame') } : {}) }); else if (FX) kit.vfx(FX, { t: 0, at: [0, .02, 0], dur: 3, scale: +(Q.get('scale') || 1) });"""


def run(*args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, *map(str, args)], env=env, capture_output=True, timeout=900)
    return proc.returncode, (proc.stdout + proc.stderr).decode('utf-8', errors='replace')


def page(folder):
    """The empty clip page with a yard, a still camera and one effect named in ?fx=."""
    src = (VIDEO / 'assets/clip-page.html').read_text(encoding='utf-8')
    for old, new in ((re.search(r'const PLACE = .*', src).group(0), PLACE), ("kit.buildScene(PLACE, VARIANT); kit.applyStyle(Q.get('style') || 'real');", BUILD),
                     ('  const r = kit.runShots(SHOTS, T);', "  const d = +(Q.get('dist') || 1); kit.camera.position.set(-1 * d, 1.4 * d, 5 * d); kit.camera.lookAt(0, .9 * d, 0); return;")):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    (folder / 'fx.src.html').write_text(src, encoding='utf-8')
    code, log = run(SCRIPTS / 'build.py', folder / 'fx.src.html', folder / 'fx.html', '--offline')
    assert code == 0, log
    return folder / 'fx.html'


class Code(unittest.TestCase):
    def test_the_old_sprites_are_gone(self):
        from runtime import kit_source
        kit = kit_source()
        for old in ("tex: 'puff'", "tex: 'flame'", 'square:', 'burstTex', 'TetrahedronGeometry(r'):
            self.assertNotIn(old, kit)
        for name in ('smoke', 'dust', 'steam', 'fire', 'sparks', 'explosion', 'spray', 'leaves', 'confetti', 'wisps', 'rain', 'snowfall', 'motes', 'fireflies'):
            self.assertRegex(kit, rf'(?m)^\s*(?:.*, )?{name}: o => ', name)
            self.assertIn(f'`{name}`', (VIDEO / 'references/vfx.md').read_text(encoding='utf-8'), name)

    def test_no_page_or_guide_leaves_the_impact_frame_to_the_kit(self):
        kit = (VIDEO / 'assets/kit.js').read_text(encoding='utf-8')
        self.assertNotIn("o.frame ?? 'auto'", kit)
        self.assertEqual(kit.count('o.frame ?? false'), 1); self.assertNotIn("o.frame ?? 'auto'", kit)
        guide = (SKILLS / 'director/references/cause-and-effect.md').read_text(encoding='utf-8')
        for kind in ('light', 'ink'):   # both kinds exist, and the director is told when each one fits
            self.assertIn(f"{kind}: '", kit); self.assertIn(f"`frame: '{kind}'`", guide); self.assertIn(f"`frame: '{kind}'`", (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))
        self.assertIn('no other hit gets one', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))


class Page(unittest.TestCase):
    def test_effects_show_move_and_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); built = page(tmp)
            moving = ['fire', 'smoke', 'dust', 'sparks']
            views = ['fx=explosion&t=.5', 't=.5'] + [f'fx={n}&t={t}' for n in moving for t in ('.4', '.55')]
            code, log = run(SCRIPTS / 'check.py', built, tmp / 'out', '--views', '|'.join(views), '--size', '240x320', '--repeat')
            self.assertEqual(code, 0, log)
            shots = [np.asarray(Image.open(tmp / f'out/v{i}.png').convert('RGB'), dtype=float) for i in range(len(views))]
            differs = lambda a, b: (np.abs(a - b).max(axis=2) > 12).mean()
            self.assertGreater(differs(shots[0], shots[1]), .08, 'explosion')
            for i, name in enumerate(moving):
                with self.subTest(effect=name):
                    a, b = shots[2 + i * 2], shots[3 + i * 2]
                    self.assertGreater(differs(a, shots[1]), .0015, 'cannot be seen')
                    self.assertGreater(differs(a, b), .001, 'does not move')

    def test_impact_frame_only_on_request_and_a_late_first_frame_is_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); built = page(tmp)
            code, log = run(SCRIPTS / 'check.py', built, tmp / 'plain', '--views', 'fx=impact&t=1.7|t=1.7|fx=impact&t=1.02', '--size', '240x320')
            self.assertEqual(code, 0, log); self.assertRegex(log, r'impact: t=1 .*→ heavy')
            late, empty, hit = (np.asarray(Image.open(tmp / f'plain/v{i}.png').convert('L'), dtype=float) for i in range(3))
            self.assertLess(abs(late.mean() - empty.mean()), 25, 'a page opened after the hit must not start with its flash')
            code, log = run(SCRIPTS / 'check.py', built, tmp / 'asked', '--views', 'fx=impact&frame=1&t=1.02', '--size', '240x320')
            self.assertEqual(code, 0, log); self.assertRegex(log, r'impact: t=1 .*→ frame')
            struck = np.asarray(Image.open(tmp / 'asked/v0.png').convert('L'), dtype=float)
            self.assertLess(struck[:60].mean(), hit[:60].mean() * .6, 'the contact should be the only light: the sky goes dark')

    def test_ink_frame_is_drawn_in_a_realistic_style_and_calm_leaves_it_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); built = page(tmp)
            code, log = run(SCRIPTS / 'check.py', built, tmp / 'out', '--views', 'fx=impact&frame=ink&t=1.01|fx=impact&frame=ink&t=1.01&calm=1|fx=impact&frame=ink&t=1.3', '--size', '240x320')
            self.assertEqual(code, 0, log); self.assertRegex(log, r'impact: t=1 .*→ frame \(asked for, ink\)')
            ink, calm, after = (np.asarray(Image.open(tmp / f'out/v{i}.png').convert('L'), dtype=float) for i in range(3))
            drawn = lambda a: ((a < 40) | (a > 215)).mean()
            self.assertGreater(drawn(ink), .8, 'two tones, black and white'); self.assertLess(drawn(calm), .5); self.assertLess(drawn(after), .5, 'the drawn frames are over')

    def test_a_small_cloud_still_melts_together(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); built = page(tmp)
            code, log = run(SCRIPTS / 'check.py', built, tmp / 'out', '--views', 'fx=smoke&scale=.05&dist=.15&t=1.5|dist=.15&t=1.5', '--size', '240x320')
            self.assertEqual(code, 0, log)
            a, b = (np.asarray(Image.open(tmp / f'out/v{i}.png').convert('RGB'), dtype=float) for i in range(2))
            m = np.abs(a - b).max(axis=2) > 10; left = m.copy(); parts = []
            while left.any():   # connected pieces of the cloud
                stack = [tuple(np.argwhere(left)[0])]; left[stack[0]] = False; n = 0
                while stack:
                    y, x = stack.pop(); n += 1
                    for j, i in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= j < m.shape[0] and 0 <= i < m.shape[1] and left[j, i]: left[j, i] = False; stack.append((j, i))
                parts.append(n)
            self.assertGreater(max(parts) / m.sum(), .6, 'smoke for a small thing falls apart into balls')


if __name__ == '__main__':
    unittest.main()
