"""Checks on the Instagram caption linter (shorts).
Run from the repository root with python -m unittest discover -s tests."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
SHORTS = SKILLS / 'shorts'
sys.path.insert(0, str(SHORTS / 'scripts'))

import caption  # noqa: E402
import clipread  # noqa: E402
import package  # noqa: E402

LINK = re.compile(r'\]\(([^)#\s]+)(?:#[^)]*)?\)')
NEWS = """OpenAI ให้ AI สองตัวช่วยกันจัดงานแต่งงานจริง ตั้งแต่จองสถานที่ไปจนถึงเลือกดอกไม้ แล้วมันก็พลาดในเรื่องที่ไม่มีใครคิดว่าจะพลาด

มันไม่ได้พลาดเพราะไม่ฉลาด แต่พลาดเพราะไม่ได้ถามเจ้าของงาน

ถ้าเป็นงานของคุณ จะยอมให้ AI ตัดสินใจแทนแค่ไหน

#AI #OpenAI #ข่าวไอที"""


def status(report, name):
    return [c['status'] for c in report['checks'] if c['check'] == name]


class Caption(unittest.TestCase):
    def test_thai_and_mixed_hashtags_are_counted_whole(self):
        r = caption.analyse(NEWS)
        self.assertEqual(r['hashtags'], ['#AI', '#OpenAI', '#ข่าวไอที'])
        self.assertEqual(clipread.HASHTAG.findall('#น้ำท่วม #กรุงเทพฯ #รู้ทันAI2026'), ['#น้ำท่วม', '#กรุงเทพฯ', '#รู้ทันAI2026'])

    def test_closing_thai_question_is_the_ask(self):
        r = caption.analyse(NEWS)
        self.assertEqual(r['asks'], ['answer a question'])
        self.assertEqual(r['verdict'], 'READY')

    def test_asks_and_words_that_only_look_like_asks(self):
        for text, asks in {
            'คุณเลือกแบบไหน': ['answer a question'],
            'งานนี้กี่บาทครับ': ['answer a question'],
            'ใครเคยเจอบ้าง': ['answer a question'],
            'ข้อไหนที่ยังไม่ได้ทำ คอมเมนต์บอกกันได้': ['comment'],
            'แชร์ให้เพื่อนที่ต้องรู้': ['share'],
            'Comment SAFE and I will send it': ['comment'],
            'แชร์ลูกโซ่กลับมาแล้ว': [],
            'ประชุมเลื่อนไปเดือนหน้า': [],
            'ร้านขายรองเท้าเซฟตี้': [],
            'เรื่องนี้ไม่มีใคร': [],
        }.items():
            with self.subTest(text=text):
                self.assertEqual(caption.find_asks(text), asks)

    def test_feed_window_ends_at_a_phrase_and_never_splits_a_cluster(self):
        text = 'คำแรก ' + 'น้ำท่วมเมืองเก่าแล้วเรือเข้าไม่ได้' * 8
        for cut in range(8, 120):
            whole, piece = caption.feed_window(text, cut)
            self.assertEqual(whole, 'คำแรก')
            self.assertTrue(text.startswith(whole + ' ' + piece))
            rest = text[len(whole) + 1 + len(piece):]
            self.assertFalse(re.match(r'[\u0E30-\u0E3A\u0E45\u0E47-\u0E4E]', rest), (cut, piece[-3:], rest[:3]))
            self.assertFalse(piece.endswith(tuple('เแโใไ')), (cut, piece[-3:]))
        self.assertEqual(caption.feed_window('สั้น ๆ'), ('สั้น ๆ', ''))

    def test_long_thai_without_spaces_is_flagged(self):
        r = caption.analyse('รหัสผ่านเดียวกันทุกเว็บคือประตูบานเดียวที่เปิดได้ทั้งบ้าน' * 4)
        self.assertEqual(status(r, 'feed'), ['WARN'])

    def test_hashtag_limit_and_broken_tags(self):
        self.assertEqual(caption.analyse('ข่าว\n' + ' '.join(f'#ข่าว{i}' for i in range(5)))['verdict'] == 'FIX', False)
        six = caption.analyse('ข่าว\n' + ' '.join(f'#ข่าว{i}' for i in range(6)))
        self.assertEqual((six['verdict'], status(six, 'hashtags')[0]), ('FIX', 'FAIL'))
        self.assertEqual(status(caption.analyse('ข่าววันนี้\n#ข่าว-ไอที'), 'tag text'), ['WARN'])
        self.assertEqual(status(caption.analyse('ข่าววันนี้\n#AI. #OpenAI'), 'tag text'), [])

    def test_search_phrase_must_be_in_a_sentence(self):
        r = caption.analyse(NEWS, keywords=['งานแต่งงาน', 'ข่าวไอที', 'หุ่นยนต์'])
        self.assertEqual(status(r, 'search'), ['PASS', 'WARN', 'WARN'])

    def test_opener_length_and_empty(self):
        self.assertEqual(status(caption.analyse('สวัสดีครับ วันนี้มีข่าว'), 'opener'), ['WARN'])
        self.assertEqual(status(caption.analyse('#ข่าว มาแล้ว'), 'opener'), ['FAIL'])
        self.assertEqual(status(caption.analyse('ก' * 2201), 'length'), ['FAIL'])
        self.assertEqual(caption.analyse('')['verdict'], 'FIX')

    def test_english_sentence_capital_is_not_a_name(self):
        self.assertEqual(status(caption.analyse('Nobody reads this first line.'), 'hook'), ['NOTE'])
        self.assertEqual(status(caption.analyse('We moved the office to Bangkok.'), 'hook'), ['PASS'])

    def test_cli_exit_code_and_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            for text, code in ((NEWS, 0), ('ข่าว ' + '#ข่าว ' * 6, 1)):
                p = Path(d) / 'c.txt'
                p.write_text(text, encoding='utf-8')
                run = subprocess.run([sys.executable, str(SHORTS / 'scripts/caption.py'), str(p), '--json'], capture_output=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual(json.loads(run.stdout.decode('utf-8'))['characters'], len(text.strip()))

    def test_package_counts_thai_tags_the_same_way(self):
        r = package.check('เงินเดือนหมดเร็ว', tags=' '.join(f'#ข่าว{i}' for i in range(6)))
        self.assertTrue(any('Instagram allows 5' in m for _, m in r['issues']))


class Docs(unittest.TestCase):
    def test_routing(self):
        self.assertIn('scripts/caption.py', (SHORTS / 'SKILL.md').read_text(encoding='utf-8'))
        self.assertIn('caption.py', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

    def test_licence_is_kept(self):
        notice = (SHORTS / 'LICENSE-instagram-agent-skill').read_text(encoding='utf-8')
        self.assertIn('Copyright (c) 2026 Jake Schincariol', notice)
        for doc in (SHORTS / 'SKILL.md', ROOT / 'README.md', ROOT / 'THIRD_PARTY_NOTICES.md'):
            self.assertIn('instagram-agent-skill', doc.read_text(encoding='utf-8'), doc)

    def test_links_resolve(self):
        for doc in [SHORTS / 'SKILL.md', *sorted((SHORTS / 'references').glob('*.md'))]:
            for target in LINK.findall(doc.read_text(encoding='utf-8')):
                if not re.match(r'[a-z]+:', target):
                    self.assertTrue((doc.parent / target).exists(), f'{doc.name}: {target}')

    def test_manifests_agree_on_the_version(self):
        versions = {json.loads((ROOT / f / 'plugin.json').read_text(encoding='utf-8'))['version']
                    for f in ('.claude-plugin', '.codex-plugin')}
        self.assertEqual(len(versions), 1)


if __name__ == '__main__':
    unittest.main()
