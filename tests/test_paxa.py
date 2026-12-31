"""voices.py --tts paxa against a stand-in for the Paxa API. No network, no key, no credits."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from unittest import mock
import wave

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'
sys.path.insert(0, str(SCRIPTS))
import paxa  # noqa: E402
import voices  # noqa: E402


def tone(seconds=.6):
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(b''.join(int(9000 * (1 if i // 60 % 2 else -1)).to_bytes(2, 'little', signed=True) for i in range(int(24000 * seconds))))
    return out.getvalue()


class Paxa(BaseHTTPRequestHandler):
    seen, answers = [], []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['content-length'])))
        self.seen.append((body, dict(self.headers)))
        status, title, extra = self.answers.pop(0) if self.answers else (200, None, {})
        data = tone() if status == 200 else json.dumps({'title': title}).encode()
        self.send_response(status)
        for k, v in extra.items():
            self.send_header(k, v)
        self.send_header('x-credits-charged', '0.3'); self.send_header('content-length', str(len(data)))
        self.end_headers(); self.wfile.write(data)

    do_GET = do_POST

    def log_message(self, *_):
        pass


class PaxaVoice(unittest.TestCase):
    LINES = {'speakers': {'palo': {'voice': 'foithong'}, 'bear': {'voice': 'massaman', 'speed': 1.2}},
             'lines': [{'who': 'bear', 'text': 'เฮ้ย ใครเคาะ', 'feeling': 'หงุดหงิด เสียงดัง'},
                       {'who': 'palo', 'text': 'ผมจับแขนลุงไว้นะ', 'feeling': 'กลัว เสียงสั่น'},
                       {'who': 'palo', 'text': 'ไม่มีอะไร'}]}

    def setUp(self):
        self.server = HTTPServer(('127.0.0.1', 0), Paxa)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        Paxa.seen, Paxa.answers = [], []
        self.url = f'http://127.0.0.1:{self.server.server_port}/v1/tts'
        self.dir = tempfile.TemporaryDirectory(); self.tmp = Path(self.dir.name)
        for p in (mock.patch.object(paxa, 'URL', self.url), mock.patch.object(paxa, 'WAIT', 0),
                  mock.patch.dict(os.environ, {'PAXA_API_KEY': 'test-key', 'no_proxy': '127.0.0.1', 'NO_PROXY': '127.0.0.1'})):
            p.start(); self.addCleanup(p.stop)
        self.addCleanup(self.dir.cleanup); self.addCleanup(self.server.server_close); self.addCleanup(self.server.shutdown)

    def build(self, lines=None, refresh=False):
        path = self.tmp / 'lines.json'; path.write_text(json.dumps(lines or self.LINES), encoding='utf-8')
        voices.build(mock.Mock(lines=path, outdir=self.tmp / 'out', tts='paxa', provider=None, duration=None, refresh=refresh, captions=True))
        return json.loads((self.tmp / 'out/timeline.json').read_text(encoding='utf-8'))

    def test_the_feeling_reaches_the_voice_and_not_the_captions(self):
        timeline = self.build()
        self.assertEqual([b['text'] for b, _ in Paxa.seen], ['[หงุดหงิด เสียงดัง] เฮ้ย ใครเคาะ', '[กลัว เสียงสั่น] ผมจับแขนลุงไว้นะ', 'ไม่มีอะไร'])
        self.assertEqual([(b['voice'], b['speed']) for b, _ in Paxa.seen], [('massaman', 1.2), ('foithong', 1), ('foithong', 1)])
        self.assertEqual([c['text'] for c in timeline['captions']], [l['text'] for l in self.LINES['lines']])
        self.assertTrue((self.tmp / 'out/mix.wav').stat().st_size > 1000)

    def test_an_unchanged_line_is_not_paid_for_twice(self):
        self.build(); self.build()
        self.assertEqual(len(Paxa.seen), 3)
        changed = json.loads(json.dumps(self.LINES)); changed['lines'][1]['feeling'] = 'โล่งใจ'
        self.build(changed)
        self.assertEqual(len(Paxa.seen), 4)

    def test_a_retry_keeps_its_idempotency_key(self):
        Paxa.answers = [(503, 'provider_unavailable', {}), (429, 'rate_limited', {})]
        self.build({**self.LINES, 'lines': self.LINES['lines'][:1]})
        keys = {h.get('Idempotency-Key') or h.get('Idempotency-key') for _, h in Paxa.seen}
        self.assertEqual((len(Paxa.seen), len(keys)), (3, 1))

    def test_refusals_say_what_to_do_and_never_show_the_key(self):
        one = {**self.LINES, 'lines': self.LINES['lines'][:1]}
        for status, title, says in ((401, 'unauthorized', 'PAXA_API_KEY'), (402, 'insufficient_credits', 'out of credits'), (400, 'tag_invalid', 'does not take this feeling')):
            with self.subTest(title=title):
                Paxa.seen, Paxa.answers = [], [(status, title, {})]
                with self.assertRaisesRegex(ValueError, says) as caught:
                    self.build(one)
                self.assertNotIn('test-key', str(caught.exception)); self.assertEqual(len(Paxa.seen), 1)

    def test_the_key_does_not_follow_a_redirect(self):
        Paxa.answers = [(302, None, {'Location': self.url + '/elsewhere'})]
        with self.assertRaisesRegex(ValueError, '302'):
            self.build({**self.LINES, 'lines': self.LINES['lines'][:1]})
        self.assertEqual(len(Paxa.seen), 1)

    def test_mistakes_are_caught_before_any_request(self):
        for line, says in (({'who': 'x', 'text': 'ฮะ'}, 'needs a Paxa voice'), ({'who': 'palo', 'text': '[ถอนหายใจ] ฮะ'}, 'captions'),
                           ({'who': 'palo', 'text': 'ฮะ', 'feeling': '[กลัว]'}, 'without brackets'), ({'who': 'palo', 'text': 'ฮะ', 'speed': 3}, '0.5 to 1.5'),
                           ({'who': 'palo', 'text': 'ฮะ', 'emotion': 'angry'}, '"feeling"')):
            with self.subTest(says=says), self.assertRaisesRegex(ValueError, says):
                self.build({**self.LINES, 'lines': [line]})
        with mock.patch.dict(os.environ, {'PAXA_API_KEY': ''}), self.assertRaisesRegex(ValueError, 'set PAXA_API_KEY'):
            self.build()
        self.assertEqual(Paxa.seen, [])


if __name__ == '__main__':
    unittest.main()
