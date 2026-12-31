# Director's Book Template (Mode C)

Load this file at step 5 (director's book, visual treatment) or when the user asks for a treatment, a style bible or "the rules before we shoot".

The book is a list of limits, not a mood board. Test every entry with this: give the book to two people who never met and have each plan the next four shots. The two sets must cut together: same lenses, same light, same palette, same rhythm. "Warm and nostalgic" fails. "One bare bulb over the sink, hard, from the left, 5:1, the back wall stays dark" passes.

- What the book doesn't forbid, someone will do: every part has a **never** line, and it names things ("no neon, no crowd, no slow motion"), not categories ("nothing modern").
- Write light and places from the world's side ("a bulb over the sink"), not the camera's ("from camera left"). Each shot row says where it falls for that camera.
- Leave a line out when it changes no decision. A 15 s clip needs about 20 lines.

## Skeleton

```markdown
# Director's Book: <clip>

## Frame
- Aspect: <9:16 | 16:9 | 4:5 | 1:1> · Length: <s> · Shots: <n> · Style lens: <slug or none>
- Hook frame: <what is on it at 0 s> · levers: <two or three from references/hooks.md> · line: <spoken or caption> · overlay: <the other half of the gap> · closed by: <beat>
- Rehooks (15 s and up): <time: what the viewer learns> · Ending: <1 open question | 2 pick a side | 3 a character's last line | 4 invitation>, <its words>
- Captions and safe area: <where they sit; vibe-video references/camera.md>

## Story
- Logline: <who wants what, what stops them, what it costs, what runs out>
- False guess: <they think A, it is B; planted: what, in which shot | none> · <true | fiction>
- Subtext: <what it is really about, which nobody says>
- Arc: <first state → turn → last state>
- Visual thesis: <one rule you could photograph>

## Energy
- Peak: <time, and why that one> · Epic: <shots> · Quiet: <the rest>
- Lead of the peak: <weight | light | camera | sound | none> · Impact frame: <light or ink, on which contact | none>

## Camera
- Lenses: <two to four, in mm, and what each is for> · Height: <default and the exception>
- Moves allowed: <names> · At most <n> of <N> shots move, and only when <reason>
- Never: <moves, lenses, framings>

## Light and colour
- Key: <the source in the world, hard or soft, how high> · Ratio on the face: <n:1> · What stays dark: <planes>
- Other sources: <named lamps, windows, screens>
- Palette: <the place card's colours; dominant, accent, forbidden> · How it changes: <beat by beat>
- Never: <sources or colours that break the world>

## Place and people
- From the place card: <the three landmark things, and where each earns its keep>
- Acting: <how big the largest gesture may be> · It lives in: <hands | eyes | breath | walk>
- Never: <the acting this story tempts you into>

## Rhythm and sound
- Average shot: <s> · Longest: <s, which> · Shortest: <s, which> · Cut on: <moment>
- Music: <mood or none> · The one sound the clip is built around: <it> · Silence: <where, how long>
- Never: <transitions and sounds that are out>

## Fixed for every shot
<what must be the same in all of them: who holds what in which hand, what is worn how, which way the room faces; the state ledger is in references/continuity-bible.md>
```

Where to look things up: lenses, sizes, screen direction in [cinematic language](../references/cinematic-language.md); ratios and colour in [lighting and color](../references/lighting-and-color.md); shot length in [editing and assembly](../references/editing-and-assembly.md); genre starting points in [genre playbooks](../references/genre-playbooks.md).

## Worked example

It shows how short and how firm a line should be. The story and the place are not for reuse. Its shots are in [shot plan](shot-plan-template.md).

```markdown
# Director's Book: The Last Sack

## Frame
- Aspect: 9:16 · Length: 16 s · Shots: 7 · Style lens: none
- Hook frame: a boy's cheek against a wet rice sack, a folded bill between his teeth · levers: curiosity gap, relatability · line: "ใบแจ้งค่าเทอม เขายังไม่กล้าบอกใคร" · overlay: none, the bill is the overlay · closed by: B3
- Rehooks: 8.6 s, the tin holds receipts: somebody has already been paying · Ending: 3, the last line: "เขาเลยเก็บมันไว้ที่เดิม"
- Captions: lower third, clear of the hands

## Story
- Logline: a shop boy who can't pay his school fees finds out that the stingiest man he knows has been paying them. If he can't pay by tomorrow he is out.
- False guess: they think he is about to lose his place, it is already paid; planted: the row of tins, shot 2 · fiction
- Subtext: some people can only be kind when nobody is looking.
- Arc: alone with it → a weight falls → he is not alone, and can't say so
- Visual thesis: whatever matters is lower in the frame than the faces.

## Energy
- Peak: 5.9 s, the sack lands · Epic: 4.0-5.6 · Quiet: the rest. The loudest moment is early on purpose; the story's largest rise is 10.4 s (65 %), when he understands who paid
- Lead of the peak: weight · Impact frame: none

## Camera
- Lenses: 28 for the room, 35 at floor level, 50 for him, 85 for hands and paper · Height: his chest; the floor for the fall
- Moves allowed: slow push · At most 2 of 7 shots move, and only when he understands something
- Never: orbit, whip, crane, anything handheld

## Light and colour
- Key: a caged lamp by the shutter, hard, above head height · Ratio on the face: 5:1 · What stays dark: the ceiling and the far shelf
- Other sources: the stove mouth, low and orange, until 11 s
- Palette: soot, wet concrete, sacking; accent stove orange; forbidden saturated blue · How it changes: warm while the stove burns, cooler once it is out
- Never: a second lamp, light from the front, neon

## Place and people
- From the place card: the row of milk tins (they fall), the shutter that never closes fully (shot 1), the step worn in the middle (his foot in shot 2)
- Acting: the largest gesture is setting a tin straight · It lives in: hands, then eyes
- Never: tears, a hug, a look between the two men

## Rhythm and sound
- Average shot: 2.3 s · Longest: 3.0 s, the fall and the last shot · Shortest: 1.6 s, the grip · Cut on: contact
- Music: calm, sad from shot 5 · Built around: the tin rolling after everything else has stopped · Silence: 0.4 s before the sack lands
- Never: fades, a sting on the stamp

## Fixed for every shot
Sack on the right shoulder; bill between the teeth until 10.4 s, then in the right hand. Shutter behind him, stove in front of him. Left sleeve rolled higher than the right.
```

## Signs that it isn't done

- A part could be pasted into another project unchanged.
- A "never" line is empty: no choice was made.
- A colour is a mood ("melancholy blue") and not a thing that has that colour.
- An average shot length without a number of shots and a length: it is arithmetic.
- The fixed list says "left of frame": that is true for one camera and false for its reverse.
