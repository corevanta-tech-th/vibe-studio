# Shot Plan Template

Load this file at step 7 (shot list) or when the user asks for a shot list or a storyboard table.

Build the rows only after the beats ([beat sheet](beat-sheet-template.md)), the rules ([director book](director-book-template.md)) and the place card (vibe-video `references/scenes.md`) exist. Every row becomes one entry in `SHOTS`, and every blocking cell becomes a `kit.keys()` track or a `rig.act()` line.

Vertical social clips: 1.5-3 s a shot, about 6-10 shots in 15-20 s; a quiet scene or a held peak may run to 4 s ([editing and assembly](../references/editing-and-assembly.md)).

## The table

| # | t (s) | Beat, job | Energy | What the frame shows | Blocking: start → move → end | Size, angle, lens | Move | Light | Must match | Words | Cut to the next |
|---:|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0-0 |  |  |  |  |  |  |  |  |  |  |

| Column | Write | Not |
|---|---|---|
| `t` | in and out on the clip's own clock, `4.6-7.0`: these numbers go into `SHOTS` | `about 2 s` |
| Beat, job | the beat's number and what this shot does for it: `B3, the sack gives him away` | `emotional moment` |
| Energy | `quiet`, `epic` or `peak`; one peak in a short clip | `intense` |
| What the frame shows | who is where, plus the two or three things of this place that must be in it, one of them near the lens | `he stands at the door` |
| Blocking | three states with a place each; the last one is where the body stops | `he hesitates` |
| Size, angle, lens | `mcu, low, 50` with the reason when it isn't obvious; camera height in words or metres | `dramatic angle` |
| Move | one move and how far, or `static` | `slight push with a bit of drift` |
| Light | which named source is the key, from which side of this camera, what stays dark | `moody` |
| Must match | what the neighbouring shots share: the hand that holds the prop, wet or dry, what already fell, which way they face | `same character` |
| Words | the narrator's line or a character's, as it will be said | `VO` |
| Cut to the next | cut, whip, match or fade, and the moment it happens on | `cut` |

## Under the table

**Event chains**, one row for each event a beat rests on, and **the peak**: what leads it (weight, light, camera, sound or none) and whether it gets an impact frame, `light` or `ink`, on which contact. How to choose: [cause and effect](../references/cause-and-effect.md).

```text
| t    | event | what follows (link @ seconds after contact) | stays | shot |
Peak: shot _, led by _ because _. Impact frame: none | light | ink, on _ .
```

## Worked example

It shows how full a row should be. The story, the place and the framing are not for reuse.

16 s, 9:16, narrator. A shop boy carries in the last sack of the night and finds out who has been paying his school fees.

| # | t (s) | Beat, job | Energy | What the frame shows | Blocking: start → move → end | Size, angle, lens | Move | Light | Must match | Words | Cut to the next |
|---:|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0-1.8 | B1, hook: what is he hiding? | quiet | his cheek against wet sacking, a folded bill between his teeth; the shutter behind him half down | already mid-step, sack on the right shoulder → one step → stops, knees bent | mcu, low, 50 | static | shutter lamp from the left; right side of the face dark | bill in the mouth, sack on the right shoulder | "ใบแจ้งค่าเทอม เขายังไม่กล้าบอกใคร" | cut as the foot lands |
| 2 | 1.8-4.0 | B1, where we are | quiet | the whole back kitchen: shelf of tins at the left edge near the lens, stove, step down to the floor | from the shutter → three heavy steps → at the edge of the step | ws, high, 28 | push, a little | lamp behind him, stove glow in front | same shoulder; tins in a straight row | "กระสอบสุดท้ายของคืน" | cut on the third step |
| 3 | 4.0-5.6 | B2, the effort | epic | his fingers slipping on the sack's corner | grip → slides 5 cm → lets go | cu, eye, 85 | static | stove from below | bill still in the mouth | (none) | cut on the slip, before it lands |
| 4 | 5.6-8.6 | B2, the drop and what it shakes loose | peak | floor level: the sack fills the bottom third, shelf above it | sack falls → lands at 5.9 → spreads and stays | ms, ground, 35 | static, camera shake after the contact | lamp makes the dust visible | tins still in a row until 5.9 | (none; the hush sits at 5.5) | cut when the tin stops |
| 5 | 8.6-10.4 | B3, the answer rolls out | quiet | an old milk tin on its side, receipts fanned over the tiles, his school's stamp on the top one | his hand comes in from the right → stops above the paper | ecu, high, 85 | static | stove glow, warm | tin and receipts as they lay | "ทุกใบ... ประทับว่าจ่ายแล้ว" | match on his look |
| 6 | 10.4-13.0 | B3, he understands | quiet | his face, the bill now in his hand; the cook's back small behind him, scrubbing | eyes on the paper → up → toward the cook, holds | mcu, eye, 50 | push, slow | stove on the near side, lamp as a rim | dust still in the air, thinner | "คนที่บอกว่าไม่มีเงิน" | cut on the look |
| 7 | 13.0-16.0 | B4, he keeps the secret too | quiet | the shelf: tins straight again, one with a dent, the boy sweeping behind | tin set down → hand leaves → he sweeps away from us | ms, eye, 35 | static | lamp only; stove now dark | the dent, rice in the cracks | "เขาเลยเก็บมันไว้ที่เดิม" | holds; loops to shot 1 |

```text
| t   | event          | what follows (link @ seconds after contact)                              | stays                          | shot |
| 5.9 | the sack lands | sacking spreads @0 → tins hop @.05 → dust out of the seams @.1-.6 → one tin tips @.3 and rolls | dented tin, rice in the cracks | 4, 5, 7 |
Peak: shot 4, led by weight: the clip is about what a heavy thing shakes loose. Impact frame: none, it is an everyday kitchen.
```

## Check it before you hand it over

- Every beat has a shot; only the turn may have more than two.
- One job a shot. Two jobs are two shots.
- Read "What the frame shows" alone, top to bottom: it tells the story.
- Read "Blocking" alone: each end is the next start, or the cut explains the difference.
- The times join up without gaps, and the average length fits the rule above.
- Neighbouring shots change size by two steps, or change angle by 30° or more ([cinematic language](../references/cinematic-language.md)). The page's lint checks this again.
- Nobody changes the side they face without a reason; the light changes side only when a source does.
- Anything the plan breaks, spills or moves is still broken, spilled or moved in later shots.
- Seconds with nothing to look at are cut, not filled.

A short answer needs only `#`, `t`, "What the frame shows" and the end state.
