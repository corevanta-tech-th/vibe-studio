"""Render speed settings: fast defaults that keep the master's quality, and the render.py flags that control them."""
import pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'skills/vibe-video'


class RenderSpeed(unittest.TestCase):
    def test_config_defaults(self):
        cfg = (ROOT / 'assets/remotion-addon/remotion.config.ts').read_text(encoding='utf-8')
        self.assertIn("setX264Preset('medium')", cfg)
        self.assertIn("setVideoImageFormat('jpeg')", cfg)
        self.assertIn('setJpegQuality(100)', cfg)
        self.assertIn('setCrf(14)', cfg)              # quality target unchanged
        self.assertIn("setPixelFormat('yuv420p')", cfg)

    def test_render_flags(self):
        out = subprocess.run([sys.executable, str(ROOT / 'scripts/render.py'), '--help'], capture_output=True, text=True,
                             encoding='utf-8', check=True).stdout
        for flag in ('--concurrency', '--browser', '--gl', '--verbose'):
            self.assertIn(flag, out)


if __name__ == '__main__':
    unittest.main()
