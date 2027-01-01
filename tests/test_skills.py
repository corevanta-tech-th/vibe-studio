"""Static checks on the skill documents. Run from the repository root with python -m unittest discover -s tests."""
from pathlib import Path
import json
import re
import unittest

SKILLS = Path(__file__).resolve().parents[1] / 'skills'
DIRECTOR = SKILLS / 'director'
LINK = re.compile(r'\]\(([^)#\s]+)(?:#[^)]*)?\)')
CODE_PATH = re.compile(r'`((?:\.\./)?(?:references|assets)/[^`*<>\s]+\.md)`')


def local_targets(text):
    for target in LINK.findall(text) + CODE_PATH.findall(text):
        if not re.match(r'[a-z]+:', target):
            yield target


class DirectorSkill(unittest.TestCase):
    def test_frontmatter(self):
        text = (DIRECTOR / 'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\nname: director\ndescription: '))

    def test_hook_step_is_wired_in(self):
        skill = (DIRECTOR / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('references/hooks.md', skill)
        self.assertIn('first 3 s', skill)
        hooks = (DIRECTOR / 'references/hooks.md').read_text(encoding='utf-8')
        for heading in ('## The six levers', '## Three layers', '## Before and after', '## Choose a story hook', '## Score the hooks'):
            self.assertIn(heading, hooks)
        self.assertIn('hooks.md', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

    def test_body_and_rehook_step_is_wired_in(self):
        skill = (DIRECTOR / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('references/body-and-rehook.md', skill)
        guide = (DIRECTOR / 'references/body-and-rehook.md').read_text(encoding='utf-8')
        for heading in ('## A 25 s clip', '## How many rehooks', '## About 2 minutes', '## Check'):
            self.assertIn(heading, guide)
        for doc in (SKILLS / 'clip/SKILL.md', DIRECTOR / 'references/hooks.md', DIRECTOR / 'assets/beat-sheet-template.md'):
            with self.subTest(doc=doc.name):
                self.assertIn('body-and-rehook.md', doc.read_text(encoding='utf-8'))

    def test_story_spine_and_endings_are_wired_in(self):
        guide = (DIRECTOR / 'references/story-spine.md').read_text(encoding='utf-8')
        for heading in ('## Endings', '## True or made up', '## The five lines', '## Check'):
            self.assertIn(heading, guide)
        self.assertEqual(len(re.findall(r'^\| [1-4] \|', guide, re.M)), 4)
        self.assertRegex(guide, r'\| 1 \| [^|]*\(default\)')
        for doc in (DIRECTOR / 'SKILL.md', SKILLS / 'clip/SKILL.md', DIRECTOR / 'references/body-and-rehook.md',
                    DIRECTOR / 'references/hooks.md', DIRECTOR / 'assets/beat-sheet-template.md'):
            with self.subTest(doc=doc.name):
                self.assertIn('story-spine.md', doc.read_text(encoding='utf-8'))
        for doc in (DIRECTOR / 'SKILL.md', DIRECTOR / 'references/body-and-rehook.md', DIRECTOR / 'assets/director-book-template.md'):
            with self.subTest(no_default_ask=doc.name):
                self.assertNotRegex(doc.read_text(encoding='utf-8'), r'(?i)\bone ask\b|\bAsk: <')

    def test_story_genres_are_wired_in_and_sourced(self):
        read = lambda p: (DIRECTOR / 'references' / p).read_text(encoding='utf-8')
        guide, sources = read('story-genres.md'), read('story-genres-sources.md')
        entries = re.findall(r'^### (.+?) \(.+?\)\n(.*?)(?=^##)', guide, re.M | re.S)
        self.assertEqual(len(entries), 11)
        for name, body in entries:
            with self.subTest(genre=name):
                for field in ('Drives it', 'Hook', 'Middle', 'Line 5 and the turn', 'Talk', 'Usual mistake', 'Checked against'):
                    self.assertIn(f'- **{field}:**', body)
                self.assertRegex(guide, rf'(?m)^\| \S+ {re.escape(name.split(" and ")[0])}')
                for author in re.findall(r'[A-Z][a-z]{2,}', re.search(r'Checked against:\*\* (.+)', body)[1]):
                    self.assertIn(author, sources)
        # Every source row says how it was read, so nobody cites a work we never opened.
        rows = [r.split('|') for r in re.findall(r'^\| (?!Genre|Shape|---).+$', sources, re.M)]
        self.assertTrue(rows)
        for row in rows:
            with self.subTest(source=row[2].strip()):
                self.assertRegex(row[3].strip(), r'^(Opened$|Through )')
        for doc in ('SKILL.md', 'references/story-spine.md', 'references/script-check.md', 'references/genre-playbooks.md'):
            with self.subTest(doc=doc):
                self.assertIn('story-genres.md', (DIRECTOR / doc).read_text(encoding='utf-8'))
        self.assertIn('story-genres.md', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

    def test_story_shapes_are_picked_by_the_director_and_credited(self):
        skill = (DIRECTOR / 'SKILL.md').read_text(encoding='utf-8')
        shapes = (DIRECTOR / 'references/story-shapes.md').read_text(encoding='utf-8')
        for heading in ('## Which one, or none', '## Strange rule, tiny move, huge result', '## Stuck in one place for years', '## Loop'):
            self.assertIn(heading, shapes)
        self.assertIn('**Shape test (every story', skill)
        self.assertIn('Otherwise none', skill)
        self.assertIn('story-shapes.md', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))
        for doc in (shapes, (DIRECTOR / 'references/story-genres-sources.md').read_text(encoding='utf-8'),
                    (SKILLS.parent / 'THIRD_PARTY_NOTICES.md').read_text(encoding='utf-8')):
            for part in ('SoovWrld', 'https://creativecommons.org/licenses/by/4.0/', 'github.com/Soovier/soovwrld-ultimate-animation-kit'):
                self.assertIn(part, doc)

    def test_questions_live_in_one_place(self):
        guide = (DIRECTOR / 'references/story-questions.md').read_text(encoding='utf-8')
        for heading in ('## The three', '## The message', '## Reading the answer', '## When not to ask'):
            self.assertIn(heading, guide)
        for doc in (DIRECTOR / 'SKILL.md', SKILLS / 'clip/SKILL.md', *(DIRECTOR / f'references/{n}.md' for n in ('story-genres', 'story-spine', 'dialogue'))):
            with self.subTest(doc=doc.name):
                text = doc.read_text(encoding='utf-8')
                self.assertIn('story-questions.md', text)
                # the older rules, each of which asked on its own
                self.assertNotRegex(text, r'ending menu|ask which of the four|with a \*\*letter\*\*')

    def test_there_is_one_script_check(self):
        check = (DIRECTOR / 'references/script-check.md').read_text(encoding='utf-8')
        self.assertEqual(re.findall(r'^(\d+)\. \*\*', check, re.M), [str(i) for i in range(1, 11)])
        for name in ('hooks', 'body-and-rehook', 'story-spine', 'dialogue'):
            with self.subTest(doc=name):
                text = (DIRECTOR / f'references/{name}.md').read_text(encoding='utf-8')
                self.assertIn('script-check.md', text); self.assertNotIn('- [ ]', text)
        self.assertIn('script-check.md', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

    def test_guides_agree_on_the_payoff_and_on_feelings(self):
        read = lambda p: (DIRECTOR / p).read_text(encoding='utf-8')
        self.assertNotIn('payoff before 15 s', read('references/genre-playbooks.md'))
        self.assertNotIn('before the middle', read('references/hook-formulas.json'))
        self.assertNotRegex(read('references/hooks.md'), r'(?i)(?<!never )name (the|a) feeling')

    def test_adapted_material_keeps_its_licence(self):
        hooks = (DIRECTOR / 'references/hooks.md').read_text(encoding='utf-8')
        self.assertIn('Muhammad Yasin', hooks)
        notice = (DIRECTOR / 'LICENSE-storytelling-skills').read_text(encoding='utf-8')
        self.assertIn('Copyright (c) 2026 Muhammad Yasin', notice)
        self.assertIn('MIT License', notice)

    def test_dialogue_rules_are_wired_in(self):
        for doc in (DIRECTOR / 'SKILL.md', SKILLS / 'clip/SKILL.md', SKILLS / 'vibe-video/SKILL.md'):
            with self.subTest(doc=doc.parent.name):
                self.assertIn('references/dialogue.md', doc.read_text(encoding='utf-8'))
        dialogue = (DIRECTOR / 'references/dialogue.md').read_text(encoding='utf-8')
        for heading in ('## The narrator', '## The rules', '## Check before handing it over', '## Into a vibe-video clip'):
            self.assertIn(heading, dialogue)
        self.assertIn('how their temper comes out', dialogue)
        self.assertIn('[feeling, 1–3]', dialogue)
        moods = re.search(r'^MOODS = \{(.*)\}', (SKILLS / 'vibe-video/scripts/voices.py').read_text(encoding='utf-8'), re.M).group(1)
        for mood in re.findall(r"'(\w+)':", moods):
            self.assertIn(f'`{mood}`', dialogue)

    def test_director_paths_resolve(self):
        for doc in [DIRECTOR / 'SKILL.md', DIRECTOR / 'references/hooks.md', DIRECTOR / 'references/dialogue.md',
                    DIRECTOR / 'references/body-and-rehook.md', DIRECTOR / 'references/story-spine.md', DIRECTOR / 'references/script-check.md', DIRECTOR / 'references/story-genres.md',
                    DIRECTOR / 'references/story-shapes.md', DIRECTOR / 'references/story-questions.md', *sorted((DIRECTOR / 'assets').glob('*.md'))]:
            text = doc.read_text(encoding='utf-8')
            for target in set(local_targets(text)):
                bases = [doc.parent, DIRECTOR, SKILLS / 'vibe-video']  # the director also names vibe-video's references
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue(any((b / target).exists() for b in bases), f'{doc.name}: {target}')



ANIMATION = SKILLS / 'animation-director'


class AnimationDirectorSkill(unittest.TestCase):
    def test_delivery_check_has_ten_items_and_a_pass_mark(self):
        skill = (ANIMATION / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('the delivery check below', skill)
        section = skill.split('## Delivery check', 1)[1].split('\n## ', 1)[0]
        self.assertEqual(len(re.findall(r'^\d+\. \*\*', section, re.M)), 10)
        self.assertIn('under 8', section)

    def test_starting_numbers_are_wired_in(self):
        principles = (ANIMATION / 'references/principles.md').read_text(encoding='utf-8')
        self.assertIn('## Starting numbers', principles)
        self.assertIn('expoOut', principles)
        self.assertIn('starting numbers', (ANIMATION / 'SKILL.md').read_text(encoding='utf-8'))

    def test_animation_director_paths_resolve(self):
        for doc in [ANIMATION / 'SKILL.md', *sorted((ANIMATION / 'references').glob('*.md'))]:
            text = doc.read_text(encoding='utf-8')
            for target in set(local_targets(text)):
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue(any((b / target).exists() for b in (doc.parent, ANIMATION, SKILLS / 'vibe-video')), f'{doc.name}: {target}')  # it also names vibe-video's references


class UploadLimits(unittest.TestCase):
    """Claude's "Upload a plugin" page refuses longer texts, and `claude plugin validate` does not warn about it."""
    def test_director_guides_are_about_clips_built_in_code(self):
        for doc in [DIRECTOR / 'SKILL.md', *sorted((DIRECTOR / 'references').rglob('*.md')), *sorted((DIRECTOR / 'assets').glob('*.md'))]:
            text = doc.read_text(encoding='utf-8')
            if doc.name == 'SKILL.md':
                text = text.replace('Not for AI video or image generation prompts', '').replace('No AI image or video generation', '').replace('The parts about AI image and video generation', '')
            with self.subTest(file=doc.relative_to(DIRECTOR).as_posix()):
                self.assertNotRegex(text, r'not in vibe-studio|Image-to-video|image-to-video|negative.prompt|prompt_bias|\bAI\b(?! voice)|提示词|text-to-video|\b[IT]2V\b')

    def test_one_shot_length_for_vertical_clips(self):
        files = ['clip/SKILL.md', 'director/SKILL.md', 'vibe-video/SKILL.md', 'vibe-video/references/camera.md', 'director/references/editing-and-assembly.md',
                 'director/references/genre-playbooks.md', 'director/assets/shot-plan-template.md']
        for name in files:
            text = (SKILLS / name).read_text(encoding='utf-8').replace('–', '-')
            with self.subTest(file=name):
                self.assertIn('1.5-3 s', text); self.assertRegex(text, r'6-10(?: shots)?(?: shots)? in 15-20 s')
                self.assertNotRegex(text, r'2-4 s each|every 1\.5-4 s|4-8 shots')

    def test_nothing_stops_clip_or_calls_a_missing_skill(self):
        clip, animation, sfx = ((SKILLS / n).read_text(encoding='utf-8') for n in ('clip/SKILL.md', 'animation-director/SKILL.md', 'audio/sfxwright/GUIDE.md'))
        self.assertIn('## When /clip calls this', animation); self.assertNotIn('/clip already calls this', animation)
        self.assertLess(clip.index('**Review the draft'), clip.index('**Render the final**'))
        self.assertNotRegex(re.sub('sfxwright', '', sfx), r'evergreen-refresh|\w+wright\b')
        self.assertIn('evergreen-refresh', (SKILLS / 'audio/sfxwright/LOCAL-CHANGES.md').read_text(encoding='utf-8'))
        readme = (SKILLS.parent / 'README.md').read_text(encoding='utf-8')
        for skill in SKILLS.glob('*/SKILL.md'):
            self.assertRegex(readme, rf'(?m)^\| `/?{skill.parent.name}` \|', 'missing from the README table')

    def test_six_skills_with_one_owner_per_job(self):
        self.assertEqual(sorted(p.parent.name for p in SKILLS.rglob('SKILL.md')), ['animation-director', 'audio', 'clip', 'director', 'shorts', 'vibe-video'])
        self.assertEqual(sorted(p.name for p in SKILLS.iterdir() if any(f.is_file() and f.suffix != '.pyc' for f in p.rglob('*'))),
                         ['animation-director', 'audio', 'clip', 'director', 'shorts', 'vibe-video'])
        for owner, part, words in (('audio', 'sfxwright/GUIDE.md', ('door creak', 'variations of this hit', 'trademarked sound')),
                                   ('director', 'references/series.md', ('crossovers', 'วางซีรีส์')),
                                   ('vibe-video', 'references/motion-graphics.md', ('kinetic captions', 'ทำโมชั่นกราฟิก'))):
            text = (SKILLS / owner / 'SKILL.md').read_text(encoding='utf-8')
            head = re.search(r'^description: (.*)$', text, re.M).group(1)
            with self.subTest(owner=owner):
                self.assertTrue((SKILLS / owner / part).is_file()); self.assertIn(part, text)
                for word in words: self.assertIn(word, head)

    def test_links_in_every_document_resolve(self):
        for doc in sorted(p for p in SKILLS.rglob('*.md') if 'node_modules' not in p.parts):
            for target in set(LINK.findall(doc.read_text(encoding='utf-8'))):
                if re.match(r'[a-z]+:', target): continue
                with self.subTest(doc=doc.relative_to(SKILLS).as_posix(), target=target):
                    self.assertTrue((doc.parent / target).exists())

    def test_shared_scripts_have_one_copy(self):
        for name in ('envelope.py', 'thai_tts.py', 'openverse.py'):
            text = (SKILLS / 'vibe-video/scripts' / name).read_text(encoding='utf-8')
            self.assertIn('runpy', text); self.assertLess(len(text), 1500, name)

    def test_plugin_descriptions(self):
        root = SKILLS.parent
        texts = {f: json.loads((root / f).read_text(encoding='utf-8'))['description'] for f in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json')}
        for plugin in json.loads((root / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins']:
            texts['.claude-plugin/marketplace.json'] = plugin['description']
        for name, text in texts.items():
            with self.subTest(file=name):
                self.assertLessEqual(len(text), 500)
        self.assertEqual(len(set(texts.values())), 1, 'the manifests describe the plugin differently')

    def test_skill_descriptions(self):
        for doc in sorted(SKILLS.glob('*/SKILL.md')):
            with self.subTest(skill=doc.parent.name):
                text = re.search(r'^description: (.*)$', doc.read_text(encoding='utf-8'), re.M).group(1)
                self.assertLessEqual(len(text), 1024)
                if text[0] not in '"\'': self.assertNotRegex(text, r': | #', 'quote it, or YAML cannot read the frontmatter')


if __name__ == '__main__':
    unittest.main()
