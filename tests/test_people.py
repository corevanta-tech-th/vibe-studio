"""The clip a new story starts as: a narrator with a real voice, people without boxes or pixels, true size beside true doors."""
import json
import math
from pathlib import Path
import re
import sys
import tempfile
import unittest
import wave

from playwright.sync_api import sync_playwright
from test_foundation import ASSETS, SCRIPTS, run

ROOT = Path(__file__).resolve().parents[1]
SHORTS = ROOT / 'skills/shorts/scripts'
THREE = ASSETS / 'remotion-addon/node_modules/three/build/three.module.js'
PLACE = """const PLACE = (variant, k) => { k.world.add(k.softBox({ size: [6, .1, 6], mat: k.mat('#9a948a', k.pbrProc('concrete'), { triplanar: true }) }));
  window.early = k.makeCharacter({ name: 'early', hat: 'none' }); return { real: true, fog: '#ccd6de', outdoor: true }; };"""
SHOTS = """[
  { t: [0, 1.5], shot: { size: 'mcu', on: 'mali' }, caps: ['ฝนตกแล้ว'] },
  { t: [1.5, 3], shot: { size: 'ws', on: 'mali' }, caps: [{ who: 'mali', text: 'ไปกันเถอะ' }] }]"""
LINES = [('narrator', .1, 'ฝนตกแล้ว', 1.0), ('mali', 1.6, 'ไปกันเถอะ', 1.0)]


def tone(path, seconds):   # a hum that swells and fades like a spoken line
    n = int(16000 * seconds)
    with wave.open(str(path), 'wb') as w:
        w.setparams((1, 2, 16000, 0, 'NONE', 'NONE'))
        w.writeframes(b''.join(int(12000 * math.sin(i * .09) * math.sin(math.pi * i / n)).to_bytes(2, 'little', signed=True) for i in range(n)))


class People(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = tempfile.TemporaryDirectory(); cls.addClassCleanup(d.cleanup); cls.tmp = Path(d.name)
        page = (ASSETS / 'clip-page.html').read_text(encoding='utf-8')
        page = re.sub(r'const PLACE = .*?\n', lambda m: PLACE + '\n', page, count=1).replace('DUR = 15', 'DUR = 3').replace('SHOTS = []', 'SHOTS = ' + SHOTS)
        page = page.replace('/*@VOICES*/', "window.mali = kit.makeCharacter({ name: 'mali', hat: 'none', top: 'shirt' }).at(0, 1); window.kit = kit;\n/*@VOICES*/", 1)
        cls.source, cls.built = cls.tmp / 'clip.src.html', cls.tmp / 'clip.html'
        cls.source.write_text(page, encoding='utf-8')
        lines = []
        for i, (who, t, text, seconds) in enumerate(LINES):
            tone(cls.tmp / f'{i}.wav', seconds); lines.append(dict(who=who, t=t, text=text, audio=f'{i}.wav'))
        (cls.tmp / 'lines.json').write_text(json.dumps(lines, ensure_ascii=False), encoding='utf-8')
        run(SCRIPTS / 'voices.py', cls.tmp / 'lines.json', cls.tmp / 'voices', '--tts', 'none', '--captions', '--duration', '3')
        run(SCRIPTS / 'build.py', cls.source, cls.built, '--offline', '--voices', cls.tmp / 'voices/voices.js')
        cls.pw = sync_playwright().start(); cls.addClassCleanup(cls.pw.stop)
        cls.browser = cls.pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); cls.addClassCleanup(cls.browser.close)
        cls.errors = []; cls.page = cls.browser.new_page(viewport={'width': 180, 'height': 320})
        cls.page.on('pageerror', lambda e: cls.errors.append(str(e)))
        cls.page.route('**/three.module.js', lambda r: r.fulfill(path=str(THREE), content_type='text/javascript'))
        cls.page.goto(cls.built.as_uri() + '?render=1'); cls.page.wait_for_function('window.vibe?.ready', timeout=90000)

    def test_the_page_can_add_its_own_style_and_pose(self):          # what api.md "Extending in the page" promises
        r = self.at(.2, '''(() => { const before = kit.state.style;
          kit.STYLES.dusk = { ...kit.STYLES.real, label: 'DUSK', sat: .95, shTint: [.8, .85, 1.15] }; kit.applyStyle('dusk'); kit.render(.2);
          const style = kit.state.style; kit.applyStyle(before);
          mali.act(.2, [[0, 'idle']]); const y = () => { mali.root.updateMatrixWorld(true); return mali.L.arm.el.getWorldPosition(new kit.THREE.Vector3()).z; };
          const rest = y(); mali.L.arm.sh.rotation.x = -1.2; mali.L.arm.el.rotation.x = -1.4;
          return { style, moved: Math.abs(y() - rest), joints: ['hips', 'torso', 'headPivot'].every(j => mali[j]) && !!mali.R.leg.hp && !!mali.R.leg.kn }; })()''')
        self.assertEqual((r['style'], r['joints']), ('dusk', True))
        self.assertGreater(r['moved'], .1)
        self.assertEqual(self.errors, [])

    def at(self, t, js):
        return self.page.evaluate(f'(() => {{ vibe.setTime({t}); return {js}; }})()')

    def test_narrator_is_heard_and_captioned(self):
        timeline = json.loads((self.tmp / 'voices/timeline.json').read_text(encoding='utf-8'))
        self.assertEqual([t['who'] for t in timeline['tracks']], ['narrator', 'mali'])
        with wave.open(str(self.tmp / 'voices/mix.wav')) as w:
            self.assertGreater(w.getnframes() / w.getframerate(), 2.5)
        cap = "[document.getElementById('cap').textContent, mali.talking, mali.voiceLevel]"
        text, talking, _ = self.at(.6, cap)
        self.assertEqual((text, talking), ('ฝนตกแล้ว', False))        # the narrator moves nobody's lips
        text, talking, level = self.at(2.1, cap)
        self.assertEqual((text, talking), ('ไปกันเถอะ', True))        # a character's own line still does
        self.assertGreater(level, .25)
        self.assertIn('narrator', json.dumps(self.page.evaluate('vibe.speech || []')) + (self.tmp / 'voices/voices.js').read_text(encoding='utf-8'))
        self.assertEqual(self.errors, [])

    def test_empty_page_takes_a_voice(self):
        out = self.tmp / 'empty.html'
        run(SCRIPTS / 'build.py', ASSETS / 'clip-page.html', out, '--offline', '--voices', self.tmp / 'voices/voices.js')
        self.assertIn('kit.captionTrack([', out.read_text(encoding='utf-8'))

    def test_pace_with_and_without_a_voice(self):
        voiced = run(SHORTS / 'pace.py', self.source, '--timeline', self.tmp / 'voices/timeline.json')
        self.assertIn('voice timeline', voiced); self.assertNotIn('VOICE ', voiced)
        early = run(SHORTS / 'pace.py', self.source, '--timeline', self.tmp / 'not-made-yet.json')
        self.assertIn('no voice timeline', early); self.assertIn('shot spans', early)
        half = json.loads((self.tmp / 'voices/timeline.json').read_text(encoding='utf-8')); half['captions'] = half['captions'][:1]
        (self.tmp / 'half.json').write_text(json.dumps(half), encoding='utf-8')
        self.assertIn('neither heard nor shown', run(SHORTS / 'pace.py', self.source, '--timeline', self.tmp / 'half.json'))

    def test_people_fit_a_real_place(self):
        size = """r => { r.root.updateMatrixWorld(true); const b = new kit.THREE.Box3(); r.root.traverseVisible(m => m.isMesh && !m.isSkinnedMesh && b.expandByObject(m, true)); return b.max.y; }"""
        for who in ('mali', 'early'):      # 'early' is made inside the place function, before the place says it is real
            self.assertAlmostEqual(self.page.evaluate(f'({size})({who})'), 1.7, delta=.05, msg=who)
        r = self.page.evaluate("""() => { const out = {}; const top = o => new kit.THREE.Box3().setFromObject(o.root).max.y;
            out.asked = top(kit.makeCharacter({ height: 1.2 })); kit.clearCast(); kit.buildScene('soi'); out.street = kit.makeCharacter({}).opts.height;
            const old = () => ({ fog: '#ccd6de', outdoor: true }); kit.buildScene(old); out.retro = kit.makeCharacter({}).opts.height;
            kit.buildScene((v, k) => { window.r2 = k.makeCharacter({}); return { fog: '#ccd6de' }; }); out.early = r2.opts.height; return out; }""")
        self.assertAlmostEqual(r['asked'], 1.2, delta=.05)
        self.assertEqual((r['street'], r['retro'], r['early']), (1.7, 2.5, 2.5))
        self.page.reload(); self.page.wait_for_function('window.vibe?.ready', timeout=90000)

    def test_no_pixels_or_facets_in_smooth_styles(self):
        look = """(style, rig, look) => { kit.applyStyle(style); const r = kit.makeCharacter({ rig, look, hat: 'cap' }); r.face('laugh').talk(true); kit.render(.35); const o = { tris: 0, small: 0, flat: 0 };
            r.root.traverseVisible(m => { if (!m.isMesh || m.material.side === kit.THREE.BackSide) return; const g = m.geometry; o.tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
              const t = m.material.uniforms && m.material.uniforms.map.value; if (t && t.image.width < 128) o.small++; if (!g.index) o.flat++; }); r.root.removeFromParent(); return o; }"""
        for rig in ('human', 'chibi'):
            for style in ('real', 'anime', 'clay'):
                r = self.page.evaluate(f'({look})("{style}", "{rig}")')
                self.assertEqual(r['small'], 0, (style, rig, r)); self.assertGreater(r['tris'], 8000)
            self.assertEqual(self.page.evaluate(f'({look})("real", "human")')['flat'], 0)
            self.assertGreater(self.page.evaluate(f'({look})("ps1", "{rig}")')['small'], 0)            # retro keeps its pixels
            self.assertEqual(self.page.evaluate(f'({look})("soft", "{rig}", "smooth")')['small'], 0)   # or on request
        self.page.evaluate("kit.applyStyle('real')")

    def test_smooth_face_answers_like_the_pixel_one(self):
        keys = self.page.evaluate("""() => { const S = mali._smooth, seen = {}; for (const k of kit.FACES) { mali.face(k); kit.render(.5); seen[k] = S.faceMat.uniforms.map.value.uuid; }
            mali.face('idle').look(1); kit.render(.5); seen.look = S.faceMat.uniforms.map.value.uuid; mali.look(null); return Object.values(seen); }""")
        self.assertEqual(len(set(keys)), len(keys))
        self.assertEqual(self.errors, [])

    def test_guides_agree_on_the_opening(self):
        for name in ('camera.md', 'scenes.md'):
            text = (ROOT / 'skills/vibe-video/references' / name).read_text(encoding='utf-8')
            self.assertNotRegex(text, r'(?i)open wide|open each act|0–3\s+wide'); self.assertNotIn('2.5-tall', text)
        self.assertIn('Open close', (ROOT / 'skills/vibe-video/references/camera.md').read_text(encoding='utf-8'))
        clip = (ROOT / 'skills/clip/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('"who": "narrator"', clip); self.assertNotIn('voices with `scripts/voices.py` when characters speak', clip)


if __name__ == '__main__':
    unittest.main()
