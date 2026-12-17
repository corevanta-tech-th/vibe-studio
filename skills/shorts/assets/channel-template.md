# channel.md

Copy this to `~/.claude/vibe-studio/channel.md` (outside the plugin folder) and fill it in. The
`director` hook step, `hookscore.py --channel` and the `shorts` skill all read it. Ten minutes here
saves every title and caption from sounding like someone else's channel.

Or send three of your own clips (or their captions) and say "เขียน channel.md จากคลิปพวกนี้".

Adapted from `templates/voice.md` in youtube-agent-skill by Jake Schincariol (MIT, see
`../LICENSE-youtube-agent-skill`), for a channel of 3D story clips instead of a person on camera.

## คนดูของช่อง (who one clip is for)

One person, named properly. Not "คนทั่วไป" but "มนุษย์เงินเดือนอายุ 25 ที่เงินหมดก่อนสิ้นเดือน
และดูคลิปบน BTS ตอนแปดโมงเช้าแบบปิดเสียง".

- คำที่เรียกคนดู: มนุษย์เงินเดือน, เด็กจบใหม่

(The line above is read by `hookscore.py`: list the words that name your viewer, comma-separated.)

## น้ำเสียงของช่อง (how the captions and voices talk)

Paste the captions of your three best clips. Polite or casual (ครับ/ค่ะ or none), slang, how much
English, whether characters swear, whether there is a narrator.

## คำที่ไม่ใช้ (words that are not ours)

Be specific: "สุดยอด", "ห้ามพลาด", "ดูให้จบ", "กดติดตามด้วยนะ".

## คำที่ใช้ (words that are ours)

Running jokes, a catchphrase, a recurring character's line. Keep them.

## สิ่งที่จะไม่อ้าง (what we will not claim)

Numbers we cannot show, real brands or banks we will not imitate, results that are not ours. The
skills refuse them for you instead of you catching them after the render.

## รูปแบบคลิป (format)

Length, aspect (9:16), the look (`toon`, `clay`…), recurring characters and sets, how a clip opens,
whether there is an end card, where it is posted (YouTube Shorts, TikTok, Reels) and when.
