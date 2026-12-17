"""Static checks on the skill documents. Run from the repository root with python -m unittest discover -s tests."""
from pathlib import Path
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

    def test_director_paths_resolve(self):
        for doc in [DIRECTOR / 'SKILL.md', DIRECTOR / 'references/hooks.md',
                    *sorted((DIRECTOR / 'assets').glob('*.md'))]:
            text = doc.read_text(encoding='utf-8')
            for target in set(local_targets(text)):
                bases = [doc.parent, DIRECTOR, SKILLS / 'vibe-video']  # the director also names vibe-video's references
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue(any((b / target).exists() for b in bases), f'{doc.name}: {target}')


if __name__ == '__main__':
    unittest.main()
