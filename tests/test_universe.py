import runpy
import unittest
from pathlib import Path

plan = runpy.run_path(str(Path(__file__).parents[1]/'skills/cinematic-universe/scripts/universe.py'))['plan']


class Continuity(unittest.TestCase):
    def setUp(self):
        self.ep = dict(id='A', day=1, place='s', cast=['a'], hook='h', action='a', payoff='p', plant=['X'])
        self.data = dict(characters={'a':'actor'}, locations={'s':'set'}, episodes=[self.ep])

    def test_reveal(self):
        self.data['episodes'].append(dict(self.ep, id='B', day=2, plant=[], resolve=['X'], requires=['A']))
        self.assertEqual(plan(self.data, 2)[1], {})

    def test_invalid_order(self):
        for change in [dict(requires=['B']), dict(resolve=['X']), dict(place='missing'), dict(cast=['unknown'])]:
            with self.assertRaises(ValueError):
                plan(dict(self.data, episodes=[dict(self.ep, **change)]))

    def test_locked(self):
        self.ep.update(tag='future', locked=True)
        self.assertNotIn('future', plan(self.data)[0])
        with self.assertRaises(ValueError):
            plan(self.data, 2)
