"""Paxa Labs voices for voices.py (`--tts paxa`): Thai, English and Mandarin speech that takes a feeling per line.

The key is read from PAXA_API_KEY and sent only to api.paxalabs.com. Every new line costs credits
(about 1 credit per 100 characters, tags included); an unchanged line comes from the cache.
Written from https://paxalabs.com/docs (read 2026-12-31).
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
import uuid

URL = 'https://api.paxalabs.com/v1/tts'
MODEL = 'paxa-tts-flash-v2'
FROM_EMOTION = {'panic': 'panicked, fast', 'deadpan': 'flat, deadpan', 'bright': 'bright, cheerful'}   # voices.py presets, for a line with no feeling of its own
RETRY = {429, 502, 503}
WAIT = 2.0
HELP = {
    'unauthorized': 'the key was refused; check PAXA_API_KEY',
    'insufficient_credits': 'the Paxa account is out of credits',
    'key_limit': 'this key reached its spending cap',
    'unknown_voice': 'no such voice; the ids are at paxalabs.com/voices',
    'tag_invalid': 'Paxa does not take this feeling. It refuses accents, other voices, singing, sound effects and some sounds: describe how the line is said',
    'unspeakable_text': 'nothing in this line can be spoken',
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """The request carries the key, so it goes to URL and nowhere else."""
    def redirect_request(self, *_):
        return None


def request_body(line):
    who, text = line['who'], line['text']
    if re.search(r'[\[\]<>]', text):
        raise ValueError(f'{who}: "{text}" has a tag in its text, which would show in the captions. Put it in "feeling"')
    voice = line.get('voice')
    if not voice:
        raise ValueError(f'{who} needs a Paxa voice: "speakers": {{"{who}": {{"voice": "<id from paxalabs.com/voices>"}}}}')
    feeling = ' '.join(str(line.get('feeling') or FROM_EMOTION.get(line.get('emotion'), '')).split())
    if re.search(r'[\[\]<>]', feeling):
        raise ValueError(f'{who}: write the feeling without brackets: "{feeling}"')
    speed = float(line.get('speed', float(line.get('rate', 150)) / 150))     # 150 is voices.py's normal rate
    if not .5 <= speed <= 1.5:
        raise ValueError(f'{who}: Paxa speaks at 0.5 to 1.5 times normal speed, not {speed:.2f}')
    return dict(model=MODEL, voice=voice, text=f'[{feeling}] {text}' if feeling else text, format='wav', speed=round(speed, 3))


def problem(error):
    try:
        body = json.loads(error.read().decode('utf-8'))
        code, detail = str(body.get('title') or body.get('code') or ''), str(body.get('detail') or body.get('reason') or '')
    except (ValueError, AttributeError):
        code, detail = '', ''
    return code, HELP.get(code) or detail or code or 'no reason given'


def speak(body, wav):
    key = os.environ.get('PAXA_API_KEY', '').strip()
    if not key:
        raise ValueError('set PAXA_API_KEY to use --tts paxa. Never write the key in lines.json or in the clip folder')
    opener = urllib.request.build_opener(NoRedirect)
    # One idempotency key for all tries, so a retry of a request that did go through is not charged twice.
    headers = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json', 'Idempotency-Key': str(uuid.uuid4())}
    for left in (2, 1, 0):
        request = urllib.request.Request(URL, json.dumps(body).encode(), headers, method='POST')
        try:
            with opener.open(request, timeout=120) as reply:
                wav.write_bytes(reply.read())
                return reply.headers.get('x-credits-charged')
        except urllib.error.HTTPError as error:
            code, why = problem(error)
            if error.code not in RETRY or not left:
                raise ValueError(f'Paxa answered {error.code}: {why} (line: "{body["text"]}")') from None
        except (urllib.error.URLError, TimeoutError) as error:
            if not left:
                raise ValueError(f'could not reach api.paxalabs.com: {getattr(error, "reason", error)}') from None
        time.sleep(WAIT * (3 - left))


def adapter(line):
    body = request_body(line)

    def generate(wav):
        charged = speak(body, wav)
        print(f'paxa {line["who"]}: {charged or "?"} credits')
    return body, generate
