"""Every clip builds its own place: no ready-made sets in the kit, no example page to copy, one checklist as the standard."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VIDEO = ROOT / 'skills/vibe-video'
ASSETS = VIDEO / 'assets'
THREE = ASSETS / 'remotion-addon/node_modules/three/build/three.module.js'
sys.path.insert(0, str(VIDEO / 'scripts'))
from runtime import kit_source

HARNESS = r'''
import * as THREE from '@THREE@';
import fs from 'fs';
const any = () => new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'then' ? undefined
  : k === 'data' ? new Uint8ClampedArray(64 * 64 * 4) : (k === 'width' || k === 'height' ? 64 : any()), apply: () => any(), set: () => true, construct: () => any() });
globalThis.document = { createElement: () => ({ getContext: () => any(), style: {}, width: 64, height: 64, appendChild() {}, addEventListener() {} }),
  getElementById: () => null, body: any(), documentElement: any(), addEventListener() {} };
globalThis.window = globalThis; globalThis.innerWidth = 1080; globalThis.innerHeight = 1920; globalThis.location = { search: '?render=1' }; globalThis.addEventListener = () => {};
const kit = new Function('THREE', fs.readFileSync('@KIT@', 'utf8') + '\nreturn createKit;')(THREE)(THREE, any());
const out = { sets: kit.SCENES, refused: {} };
for (const name of ['city', 'office', 'forest', 'canyon', 'site']) try { kit.buildScene(name); out.refused[name] = ''; } catch (e) { out.refused[name] = e.message; }
const HUT = (v, k) => { const P = k.parts, b = P.builder(); const stool = P.proto('stool', c => c.put(P.R(.4, .04, .4, .01), P.M('wood', '#d8c8ae', { peel: .3 }), 0, .45, 0));
  for (let i = 0; i < 40; i++) b.use(stool, i % 8, 0, Math.floor(i / 8)); b.flush({ name: 'hut' }); return { real: true, fog: '#ccd6de', outdoor: true }; };
HUT.setName = 'forest'; const info = kit.buildScene(HUT, 'golden'); let meshes = 0; kit.world.traverse(o => { if (o.isMesh) meshes++; });
const both = [[[0, 0], [.2, 0], [.2, .3], [0, .3]], [[0, .3], [.2, .3], [.2, 0], [0, 0]]].map(p => { const g = kit.parts.lathe(p, 8), N = g.attributes.normal, P = g.attributes.position; let s = 0;
  for (let i = 0; i < P.count; i++) s += P.getX(i) * N.getX(i) + P.getZ(i) * N.getZ(i); return s > 0; });
out.outward = both; out.custom = { name: info.name, variant: info.variant, meshes };
console.log(JSON.stringify(out));
'''


def read(*parts):
    return ROOT.joinpath(*parts).read_text(encoding='utf-8')


class Places(unittest.TestCase):
    def test_kit_ships_no_ready_made_sets(self):
        if shutil.which('node') is None or not THREE.exists():
            self.skipTest('node or three (npm ci in remotion-addon) missing')
        with tempfile.TemporaryDirectory() as d:
            f, kit = Path(d) / 'run.mjs', Path(d) / 'kit.js'
            kit.write_text(kit_source(), encoding='utf-8')
            f.write_text(HARNESS.replace('@THREE@', THREE.as_uri()).replace('@KIT@', kit.as_posix()), encoding='utf-8')
            out = subprocess.run(['node', str(f)], capture_output=True, text=True, timeout=300)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        r = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertEqual(r['sets'], ['soi'])                       # the street the demos and tests stand on
        for name, message in r['refused'].items():
            self.assertIn('references/scenes.md', message, name)   # an old call says where to go
        self.assertEqual((r['custom']['name'], r['custom']['variant']), ('forest', 'golden'))
        self.assertGreater(r['custom']['meshes'], 0)
        self.assertEqual(r['outward'], [True, True])               # a turned shape faces outward whichever way its profile is written

    def test_checklist_has_fifteen_techniques(self):
        text = read('skills/vibe-video/references/realism-checklist.md')
        self.assertEqual([int(n) for n in re.findall(r'^\| (\d+) \| \*\*', text, re.M)], list(range(1, 16)))
        self.assertIn('peel', text)
        for doc in ('skills/clip/SKILL.md', 'skills/vibe-video/SKILL.md', 'agents/set-builder.md', 'agents/clip-reviewer.md'):
            self.assertIn('realism-checklist.md', read(doc), doc)

    def test_checklist_says_what_each_style_must_show(self):
        text = read('skills/vibe-video/references/realism-checklist.md')
        table = text.split('## What must be seen')[1].split('\n## ')[0]
        rows = {name: row for row in table.splitlines() if row.startswith('| `') for name in re.findall(r'`(\w+)`', row.split('|')[1])}
        kit = read('skills/vibe-video/assets/kit.js').split('const STYLES = {')[1].split('\n  };')[0]
        self.assertEqual(set(rows), set(re.findall(r'^\s+(\w+):\s+\{ label', kit, re.M)))
        self.assertNotRegex(rows['real'].split('|')[2], r'\b1\b')          # uneven ground is for places that have ground
        self.assertIn('What must be seen', read('agents/clip-reviewer.md'))

    def test_the_place_comes_before_the_shots(self):
        clip = read('skills/clip/SKILL.md')
        steps = re.findall(r'^(\d+)\. \*\*(.+?)[.:]?\*\*', clip, re.M)
        self.assertEqual([int(n) for n, _ in steps], list(range(len(steps))))
        names = [name for _, name in steps]
        self.assertLess(names.index('Place card'), names.index('Direct'))
        self.assertLess(names.index('Direct'), names.index('Build'))

    def test_new_things_stay_in_the_page(self):
        video = read('skills/vibe-video/SKILL.md')
        self.assertNotIn('to kit.js', video)
        self.assertNotIn('as a published artifact', video)
        self.assertIn('Extending in the page', read('skills/vibe-video/references/api.md'))

    def test_clip_starts_from_an_empty_page(self):
        clip = read('skills/clip/SKILL.md')
        self.assertIn('assets/clip-page.html', clip)
        self.assertEqual(re.findall(r'example-(?!\*)[a-z]+', clip), [])   # no named example to start from
        self.assertNotIn('closest example', clip)
        page = read('skills/vibe-video/assets/clip-page.html')
        self.assertIn('SHOTS = []', page)
        self.assertNotIn('makeCharacter', page)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'page.html'
            done = subprocess.run([sys.executable, VIDEO / 'scripts/build.py', ASSETS / 'clip-page.html', out, '--offline'], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertIn('const parts = (() =>', out.read_text(encoding='utf-8'))

    def test_agents_do_not_build_the_old_way(self):
        builder = read('agents/set-builder.md')
        for old in ('low-poly', 'from boxes', 'detail.box', "buildScene('city'"):
            self.assertNotIn(old, builder)
        self.assertIn('hard-edged box', read('agents/clip-reviewer.md'))


if __name__ == '__main__':
    unittest.main()
