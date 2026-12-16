import pathlib, sys, unittest
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'))
import foley

SR = 44100


def hits(x, win=.005, rel=.45):
    """Where the loudness jumps up: the heel, then the toe."""
    w = int(win * SR); e = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
    rise = np.where((e[1:] > e[:-1] * 1.6) & (e[1:] > rel * e.max()))[0] + 1
    out = []
    for r in rise:
        if not out or r - out[-1] > 4: out.append(r)
    return [r * win for r in out]


class FootstepTest(unittest.TestCase):
    def test_heel_then_toe(self):
        rng = np.random.default_rng(3)
        for surface in foley.SURFACES:
            x = foley.footstep(surface, 'walk', rng=rng)
            self.assertLessEqual(np.max(np.abs(x)), .81)
            self.assertLess(np.sqrt(np.mean(x[-int(.05 * SR):] ** 2)), .01)      # dies away, no hiss to the end

    def test_toe_lands_sooner_when_running(self):
        def gap(gait):
            rng = np.random.default_rng(4); g = []
            for _ in range(20):
                h = hits(foley.footstep('stone', gait, rng=rng), rel=.15)
                if len(h) >= 2: g.append(h[1] - h[0])
            return np.median(g)
        self.assertGreater(gap('walk'), gap('run'))

    def test_takes_differ_and_repeat_with_seed(self):
        a = foley.takes('wood', 'walk', count=4, seed=9); b = foley.takes('wood', 'walk', count=4, seed=9)
        self.assertTrue(all(np.allclose(x, y) for x, y in zip(a, b)))
        self.assertFalse(np.allclose(a[0], a[1]))

    def test_wet_adds_splash(self):
        dry = foley.footstep('stone', 'walk', False, np.random.default_rng(1))
        wet = foley.footstep('stone', 'walk', True, np.random.default_rng(1))
        tail = slice(int(.06 * SR), int(.2 * SR))
        self.assertGreater(np.sqrt(np.mean(wet[tail] ** 2)), np.sqrt(np.mean(dry[tail] ** 2)))


if __name__ == '__main__':
    unittest.main()
