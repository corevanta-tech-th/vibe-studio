# Sound and Dialogue

Load this file for a sound plan, spoken or lip-synced dialogue, voice-over or a music brief (step 8, Mode H). Fillable template: [sound-plan-template.md](../assets/sound-plan-template.md). Cut logic and timing live in [editing-and-assembly.md](editing-and-assembly.md). The words the narrator and characters say are written with [dialogue.md](dialogue.md).

Times are seconds. A time written `@t` is measured from that shot's first frame; a bare time (`m:ss.d`) is clip time, the clock that `SHOTS`, `kit.sound` and `lines.json` use.

## Sound is a directing decision

Sound gets decided at shot-design time or it does not get decided at all. What a character hears determines where they look; the look determines the eyeline; the eyeline determines the next shot and its screen direction. Write sound after the shot list and you are decorating, not directing.

Three decisions belong in the director's book, before anything is built:

1. What the audience hears that the character does not (suspense), or what the character hears that the audience does not (dread).
2. Which of the five layers carries this scene, and which layer is deliberately absent.
3. Where the scene's one silence lands.

Worked, on the doorway scene used throughout this file: the audience hears a television behind the closed door; she never reacts to it, so we never learn whether she heard it. That one decision gives the scene its question.

### The continuity-glue rule

Lay **one unbroken ambience bed under the whole sequence**, never re-triggered at a cut. The ear then reports "one place, one continuous time", and the cuts stop feeling like separate pictures. Test it: mute the bed and replay two shots. Muted, the cut reads as two rooms; with the bed, one room from two angles.

It hides nothing in the story. A changed costume or a prop that swapped hands is read as an event, whatever plays under it; those are tracked in [continuity-bible.md](continuity-bible.md).

**In vibe-video this is automatic.** `render.py --sfx` lays one ambience for the whole clip, chosen by the place's `setName` and its weather or night variant. It is one bed per clip, so a story that changes place needs a bed made for it: build the mix with the audio skill or bring your own file. `--sfx` also puts footsteps under every step of a `walk` or `run`, a soft swish on every plain cut, a whoosh on a whip and a landing on a `fall`; plan only what comes on top of those.

## The five-layer sound brief

| Layer | Code | Definition | Cut to picture? | Typical level, dB relative to dialogue at 0 |
|---|---|---|---|---|
| Room tone（房间底噪） | RT | The signature of the enclosing space with nothing happening in it: HVAC, refrigerator, lift shaft, hard-surface hiss | No — continuous under everything | −40 to −30 |
| Ambience（环境声） | AMB | The world outside the frame that is doing something: rain, traffic, birds, crowd, machinery, wind | No — continuous, crossfaded only at a location change | −28 to −18 |
| Foley（拟音） | FOL | Body-and-object sounds the on-screen subject makes: footsteps, cloth, breath, sitting, handling | Yes — synced to the visible movement | −22 to −14 |
| Spot effects（效果音） | SFX | Discrete events with a story job: a lock, a phone, a glass, a door, an impact | Yes — synced to the frame | −16 to −6 |
| Music（音乐） | MUS | Score, or source placed physically in the room | No — to named beats on its own bar grid, never to a picture cut | −20 under dialogue, −8 in the clear |

**One scale, and this file owns it.** Every level in the skill is dB relative to dialogue at 0; none is dBFS. Where a scene has no dialogue, 0 is the level dialogue would have had, and the ranges stay the same. Do not re-anchor to the loudest element in the scene; that shifts every number in the plan. The ranges are starting points: an element suppressed on purpose sits under its band, and the plan says so. `--sfx` sets its own levels, so these matter when the audio skill or a person makes the mix.

[sound-plan-template.md](../assets/sound-plan-template.md) carries the worksheet for the per-shot decision. Programme loudness is set once, at the final mix: vertical and web delivery usually lands between −16 and −14 LUFS integrated, so check your platform's current figure.

### Sound perspective

The layer table bands a level per layer; perspective is what moves an element inside its band. Every source carries the level, filter and reverb of the distance and the barrier between it and the camera, and a plan that reuses one bed unchanged across an extreme wide and a close-up is the quickest way to sound pasted on. Offsets below are relative to the same element heard in the open, in the camera's own room, on the same dB-relative-to-dialogue scale.

| Where the source is | Level | Filter | Reverb |
|---|---|---|---|
| Same room as camera | 0, the reference | Full band | The room's own tail, early reflections audible |
| Through a partition — closed door, wall | −12 to −18 | LPF 600–900 Hz, 12 dB/oct or steeper | Far room's tail only, no near-room early reflections |
| Outside heard from inside — window, street below | −10 to −16 | LPF 1.5–2.5 kHz, thin below 120 Hz unless the source is traffic | Near-room tail added on top: it enters, then reverberates where the camera is |
| Off-screen versus on-screen, same room | −3 to −6 | Unchanged | Roughly half again as much tail; that wet/dry ratio is what places it out of frame |

Put the filter and the reverb on the sound file itself before it goes into the mix; the mixing scripts only set level, position, fades and ducking.

Shot size moves perspective with it. Hold the widest size as the reference; on a closer size of the same action bring foley up 3–6 dB and dry it, and reverse the move going wide. Leave room tone and ambience where they are — the bed is the one thing a cut must not move, per the continuity-glue rule above.

### Per-shot notation

Compact one-line form, for the shot list:

```text
SND S02 | SPACE MCU, stairwell; TV through the closed door -15, LPF 800 Hz, far-room tail only | RT stairwell, cold, faint lift hum | AMB rain on skylight, steady | FOL coat rustle @0.6, parcel paper crush @2.9 | SFX none | MUS M1 in @1.4 | SIL none
```

The full table, the dialogue sheet and the checklist are in [sound-plan-template.md](../assets/sound-plan-template.md). Four rules for either form: every shot gets a room-tone entry even when the entry is "bed continues"; every shot gets a `SPACE` entry naming the shot size and any source not in the camera's room, written `same room` when there is none; a cell you left blank is a decision you did not take, so write `none`; and deliberate silence is written in as an entry, never as an empty cell.

### Which layer carries which genre

Per-genre sound defaults are in [genre-playbooks.md](genre-playbooks.md): a `Sound lead` column in its table and a `Sound:` line per genre. Two decisions they cannot make for you: which layer you are deliberately **suppressing** — naming the absent layer is the choice, and "no score under this beat" is a stronger instruction than any adjective about the score you do want — and where the scene's one silence lands, which is per-scene, never per-genre.

## Diegetic, non-diegetic, meta-diegetic

- **Diegetic**: exists in the world; the characters can hear it. A radio, a doorbell, footsteps.
- **Non-diegetic**: only the audience hears it. Score, narration from outside the story.
- **Meta-diegetic**: sourced inside a character's head — their memory, their imagining, their distorted perception. The audience is loaned the character's interior.

Moving a sound across a boundary changes the scene without touching the picture. It is made in the mix (audio skill or your own), not by `--sfx`.

| Move | Effect | Execution |
|---|---|---|
| Non-diegetic → diegetic (score turns out to be a radio in the room) | Deflates the moment, grounds the scene, often comic or cruel | Same stem. At the crossing point, band-pass to roughly 300 Hz–4 kHz, add the room's reverb, narrow to mono, drop 6 dB |
| Diegetic → non-diegetic (a source sound continues over a cut to another place) | Abstracts the sound into a theme; links two places or two times | Same stem. Remove the band-pass, go full-band, dry and wide, hold the level |
| Diegetic → meta-diegetic (the world ducks away to a heartbeat, tinnitus, or one breath) | The audience becomes subjective; interiority without a line of dialogue | Duck AMB and FOL by 18–24 dB over 0.3–0.7 s, bring one close, dry element up, hold 1.5–3 s, restore over 0.5 s |

Worked, on the doorway scene below. Cue M1 is non-diegetic and stops dead on a frame. Had it instead turned into the television behind the door, the cue would have been in the room all along, and her hesitation would read as small rather than as felt. That is the deflation move, and naming it is how you decide the scene does not want it.

Discipline: cross a boundary at most once per scene. Twice and the audience stops trusting the sound.

## Sound as pacing

All six work above the picture. Every sound and every voice line has its own clip time, so it can start before a cut or run past one without changing the shots.

| Device | What it does | Numbers | How |
|---|---|---|---|
| Pre-lap (J-cut) | Shot B's sound arrives before shot B's picture; the ear leads the eye | Lead 0.3–1.0 s; 0.5 s is the safe default | Give the line in `lines.json`, or the effect, a `t` that much before the cut |
| L-cut | Shot A's sound continues under shot B | 0.5–2 s past the cut | Start the line in A and let it finish over B: the best way to show someone listening |
| Sound bridge | One sound continues across the cut, welding two spaces | At least 1 s either side | One long sound, or music: neighbouring shots with the same `mood` keep the same track playing |
| Ambience change as a location cut | A new bed tells the audience they are somewhere new, with no establishing shot | Crossfade 0.5–1.0 s for a hard place change, 1–2 s for a drift or a time shift | Your own bed or the audio skill's mix; `--sfx` keeps one bed |
| Black picture, sound goes on | The audience listens because there is nothing to see | 1–2 s | A shot with `black: true` |
| Hard silence as a cut | Music and background drop at the cut point | 0.2–0.5 s | `kit.sound('hush', { t, dur })`; effects and voices stay. Useful where two shots have little in common |

## Silence engineering

Silence and quiet are different tools. **Quiet** thins the layers: kill SFX and score, keep RT and one AMB element. **Silence** removes everything including room tone, which is a violent, unnatural event and reads as an authored decision.

Duration limits, measured from the last audible element:

| Held for | Reads as |
|---|---|
| 0.2–0.5 s | A punctuation mark; the audience does not consciously notice |
| 0.5–1.0 s | Impact, shock, or the floor dropping out. Safe |
| 1.0–2.0 s | Deliberate and heavy. Works only if the picture is doing something |
| Over 2.0 s of true digital silence | A technical fault. The audience checks their speakers |

Rule: past 1.0 s, do not hold at true zero. Fall to a floor roughly 15 dB under the bed's working level instead. The audience still experiences silence; the speakers still sound alive. `kit.sound('hush')` does this by itself: near nothing up to 1 s, a low floor beyond it. It never takes a voice or an effect away, so leave the hole empty of both.

Placement: put silence **before** the line that matters, not after it. Put it **on the reaction**, not on the action. Worked, on the doorway scene: her last footfall lands at `@4.5`, she breathes out at `@5.8`, and then the bed holds alone for 1.2 s while she does nothing but stand at the door. After an impact, one held beat of quiet is what makes the impact memorable — see the breath pattern in [editing-and-assembly.md](editing-and-assembly.md).

## Voice-over

VO is a crutch when it states what the image already shows, explains a feeling the performance should carry, or patches a scene that does not work. VO is structure when it comes from a different time or person than the picture — a later self, another character, a letter, an institutional voice — or when the picture is fragmentary by design.

The reliable device is **VO that contradicts the image**. The words say one thing, the picture quietly shows another, and the gap is the meaning. Construct it by writing a flatly factual VO line, then designing the shot so it contradicts exactly one word in that line. VO: "We were fine that year." Picture: an unmade bed, two coats by the door, one of them dusty.

Writing VO that leaves room for the picture. The narrator of a clip follows these too:

- Density: **the speech fills about half of the clip at most**, measured in seconds, not words, because Thai has no spaces to count by. Add up `spoken_seconds` (`scripts/thaitext.py`) for the lines: 25 s of clip, about 12 s of talk. VO that never stops turns the film into an illustrated podcast. No single line over about 3 s. In English that is about 1.3 words per second of picture and 8 words a line. A starting value: the scripts written with it so far ran from 38 % to 51 %, and none has been tested on viewers.
- Enter 0.8–1.5 s after the cut, never on the first frame. The audience needs to see the shot before they are told about it. The hook line is the exception: it is heard by about 1 s ([hooks.md](hooks.md)).
- Exit at least 1.0 s before the shot ends. Never land the last word on the last frame. In a vertical clip with 1.5–3 s shots there is seldom room for both gaps: cut the sentence down, give it the clip's one longer shot, or let it run over a cut on purpose (the pace check will note it).
- One idea per sentence. If it needs two unrelated pictures, split it.

### Lines spoken on camera

The shot has to hold more than the words: **shot length = 0.6 s before the line + speech + 0.8 s after it**. Dialogue runs at about 2.5 words per second, so keep an on-camera line to 6 words or fewer: that is already a 3.8 s shot. In a vertical clip, go shorter or finish the line over the listener's face.

These rates are for planning, and Thai has no spaces to count by. `scripts/voices.py` measures every line and writes the real times to `timeline.json`; those win.

## Music brief

Brief the **function**, not the genre. "Sad piano" says nothing; "hold the audience inside her indecision and refuse to resolve" tells a composer, or you while searching, what to look for. In the page a cue is a `mood` on the shots it covers (`calm`, `light`, `fun`, `tense`, `action`, `sad`), or one track passed with `--music`; the brief decides which mood, where it changes and where there is none.

Function vocabulary: PRESSURE, WITHHOLD, RELEASE, IRONY (contradicts the picture), GLUE (spans a visual discontinuity), CLOCK (drives the cut rhythm), PERMISSION (tells the audience the scene is over and they may now feel).

The keys below are the ones [sound-plan-template.md](../assets/sound-plan-template.md) uses, so a filled brief drops straight into the plan. This is cue M1 of the worked example at the end of this file:

```yaml
cue_id: M1
scene: DW_SC01
function: WITHHOLD — hold her indecision, never resolve, no cadence
in_point: "0:10.2"
out_point: "0:23.5"
tempo: 72 BPM, 4/4, bar = 3.33 s
bar_lines: ["0:10.2", "0:13.5", "0:16.9", "0:20.2", "0:23.5"]
instrumentation: solo cello, one sustained synth pad beneath, no percussion, no piano
shape: enter at -30, rise 6 dB across 8 s, stop dead on the frame
level_rel_dialogue: -30 rising to -24, deliberately under the music band
must_not: no hummable melody, no cadence, no swell at the exit, no hit on the bag set-down
```

The `must_not` line does more work than the rest of the brief. Fill it every time, including when the answer is "no score in this scene".

### BPM to cut length (4/4)

Use this to let tempo drive shot durations rather than fighting it. Cutting on a bar line is invisible; cutting a fraction off a beat is audible as a stumble.

| BPM | Beat | 1 bar (4 beats) | 2 bars | 4 bars | Natural cut unit |
|---|---|---|---|---|---|
| 60 | 1.00 s | 4.00 s | 8.00 s | 16.0 s | 1–2 bars — slow drama |
| 72 | 0.83 s | 3.33 s | 6.67 s | 13.3 s | 2 bars — drama |
| 80 | 0.75 s | 3.00 s | 6.00 s | 12.0 s | 2 bars — drama |
| 90 | 0.67 s | 2.67 s | 5.33 s | 10.7 s | 1–2 bars |
| 100 | 0.60 s | 2.40 s | 4.80 s | 9.60 s | 1 bar — commercial |
| 120 | 0.50 s | 2.00 s | 4.00 s | 8.00 s | 1 bar — montage |
| 128 | 0.47 s | 1.88 s | 3.75 s | 7.50 s | 1 bar — social vertical |
| 140 | 0.43 s | 1.71 s | 3.43 s | 6.86 s | 1 bar — trailer mid-section |
| 160 | 0.38 s | 1.50 s | 3.00 s | 6.00 s | 1 bar — action |
| 174 | 0.34 s | 1.38 s | 2.76 s | 5.52 s | 1–2 bars |

Read it in both directions. If you want 3-second shots, you want 80 BPM at one bar per shot, or 160 BPM at two. If the track is fixed at 128 BPM, your shot lengths are multiples of the 0.47 s beat — 0.94 / 1.41 / 1.88 / 2.81 / 3.75 / 7.50 s — and where you land inside that grid is itself a choice: a bar line is invisible, beats 2, 3 and 4 are audible but musical, and anything off the grid reads as an error.

### Choosing a track

Choose by tempo, arrangement density and dynamic shape — never because you like the song. The moment four shots are cut to a hook, the hook owns the edit and every replacement fails against it. In the plan, write the **BPM and the shape**, not the track title.

### When music should be absent

- Any beat where the question is "what will they do." Score answers it before the character does.
- Under a comic pause. The score fills the hole the laugh was going to occupy.
- The opening 15–20 seconds of a longer piece, if the world's own sound needs to establish it. Music has exactly one entrance; spending it on frame one wastes it.
- Under dialogue that is already carrying subtext. Score there becomes an instruction to the audience.
- When the picture already has a pulse — rain, machinery, a treadmill, footsteps, breathing. Two clocks fight.

## Worked example: 25-second, three-shot scene

Scene: a person stands at a closed apartment door holding something they intend to give away, hesitates, and leaves without knocking. Register: drama. Carrying layers: room tone plus foley, with one cue late.

A filled plan in the shape of [sound-plan-template.md](../assets/sound-plan-template.md). It goes well past what `--sfx` makes, so it is a brief for the audio skill or for a person mixing.

```markdown
## Sound Plan — "Doorway" (DW_SC01, 0:00–0:25.0, 3 shots)

Picture, for reference only:
  S01  0:00.0–0:09.8  WS landing; she climbs into frame and stops at the door
  S02  0:09.8–0:18.6  MCU her hands on the parcel, then her face at the door
  S03  0:18.6–0:25.0  WS from behind; she turns, sets the parcel down, descends

Bed — one region per layer, the whole scene, never re-triggered at a cut:
  Room tone  interior stairwell, cold concrete, faint lift-motor hum .... -30
  Ambience   rain on the skylight two floors up, steady, no gusts ....... -26

| Shot | In-Out | Dur | Room tone | Ambience | Foley | Spot FX | Music |
|---|---|---|---|---|---|---|---|
| SH01 | 0:00.0-0:09.8 | 9.8 s | bed | bed | Shoe on concrete x6 at @0.0 / 0.7 / 1.5 / 2.4 / 3.4 / 4.5, gaps lengthening as she slows; coat rustle @5.0; breath out @5.8; one scuff @7.6 as her weight shifts. Deliberate: nothing between @5.8 and @7.0 but the bed | none | none - no score yet |
| SH02 | 0:09.8-0:18.6 | 8.8 s | bed continues | bed, 2 dB down - she is closer to the wall | Parcel paper crush @0.4 and @2.1; fabric shift @3.8 | Television behind the door: muffled, no intelligible word, LPF ~800 Hz, -30, in at 0:09.4 (0.4 s before the picture cut), holds to the end of the shot | M1 in at 0:10.2 |
| SH03 | 0:18.6-0:25.0 | 6.4 s | bed continues | bed returns to level, +2 dB as she moves back into the stairwell | Parcel set down @1.0, soft, no thud; 5 descending steps from @2.2, accelerating and thinning, last one at @4.7 | Television falls 12 dB from @2.2 to @4.9 as she descends out of earshot; gone by 0:23.5 | M1 out at 0:23.5, cut dead on the frame |

### Music
M1 exactly as briefed in the music-brief block above. No second cue.

### Dialogue / VO
None. The television is the only voice and it is deliberately unintelligible - the
audience must not learn whether anyone is home.

### Silence map
0:05.8-0:07.0  quiet, 1.2 s - bed only. Sits in the 1.0-2.0 s band, which is legal
               only because the picture is doing something: she has stopped moving
               and has not yet decided.
0:23.5-0:25.0  quiet, 1.5 s - score cut dead, television out of earshot, bed only.
No true digital silence anywhere. The bed never falls below -45 relative to dialogue,
15 dB under its working level.

### Notes for the mix
- The television enters 0.4 s before the picture cut to S02, so the cut is
  motivated by sound.
- S02 to S03 is the same location, so the bed does not change; the +2 dB is a level
  move, not a new region.
- The descending steps thin out and stop at @4.7 (0:23.3), before the quiet begins.
  She is still on the stairs when the sound leaves her, so the scene ends on the
  room rather than on her.
```

Cross-checks before this plan is finished: every shot has a room-tone entry; the bed is one region per layer; each silence is placed and inside the duration limits; the cue has a `must_not` line; no on-camera line exceeds 6 words and no laid-in line exceeds 12.
