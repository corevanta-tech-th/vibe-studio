"""Imported rigged characters: cc0.py import-character / char: specs, and kit.actor (skinning, clips, retargeting) under node.
Synthetic files only: a two-bone column with Idle/Walk clips, and an animations-only file whose bones carry a Mixamo-style prefix."""
import base64
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'
THREE = ASSETS / 'remotion-addon/node_modules/three/build/three.module.js'
sys.path.insert(0, str(SCRIPTS))
import cc0  # noqa: E402
from runtime import kit_source  # noqa: E402


def f32(*v):
    return struct.pack(f'<{len(v)}f', *v)


def gltf_char(prefix='', skin=True, clips=('idle', 'walk')):
    """A 4×1.75 column skinned to Hips (bottom) and Head (top), plus clips. Returns a .gltf dict with an embedded buffer."""
    blob, views, accs = bytearray(), [], []

    def add(data, count, typ, comp=5126, mn=None, mx=None):
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)})
        blob.extend(data)
        a = {'bufferView': len(views) - 1, 'componentType': comp, 'count': count, 'type': typ}
        if mn is not None:
            a['min'], a['max'] = mn, mx
        accs.append(a)
        return len(accs) - 1

    nodes = [{'name': prefix + 'Hips', 'translation': [0, .9, 0], 'children': [1]}, {'name': prefix + 'Head', 'translation': [0, .7, 0]}]
    meshes, skins, scene = [], [], [0]
    if skin:
        ys = [0, 0, 0, 0, 1.75, 1.75, 1.75, 1.75]
        xz = [(-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2)] * 2
        pos = add(b''.join(f32(x, y, z) for (x, z), y in zip(xz, ys)), 8, 'VEC3', mn=[-.2, 0, -.2], mx=[.2, 1.75, .2])
        nor = add(b''.join(f32(0, 0, 1) for _ in range(8)), 8, 'VEC3')
        jnt = add(b''.join(struct.pack('<4H', 0 if y < 1 else 1, 0, 0, 0) for y in ys), 8, 'VEC4', 5123)
        wgt = add(b''.join(f32(1, 0, 0, 0) for _ in ys), 8, 'VEC4')
        idx = add(struct.pack('<24H', 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7), 24, 'SCALAR', 5123)
        ibm = add(b''.join(f32(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -y, 0, 1) for y in (.9, 1.6)), 2, 'MAT4')
        meshes = [{'primitives': [{'attributes': {'POSITION': pos, 'NORMAL': nor, 'JOINTS_0': jnt, 'WEIGHTS_0': wgt}, 'indices': idx}]}]
        nodes.append({'name': 'Body', 'mesh': 0, 'skin': 0})
        skins = [{'joints': [0, 1], 'inverseBindMatrices': ibm}]
        scene = [0, 2]
    t = add(f32(0, 1), 2, 'SCALAR', mn=[0], mx=[1])
    anims = []
    s = 0.7071068
    if 'idle' in clips:
        r = add(f32(0, 0, 0, 1, s, 0, 0, s), 2, 'VEC4')          # head tips 90° about x
        anims.append({'name': 'Idle_Loop', 'samplers': [{'input': t, 'output': r}], 'channels': [{'sampler': 0, 'target': {'node': 1, 'path': 'rotation'}}]})
    if 'walk' in clips:
        tr = add(f32(0, .9, 0, 3, .9, 0), 2, 'VEC3')              # root motion along x (inPlace drops it)
        anims.append({'name': 'Walk_Loop', 'samplers': [{'input': t, 'output': tr}], 'channels': [{'sampler': 0, 'target': {'node': 0, 'path': 'translation'}}]})
    if 'talk' in clips:
        r = add(f32(0, 0, 0, 1, 0, s, 0, s), 2, 'VEC4')          # head turns 90° about y
        anims.append({'name': 'Talking', 'samplers': [{'input': t, 'output': r}], 'channels': [{'sampler': 0, 'target': {'node': 1, 'path': 'rotation'}}]})
    g = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': scene}], 'nodes': nodes, 'accessors': accs, 'bufferViews': views,
         'buffers': [{'byteLength': len(blob), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(bytes(blob)).decode()}]}
    if meshes:
        g.update(meshes=meshes, skins=skins)
    if anims:
        g['animations'] = anims
    return g


def glb(g):
    return cc0.pack_glb(g, lambda uri: (_ for _ in ()).throw(AssertionError(uri)))


class Characters(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.old = os.environ.get('VIBE_ASSET_CACHE')
        os.environ['VIBE_ASSET_CACHE'] = str(self.tmp / 'cache')

    def tearDown(self):
        if self.old is None:
            os.environ.pop('VIBE_ASSET_CACHE', None)
        else:
            os.environ['VIBE_ASSET_CACHE'] = self.old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pack(self):
        """A zip like a downloaded pack: one character as .gltf + .bin, an animations-only GLB, a static prop, an FBX."""
        g = gltf_char()
        data = base64.b64decode(g['buffers'][0]['uri'].split(',', 1)[1])
        g['buffers'][0]['uri'] = 'Hero.bin'
        static = {'asset': {'version': '2.0'}, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Crate'}]}
        z = self.tmp / 'Pack.zip'
        with zipfile.ZipFile(z, 'w') as f:
            f.writestr('Pack/glTF/Hero.gltf', json.dumps(g))
            f.writestr('Pack/glTF/Hero.bin', data)
            f.writestr('Pack/glTF/Moves.glb', glb(gltf_char('mixamorig:', skin=False, clips=('talk',))))
            f.writestr('Pack/glTF/Crate.glb', glb(static))
            f.writestr('Pack/FBX/Hero.fbx', b'fbx')
            f.writestr('__MACOSX/Pack/._Hero.gltf', b'junk')
        return z

    def test_import_and_resolve(self):
        done = dict(cc0.import_character(self.pack(), source='Test Pack'))
        self.assertEqual(sorted(done), ['hero', 'moves'])                     # the static prop is skipped
        self.assertEqual(done['hero']['bones'], 2)
        self.assertEqual(done['hero']['clips'], ['Idle_Loop', 'Walk_Loop'])
        self.assertEqual(done['moves']['skins'], 0)
        self.assertFalse(any(p.suffix == '.fbx' for p in (self.tmp / 'cache/characters').iterdir()))
        p = cc0.resolve('char:hero')
        self.assertEqual((p['kind'], p['id'], p['licence']), ('char', 'hero', 'CC0'))
        self.assertEqual(base64.b64decode(p['glb'])[:4], b'glTF')
        self.assertIn('Test Pack', p['credit'])
        self.assertIn('2 bones', cc0.summary(p))
        self.assertEqual(cc0.guess_clip('walk', p['clips']), 'Walk_Loop')
        self.assertEqual(cc0.guess_clip('idle', ['Idle_Gun', 'Idle_Loop', 'Idle']), 'Idle_Loop')
        with self.assertRaises(cc0.AssetError) as e:
            cc0.resolve('char:nobody')
        self.assertIn('hero', str(e.exception))

    def test_local_file_and_name(self):
        f = self.tmp / 'one.glb'
        f.write_bytes(glb(gltf_char()))
        p = cc0.resolve(f'char:{f}')
        self.assertEqual(p['clips'], ['Idle_Loop', 'Walk_Loop'])
        done = cc0.import_character(f, name='Mali Hero', licence='CC-BY 4.0')
        self.assertEqual(done[0][0], 'mali-hero')
        self.assertIn('CC-BY 4.0', cc0.resolve('char:mali-hero')['credit'])

    def test_fbx_only_pack_says_why(self):
        z = self.tmp / 'fbx.zip'
        with zipfile.ZipFile(z, 'w') as f:
            f.writestr('a/Hero.fbx', b'fbx')
        with self.assertRaises(cc0.AssetError) as e:
            cc0.import_character(z)
        self.assertIn('glTF', str(e.exception))

    def test_cli(self):
        z = self.pack()
        env = dict(os.environ)
        out = subprocess.run([sys.executable, str(SCRIPTS / 'cc0.py'), 'import-character', str(z), '--source', 'Test Pack'],
                             capture_output=True, text=True, env=env)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('char:hero', out.stdout)
        self.assertIn('walk=Walk_Loop', out.stdout)
        out = subprocess.run([sys.executable, str(SCRIPTS / 'cc0.py'), 'characters'], capture_output=True, text=True, env=env)
        self.assertIn('char:moves', out.stdout)

    def test_kit_actor_in_node(self):
        if shutil.which('node') is None or not THREE.exists():
            self.skipTest('node or three (npm ci in remotion-addon) missing')
        hero = cc0.resolve('char:' + str(self.write('hero.glb', gltf_char())))
        moves = cc0.resolve('char:' + str(self.write('moves.glb', gltf_char('mixamorig:', skin=False, clips=('talk',)))))
        (self.tmp / 'assets.json').write_text(json.dumps({'hero': hero, 'moves': moves}))
        harness = self.tmp / 'run.mjs'
        (self.tmp / 'kit.js').write_text(kit_source(), encoding='utf-8')
        harness.write_text(NODE_HARNESS.replace('@THREE@', THREE.as_uri()).replace('@KIT@', (self.tmp / 'kit.js').as_posix())
                           .replace('@ASSETS@', str(self.tmp / 'assets.json')))
        out = subprocess.run(['node', str(harness)], capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        r = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertEqual(r['clips'], ['Idle_Loop', 'Walk_Loop', 'Talking'])   # the anims file retargets through the bone-name prefix
        self.assertAlmostEqual(r['height'], 2.5, delta=.05)                  # scaled to a kit character, feet on the ground
        self.assertAlmostEqual(r['minY'], 0, delta=.02)
        self.assertGreater(r['idleMove'], .3)                                # the head vertices follow the Idle clip
        self.assertLess(r['walkSlide'], .01)                                 # inPlace: the walk's root motion does not slide the mesh
        self.assertGreater(r['talkMove'], .3)                                # a voice/caption with its name plays the talk clip
        self.assertTrue(r['framed'])                                         # shots can frame it by name
        self.assertEqual(r['warnings'], [])

    def write(self, name, g):
        f = self.tmp / name
        f.write_bytes(glb(g))
        return f


NODE_HARNESS = r'''
import * as THREE from '@THREE@';
import fs from 'fs';
const any = () => new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'data' ? new Uint8ClampedArray(64 * 64 * 4)
  : (k === 'width' || k === 'height' ? 64 : any()), apply: () => any(), set: () => true, construct: () => any() });
globalThis.document = { createElement: () => ({ getContext: () => any(), style: {}, width: 64, height: 64 }) };
globalThis.window = globalThis; globalThis.innerWidth = 1080; globalThis.innerHeight = 1920; globalThis.location = { search: '' };
const warnings = []; console.warn = m => warnings.push(String(m));
const createKit = new Function('THREE', fs.readFileSync('@KIT@', 'utf8') + '\nreturn createKit;')(THREE);
const kit = createKit(THREE, { capabilities: { getMaxAnisotropy: () => 8 }, domElement: {} });
const ASSETS = JSON.parse(fs.readFileSync('@ASSETS@', 'utf8'));
const A = kit.actor(ASSETS.hero, { anims: ASSETS.moves, name: 'Mali', at: [2, 0] });
const geo = () => { let g; A.root.traverse(m => { if (m.isMesh && m.geometry.attributes.position.count === 8) g = m; }); return g; };
const mesh = geo(); const box = new THREE.Box3().setFromObject(mesh);
const top = () => { mesh.updateMatrixWorld(true); return new THREE.Vector3().fromBufferAttribute(mesh.geometry.attributes.position, 6).applyMatrix4(mesh.matrixWorld); };
A.act(0, [[0, 'idle']]); const h0 = top(); A.act(.99, [[0, 'idle']]); const idleMove = top().distanceTo(h0);
A.act(0, [[0, 'walk']]); const w0 = new THREE.Box3().setFromObject(mesh).getCenter(new THREE.Vector3());
A.act(.5, [[0, 'walk']]); const walkSlide = Math.abs(new THREE.Box3().setFromObject(mesh).getCenter(new THREE.Vector3()).x - w0.x);
A.talking = true; A.act(0, [[0, 'idle']]); const t0 = top(); A.act(.99, [[0, 'idle']]); const t1 = top(); A.talking = false;
A.act(.99, [[0, 'idle']]); const talkMove = t1.distanceTo(top());
let framed = true; try { kit.frameShot({ on: 'Mali', size: 'mcu' }, 0, 0); } catch (e) { framed = String(e); }
console.log(JSON.stringify({ clips: A.clips, height: box.max.y - box.min.y, minY: box.min.y, idleMove, walkSlide, talkMove, framed, warnings }));
'''

if __name__ == '__main__':
    unittest.main()
