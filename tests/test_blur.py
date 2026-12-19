"""Motion blur (?mb=N&shutter=S): sub-frames are averaged, the result stays deterministic and still frames are untouched."""
from pathlib import Path
import io
import subprocess
import sys
import tempfile
import unittest
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
LOCAL = KIT / 'assets/remotion-addon/node_modules/three/build'


class MotionBlur(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.page = Path(cls.tmp.name) / 'clip.html'
        subprocess.run([sys.executable, KIT / 'scripts/build.py', KIT / 'assets/example-office.src.html', cls.page], check=True, capture_output=True)
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop(); cls.tmp.cleanup()

    def frame(self, t, query=''):
        tab = self.browser.new_page(viewport={'width': 270, 'height': 480})
        errors = []
        tab.on('pageerror', lambda e: errors.append(str(e)))
        def route(r):
            name = r.request.url.split('/')[-1].split('?')[0]
            if '/three' in r.request.url and (LOCAL / name).exists(): r.fulfill(path=str(LOCAL / name), content_type='text/javascript')
            elif r.request.url.startswith('file:'): r.continue_()
            else: r.abort()
        tab.route('**/*', route)
        tab.add_init_script('window.__vibePreview = true')
        tab.goto(self.page.as_uri() + '?render=1' + query)
        tab.wait_for_function('window.vibe?.ready', timeout=30000)
        tab.evaluate('t => vibe.setTime(t)', t)
        image = Image.open(io.BytesIO(tab.screenshot())).convert('RGB')
        tab.close()
        self.assertEqual(errors, [])
        return image

    def diff(self, a, b):
        return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)

    def test_blur(self):
        t = 3.0   # camera and people move in this clip
        sharp = self.frame(t)
        blur = self.frame(t, '&mb=4&shutter=0.25')
        self.assertGreater(self.diff(sharp, blur), 0.05, 'blur changed nothing')
        self.assertEqual(self.diff(blur, self.frame(t, '&mb=4&shutter=0.25')), 0, 'blurred frame must be deterministic')

    def test_off_is_identical(self):
        t = 3.0
        self.assertEqual(self.diff(self.frame(t), self.frame(t, '&mb=1&shutter=0.25')), 0)
        self.assertEqual(self.diff(self.frame(t), self.frame(t, '&mb=4')), 0, 'mb without a shutter is ignored')


if __name__ == '__main__':
    unittest.main()
