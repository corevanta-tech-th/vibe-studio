"""Motion personalities in kit.motion: one easing set, duration palette and overshoot budget per archetype."""
from pathlib import Path
import unittest
from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[1] / 'skills/vibe-video/assets/kit.js'
SRC = KIT.read_text(encoding='utf-8')
MOTION = SRC[SRC.index('function createVibeMotion'):]


class Personality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()
        cls.tab = cls.browser.new_page()
        cls.tab.set_content('<p id="c"></p>')
        cls.tab.add_script_tag(content=MOTION + '\nwindow.state = {}; window.m = createVibeMotion(null, state);')

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop()

    def js(self, code):
        return self.tab.evaluate(code)

    def peak(self, name):   # largest pose('pop') scale over its duration, minus 1
        return self.js(f"""(() => {{ m.use({name!r}); const d = m.personality().standard; let p = 0;
            for (let i = 0; i <= 200; i++) p = Math.max(p, m.pose('pop', i / 200 * d, 0, d).scale); m.use(null); return p - 1; }})()""")

    def test_default_is_unchanged(self):
        # no personality chosen: the original curves and the original .36 s default
        self.assertEqual(self.js("m.personality().name"), None)
        self.assertEqual(self.js("m.pose('rise', .18, 0).y"), self.js("42 * (1 - (.5 * .5 * (3 - 2 * .5)))"))
        self.assertAlmostEqual(self.js("m.pose('pop', .36, 0).scale"), 1)

    def test_overshoot_budget(self):
        self.assertAlmostEqual(self.peak('premium'), 0, places=3)   # premium never passes its target
        self.assertAlmostEqual(self.peak('playful'), .15, places=2)
        self.assertAlmostEqual(self.peak('energetic'), .22, places=2)
        self.assertLess(self.peak('corporate'), .03)

    def test_duration_palette(self):
        self.assertEqual(self.js("m.use('premium')"), {'name': 'premium', 'quick': .35, 'standard': .5, 'slow': .8, 'overshoot': 0})
        self.assertEqual(self.js("m.use('energetic').standard"), .18)
        # pose() without a duration takes the palette's standard step
        self.assertAlmostEqual(self.js("m.use('premium'); m.pose('rise', .5, 0).y"), 0)
        self.assertGreater(self.js("m.use('premium'); m.pose('rise', .25, 0).y"), 0)
        self.js("m.use(null)")

    def test_directional_easing(self):
        # entrances decelerate (ahead of linear at the midpoint), exits accelerate (behind it), moves are symmetric
        for name in ('playful', 'premium', 'corporate', 'energetic'):
            self.js(f"m.use({name!r})")
            self.assertGreater(self.js("m.ease('enter', .5, 0, 1)"), .5, name)
            self.assertLess(self.js("m.ease('exit', .5, 0, 1)"), .5, name)
            self.assertAlmostEqual(self.js("m.ease('move', .5, 0, 1)"), .5, places=6)
            self.assertEqual(self.js("[m.ease('enter', 0, 0, 1), m.ease('enter', 1, 0, 1), m.ease('exit', 1, 0, 1)]"), [0, 1, 1])
            self.assertAlmostEqual(self.js("m.ease('pop', 1, 0, 'quick')"), 1, places=6)
        self.js("m.use(null)")

    def test_calm_wins(self):
        self.js("m.use('energetic'); state.calm = true")
        self.assertEqual(self.js("m.pose('pop', .05, 0).scale"), 1)   # reduced motion: no pop, no overshoot
        self.assertLessEqual(self.js("Math.max(...Array.from({length: 101}, (_, i) => m.ease('pop', i / 100, 0, 1)))"), 1)
        self.js("state.calm = false; m.use(null)")

    def test_caption_strength_follows_personality(self):
        def lift(name):
            return self.js(f"""(() => {{ m.use({name!r}); const el = document.getElementById('c');
                const words = [{{text: 'เห็น', start: 0, end: 1}}];
                let top = 0; for (let i = 1; i < 60; i++) {{ m.caption(el, words, i / 100, {{emphasis: ['เห็น']}});
                  const s = el.children[0].style.transform.match(/scale\\(([\\d.]+)\\)/); if (s) top = Math.max(top, +s[1]); }}
                m.use(null); return top; }})()""")
        self.assertLess(lift('premium'), lift('energetic'))

    def test_errors(self):
        with self.assertRaises(Exception):
            self.js("m.use('bouncy')")
        with self.assertRaises(Exception):
            self.js("m.ease('slide', 0)")


if __name__ == '__main__':
    unittest.main()
