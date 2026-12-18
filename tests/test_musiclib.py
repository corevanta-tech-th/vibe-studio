import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'))
import musiclib


class MusicLibraryTest(unittest.TestCase):
    def test_shots_and_shuffle(self):
        with tempfile.TemporaryDirectory() as root:
            for name in ('Fun', 'Action'):
                folder = Path(root) / name
                folder.mkdir()
                for i in range(3):
                    (folder / f'{i}.wav').touch()
            moods = ['light', 'fun', 'action', None, 'action', 'fun', 'action', 'fun']
            cues = [dict(t=i, type='cut', mood=m) for i, m in enumerate(moods)]
            rows = musiclib.plan(root, cues, 'light', 8, 7)
            self.assertEqual([r['start'] for r in rows], [0, 2, 3, 4, 5, 6, 7])
            tracks = [r['file'] for r in rows if r['folder'] == 'Fun']
            self.assertEqual(len(set(tracks[:3])), 3)
            self.assertNotEqual(tracks[2], tracks[3])
            self.assertEqual(musiclib.plan(root, [], 'sad', 1, 7), [])
