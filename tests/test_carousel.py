"""Checks on the Instagram caption linter (shorts) and the carousel skill.
The builder test needs Playwright Chromium and skips where Playwright is not installed.
Run from the repository root with python -m unittest discover -s tests."""
from pathlib import Path
import copy
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
CAROUSEL = SKILLS / 'carousel'
SHORTS = SKILLS / 'shorts'
sys.path.insert(0, str(SHORTS / 'scripts'))
sys.path.insert(0, str(CAROUSEL / 'scripts'))

import caption  # noqa: E402
import carousel  # noqa: E402
import clipread  # noqa: E402
import package  # noqa: E402

EXAMPLE = CAROUSEL / 'assets/deck-example.json'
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


class Deck(unittest.TestCase):
    def deck(self, **changes):
        d = carousel.load(EXAMPLE)
        d.update(changes)
        return d

    def messages(self, deck, level=None):
        return [m for lv, _, m in carousel.check(deck) if level in (None, lv)]

    def test_example_is_clean_and_its_caption_is_ready(self):
        d = self.deck()
        self.assertEqual(carousel.check(d), [])
        self.assertEqual(caption.analyse(d['caption'])['verdict'], 'READY')
        self.assertEqual([s['role'] for s in d['slides']], ['cover', 'stake', 'idea', 'idea', 'idea', 'idea', 'recap', 'cta'])

    def test_recap_fills_itself_from_the_ideas(self):
        d = self.deck()
        self.assertEqual(d['slides'][6]['items'], [s['title'] for s in d['slides'] if s['role'] == 'idea'])

    def test_cover_number_must_be_kept(self):
        d = self.deck()
        d['slides'][0]['text'] = '9 เรื่องที่ทำเสร็จในคืนนี้'
        self.assertTrue(any('the cover says 9' in m for m in self.messages(d)))

    def test_copy_limits_measure_thai(self):
        d = self.deck()
        d['slides'][0]['title'] = 'รหัสผ่านเดียวกันทุกเว็บทำให้บัญชีทั้งหมดของคุณเสี่ยงไปพร้อมกัน'
        d['slides'][2]['text'] = 'อีเมลใช้รีเซ็ตรหัสของบัญชีอื่นได้ จึงต้องเปลี่ยนเป็นอันดับแรก ' * 3
        d['slides'][1] = dict(role='stake', title='รหัสผ่านเดียวกันทุกเว็บ')
        d['slides'][-1]['text'] = 'กดติดตามเพจไว้ แล้วแชร์ให้เพื่อนด้วย'
        found = ' '.join(self.messages(d))
        for part in ('headline is about', 'words under the headline', 'repeats the cover', 'asks ('):
            self.assertIn(part, found)

    def test_deck_shape_contrast_and_missing_files(self):
        self.assertTrue(self.messages(self.deck(slides=[]), 'FAIL'))
        d = self.deck()
        self.assertTrue(self.messages(dict(d, slides=d['slides'] * 3), 'FAIL'))
        d['theme'] = dict(d['theme'], muted='#333333', logo='nowhere.png')
        d['slides'][3]['image'] = 'nowhere.png'
        found = ' '.join(self.messages(d, 'FAIL'))
        for part in ('contrast', 'logo not found', 'picture not found'):
            self.assertIn(part, found)

    def test_theme_file_and_deck_theme(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / 'look').mkdir()
            (d / 'look/theme.json').write_text('{"bg": "#0b1f3a", "accent": "#00ffcc", "logo": "l.png"}', encoding='utf-8')
            (d / 'deck.json').write_text('{"theme": {"accent": "#ffffff"}, "slides": []}', encoding='utf-8')
            theme = carousel.load(d / 'deck.json', d / 'look/theme.json')['theme']
        self.assertEqual((theme['bg'], theme['accent']), ('#0b1f3a', '#ffffff'))
        self.assertEqual(Path(theme['logo']).parent.name, 'look')

    def test_page_escapes_the_copy(self):
        d = copy.deepcopy(self.deck())
        d['slides'][1]['title'] = '<script>x</script>'
        d['slides'][0]['alt'] = '"><b>'
        text = carousel.page(d)
        self.assertNotIn('<script>', text)
        self.assertNotIn('"><b>', text)

    def test_copy_check_does_not_need_a_browser(self):
        run = subprocess.run([sys.executable, str(CAROUSEL / 'scripts/carousel.py'), str(EXAMPLE)], capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('ทำให้ครบคืนนี้', run.stdout.decode('utf-8'))


@unittest.skipUnless(importlib.util.find_spec('playwright'), 'Playwright is not installed')
class Build(unittest.TestCase):
    def test_pictures_and_overflow(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            Image.new('RGB', (800, 1000), '#336699').save(d / 'pic.png')
            Image.new('RGBA', (300, 100), '#ffffff').save(d / 'logo.png')
            deck = json.loads(EXAMPLE.read_text(encoding='utf-8'))
            deck['theme'] = dict(logo='logo.png', logo_at='top-right')
            deck['slides'][0]['image'] = deck['slides'][3]['image'] = 'pic.png'
            (d / 'deck.json').write_text(json.dumps(deck, ensure_ascii=False), encoding='utf-8')
            loaded = carousel.load(d / 'deck.json')
            (d / 'out').mkdir()
            (d / 'out/slide-99.png').write_bytes(b'old')
            self.assertEqual(carousel.build(loaded, d / 'out'), [])
            slides = sorted((d / 'out').glob('slide-*.png'))
            self.assertEqual(len(slides), 8)
            for p in slides:
                with Image.open(p) as im:
                    self.assertEqual(im.size, (1080, 1350))
            post = (d / 'out/post.txt').read_text(encoding='utf-8')
            self.assertIn('#รหัสผ่าน', post)
            self.assertIn('ALT TEXT', post)
            self.assertTrue((d / 'out/sheet.png').is_file())
            loaded['slides'][2]['text'] = 'อีเมลใช้รีเซ็ตรหัสของบัญชีอื่นได้ จึงต้องเปลี่ยนเป็นอันดับแรก ' * 30
            self.assertIn(('FAIL', 3), [n[:2] for n in carousel.build(loaded, d / 'out')])


class Docs(unittest.TestCase):
    def test_frontmatter_gate_and_routing(self):
        text = (CAROUSEL / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\nname: carousel\ndescription: '))
        self.assertLessEqual(len(re.search(r'^description: (.*)$', text, re.M).group(1)), 1024)
        self.assertIn('Never invent a number', text)
        self.assertIn('ปล่อยเลย หรือแก้ก่อน?', text)
        shorts = (SHORTS / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('scripts/caption.py', shorts)
        self.assertIn('carousel', shorts)
        self.assertIn('caption.py', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

    def test_licence_is_kept(self):
        for folder in (CAROUSEL, SHORTS):
            notice = (folder / 'LICENSE-instagram-agent-skill').read_text(encoding='utf-8')
            self.assertIn('Copyright (c) 2026 Jake Schincariol', notice)
        for doc in (CAROUSEL / 'SKILL.md', SHORTS / 'SKILL.md', ROOT / 'README.md', ROOT / 'THIRD_PARTY_NOTICES.md'):
            self.assertIn('instagram-agent-skill', doc.read_text(encoding='utf-8'), doc)

    def test_links_resolve(self):
        for doc in [CAROUSEL / 'SKILL.md', *sorted((CAROUSEL / 'references').glob('*.md'))]:
            for target in LINK.findall(doc.read_text(encoding='utf-8')):
                if not re.match(r'[a-z]+:', target):
                    self.assertTrue((doc.parent / target).exists(), f'{doc.name}: {target}')

    def test_manifests_agree_on_the_version(self):
        versions = {json.loads((ROOT / f / 'plugin.json').read_text(encoding='utf-8'))['version']
                    for f in ('.claude-plugin', '.codex-plugin')}
        self.assertEqual(len(versions), 1)


if __name__ == '__main__':
    unittest.main()
