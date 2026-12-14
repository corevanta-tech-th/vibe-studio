import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import wave

from playwright.sync_api import sync_playwright
from test_foundation import ASSETS, SCRIPTS, run


class Story(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.tmp = Path(directory.name)

    def test_voice_and_word_times(self):
        with wave.open(str(self.tmp / 'silent.wav'), 'wb') as wav:
            wav.setparams((1, 2, 16000, 0, 'NONE', 'NONE'))
            wav.writeframes(bytes(32000))
        lines = self.tmp / 'lines.json'
        line = dict(who='hero', text='ทดสอบ', audio='silent.wav', t=0,
                    words=[dict(text='ทดสอบ', start=.2, end=.8)])
        lines.write_text(json.dumps([line], ensure_ascii=False), encoding='utf-8-sig')
        command = [SCRIPTS / 'voices.py', lines, self.tmp, '--captions', '--tts', 'none']
        run(*command)
        env = json.loads((self.tmp / '01_hero.json').read_text())
        self.assertEqual(env['env'], [0] * 30)
        timeline = json.loads((self.tmp / 'timeline.json').read_text(encoding='utf-8'))
        cue = timeline['captions'][0]
        self.assertEqual((cue['start'], cue['end'], cue['timing']), (.2, .8, 'provided'))
        self.assertIn('beyond clip', run(*command, '--duration', '.5', success=False))
        line['words'][0]['end'] = 1.2
        lines.write_text(json.dumps([line]))
        self.assertIn('word times', run(*command, success=False))

    def test_provider_and_cache(self):
        provider = self.tmp / 'provider.json'
        script = (
            "import sys,wave; assert sys.argv[1:] == ['ทดสอบ', '176', '64', sys.argv[-1]]; "
            "w=wave.open(sys.argv[-1],'wb'); w.setparams((1,2,8000,0,'NONE','NONE')); "
            "w.writeframes(bytes([20,35])*2000); w.close()"
        )
        provider.write_text(json.dumps([sys.executable, '-X', 'utf8', '-c', script,
                                        '{text}', '{rate}', '{pitch}', '{out}']))
        lines = self.tmp / 'lines.json'
        lines.write_text(json.dumps([dict(who='boss', t=0, text='ทดสอบ', emotion='panic')]))
        command = [SCRIPTS / 'voices.py', lines, self.tmp / 'เสียง', '--provider', provider, '--captions']
        self.assertIn('duration must be finite', run(*command, '--duration', 'nan', success=False))
        run(*command)
        self.assertIn('cached', run(*command))
        self.assertNotIn('cached', run(*command, '--refresh'))
        timeline = json.loads((self.tmp / 'เสียง/timeline.json').read_text(encoding='utf-8'))
        self.assertEqual(timeline['captions'][0]['timing'], 'estimated')

    def test_windows_boundaries(self):
        spec = importlib.util.spec_from_file_location('voices', SCRIPTS / 'voices.py')
        voices = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(SCRIPTS))
        try:
            spec.loader.exec_module(voices)
        finally:
            sys.path.pop(0)
        markers = [dict(text='มี', start=.1), dict(text='ของ', start=.4)]
        words = voices.align_words('มี ของ!', markers, .9)
        self.assertEqual(words, [dict(text='มี ', start=.1, end=.4),
                                 dict(text='ของ!', start=.4, end=.9)])
        self.assertEqual(voices.align_words('มี 3', markers, .9), [])

    @unittest.skipUnless(importlib.util.find_spec('espeakng_loader'), 'optional Thai draft voice')
    def test_thai_cache(self):
        lines = self.tmp / 'sample.json'
        lines.write_text(json.dumps([dict(who='actor', text=text) for text in ['สวัสดี', 'วันนี้', 'ไปไหน']]))
        args = [SCRIPTS / 'voices.py', lines, self.tmp,
                '--captions', '--duration', '8']
        run(*args)
        first = (self.tmp / 'mix.wav').read_bytes()
        self.assertEqual(run(*args).count('cached '), 3)
        self.assertEqual(first, (self.tmp / 'mix.wav').read_bytes())
        levels = json.loads((self.tmp / '01_actor.json').read_text())['env']
        self.assertGreater(max(levels), .5)

    def test_pose_and_captions_in_browser(self):
        # Use the real WebGL kit, expose it only in this test fixture.
        src = (ASSETS / 'example-soi.src.html').read_text(encoding='utf-8')
        template, built = self.tmp / 'fixture.src.html', self.tmp / 'fixture.html'
        template.write_text(src.replace('const player = kit.run', 'window.testKit=kit; const player = kit.run'), encoding='utf-8')
        run(SCRIPTS / 'build.py', template, built)
        three = ASSETS / 'remotion-addon/node_modules/three/build/three.module.js'
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            page = browser.new_page(viewport={'width': 360, 'height': 640})
            page.route('**/three.module.js', lambda route: route.fulfill(path=str(three), content_type='text/javascript'))
            page.goto(built.as_uri() + '?render=1&nodraw=1')
            page.wait_for_function('window.vibe?.ready', timeout=10000)
            result = page.evaluate("""() => {
              const kit = window.testKit, V = kit.THREE.Vector3, errors = [];
              for (const rig of kit.RIGS) {
                const r = kit.makeCharacter({rig, height:1.77}).at(.2,-1,.7);
                for (const name of kit.REACTIONS) {
                  r.react(name,.4);
                  const a = r.handPosition('R');
                  r.react('panic',1);
                  r.react(name,.4);
                  if (!(a.distanceTo(r.handPosition('R')) < 1e-6)) errors.push([rig,name]);
                }
                for (const side of ['L','R']) {
                  const {sh,el} = r[side].arm;
                  const target = sh.parent.localToWorld(sh.position.clone().add(new V(.04,-.18,.25)));
                  if (!r.reach(side,target) || !(r.handPosition(side).distanceTo(target)<1e-5))
                    errors.push([rig,side,'reach']);
                  if (r.reach(side,[0,500,0])) errors.push([rig,'clamp']);
                }
              }
              const el = document.getElementById('cap');
              kit.captionTrack([{who:'aoi',text:'ของหมด',t:0,start:.1,end:1.4,
                words:[{text:'ของ',start:.1,end:.25},{text:'หมด',start:.4,end:1.4}]}]);
              kit.paintCaption(el,1);
              if (!el.children[1].style.color) errors.push('second word');
              kit.paintCaption(el,.17);
              if (!el.children[0].style.color || el.children[1].style.color) errors.push('seek');
              kit.paintCaption(el,1.5);
              if (!el.hidden || el.textContent) errors.push('end');
              return errors;
            }""")
            browser.close()
        self.assertEqual(result, [])
