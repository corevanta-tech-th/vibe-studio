"""Small Thai-aware text helpers shared by hookscore.py and the shorts skill's tools.

Standard library only. Thai has no spaces between words and stacks vowels and tone marks on the
consonant, so character counts from len() overstate how wide a line is and word splitting on spaces
undercounts words. These helpers give the two numbers the tools need, and an honest estimate of how
long a line takes to say.
"""
import re
import unicodedata

# Thai marks that sit above or below the consonant and take no width of their own.
_COMBINING = set(range(0x0E31, 0x0E32)) | set(range(0x0E34, 0x0E3B)) | set(range(0x0E47, 0x0E4F))
_ZERO = {0x200B, 0x200C, 0x200D, 0xFE0F}
THAI = re.compile(r'[\u0E01-\u0E5B]')
LATIN_WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
_THAI_DIGITS = str.maketrans('๐๑๒๓๔๕๖๗๘๙', '0123456789')
# One hashtag, Thai included. \w alone stops at Thai vowels and tone marks, so "#ข่าวไอที" would be cut or missed.
HASHTAG = re.compile(r'#[\w\u0E01-\u0E3A\u0E40-\u0E4E\U0001F300-\U0001FAFF]+')
NUMBER = re.compile(r'[0-9๐-๙][0-9๐-๙,.]*')
DIGIT_WORDS = {'ศูนย์': 0, 'หนึ่ง': 1, 'เอ็ด': 1, 'สอง': 2, 'ยี่': 2, 'สาม': 3, 'สี่': 4, 'ห้า': 5, 'หก': 6,
               'เจ็ด': 7, 'แปด': 8, 'เก้า': 9}
SCALE_WORDS = {'สิบ': 10, 'ร้อย': 100, 'พัน': 1000, 'หมื่น': 10000, 'แสน': 100000, 'ล้าน': 1000000}
# A spelled-out Thai number only counts when a unit or classifier follows it: "ห้า" inside "ห้าม" or
# "สาม" inside "สามี" is not a number.
UNITS = ('บาท', 'สตางค์', 'วินาที', 'นาที', 'ชั่วโมง', 'วัน', 'คืน', 'สัปดาห์', 'อาทิตย์', 'เดือน', 'ปี', 'โมง', 'ทุ่ม',
         'คน', 'อย่าง', 'ข้อ', 'ครั้ง', 'ฟอง', 'จาน', 'ชิ้น', 'เท่า', 'เปอร์เซ็นต์', 'ตัว', 'ร้าน', 'แห่ง', 'ขั้น',
         'วิธี', 'เรื่อง', 'ใบ', 'อัน', 'กิโล', 'เมตร', 'ขวบ', 'รอบ', 'แก้ว', 'ห่อ', 'ถุง', 'คัน', 'หลัง', 'ห้อง')
_WORD = '|'.join(sorted(list(DIGIT_WORDS) + list(SCALE_WORDS), key=len, reverse=True))
SPELLED = re.compile(rf'((?:{_WORD})+)\s?(?={"|".join(UNITS)})')


def _spelled_value(run):
    total, current = 0, 0
    for w in re.findall(_WORD, run):
        if w in DIGIT_WORDS:
            current = DIGIT_WORDS[w]
        else:
            scale = SCALE_WORDS[w]
            if scale == 1000000:
                total = (total + (current or 1)) * scale; current = 0
            else:
                total += (current or 1) * scale; current = 0
    return total + current


def cells(text):
    """How many character cells a line takes on screen: Thai above/below marks count 0, wide glyphs 2."""
    n = 0
    for ch in text:
        o = ord(ch)
        if o in _COMBINING or o in _ZERO or unicodedata.category(ch) in ('Mn', 'Me', 'Cf'):
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1
    return n


def word_estimate(text):
    """About how many words a line has. Thai has no spaces between words, so every 4 Thai cells count as one:
    an ESTIMATE that matches the "3 words or ~12 Thai cells" rule for covers."""
    thai = cells(''.join(THAI.findall(NUMBER.sub('', text))))
    return len(LATIN_WORD.findall(text)) + len(NUMBER.findall(text)) + -(-thai // 4)


def compact(text):
    """Lower-case, letters and digits only, Thai digits as Arabic: the form used to compare two texts."""
    text = text.translate(_THAI_DIGITS).lower()
    return ''.join(ch for ch in text if (ch.isalnum() or 0x0E31 <= ord(ch) <= 0x0E4E) and ord(ch) not in _ZERO
                   and ch not in 'ฯๆ')


def numbers(text):
    """Every number a line states, as digit strings: '฿0', 'ศูนย์บาท' and '๐' all give '0'."""
    found = {re.sub(r'[,.]$', '', m).replace(',', '') for m in NUMBER.findall(text.translate(_THAI_DIGITS))}
    for m in SPELLED.finditer(text):
        found.add(str(_spelled_value(m.group(1))))
    return found


def spoken_seconds(text, thai_syllables_per_s=5.0, english_wpm=150):
    """An ESTIMATE of how long a line takes to say. Prefer real timing from voices.py's timeline.json.

    Thai: about three character cells per syllable and about five syllables a second for TTS and
    casual speech. English: 150 words a minute. A number is said as roughly two syllables.
    """
    thai_cells = cells(''.join(THAI.findall(re.sub(r'[0-9๐-๙]', '', text))))
    latin = len(LATIN_WORD.findall(text))
    nums = len(NUMBER.findall(text))
    syllables = thai_cells / 3.0 + nums * 2
    return round(syllables / thai_syllables_per_s + latin / (english_wpm / 60.0), 2)


def longest_shared(a, b):
    """The longest run of letters two texts share (spaces and punctuation ignored)."""
    import difflib
    x, y = compact(a), compact(b)
    if not x or not y:
        return ''
    m = difflib.SequenceMatcher(None, x, y, autojunk=False).find_longest_match(0, len(x), 0, len(y))
    return x[m.a:m.a + m.size]


STOP = {'the', 'a', 'an', 'of', 'for', 'to', 'in', 'on', 'and', 'or', 'is', 'are', 'with', 'your',
        'you', 'my', 'i', 'this', 'that', 'it', 'how', 'what', 'why'}


def repeats(a, b, min_run=5):
    """Return the words or run of letters two texts repeat, or '' when they say different things."""
    shared_words = ({w.lower() for w in LATIN_WORD.findall(a)} & {w.lower() for w in LATIN_WORD.findall(b)}) - STOP
    if shared_words:
        return ', '.join(sorted(shared_words))
    run = longest_shared(a, b)
    shortest = min(len(compact(a)), len(compact(b)))
    if run and THAI.search(run) and (cells(run) >= min_run or (shortest and len(run) >= .6 * shortest and len(run) >= 3)):
        return run
    return ''
