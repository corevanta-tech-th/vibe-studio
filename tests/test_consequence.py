"""What follows from an event: the director plans it, /clip hands it on, and the few sounds a picture can't make by itself reach the mix."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
sys.path.insert(0, str(SKILLS / 'audio/scripts'))


def soundtrack(cues, *args):
    """The built-in mix of a 4 s clip as floats, with its rate."""
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp / 'cues.json').write_text(json.dumps({'duration': 4, 'mood': 'light', 'scene': None, 'events': [], 'cues': cues}), encoding='utf-8')
        done = subprocess.run([sys.executable, SKILLS / 'vibe-video/scripts/soundtrack.py', tmp / 'cues.json', tmp / 'out.wav', '--engine', 'builtin', *args], capture_output=True, text=True)
        if done.returncode: raise AssertionError(done.stdout + done.stderr)
        with wave.open(str(tmp / 'out.wav')) as wav:
            return np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16).astype(float) / 32768, wav.getframerate()


def level(x, sr, a, b): return float(np.sqrt(np.mean(x[int(a * sr):int(b * sr)] ** 2)))


class Plan(unittest.TestCase):
    def test_director_clip_and_reviewer_share_the_step(self):
        for doc in ('director/SKILL.md', 'clip/SKILL.md'):
            self.assertIn('references/cause-and-effect.md', (SKILLS / doc).read_text(encoding='utf-8'), doc)
        self.assertIn('Event chains', (SKILLS.parent / 'agents/clip-reviewer.md').read_text(encoding='utf-8'))
        steps = re.findall(r'^(\d+)\. \*\*', (SKILLS / 'director/SKILL.md').read_text(encoding='utf-8').split('## Pipeline', 1)[1].split('\n## ', 1)[0], re.M)
        self.assertEqual([int(s) for s in steps], list(range(1, 11)))

    def test_it_stays_a_choice(self):
        text = (SKILLS / 'director/references/cause-and-effect.md').read_text(encoding='utf-8')
        self.assertIn('Nothing on this page is compulsory', text)
        self.assertNotIn('cause-and-effect', (SKILLS / 'vibe-video/references/realism-checklist.md').read_text(encoding='utf-8'))

    def test_energy_comes_first_and_the_director_asks_for_impact_frames(self):
        text = (SKILLS / 'director/references/cause-and-effect.md').read_text(encoding='utf-8')
        self.assertLess(text.index('## 1. The energy of each scene'), text.index('## 2. The event chain'))
        for mark in ('**quiet**', '**epic**', '**peak**', "frame: 'light'", "frame: 'ink'"):
            self.assertIn(mark, text)
        for doc in ('director/SKILL.md', 'animation-director/SKILL.md', 'vibe-video/SKILL.md', 'vibe-video/references/vfx.md', 'clip/SKILL.md'):
            self.assertNotRegex((SKILLS / doc).read_text(encoding='utf-8'), r'(?i)kit (choose|picks?|gives it)[^.]{0,30} impact frame', doc)

    def test_every_kit_call_it_names_exists(self):
        text = (SKILLS / 'director/references/cause-and-effect.md').read_text(encoding='utf-8')
        kit = (SKILLS / 'vibe-video/assets/kit.js').read_text(encoding='utf-8')
        api = kit[kit.index('const kitApi = {'):]
        for name in set(re.findall(r'\bkit\.([a-zA-Z]+)', text)):
            self.assertRegex(api, rf'\b{name}\b', name)


class Mix(unittest.TestCase):
    def test_hush_opens_a_hole_and_closes_it(self):
        x, sr = soundtrack([{'t': 0, 'type': 'start'}, {'t': 1.5, 'type': 'vfx', 'name': 'hush', 'dur': .5}])
        self.assertLess(level(x, sr, 1.55, 1.95), 1e-4)
        self.assertGreater(level(x, sr, .8, 1.4), .01)
        self.assertGreater(level(x, sr, 2.4, 3), .01)

    def test_thud_and_rattle_sound_inside_the_hush(self):
        hush = {'t': 1, 'type': 'vfx', 'name': 'hush', 'dur': 1}
        for name, low in (('thud', True), ('rattle', False)):
            x, sr = soundtrack([{'t': 0, 'type': 'start'}, hush, {'t': 1.2, 'type': 'vfx', 'name': name, 'dur': .6, 'power': 1}])
            self.assertLess(level(x, sr, 1.05, 1.15), 1e-3, name)
            self.assertGreater(level(x, sr, 1.2, 1.4), .005, name)
            part = x[int(1.2 * sr):int(1.6 * sr)]; f = np.fft.rfftfreq(len(part), 1 / sr); p = np.abs(np.fft.rfft(part)) ** 2
            self.assertEqual(p[f < 300].sum() > p[f > 1000].sum(), low, name)

    def test_cut_to_black_is_silent(self):
        cut = {'t': 2, 'type': 'cut', 'whip': False, 'shake': False}
        plain, sr = soundtrack([{'t': 0, 'type': 'start'}, cut, {'t': 3, 'type': 'vfx', 'name': 'thud', 'dur': .6, 'power': 1}], '--no-music')
        black, sr = soundtrack([{'t': 0, 'type': 'start'}, {**cut, 'black': True}, {'t': 3, 'type': 'vfx', 'name': 'thud', 'dur': .6, 'power': 1}], '--no-music')
        self.assertGreater(level(plain, sr, 1.93, 2.07), 2 * level(black, sr, 1.93, 2.07))

    def test_audio_skill_gets_the_same_cues(self):
        import from_vibe, engines, mix_audio
        C = {'duration': 3, 'cues': [{'t': 0, 'type': 'start'}, {'t': 1, 'type': 'cut', 'whip': False, 'black': True}, {'t': 1.2, 'type': 'vfx', 'name': 'hush', 'dur': .4},
                                     {'t': 1.6, 'type': 'vfx', 'name': 'thud', 'dur': .6}, {'t': 1.7, 'type': 'vfx', 'name': 'rattle', 'dur': .7}]}
        B = from_vibe.to_brief(C)
        self.assertEqual([s['kind'] for s in B['sfx']], ['impact', 'rumble', 'rattle'])
        self.assertEqual(B['fades'], [{'type': 'hush', 'start': 1.2, 'dur': .4}])
        self.assertGreater(np.abs(engines.BUILTIN['rattle'](np.random.default_rng(1), {'duration': .5})).max(), .1)
        with tempfile.TemporaryDirectory() as folder:
            wav = Path(folder) / 'm.wav'
            with wave.open(str(wav), 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.sin(np.arange(3 * 48000) * .05) * 9000).astype(np.int16).tobytes())
            T = {'duration': 3, 'assets': {'m': {'path': str(wav)}}, 'events': [{'asset': 'm', 'start': 0, 'category': 'music'}], 'fades': B['fades']}
            out = mix_audio.mix(T, target=(None, -1.0))[0][:, 0]; sr = mix_audio.SR
        self.assertLess(level(out, sr, 1.3, 1.5), .05 * level(out, sr, .3, .9))
        self.assertGreater(level(out, sr, 2.1, 2.6), .5 * level(out, sr, .3, .9))


if __name__ == '__main__':
    unittest.main()
