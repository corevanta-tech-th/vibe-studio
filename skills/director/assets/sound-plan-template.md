# Sound Plan Template (Mode H)

Load this file at step 8 (sound plan) or when the user asks for the sound of a clip. The craft, meaning what a background does, how a sound can lead a cut, what music is for and how fast people speak, is in [sound and dialogue](../references/sound-and-dialogue.md).

Most of a clip's sound makes itself. `render.py --sfx` reads the page and lays one unbroken ambience for the kind of place, footsteps on the right surface, cut swishes, impacts, effects and music by mood. **Plan only what the story needs beyond that, and what must be kept out.**

| Layer | Who makes it | You decide |
|---|---|---|
| Narrator and characters | `scripts/voices.py` from `lines.json` | the words, who says them, when each starts |
| Music | the user's folders or the built-in loops | `mood` for the clip, and on the shots that feel different |
| Ambience | automatic, from `PLACE.setName` and the variant | the kind of place, and where it stops |
| Steps, falls, effects | automatic, at the contact | which hit is the biggest (`beat`) |
| Story sounds | `kit.sound('thud' \| 'rattle' \| 'hush', …)`, or the audio skill for anything else | what, when, why |
| Silence | `kit.sound('hush', { t, dur })` | the moment before the thing that matters |

## The table

| Shot | t (s) | Voice (who, line, start) | Mood | Story sounds @ time | Silence | Not here |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

- Times are on the clip's own clock, the same as in the shot plan.
- Write `auto` where the automatic sound is right and `none` where you decided against one. An empty cell means nobody decided.
- "Not here" matters most: a joke with music under it, a step in a shot where nobody walks.

Worked rows, for the example in [shot plan](shot-plan-template.md):

| Shot | t (s) | Voice (who, line, start) | Mood | Story sounds @ time | Silence | Not here |
|---|---|---|---|---|---|---|
| 1 | 0-1.8 | narrator @0.1 "ใบแจ้งค่าเทอม เขายังไม่กล้าบอกใคร" | calm | breath through the teeth @0.0 (recording) | none | footsteps before the foot lands |
| 4 | 5.6-8.6 | none | calm | `thud` @5.9, `rattle` @5.95 for .8 s, tin rolling @6.3-8.2 (recording) | `hush` @5.5 for .4 s | a whoosh on the falling sack |
| 5 | 8.6-10.4 | narrator @8.9 "ทุกใบ... ประทับว่าจ่ายแล้ว" | sad | none | none | any sting: the stamp is the reveal |

## Lines

| t | Who | Line | About how long | In the shot? |
|---:|---|---|---:|---|
|  |  |  |  |  |

Say each line aloud with a clock, or run `voices.py`: its `timeline.json` has the real lengths. A line that runs past its shot gets shorter or the cut moves; the voice never gets faster.

## Before the final render

- Every caption in `SHOTS` has a line, with the same words, unless the clip is silent.
- No two voices overlap, and none starts within 0.1 s of a big hit.
- At most one long silence. Under 1 s it can be complete; longer ones keep a little air.
- The mood changes on a cut, and only where the feeling does.
- Watch once with the picture off: the story's turn can still be heard.
