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

**Fill the blanks yourself**: names, ages, personalities, ways of speaking. Which story and how it ends are asked once, before this ([the questions](story-questions.md)); nothing else is asked back. A script with no length given is for a 30 s clip; a clip keeps the length in its own brief. That is the length of the clip with its pauses and actions, not 30 s of talk.

## A voice for each character, before any line

Write one line per character: age, personality, and how they talk. Decide what sets their mouths apart, in at least three of:

- sentence length and speed
- sentence endings: polite (ครับ, ค่ะ), close (วะ, ดิ, อะ) or none
- a filler or habit (แบบ, คือ, อืม, repeating a word)
- what they talk about (people, things, plans, the clock)
- what they do when pushed (talk more, change the subject, go silent, do something with their hands)

The [genre](story-genres.md) sets what talk is for (in comedy nobody knows they are funny, in horror there is less and less of it); the character sets how it sounds.

Then add **how their temper comes out**: what fear, anger and being pleased each sound like in this person's mouth. The same moment, three people:

| The box under the bed just moved | Temper | The line |
|---|---|---|
| ปากแข็ง ขี้กลัว | denies it, then gives himself away | "ไม่ได้กลัวนะ แค่... ใครปิดไฟวะ" |
| ใจร้อน | goes at it, repeats himself | "เฮ้ย ออกมาเลย ออกมาเดี๋ยวนี้" |
| นิ่ง ช่างสังเกต | gets quieter and more exact | "เมื่อวานมันอยู่ชิดผนังกว่านี้" |

If two characters could swap lines here, they have no temper yet.

## The rules

1. **Spoken Thai** (or the clip's language as people say it), never written language. Short sentences, dropped subjects, particles.
2. **Sentences trail off.** People don't finish them.
3. **People cut in.** End the cut line with `—`, and the other person starts at once.
4. **No one says what they feel.** No "เสียใจ", "คิดถึง", "โกรธ", "ฉันรู้สึก…". Not naming it does not mean a flat voice: every line has a feeling in it, and it shows in how they speak: what they talk about instead, a sentence that gets shorter or runs on, a dodge, a repeat, a silence, something done with the hands.
5. **Cover the names and you can still tell who is speaking.**
6. **As it would be said in real life, at real-life size.** One breath, answering what just happened, not announcing it for the viewer. Say it out loud as if to someone across a dinner table: if it sounds like a film, a game or an advert, rewrite it. People mutter more than they shout, and joke when they are scared.
7. **The feeling moves.** Nobody ends a scene in the mood they began it in. Give each character one line where the temper slips and the opposite shows: the loud one goes quiet, the calm one snaps. Their own words stay, so it is still clearly them. Save it for the turn.

## The page

One line for the scene, the voices, then the script: `**name** [feeling, 1–3]**:** line`, with actions in parentheses on their own lines. The feeling is for the voice and the face and is never spoken; 1 is held in, 3 is as far as this person would go in real life, and a scene has one 3 at most, or none. Leave the tag off when it is the same as that character's line before.

When the script is for a clip, open each beat with its time (`**0–3 วิ**`), write the narrator as `**เสียงเล่า:**` and words on the screen as `**บนจอ:**`. Above the script go the genre and ending, the five lines and the chosen hook's three layers, with the other two of the top three in a line; nothing else is needed unless asked for.

## Example (for a 30 s clip)

The morning one of two roommates moves out. The speech is about 14 s by estimate (not recorded); the rest of the 30 s is pauses and action.

- **มายด์ (22):** ขี้เกรงใจ กลัวความเงียบ พูดเร็ว ยาว เปลี่ยนเรื่องกลางประโยค ติด "แบบ" กับ "คือ" อารมณ์: ใจหายแล้วยิ่งพูดเร็ว กลบด้วยเรื่องตลก หลุดเมื่อไหร่จะเงียบ
- **ต้น (23):** ใส่ใจแต่ไม่บอก พูดทีละไม่กี่คำ ไม่ลงท้ายสุภาพ คุยแต่เรื่องสิ่งของ อารมณ์: ยิ่งรู้สึกมากยิ่งห้วน หลุดเมื่อไหร่จะดูแลออกมาตรง ๆ

**ฉาก:** ครัวเล็กในห้องเช่า กล่องวางเต็มหน้าประตู หม้อหุงข้าวเก่าเสียบปลั๊กอยู่

**มายด์** [ร่าเริงเกินจริง, 2]**:** หม้อนี่แกเก็บไว้เลยนะ ห้องใหม่ฉันมีเซเว่นข้างล่าง คือแบบ สบายกว่านี่ตั้ง—
**ต้น** [ห้วน, 1]**:** ฝามันหลวม
**มายด์:** หา
**ต้น:** ต้องกดสองที
**มายด์** [แก้ตัว, 2]**:** เออ รู้น่า อยู่มาสี่ปี ฉันก็กดของฉันทุก—
**ต้น:** ไม่เคยกด
(มายด์หัวเราะ แล้วค่อย ๆ หยุด)
**มายด์** [หลุด เสียงเบาลง, 1]**:** ...แล้วใครกดวะ
(ต้นไม่ตอบ ฉีกเทปกาว เขียน "กด 2 ที" แปะบนฝา)
**มายด์** [โวยกลบ, 3]**:** เฮ้ย ก็บอกว่าให้แก—
**ต้น:** รถถึงไหนแล้ว
**มายด์** [ลน, 2]**:** สองนาที คือพี่เขาขับเร็วมาก แบบ จะรีบไปไหนของเขาก็—
**ต้น:** กินข้าวก่อนดิ
**มายด์:** สองนาทีเนี่ยนะ
**ต้น** [หลุด อ่อนลง, 1]**:** หุงไว้แล้ว
(มือถือมายด์สั่น มายด์คว่ำจอลง เอื้อมไปที่ฝาหม้อ กดหนึ่งที หยุด)
**มายด์** [เบา ยอมช้าลง, 1]**:** ...อีกทีใช่ปะ

## Check before handing it over

[Script check](script-check.md), items 9 and 10. `spoken_seconds` in `scripts/thaitext.py` estimates each line; the real length is in `voices.py`'s `timeline.json`. Add the pauses and actions.

## Into a vibe-video clip

- One entry in `lines.json` per line, `who` = that rig's `name`. Actions in parentheses are not spoken: make them poses, faces and props in `frameAt`, and leave their time between lines.
- **Cutting in:** `voices.py` refuses overlapping captions. Keep the `—` on the cut line and give the next one `"pause": 0` and no `"t"`.
- **A silence:** give the next line a later `"t"`.
- **The feeling tag** becomes a face and pose on the rig (`kit.js` faces: `happy`, `laugh`, `smug`, `shocked`, `panic`, `angry`, `sad`, `think`, `sideEye`, `deadpan`) and `"emotion"` on the line in `lines.json`. That field knows only `neutral`, `panic`, `deadpan` and `bright`, and the built-in voice just changes pitch and speed with it. For anger, tears or a shaking voice, also write the tag out as `"feeling"` on every line, with its strength in words (`หลุด, 1` becomes `"เสียงเบาลง เหมือนลืมตัว"`): Paxa voices play it (vibe-video `references/short-form.md`), the others skip it. A recording still acts best.
- Keep the voices apart in sound too, with a `pitch` and `rate` per character: `{ "speakers": { "ton": { "pitch": 40, "rate": 130 } }, "lines": […] }`.
- **The hook** is the first line, so score only candidates this character would say ([hooks.md](hooks.md)). Don't swap in a formula line that breaks the voice.
