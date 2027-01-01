# Hooks: the first 3 seconds

Load this at Step 3 (beat map) for every clip meant to be watched on its own: Shorts, Reels, TikTok, a feed post, a standalone explainer. That is almost every vibe-video clip. Skip it only when the user says the clip is a middle scene of a longer piece; then write `Hook frame: n/a — <why>` in the director's book.

Adapted from **storytelling-hooks** in *storytelling-skills* by Muhammad Yasin (https://github.com/yaxeen/storytelling-skills), MIT licence, notice in `../LICENSE-storytelling-skills`. Rewritten for code-built 3D story clips and a Thai audience; the generic script-writing workflow is left out.

The formula bank (`hook-formulas.json`) and the scorer (`../scripts/hookscore.py`) are adapted from **yt-script** in *youtube-agent-skill* by Jake Schincariol (https://github.com/jakeschincariol/youtube-agent-skill), MIT licence, notice in `../LICENSE-youtube-agent-skill`. Rebuilt for 3-second vertical hooks, Thai text and the six levers below.

## The rule

By 3.0 s the viewer has seen something odd or mid-action, heard or read one line that opens a question, and noticed a change. If any of the three is missing, the clip has no hook yet.

- **0.0 s:** the first frame is already lit and already moving. No fade from black, no empty set, no slow establishing push.
- **By ~1 s:** the first words land (spoken line or overlay). This is the social-vertical contract in `genre-playbooks.md`: hook inside the first second, a visible change by 3 s.
- **By 3 s:** the question is fully open and something visibly changed (a cut, a reaction, an impact, a reveal).

The hook opens the question; it is not the biggest moment. The beat sheet's largest rise still belongs at or after 60 % of the runtime. A hook that spends the climax leaves nothing to pay off. What holds the viewer between the two is in [body and rehook](body-and-rehook.md).

## The six levers

Stack two or three in the hook. Name them in the plan so a reviewer can check them.

| # | Lever | Its job | What it looks like in a vibe-video clip |
|---|---|---|---|
| 1 | Curiosity gap | Open a question and leave it open | Something specific but unexplained on screen: a phone showing ฿0, a door left open, a character frozen mid-reach |
| 2 | Emotional mirror | Show a feeling the viewer has had | The face and pose carry the feeling the viewer already knows (`face('shocked')`, a slump). The line says what happened, not what it felt like: the narrator and the characters never name a feeling ([dialogue](dialogue.md)) |
| 3 | Conflict engine | A goal plus what blocks it | The character wants one visible thing and one visible thing is in the way, both in the first shot |
| 4 | Relatability | A moment the target viewer has lived | A Thai everyday situation the audience shares: payday, the BTS at 8 am, the boss's LINE at 22:00 |
| 5 | Pattern + surprise | Set an expectation, then break it | Calm for 1 s, then the "but": a whip, an impact, an object that should not be there |
| 6 | Three-act shape | Setup, problem, resolution | The whole clip; the hook is the first act squeezed into one shot that already contains the problem |

**Qualify the viewer.** A hook that grabs everyone keeps no one. Put one word or one detail that names who the clip is for ("มนุษย์เงินเดือน", "เด็กจบใหม่", "คนขายของออนไลน์"). Losing the wrong viewers at second 3 is fine; losing the right ones is not.

## Three layers, and where each lives in vibe-video

Most feeds start muted, so the hook is three layers that land together, and each must work on its own.

| Layer | Rule | vibe-video |
|---|---|---|
| First frame | Readable with sound off: motion, an odd object, a mid-action pose, a before/after split, a number on screen | `SHOTS[0]` starts at `t: 0` with no `fadeIn`; the rig is already in a key pose (`rig.act` key at 0); MCU/CU or a strong angle beats a wide; a held prop by `rig.carry(prop, { use: 'look' \| 'show' })` |
| Spoken line | One short line that opens the gap, finished by ~2.5–3 s | `caps: [{ who: 'hero', text: '…' }]` for a character, a plain string for narration; time it with `scripts/voices.py` instead of guessing the length |
| Text overlay | The other half of the gap, never a copy of the spoken line | `kit.textPop('…', { t, at \| follow: rig })` for one word or number, `kit.motion.caption(…, { emphasis })` to lift the key word, `kit.mark('!' \| '?', { follow, t })` for a reaction |

Pair the spoken line and the overlay like a title and a thumbnail: one names the question, the other shows the stake, the number or the audience. Sound belongs to the hook too: a hit, pop or whoosh on the first change (`render.py --sfx` places them on cues; an `impact`, `mark` or whip at ≤ 1 s gives it something to sit on).

## Patterns (Thai)

Fill in the brackets; keep the mechanism.

| Lever(s) | Line pattern | Example |
|---|---|---|
| 1 | "[สิ่งที่ทุกคนทำ] … แต่ไม่มีใครเห็น [รายละเอียดเดียว] ที่ทำให้ [ผลเสีย]" | "ทุกคนโอนเงินผ่านแอป แต่ไม่มีใครดูบรรทัดเดียวที่ทำให้เงินหาย" |
| 1 + number | "[ทำ X] ทุกวัน [N] วัน … วันที่ [M] ทุกอย่างเปลี่ยน" | "ตื่นตีห้าทุกวัน 30 วัน วันที่ 12 ทุกอย่างเปลี่ยน" |
| 2 | "ถ้า [ความรู้สึกในคำพูดของคนดู] … คลิปนี้สำหรับคุณ" | "ถ้าเปิดแอปธนาคารแล้วใจหล่นวูบ คลิปนี้สำหรับคุณ" |
| 3 | "คุณทำทุกอย่างถูกแล้ว … แต่ [นิสัยเล็ก ๆ หนึ่งอย่าง] กำลังกั้นคุณไว้" | "คุณทำงานหนักถูกแล้ว แต่ข้อความเดียวตอนสี่ทุ่มกำลังกินวันหยุดคุณ" |
| 5 | "ทุกคนบอกว่า [คำแนะนำ] … แต่ [ผลตรงข้าม]" | "ทุกคนบอกให้เก็บเงินก่อนใช้ แต่ต้นรวยขึ้นตอนเลิกทำแบบนั้น" |
| 4 + qualify | "[กลุ่มคนดู]: เหตุผลที่ [ปัญหาร่วม] ไม่ใช่อย่างที่คิด" | "เด็กจบใหม่: เหตุผลที่เงินเดือนไม่พอไม่ใช่อย่างที่คิด" |

First-frame patterns that suit the kit: mid-action interrupt (a pose caught halfway, a prop falling), the odd object (something out of place in a familiar set), before/after split (two rigs or two lamps side by side), proof on screen (a number via `textPop`), POV of the problem (an over-the-shoulder on the phone).

## Before and after

Brief: 15 s, 9:16, `office`, night, Thai captions, for young office workers. Story: Ton's salary arrived yesterday and is already gone; a forgotten subscription took it.

**Before** (no hook; a topic label after a fade):

```js
{ t: [0, 3], fadeIn: .6, shot: { size: 'ws', on: 'ton', move: 'push' },
  caps: ['นี่คือต้น พนักงานออฟฟิศธรรมดาคนหนึ่ง'] }
```

The first frame is black, the wide shot is an empty room on a phone, the line answers nothing and asks nothing, and nothing changes before 3 s.

**After** (levers 4 + 2 + 1, with a number; `ton` holds a phone, `face('shocked')` keyed at 0):

```js
{ t: [0, 1.4], shot: { size: 'mcu', on: 'ton', angle: 'low', side: 35 },
  caps: [{ who: 'ton', text: 'เงินเดือนเพิ่งเข้าเมื่อวาน' }] },
{ t: [1.4, 3.0], shot: { size: 'cu', on: 'ton', angle: 'high', side: 20, move: 'push' },
  caps: [{ who: 'ton', text: 'แล้วทำไมเหลือศูนย์บาท?' }] },
// in build(): ton.carry(phone, { use: 'look' }) every frame; overlay and reaction
kit.mark('!', { follow: ton, t: 0.3 });
kit.textPop('฿0', { follow: ton, t: 1.5, color: '#ff5a5a' });
```

- First frame: a lit MCU of a frozen, shocked face over a glowing phone; reads on mute.
- Spoken: relatable payday (4), the stomach-drop, on his face and not in his words (2), an open "why" (1). "เงินเดือน" qualifies office workers.
- Overlay: "฿0" carries the number the line only asks about; it is not a copy of the caption.
- Change by 3 s: the cut to a high close-up that makes Ton look small, plus the pop on the number.
- Bookend: the last shot returns to the phone ("เงินเดือนเข้าแล้ว … คราวนี้อยู่ครบ"), so the clip closes the loop it opened.

## Building the hook in the plan

1. **Audience in one line.** Who should keep watching, in the user's words or inferred and stated with the other assumptions.
2. **Write five candidate hooks.** Fiction: five different moments or voices from the story, each opening it the way its [genre](story-genres.md) does. True stories, advice and ads: five different formulas from [the formula bank](hook-formulas.json), in the channel's words.
3. **Choose and show the top three**, numbered: fiction by **Choose a story hook**, the rest by **Score the hooks**, both below. Recommend #1 and say in a clause which question it opens and for whom. Carry on with it without waiting; the user may still pick another by number.
4. **Put it in the plan:** beat B1 is the hook beat (story function "open the question", 0–3 s); the shot list's first row names its first frame, spoken line and overlay; the director's book fills `Hook frame`; the edit plan has no fade-in at 0.
5. **Pay it off.** Every gap opened in the hook is closed by the payoff. The ending the person chose comes after it ([story spine](story-spine.md)) and ideally repeats the hook's key word or number (the bookend).

## Choose a story hook (fiction)

The scorer counts words about money, offices and "คุณ". A line from a story has none of those, so its score says nothing: "ลิฟต์ตึกนี้ไม่มีชั้นสี่ แต่เมื่อคืนมันจอด" gets 39, while a string of keywords that means nothing gets over 80. Don't score fiction and don't show a number for it.

1. `python scripts/hookscore.py --story hooks.txt [--overlay "…"]` checks only what can be measured: said inside 3 s, no introduction, one question, doesn't answer itself, overlay not a copy and at most three words or about 12 Thai characters. Fix or drop what it flags.
2. For each line left, write **the question a viewer would ask out loud** after it. No question, or only "แล้วไง": drop it.
3. Rank the rest by, in order: does the question lead to the false guess in the [story spine](story-spine.md)? Would only this character say it this way? Can the first frame be built, and does it work with the sound off?
4. Show the top three with the question each opens, no score:

   ```
   1. เก้าอี้ของตาไม่มีใครนั่ง แต่มันอุ่นอยู่   → "แล้วใครนั่ง"
   ```

## Score the hooks (true stories, advice, ads)

A hook is judged in about a second, so judge it with numbers before the clip is built around it.

1. Pick five formulas from `hook-formulas.json` that fit the story (each entry has a Thai name, an example line, the first frame it needs in vibe-video, and when it fails). Different formulas, not five wordings of one.
2. Write one line per formula into `hooks.txt` and run:
   ```bash
   python scripts/hookscore.py hooks.txt   # from the director skill folder --overlay "<overlay text>" --audience "<who>"
   ```
   Add `--channel ~/.claude/vibe-studio/channel.md` when it exists (its audience words count). After `voices.py` has run, re-score the chosen line with `--timeline out/voices/timeline.json` to use the real timing instead of the estimate.
3. Each line gets five properties, 0–100: **SPECIFIC** (a number, a time, a name), **VIEWER** (it speaks to or names the viewer, or an everyday Thai moment they recognise), **STAKES** (what it costs them or what is in the way), **GAP** (a question left open) and **FIT** (said inside 3 s). The verdict is 60 % the mean and 40 % the weakest property, because a hook leaks at its weakest point. STRONG ≥ 68, WORKABLE ≥ 45, WEAK below.
4. Fix the weakest property of the top line once (the tool prints the fix) and re-score. Show the top three to the user in this form:

   ```
   1. เงินเดือนเพิ่งเข้าเมื่อวาน แล้วทำไมเหลือศูนย์บาท?   79 STRONG · คำถามที่คนดูพิมพ์ค้น · curiosity gap, relatability
   2. ...
   3. ...
   ```
5. If the top two are within 5 points, say so: either works, pick by which first frame is easier to build.

The scores are a structured second opinion, not a prediction of views; they are not calibrated on view data. A WEAK line the user likes is their call; say which property is weak and build it.

Two questions in one line lose points: one gap per hook. The score still counts words, so a stuffed line can score well; read it aloud before you trust it.

**Never invent a number, a date, a person or a source** to raise SPECIFIC. If the brief has no figure, ask for one or write the line without it. In fiction they may be made up, as long as the clip keeps to them. The tool flags every digit as "check this is real".

## Common mistakes

| Mistake | Fix |
|---|---|
| Fade from black or a slow establishing wide at 0 s | Start on the problem, mid-action, at MCU or closer; establish later or never |
| The line answers its own question | Keep the gap open until the payoff beat |
| Overlay repeats the caption | The overlay carries the number, the stake or the audience |
| Only the line was planned | Plan all three layers plus the first sound |
| Hook for everyone ("หยุดก่อน!") | Add one qualifying word for the viewer you want |
| Two questions in one hook | One gap per clip |
| A gap the clip never closes | Close every loop; clickbait loses the next clip's viewers |
| "นิดหน่อย", "เยอะมาก" where a number exists | "3 วัน", "฿0", "สี่ทุ่ม" |

## Check

The hook is checked with the rest of the script, once: [script check](script-check.md), items 2 to 4.
