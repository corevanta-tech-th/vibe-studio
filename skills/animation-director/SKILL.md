---
name: animation-director
description: Adds the six-cue direction layer (LIGHT, TEXTURE, DEPTH, MOTION, EFFECTS, SOUND) to any animation so it comes out deep and cinematic instead of flat. Asks for an inspiration and studies it, writes a one-page score, shows stills before animating, applies the twelve principles of animation, then hands the build to vibe-video (3D clips), Blender, or a 2D canvas page, and the sound to the audio skill. Use when the user wants to make, improve or fix an animation, logo animation, Blender scene or 2D explainer, or says an animation looks flat, cheap, stiff or "like AI"; also when they mention the score, the six cues or a reference animation to match. A story clip starts with /clip, which calls this only when there is a reference to study or a look to hit. For moving type, Thai kinetic captions or a match cut in a vibe-video page, use motion-graphics.
---

# Animation Director

Undirected code animation looks flat for six reasons, and each is a decision nobody took:

| Flat because | Cue | The decision |
|---|---|---|
| light comes from everywhere | **LIGHT** | where it comes from, its colour, what stays in shadow |
| every surface is one clean fill | **TEXTURE** | what each surface is made of |
| everything sits on one plane | **DEPTH** | what is near, what is far, what the air does between |
| things slide at constant speed | **MOTION** | how camera and subject move, and with what weight |
| the air is empty | **EFFECTS** | what lives in the air and on the lens |
| silent, or sound ignores the picture | **SOUND** | what is heard, and on which frame |

You are the director: take those six decisions on purpose, write them as a **score**, get it approved, then build and check. The tool only plays the score. Speak plainly and show pictures, not code.

## How this fits vibe-studio

This skill is the direction layer; it does not duplicate the builders.

| Job | Who does it |
|---|---|
| story, beats, blocking, shot list | `director` skill |
| 3D clip with characters, sets, lamps, rain (default 3D route) | `vibe-video` skill; its kit already implements most cues (`references/styles.md`, `animation.md`, `vfx.md`) |
| missing set or prop | `set-builder` agent |
| music, SFX, voices, mix, loudness | `audio` skill, or `render.py --sfx` |
| checking the page and MP4 | `vibe-video/scripts/check.py`, `audio/scripts/check_audio.py`, `clip-reviewer` agent |
| **inspiration, score, stills approval, principles, Blender, 2D canvas, matching music hits** | **this skill** |

## When /clip calls this

`/clip` runs from the idea to the MP4 without stopping, so don't stop it here. Do steps 2 and 4 only: study the reference and write the score into the director's plan. Don't ask for an inspiration that wasn't offered, don't wait for approval of the score or the stills (say in one line what you chose), and leave the building, the checks and the delivery to `/clip`. Its checks replace the still check and the delivery check below. Wait for approval only when the person asked to see it first.

## Workflow

On its own, this skill asks and shows before it builds:

Work in a project folder the user can open, never inside a skill folder: `score.md`, `reference/` (`inspiration/`, `brand/`, `fonts/`, `study/`), `src/`, `stills/`, `renders/`, `sound/` (`music/`).

1. **Open the folders and brief.** Create the project folder and, in your first message, give its path and suggest filling `reference/inspiration`, `reference/brand`, `reference/fonts` and `sound/music`. It is a suggestion, never a gate; make it once. Ask once (skip what is already told): what is it; where is it watched (9:16, 1:1, 16:9) and how long; 2D or 3D; an inspiration; sound; brand. Always ask for the inspiration, even in a hurry. Files in the folders answer the questions: brand colours replace the reference's palette, supplied fonts are always loaded (never a look-alike), a music file is the track.
2. **Study the inspiration.** Read `references/inspiration.md`; run `scripts/study_reference.py`. Take craft (light, pace, camera, texture), never characters or exact shots. With no reference, offer the three looks listed there and name a pick.
3. **Choose the route.**
   - 3D story clip → `vibe-video` (the default).
   - 3D wanted and Blender installed → propose Blender in one sentence (real light, depth of field, an editable file); read `references/blender.md`. If it is missing, say so and use vibe-video unless the user installs it. Never download or install it unasked.
   - 2D or no preference → `assets/template_2d.html` (canvas page); depth from layers, parallax, atmosphere and blur.
4. **Write the score.** Copy `assets/score_template.md` to `<project>/score.md`; `references/score.md` explains every cue and how to build it per route. One page, shown in plain words, approved before building.
5. **Stills first.** Render one key frame per shot, look at each at full size and at phone size, and score it with the still check below. Show them and get approval before animating.
6. **Animate.** Read `references/principles.md`; start from its starting numbers and change them on purpose. Nothing moves at constant speed; every important action has preparation, action and settle; the camera is a character and never reverses inside a shot; one main thing per shot; no dead air. Draft low-res, look at frames, then final.
7. **Sound.** Write the hit frames (where the main actions land) in the score. The `audio` skill or `render.py --sfx` builds the track. With the user's own music, run `scripts/music_hits.py music.mp3 --fps 30 --actions hits.json` and move actions onto the track's real hits. Never download music or sounds without asking, and state the licence.
8. **Review and deliver.** Run the project checks (`check.py` for vibe-video pages, `check_audio.py` for the mix, the `clip-reviewer` agent), then the delivery check below on the finished frames. Deliver the video, the folder, what you made, the choices you took for the user, and what you could not check (you cannot hear the mix or watch it in real time).

## Still check (step 5, per key frame; 0 missing, 1 weak, 2 directed)

LIGHT: a nameable source, a lit side and a shadow side. TEXTURE: no large perfectly flat fill. DEPTH: foreground, middle and background separated by scale, blur or haze. EFFECTS: something alive in the air. Composition: the subject reads in one second on a phone. Fix anything scoring 0, then 1s that hurt readability. If depth or effects make the subject harder to read, reduce them.

## Delivery check (step 8, on the finished video; 1 point each)

Score the finished piece out of 10 and fix everything that fails while the total is under 8. Say the score and the misses when you deliver.

1. **MOTION, ease:** nothing that should have weight moves at constant speed; only drifts and spins are linear.
2. **MOTION, weight:** at least one action is prepared (anticipation) and at least one overshoots or trails and settles (follow-through).
3. **MOTION, camera:** the view changes on purpose at least twice (a cut or a move with a reason), never reversing inside a shot. A single shot under 8 s with one motivated move passes.
4. **DEPTH:** foreground, subject plane and background read as separate layers in every shot.
5. **LIGHT and staging:** each beat has one place to look, and it is the brightest, sharpest or most contrasted thing in frame.
6. **SOUND:** every hit lands with a sound on its frame (`check_audio.py` sync within its 20 ms warning), or the score says why it is silent.
7. **Rhythm:** at least one held moment and one contrast (fast against calm, loud against quiet, close against wide).
8. **Text:** readable at phone size, on screen long enough to read twice, and inside the safe zones (`references/score.md` Composition; `?guides=1` on vibe-video pages).
9. **Opening:** frame 0 already shows the subject, lit and readable; no fade from black.
10. **Ending:** the last action settles and the frame rests for about a second; for a Shorts loop, follow the `shorts` skill's bookend instead.

## Upgrading an existing animation

Render three stills (or run the project's check on the video), score the six cues 0/1/2 with one sentence of evidence each, and show the table. Still ask for an inspiration. Fix in the order LIGHT, TEXTURE, DEPTH, MOTION, EFFECTS, SOUND (texture and depth are invisible without light). Keep content, timing and brand colours; back up the original; show a before and after of the same frame.

## Rules on every route

Clear before beautiful. Calm: one light idea, one camera move, one main action per shot. One hit is the climax: in vibe-video mark it `beat: 'climax'`, and the kit spaces the hit-stops and flashes of the rest (`references/vfx.md`). An impact frame is the director's choice, `frame: 'light'` or `frame: 'ink'` on a peak that earns it and none anywhere else ([the energy of each scene](../director/references/cause-and-effect.md)); never stack a flash on every hit. Poses change with weight (`rig.act`, keyed `pose`), never by snapping. Held things face their reader (`rig.carry`). Motivated: every light has a source, every camera move a reason. Nothing perfectly clean. Text stays long enough to read twice. Deterministic: a frame depends only on its number. Look at every frame before saying it is done. The user's taste wins: if the reference is flat on purpose (poster style, pixel art), direct inside that style.

## Files

| File | Use |
|---|---|
| `references/inspiration.md` | asking for and studying a reference; looks to offer |
| `references/score.md` | the six cues in depth, colour, composition, shot list |
| `references/principles.md` | the twelve principles as numbers and code; starting numbers for eases, stagger, punch-in, parallax and idle life |
| `references/blender.md`, `assets/blender_directed_scene.py` | the Blender route and a scene to copy |
| `assets/template_2d.html` | a directed 2D canvas scene |
| `assets/score_template.md` | the score to fill |
| `scripts/study_reference.py` | shots, pace, palette and contact sheet of a reference video |
| `scripts/music_hits.py` | a music track's real hits against the actions' frames |

Scripts need Python 3 with numpy and Pillow, and ffmpeg. If one is missing, say in one line what is missing and what you can still do.

