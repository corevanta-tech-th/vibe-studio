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
        for heading in ('## The six levers', '## Three layers', '## Before and after', '## Hook checklist'):
            self.assertIn(heading, hooks)
        self.assertGreaterEqual(hooks.split('## Hook checklist', 1)[1].count('- [ ]'), 8)
        self.assertIn('hooks.md', (SKILLS / 'clip/SKILL.md').read_text(encoding='utf-8'))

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

    def test_director_paths_resolve(self):
        for doc in [DIRECTOR / 'SKILL.md', DIRECTOR / 'references/hooks.md', DIRECTOR / 'references/dialogue.md',
                    *sorted((DIRECTOR / 'assets').glob('*.md'))]:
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
                self.assertLessEqual(len(re.search(r'^description: (.*)$', doc.read_text(encoding='utf-8'), re.M).group(1)), 1024)


if __name__ == '__main__':
    unittest.main()
