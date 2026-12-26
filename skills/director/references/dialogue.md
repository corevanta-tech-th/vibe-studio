# Dialogue and narration that sound like people

Load this when anyone speaks: a clip's narrator (every clip has one by default), a dialogue script ("เขียนบทพูด"), or a clip whose brief gives characters lines or asks for dialogue. The narrator follows "The narrator" below. Everything from "The brief" to "Check before handing it over" is for what characters say.

## The narrator

A friend telling you what happened, not someone reading an announcement.

1. **Short sentences.** One thing each, some longer, some shorter.
2. **Spoken Thai** (or the clip's language as people say it). "แล้วก็", "คือ", "นั่นแหละ", a few, not on every line.
3. **Don't repeat the picture.** Say what the eye can't see.
4. **Don't name a feeling.** Tell what the person did instead.
5. **Leave a gap** before the line that matters. The first line still comes by about 1 s ([hooks.md](hooks.md)).

- Reads like a report: "ต้นรู้สึกเสียใจมากที่มายด์ต้องย้ายออกไป"
- Sounds like a person: "หม้อใบนั้นฝาหลวม ต้องกดสองที... สี่ปีมานี้ มายด์ไม่เคยกดเองเลย"

With an AI voice, make one sentence at a time, which keeps the timing in your hands: one `lines.json` entry per sentence, and a later `"t"` for a gap. Timing, density and music under the voice stay as in [sound-and-dialogue.md](sound-and-dialogue.md) "Voice-over".

## The brief

The person can fill this in, or send any part of it:

```
เขียนบทพูดคลิปสั้น 30 วินาที เรื่อง [เรื่องของเรา]
ตัวละคร (ชื่อ อายุ นิสัย วิธีพูด): [คนที่ 1] [คนที่ 2]
```

**Fill every blank yourself and don't ask back**: story, names, ages, personalities, ways of speaking. A script with no length given is for a 30 s clip; a clip keeps the length in its own brief. That is the length of the clip with its pauses and actions, not 30 s of talk.

## A voice for each character, before any line

Write one line per character: age, personality, and how they talk. Decide what sets their mouths apart, in at least three of:

- sentence length and speed
- sentence endings: polite (ครับ, ค่ะ), close (วะ, ดิ, อะ) or none
- a filler or habit (แบบ, คือ, อืม, repeating a word)
- what they talk about (people, things, plans, the clock)
- what they do when pushed (talk more, change the subject, go silent, do something with their hands)

## The rules

1. **Spoken Thai** (or the clip's language as people say it), never written language. Short sentences, dropped subjects, particles.
2. **Sentences trail off.** People don't finish them.
3. **People cut in.** End the cut line with `—`, and the other person starts at once.
4. **No one says what they feel.** No "เสียใจ", "คิดถึง", "โกรธ", "ฉันรู้สึก…". The feeling shows in how they speak: what they talk about instead, a sentence that gets shorter or runs on, a dodge, a repeat, a silence, something done with the hands.
5. **Cover the names and you can still tell who is speaking.**

## The page

One line for the scene, the voices, then the script: `**name:** line`, with actions in parentheses on their own lines.

## Example (for a 30 s clip)

The morning one of two roommates moves out. The speech is about 14 s by estimate (not recorded); the rest of the 30 s is pauses and action.

- **มายด์ (22):** ขี้เกรงใจ กลัวความเงียบ พูดเร็ว ยาว เปลี่ยนเรื่องกลางประโยค ติด "แบบ" กับ "คือ"
- **ต้น (23):** ใส่ใจแต่ไม่บอก พูดทีละไม่กี่คำ ไม่ลงท้ายสุภาพ คุยแต่เรื่องสิ่งของ

**ฉาก:** ครัวเล็กในห้องเช่า กล่องวางเต็มหน้าประตู หม้อหุงข้าวเก่าเสียบปลั๊กอยู่

**มายด์:** หม้อนี่แกเก็บไว้เลยนะ ห้องใหม่ฉันมีเซเว่นข้างล่าง คือแบบ สบายกว่านี่ตั้ง—
**ต้น:** ฝามันหลวม
**มายด์:** หา
**ต้น:** ต้องกดสองที
**มายด์:** เออ รู้น่า อยู่มาสี่ปี ฉันก็กดของฉันทุก—
**ต้น:** ไม่เคยกด
(มายด์หัวเราะ แล้วค่อย ๆ หยุด)
**มายด์:** ...แล้วใครกดวะ
(ต้นไม่ตอบ ฉีกเทปกาว เขียน "กด 2 ที" แปะบนฝา)
**มายด์:** เฮ้ย ก็บอกว่าให้แก—
**ต้น:** รถถึงไหนแล้ว
**มายด์:** สองนาที คือพี่เขาขับเร็วมาก แบบ จะรีบไปไหนของเขาก็—
**ต้น:** กินข้าวก่อนดิ
**มายด์:** สองนาทีเนี่ยนะ
**ต้น:** หุงไว้แล้ว
(มือถือมายด์สั่น มายด์คว่ำจอลง เอื้อมไปที่ฝาหม้อ กดหนึ่งที หยุด)
**มายด์:** ...อีกทีใช่ปะ

## Check before handing it over

- [ ] With the names covered, every line still points to one person.
- [ ] No line names a feeling.
- [ ] After every `—`, the other person is the next to speak.
- [ ] Nothing reads like a written sentence when said out loud.
- [ ] The length fits: add `spoken_seconds` from `scripts/thaitext.py` for the lines, plus the pauses and actions. It is an estimate; the real length is in `voices.py`'s `timeline.json`.

## Into a vibe-video clip

- One entry in `lines.json` per line, `who` = that rig's `name`. Actions in parentheses are not spoken: make them poses, faces and props in `frameAt`, and leave their time between lines.
- **Cutting in:** `voices.py` refuses overlapping captions. Keep the `—` on the cut line and give the next one `"pause": 0` and no `"t"`.
- **A silence:** give the next line a later `"t"`.
- Keep the voices apart in sound too, with a `pitch` and `rate` per character: `{ "speakers": { "ton": { "pitch": 40, "rate": 130 } }, "lines": […] }`.
- **The hook** is the first line, so score only candidates this character would say ([hooks.md](hooks.md)). Don't swap in a formula line that breaks the voice.
