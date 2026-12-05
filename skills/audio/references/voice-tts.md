# Voice and TTS

Each line is its own file, so it can be timed, ducked, lip-synced and redone alone.

Order of preference:
1. **Recording**: `{"speaker", "start", "audio": "rec/line3.wav"}`. Clean it first with `process_audio.py --trim-silence -50 --highpass 80 --denoise .6 --lufs -17`.
2. **Your TTS tool**: `"tts": {"engine": "command", "command": "mytts --text {text} --voice {voice} --out {out}"}`. The placeholders are shell-quoted, and the command must write `{out}` (wav/mp3 both work). Add `"licence"` and `"source"` if the provider's terms need a credit.
3. **Draft**: `"tts": {"engine": "espeak", "language": "th", "pitch": 50, "rate": 150}`. This needs `pip install espeakng-loader`. It works offline and is good for timing, animatics and lip-sync tests. The Thai is robotic and its tones are often wrong, so never ship it without listening and saying so.

Speakers: give each a stable pitch/voice so the listener can tell them apart, and leave 0.2–0.4 s between lines unless they interrupt each other on purpose.
Lip-sync: build_timeline writes `lipsync/<asset>.json` = `{fps: 30, duration, env: [0..1 per frame]}` per line (mouth closed < .08, small < .25, open < .5, else wide).
Levels: voices are auto-levelled to −17 LUFS before mixing, and everything else is set against them.
Thai text: keep lines short (≤ 2 s spoken each) and avoid English acronyms inside Thai TTS lines (spell them in Thai), and check that numbers are read the way you want.
