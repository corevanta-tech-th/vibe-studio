"""Checks on the hook scorer (director) and the shorts tools. Standard library only, no browser.
Run from the repository root with python -m unittest discover -s tests."""
from pathlib import Path
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
DIRECTOR = SKILLS / 'director'
SHORTS = SKILLS / 'shorts'
sys.path.insert(0, str(DIRECTOR / 'scripts'))
sys.path.insert(0, str(SHORTS / 'scripts'))

import thaitext  # noqa: E402
import hookscore  # noqa: E402
import clipread  # noqa: E402
import pace  # noqa: E402
import package  # noqa: E402
import retention  # noqa: E402
import outliers  # noqa: E402

FORMULAS = json.loads((DIRECTOR / 'references/hook-formulas.json').read_text(encoding='utf-8'))
SOI = (SKILLS / 'vibe-video/assets/example-soi.src.html').read_text(encoding='utf-8')
LINK = re.compile(r'\]\(([^)#\s]+)(?:#[^)]*)?\)')

GOOD_PAGE = """
const SHOTS = [
  { t: [0, 2.2], shot: { size: 'MCU' }, caps: ['เงินเดือนเพิ่งเข้าเมื่อวาน แล้วทำไมเหลือ ฿0?'] },
  { t: [2.2, 4.6], shot: { size: 'CU' }, caps: ['เปิดแอปธนาคาร'] },
  { t: [4.6, 7.0], shot: { size: 'MS' }, caps: ['ค่าห้อง ค่ากิน ค่าผ่อน'] },
  { t: [7.0, 9.0], shot: { size: 'CU' }, caps: ['เดือนหน้าเหลือ ฿0 อีกไหม?'] },
];
kit.impact({ t: 1.1, beat: 'hit' });
kit.impact({ t: 6.2, beat: 'climax' });
"""


class ThaiText(unittest.TestCase):
    def test_marks_take_no_width(self):
        self.assertEqual(thaitext.cells('ที่'), 1)
        self.assertEqual(thaitext.cells('น้ำ'), 2)
        self.assertLess(thaitext.cells('เงินเดือนเพิ่งเข้า'), len('เงินเดือนเพิ่งเข้า'))

    def test_spelled_numbers_need_a_unit(self):
        self.assertFalse(thaitext.numbers('ห้ามพลาด'))
        self.assertIn('30', thaitext.numbers('สามสิบวันหลังเลิกกาแฟ'))
        self.assertIn('250', thaitext.numbers('สองร้อยห้าสิบคน'))
        self.assertIn('15000', thaitext.numbers('เงินเดือน 15,000'))

    def test_compact_keeps_thai_vowels(self):
        self.assertEqual(thaitext.compact('ขาย ทุก อย่าง!'), 'ขายทุกอย่าง')


class HookFormulas(unittest.TestCase):
    def test_bank_is_complete(self):
        hooks = FORMULAS['hooks']
        self.assertEqual(len(hooks), 21)
        self.assertEqual(len({h['id'] for h in hooks}), 21)
        for h in hooks:
            for key in ('id', 'name', 'th', 'levers', 'shape', 'line', 'frame', 'fails_when', 'match'):
                self.assertTrue(h.get(key), f"{h.get('id')} missing {key}")
            self.assertTrue(set(h['levers']) <= {1, 2, 3, 4, 5, 6}, h['id'])
            for pattern in h['match']:
                re.compile(pattern)
            self.assertTrue(thaitext.THAI.search(h['line']), f"{h['id']} example is not Thai")
        self.assertIn('Jake Schincariol', FORMULAS['note'])

    def test_each_example_classifies_as_its_own_formula(self):
        for h in FORMULAS['hooks']:
            found, _ = hookscore.classify(h['line'])
            self.assertEqual(found and found['id'], h['id'], h['line'])


class HookScore(unittest.TestCase):
    GOOD = ['ทำไมคนเงินเดือน 15,000 เก็บเงินได้มากกว่าคนเงินเดือน 50,000?',
            'เงินเดือนเพิ่งเข้าเมื่อวาน แล้วทำไมเหลือศูนย์บาท?']
    LAZY = ['สวัสดีครับ วันนี้จะมาเล่าเรื่องหนึ่ง', 'นี่คือต้นไม้ที่สวยที่สุด']

    def test_good_beats_lazy_by_a_margin(self):
        good = min(hookscore.score(x, [])['verdict'] for x in self.GOOD)
        lazy = max(hookscore.score(x, [])['verdict'] for x in self.LAZY)
        self.assertGreater(good - lazy, 25)
        for x in self.LAZY:
            self.assertEqual(hookscore.score(x, [])['band'], 'WEAK')

    def test_weakest_link_pulls_the_verdict_down(self):
        r = hookscore.score(self.GOOD[0], [])
        mean = sum(r['properties'].values()) / 5
        self.assertLessEqual(r['verdict'], round(mean))

    def test_slow_line_loses_fit(self):
        quick = hookscore.score(self.GOOD[1], [], seconds=2.0)['properties']['FIT']
        slow = hookscore.score(self.GOOD[1], [], seconds=5.5)['properties']['FIT']
        self.assertGreater(quick, slow)

    def test_a_word_inside_another_word_does_not_count(self):
        for text, words in (('แก้วใบนี้', ['แก']), ('เกินไปแล้ว', ['กิน']), ('สายไฟขาด', ['สาย']), ('ทันทีเลย', ['ทัน'])):
            with self.subTest(text=text):
                self.assertEqual(hookscore.hits(text, words), 0)
        self.assertEqual(hookscore.hits('แกมาสาย ไม่ทัน', ['แก', 'สาย', 'ทัน']), 3)

    def test_two_questions_lose_the_gap(self):
        self.assertGreater(hookscore.gap('เงินหาย แต่ใครกิน?'), hookscore.gap('ทำไมเงินหาย แต่ใครกิน?'))

    def test_fiction_gets_faults_and_no_score(self):
        good, two = 'เก้าอี้ของตาไม่มีใครนั่ง แต่มันอุ่นอยู่', 'ใครปิดไฟ แล้วทำไมมันหัวเราะ'
        self.assertEqual(hookscore.story_check(good)['faults'], [])
        self.assertIn('two questions', hookscore.story_check(two)['faults'][0])
        self.assertIn('introducing', hookscore.story_check('นี่คือต้น คนที่ไม่เคยหลับ')['faults'][0])
        out = subprocess.run([sys.executable, str(DIRECTOR / 'scripts/hookscore.py'), '--story', '--hook', good], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        self.assertEqual(out.returncode, 0, out.stderr); self.assertNotIn('VERDICT', out.stdout); self.assertNotIn('winner', out.stdout)

    def test_overlay_copy_is_flagged(self):
        line = 'เงินเดือนเพิ่งเข้าเมื่อวาน แล้วทำไมเหลือศูนย์บาท?'
        self.assertTrue(hookscore.overlay_issues(line, 'เงินเดือนเพิ่งเข้าเมื่อวาน'))
        self.assertFalse(hookscore.overlay_issues(line, '฿0'))

    def test_cli_ranks_and_names_a_winner(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'hooks.txt'
            p.write_text('\n'.join(self.LAZY + self.GOOD), encoding='utf-8')
            out = subprocess.run([sys.executable, str(DIRECTOR / 'scripts/hookscore.py'), str(p), '--json'],
                                 capture_output=True, text=True, encoding='utf-8', check=True).stdout
        ranked = json.loads(out)
        self.assertEqual(len(ranked), 4)
        self.assertEqual([r['verdict'] for r in ranked], sorted((r['verdict'] for r in ranked), reverse=True))
        self.assertIn(ranked[0]['hook'], self.GOOD)


class Pace(unittest.TestCase):
    def kinds(self, report, level=None):
        return {(f['level'], f['kind']) for f in report['findings'] if level in (None, f['level'])}

    def test_example_soi_fade_in_fails_the_hook(self):
        r = pace.check(SOI)
        self.assertIn(('FAIL', 'HOOK'), self.kinds(r))

    def test_good_page_passes_the_hook(self):
        r = pace.check(GOOD_PAGE)
        self.assertNotIn('HOOK', {f['kind'] for f in r['findings'] if f['level'] in ('FAIL', 'WARN')})
        self.assertNotIn('PAYOFF', {f['kind'] for f in r['findings']})

    def test_times_kept_in_constants_are_read(self):
        page = """
        // const HIT = 99, it's only a note
        const DUR = 9, CUT = [0, 2.2, 4.6];
        const HIT = CUT[1]
          + .4, T = { peak: 1 + 1.5 };
        const SHOTS = [
          { t: [CUT[0], CUT[1]], shot: { size: 'MCU' }, caps: ['เงินเดือนเพิ่งเข้า'] },
          { t: [CUT[1], CUT[2]], keys: { t: 3 }, caps: ['เปิดแอป'] },
          { t: [CUT[2], DUR], fadeOut: DUR - 8.5, caps: ['เหลือ 0'] },
        ];
        kit.impact({ t: HIT, beat: 'hit' });
        kit.impact({ at: [0, 0, 0], t: T.peak, beat: 'climax' });
        """
        self.assertEqual([(s['start'], s['end']) for s in clipread.shots(page)], [(0, 2.2), (2.2, 4.6), (4.6, 9)])
        self.assertEqual(clipread.shots(page)[-1]['fade_out'], .5)
        self.assertEqual([c['t'] for c in clipread.cues(page)], [2.5, 2.6])
        r = pace.check(page)
        self.assertEqual(r['duration'], 9)
        self.assertTrue([f for f in r['findings'] if f['kind'] == 'PAYOFF' and '2.5 s' in f['msg']], r['findings'])
        self.assertFalse([f for f in r['findings'] if f['kind'] == 'PAGE'])

    def test_times_that_cannot_be_read_are_named(self):
        page = """
        let beat = 0; beat += 2;
        const HIT = later(4), t = 5;
        const SHOTS = [{ t: [0, 2], caps: ['หนึ่ง'] }, { t: [2, beat], caps: ['สอง'] }, { t: [4, 6], caps: ['สาม'] }];
        for (const t of [1, 3]) kit.mark('!', { t });
        kit.impact({ t: HIT, beat: 'climax' });
        """
        r = pace.check(page)
        self.assertEqual(r['shots'], 2)
        found = [(f['level'], f['msg']) for f in r['findings'] if f['kind'] == 'PAGE']
        self.assertEqual([level for level, _ in found], ['FAIL', 'WARN', 'NOTE'])
        self.assertIn('shot 2 (t: [2, beat])', found[0][1])
        self.assertIn('climax was not checked', found[1][1])
        said = io.StringIO()
        with redirect_stderr(said):
            clipread.say_unread(page)
        self.assertIn('[2, beat]', said.getvalue())

    def test_parser_reads_shots(self):
        s = clipread.shots(GOOD_PAGE)
        self.assertEqual(len(s), 4)
        self.assertEqual((s[0]['start'], s[-1]['end']), (0, 9.0))
        self.assertIn('฿0', s[0]['caps'][0]['text'])


class Package(unittest.TestCase):
    def issues(self, r):
        return {k for k, _ in r['issues']}

    def test_long_and_vague_titles_are_flagged(self):
        r = package.check('คลิปนี้ต้องดู!!! ' + 'สุดยอดมาก ' * 12)
        self.assertTrue({'length', 'feed', 'shouting'} <= self.issues(r))

    def test_cover_that_repeats_the_title(self):
        r = package.check('ป้าขายทุกอย่างในซอยนี้', cover='ขายทุกอย่าง')
        self.assertIn('cover', ' '.join(self.issues(r)))

    def test_promise_must_be_in_the_clip(self):
        said = clipread.clip_text(GOOD_PAGE)
        broken = package.check('เงินเดือน 100 บาท ทำยังไง', clip_said=said)
        kept = package.check('เงินเดือนเข้า แล้วเหลือ ฿0', clip_said=said)
        self.assertIn('promise', self.issues(broken))
        self.assertNotIn('promise', self.issues(kept))

    def test_too_many_hashtags(self):
        r = package.check('เงินเดือนหมดเร็ว', tags=' '.join(f'#t{i}' for i in range(61)))
        self.assertTrue(any('60' in m for _, m in r['issues']))


class Retention(unittest.TestCase):
    def test_cliff_is_named_by_shot_and_rewatch_is_seen(self):
        rows = [(0, 100), (1, 96), (2, 93), (3, 91), (4, 89), (5, 88), (6, 86), (7, 84),
                (8, 70), (9, 68), (10, 67)]
        s = clipread.shots(GOOD_PAGE)
        r = retention.read(rows, duration=10, shots=s, caps=clipread.plain_caption_times(s))
        top = r['cliffs'][0]
        self.assertEqual(top['at_seconds'], 7)
        self.assertEqual(top['shot'], 4)
        loop = retention.read([(0, 100), (2, 92), (4, 85), (6, 80), (8, 78), (9, 84), (10, 104)], duration=10)
        self.assertTrue(loop['over_100'])
        self.assertTrue(loop['rewatch'])

    def test_low_viewed_share_is_the_biggest_leak(self):
        rows = [(x, 100 - x) for x in range(11)]
        self.assertEqual(retention.read(rows, duration=10, viewed=41)['biggest'], 'swipe')


class Outliers(unittest.TestCase):
    def test_multiple_over_own_median_and_thin_channels_skipped(self):
        rows = [dict(channel='A', title=f'คลิป {i}', views=1000) for i in range(4)]
        rows.append(dict(channel='A', title='ทำไมคนเงินเดือน 15,000 เก็บเงินได้มากกว่า?', views=8000))
        rows += [dict(channel='B', title='x', views=10) for _ in range(2)]
        r = outliers.rank(rows, lo=2.0)
        self.assertEqual(len(r['outliers']), 1)
        self.assertEqual(r['outliers'][0]['multiple'], 8.0)
        self.assertEqual(r['skipped_thin_channels'], [('B', 2)])


class Docs(unittest.TestCase):
    def test_shorts_frontmatter_and_gate(self):
        text = (SHORTS / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\nname: shorts\ndescription: '))
        self.assertIn('Never invent a number', text)
        self.assertIn('ปล่อยเลย หรือแก้ก่อน?', text)

    def test_clip_shows_three_scored_hooks_and_runs_pace(self):
        clip = (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('hookscore.py', clip)
        self.assertIn('top three', clip)
        self.assertIn('pace.py', clip)
        hooks = (DIRECTOR / 'references/hooks.md').read_text(encoding='utf-8')
        self.assertIn('## Score the hooks', hooks)

    def test_licence_is_kept(self):
        for folder in (DIRECTOR, SHORTS):
            notice = (folder / 'LICENSE-youtube-agent-skill').read_text(encoding='utf-8')
            self.assertIn('Copyright (c) 2026 Jake Schincariol', notice)
            self.assertIn('MIT License', notice)
        for doc in (SHORTS / 'SKILL.md', DIRECTOR / 'references/hooks.md', ROOT / 'README.md'):
            self.assertIn('Jake Schincariol', doc.read_text(encoding='utf-8'), doc)

    def test_shorts_links_resolve(self):
        for doc in [SHORTS / 'SKILL.md', *sorted((SHORTS / 'references').glob('*.md'))]:
            for target in LINK.findall(doc.read_text(encoding='utf-8')):
                if re.match(r'[a-z]+:', target):
                    continue
                self.assertTrue((doc.parent / target).exists() or (SHORTS / target).exists(),
                                f'{doc.name}: {target}')


if __name__ == '__main__':
    unittest.main()
