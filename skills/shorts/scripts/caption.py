#!/usr/bin/env python3
"""caption.py - lint a whole Instagram caption, Thai or English, and show what the feed shows before "more".

    python caption.py caption.txt
    python caption.py caption.txt --job A                      # a Reel: the video already carries the hook
    python caption.py caption.txt --keywords "ข่าว AI|งานแต่งงาน"   # phrases people should find it by
    python caption.py - --json < caption.txt

package.py checks a clip's title, cover and first caption line as one unit. This checks the full caption
of any Instagram post: a Reel, one picture or a carousel. READY and REVIEW exit 0, FIX exits 1.

  length     2,200 characters at most (Instagram's documented limit)
  feed       the text before "more". 125 characters is an ESTIMATE: the real cut moves with the phone, the
             font size and the line breaks. The box ends at the last complete phrase (a space or a line
             break), because Thai has no spaces between words and a cut at exactly 125 can split one
  opener     line one is not a greeting, a hashtag or a mention
  hook       a number or a name inside the feed window (job B only)
  hashtags   5 at most per post (Instagram's Help Center), Thai tags counted; generic tags flagged
  tag text   a tag that stops early because of a character Instagram does not allow in tags
  ask        one thing to do. A caption that ends with a question asks for an answer, so that counts
  link       links in a caption cannot be tapped
  emoji      more than 4 per 100 characters reads as decoration
  search     each --keywords phrase is in the sentences, not only in a hashtag

Adapted from caption.py (ig-caption) in instagram-agent-skill by Jake Schincariol (MIT,
../LICENSE-instagram-agent-skill). The Thai hashtags, the phrase-safe feed window, the Thai asks and
closing questions, the tag-text check and the notes for what a script cannot judge are new.
"""
import argparse
import json
import os
import re
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clipread as cr  # noqa: E402

LIMIT = 2200       # Instagram's documented caption limit
FEED = 125         # an estimate, see the docstring
TAG_LIMIT = 5      # help.instagram.com/351460621611097, read 2026-12-23
EMOJI_PER_100 = 4

MENTION = re.compile(r'(?<![\w.])@[A-Za-z0-9_.]+')
LINK = re.compile(r'https?://\S+|\bwww\.\S+|\b[a-z0-9-]+\.(?:com|co|io|net|org|ai|app|th|me|ly|gg)/\S*', re.I)
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')
# "-", "&" and the like end a hashtag; flagged only when more text follows, so "#AI." is fine
TAG_STOP = re.compile(cr.HASHTAG.pattern + r"[-&$%+.'’][A-Za-z0-9\u0E01-\u0E4E]+")
# OpenAI, AI, GPT5 anywhere; Bangkok only when it does not open a sentence, where any English word has a capital
NAME = re.compile(r'(?<![A-Za-z0-9])[A-Z][a-z]*[A-Z0-9][A-Za-z0-9]*|(?<=[^\s.!?] )[A-Z][a-z]{2,}|(?<=[\u0E01-\u0E4E])[A-Z][a-z]{2,}')
GREETING = re.compile(r'^\W*(สวัสดี|หวัดดี|โพสต์นี้|คลิปนี้|วันนี้(?:จะ|มา|เรา|แอด|ผม)|hi\b|hello\b|hey\b|in this (?:post|video|reel)\b)', re.I)
CREDIT = re.compile(r'^\s*(?:เครดิต|ที่มา|อ้างอิง|ภาพ|เพลง|credits?|sources?|music|photo)\s*[:：]', re.I)
GENERIC = {'#viral', '#fyp', '#explore', '#explorepage', '#foryou', '#foryoupage', '#trending', '#instagood', '#love',
           '#follow', '#like4like', '#reels', '#reelsinstagram', '#viralreels', '#instadaily', '#ฟีด', '#ไวรัล',
           '#กระแส', '#เทรนด์', '#เทรนด์วันนี้', '#ขึ้นฟีด', '#ขึ้นฟีดเถอะ', '#ฟีดดด', '#อย่าปิดการมองเห็น'}

# Thai verbs are matched with the word that makes them an ask: "แชร์" alone is also in "แชร์ลูกโซ่",
# "เซฟ" in "เซฟตี้", and "เลื่อนไป" means postponed.
ASKS = [
    ('comment', r'(?:คอมเมนต์|คอมเมนท์|คอมเม้นท์|คอมเม้น|เมนต์|เม้น)\s?(?:บอก|มา|ไว้|คำว่า|ว่า|เลย|กัน|ด้านล่าง|ใต้)|พิมพ์\s?(?:คำว่า|ว่า|["“])'
                r'|\bcomment (?:the word |below|["“])|(?-i:\b[Cc]omment [A-Z0-9]{2,}\b)|\btell me\b|\blet me know\b'),
    ('message', r'ทัก(?:แชท|แชต|อินบ็อกซ์|ไลน์|ไดเรก|DM|มา)|(?:ส่ง)?ข้อความมา|\b(?:dm|message) (?:me|us)\b'),
    ('save', r'(?:เซฟ|บันทึก)(?:โพสต์|เก็บ|ไว้|เลย)|\bsave (?:this|it)\b'),
    ('share', r'แชร์(?:โพสต์|ให้|ต่อ|ไว้|เก็บ|เลย|ไป)|ส่งต่อให้|แท็ก(?:เพื่อน|คน)|\bshare (?:this|it)\b|\bsend this to\b|\btag (?:a|your)\b'),
    ('follow', r'(?:กด|ฝาก)\s?(?:ติดตาม|ฟอล)|ติดตาม(?:เพจ|ช่อง|เรา|ไว้|กันได้)|\bfollow (?:me|us|for)\b'),
    ('link in bio', r'ลิงก์(?:อยู่)?(?:ที่|ใน|หน้า)?\s?(?:โปรไฟล์|ไบโอ|bio)|\blink in (?:my |our )?bio\b'),
    ('swipe', r'(?:ปัด|เลื่อน)(?:ดู|ซ้าย|ขวา)|\bswipe\b'),
]
ASKS = [(name, re.compile(pattern, re.I)) for name, pattern in ASKS]
_QUESTION_WORD = (r'ไหม|มั้ย|มั๊ย|หรือเปล่า|รึเปล่า|หรือยัง|หรือไม่|ยังไง|อย่างไร|เมื่อไหร่|เมื่อไร|เท่าไหร่|เท่าไร|ทำไม|กี่[\u0E01-\u0E4E]{1,10}'
                  r'|(?<!ไม่มี)(?:อะไร|ใคร|(?:แค่|แบบ|อัน|ข้อ|คน|ตัว|ทาง|ฝั่ง|ตรง|ที่)ไหน)')
QUESTION_END = re.compile(rf'(?:[?？]|(?<!ไม่มี)(?:ใคร|อะไร|ไหน)[^\n]{{0,40}}บ้าง|(?:{_QUESTION_WORD})(?:บ้าง|กัน|ดี|นะ|คะ|ครับ|ขอรับ|\s)*)[\W_]*$')


def body_lines(text):
    """The caption's sentences: hashtags taken out, credit lines dropped."""
    lines = (cr.HASHTAG.sub('', l).strip() for l in text.splitlines() if not CREDIT.match(l))
    return [l for l in lines if re.search(r'\w', l)]


def find_asks(text):
    """What the text asks the reader to do. A question that ends it asks for a comment."""
    body = '\n'.join(body_lines(text))
    asks = [name for name, pattern in ASKS if pattern.search(body)]
    if body and QUESTION_END.search(body) and 'comment' not in asks:
        asks.append('answer a question')
    return asks


def feed_window(text, cut=FEED):
    """(whole phrases before the cut, the piece of a phrase that may also show). Never splits a Thai cluster."""
    text = text.strip()
    if len(text) <= cut:
        return text, ''
    end = cut
    # step back over a mark that belongs to the letter before it, and never leave เ แ โ ใ ไ hanging
    while end > 1 and ('\u0E31' <= text[end] <= '\u0E3A' or '\u0E47' <= text[end] <= '\u0E4E'
                       or text[end] in 'ะาๅ\u200d\ufe0f' or text[end - 1] in 'เแโใไ\u200d'):
        end -= 1
    shown = text[:end]
    if text[end].isspace():
        return shown.rstrip(), ''
    spaces = [m.start() for m in re.finditer(r'\s', shown)]
    if not spaces:
        return '', shown
    return shown[:spaces[-1]].rstrip(), shown[spaces[-1] + 1:]


def analyse(text, job='B', keywords=(), cut=FEED):
    text = text.strip().lstrip('\ufeff')
    whole, piece = feed_window(text, cut)
    window = whole or piece
    first = text.splitlines()[0].strip() if text else ''
    tags, sentences = cr.HASHTAG.findall(text), '\n'.join(body_lines(text))
    asks, links, emoji = find_asks(text), LINK.findall(text), EMOJI.findall(text)
    checks = []

    def add(name, status, detail):
        checks.append(dict(check=name, status=status, detail=detail))

    if not text:
        add('length', 'FAIL', 'the caption is empty')
    else:
        add('length', 'FAIL' if len(text) > LIMIT else 'PASS', f'{len(text)} of {LIMIT} characters')

    if piece and not whole:
        add('feed', 'WARN', f'no space or line break in the first {cut} characters, so the cut can land inside a word; break the line up')
    elif piece or len(text) > cut:
        add('feed', 'PASS', f'the last complete phrase before "more" ends at character {len(whole)}; the point must be made by there')
    else:
        add('feed', 'PASS', 'the whole caption fits before "more"')

    if first[:1] in ('#', '@'):
        add('opener', 'FAIL', 'line one opens with a hashtag or a mention; open with a sentence')
    elif GREETING.search(first):
        add('opener', 'WARN', f'line one opens with "{GREETING.search(first).group(1)}"; start with the point')
    elif first:
        add('opener', 'PASS', 'opens with a sentence')

    if job == 'B':
        found = sorted(cr.numbers(window)) + NAME.findall(cr.HASHTAG.sub('', window))
        if found:
            add('hook', 'PASS', f'something concrete before "more": {", ".join(dict.fromkeys(found))}')
        else:
            add('hook', 'NOTE', 'no number or Latin-script name before "more". A script cannot spot a Thai name, so judge line one yourself')
    elif asks and not find_asks(window):
        add('hook', 'NOTE', 'job A: the video carries the hook, so the ask can move up before "more"')

    generic = [t for t in tags if t.lower() in GENERIC]
    if len(tags) > TAG_LIMIT:
        add('hashtags', 'FAIL', f'{len(tags)} hashtags; Instagram allows {TAG_LIMIT} on a post, comments included')
    elif generic:
        add('hashtags', 'WARN', f'{", ".join(generic)} names no topic; use a tag that does')
    else:
        add('hashtags', 'PASS', f'{len(tags)}: {" ".join(tags)}' if tags else 'none, which is fine')
    if any(t in window for t in tags):
        add('hashtags', 'WARN', 'a hashtag sits before "more"; move it to the last line')
    for m in TAG_STOP.finditer(text):
        add('tag text', 'WARN', f'"{m.group(0)}" becomes {cr.HASHTAG.match(m.group(0)).group(0)}; hashtags take letters, numbers and _')

    if len(asks) == 1:
        add('ask', 'PASS', asks[0])
    elif asks:
        add('ask', 'WARN', f'{len(asks)} asks ({", ".join(asks)}); keep the one this post is for')
    else:
        add('ask', 'WARN', 'nothing to do at the end; ask one question or one action')

    if links:
        add('link', 'WARN', f'{", ".join(links)} cannot be tapped in a caption; put it in the profile')
    density = len(emoji) * 100 / max(len(text), 1)
    if density > EMOJI_PER_100:
        add('emoji', 'WARN', f'{len(emoji)} emoji, {density:.1f} per 100 characters')

    for k in (k.strip() for k in keywords):
        if not k:
            continue
        if cr.compact(k) in cr.compact(sentences):
            add('search', 'PASS', f'"{k}" is in the sentences')
        elif cr.compact(k) in cr.compact(text):
            add('search', 'WARN', f'"{k}" is only in a hashtag; say it in a sentence too')
        else:
            add('search', 'WARN', f'"{k}" is missing')

    levels = {c['status'] for c in checks}
    return dict(characters=len(text), feed=whole, feed_piece=piece, truncated=len(text) > cut, hashtags=tags,
                mentions=MENTION.findall(text), links=links, asks=asks, emoji=len(emoji), checks=checks,
                verdict='FIX' if 'FAIL' in levels else 'REVIEW' if 'WARN' in levels else 'READY')


def _wrap(text, width):
    """Wrap by on-screen cells: textwrap counts Thai marks as width."""
    out = []
    for raw in text.split('\n'):
        line = ''
        for part in re.findall(r'\S+\s*', raw) or ['']:
            if line and cr.cells(line + part.rstrip()) > width:
                out.append(line.rstrip()); line = ''
            while cr.cells(part) > width:            # one phrase longer than the box
                n = next(i for i in range(1, len(part) + 1) if cr.cells(part[:i]) > width) - 1
                out.append(part[:n]); part = part[n:]
            line += part
        out.append(line.rstrip())
    return out


def show(r, width=54):
    print(f"\n  before \"more\" (estimate, about {FEED} characters)")
    print('  +' + '-' * (width + 2) + '+')
    for line in _wrap(r['feed'] or r['feed_piece'], width):
        print(f"  | {line}{' ' * (width - cr.cells(line))} |")
    print('  +' + '-' * (width + 2) + '+')
    if r['feed'] and r['feed_piece']:
        print(f"  part of the next phrase may also show: \"{r['feed_piece']}\"")
    print()
    for c in r['checks']:
        body = textwrap.wrap(c['detail'], 200) or ['']
        print(f"  {c['status']:<5} {c['check']:<9} {body[0]}")
        for extra in body[1:]:
            print(' ' * 18 + extra)
    print(f"\n  {r['verdict']}\n")


def main(argv=None):
    for stream in (sys.stdin, sys.stdout):           # Windows consoles are not UTF-8 by default
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Lint an Instagram caption, Thai or English.')
    ap.add_argument('input', help='caption file, or - for stdin')
    ap.add_argument('--job', choices=['A', 'B'], default='B', help='A: a Reel carries the hook. B: the caption does (default)')
    ap.add_argument('--keywords', default='', help='phrases to be found by, separated with |')
    ap.add_argument('--feed', type=int, default=FEED, help=f'characters shown before "more" (default {FEED})')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    if a.input == '-':
        text = sys.stdin.read()
    else:
        with open(a.input, encoding='utf-8-sig') as f:
            text = f.read()
    r = analyse(text, a.job, a.keywords.split('|'), a.feed)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        show(r)
    return int(r['verdict'] == 'FIX')


if __name__ == '__main__':
    sys.exit(main())
