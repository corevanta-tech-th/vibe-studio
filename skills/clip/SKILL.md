---
name: clip
description: One command from an idea to a finished 3D clip — direct it, build it with vibe-video, add sound, render the MP4. Use when the user types /clip, or asks "make a clip of …", "ทำคลิป …" and wants the whole thing done end to end.
---

# /clip — idea to MP4

See [the short-form walkthrough](../vibe-video/references/short-form.md) for setup. Add `--verbose` to render.py to see the WebGL renderer. Include PSX model credits when those rigs appear.

Run the vibe-studio pipeline in order. Keep the person informed with a task list (place · direct · build · check · sound · pace · render · deliver · package) and keep narration short.

**Every clip gets its own place.** It is written from the story, never copied from a page in this repository and never picked from a list: the `assets/example-*.src.html` pages and the demo street are there to show single techniques and to test the kit. Do not open them for a layout, a prop list, a palette or a shot list. What stays the same from clip to clip is the standard, [the realism checklist](../vibe-video/references/realism-checklist.md).

0. **Look:** unless another is named, the clip is realistic: vibe-video "Default look for new clips" (style `real`, subdivided smooth models, new PBR and `kit.air` effects, dense map, no box shapes).
1. **Read the brief.** Duration (default 15–20 s), aspect (default 9:16), where and when it happens, style, characters, language of captions. A narrator tells the story by default (captions as plain strings); characters speak only when the brief gives them lines. Infer what is missing and state the assumptions in one line; ask at most one question, only if a wrong guess would waste the render.
2. **Direct** with the `director` skill: a compact pass — visual thesis in one line, the hook for the first 3 s (levers, first frame, line, overlay; director's `references/hooks.md`), beats, an optional director style if one was named, blocking, and a shot list of 4–8 shots — then its "Translate to vibe-video" step. Score five candidate hook lines with director's `scripts/hookscore.py` (**Score the hooks** in `references/hooks.md`) and show the **top three, numbered, with score, formula and levers**, then the shot list in a short table. Build with #1 without waiting for approval unless the user asked to approve first; if they reply with a number, swap that line into `SHOTS[0]` (and its overlay and first frame) before the final render. Never invent a number, date or name to raise a score. If the user gave an inspiration or reference animation, or says the look must feel a certain way, also run the `animation-director` skill's reference study and write its six-cue score (LIGHT, TEXTURE, DEPTH, MOTION, EFFECTS, SOUND) before building; use vibe-video as the route.
3. **Place card.** Write `out/<clip>.place.md` before any code, from the story and not from memory of another scene (format in vibe-video `references/scenes.md` "Place card"): where exactly, era and wealth of the place, time and weather, palette with hex colours, materials, **three landmark things only this place has**, what is near, in the middle and far away, what is worn and why, what moves, and which of the 15 techniques will show in which shot. Then read the place cards already in the working folder (`ls -t **/*.place.md`): the new one must differ from each of the last five in at least three of kind of place, time or weather, palette, layout, landmark things. If it doesn't, change the card now, while it costs nothing.
4. **Build** with the `vibe-video` skill. Copy `assets/clip-page.html` (an empty page: engine, captions, player), write `PLACE` from the card with `kit.parts` and the realism kit, then `SHOTS` and `frameAt` from the shot list (with the director's cast, `kit.actor` for an imported character, and a `mood` on the shots where the music should change). A large place, or one with more than two kinds of prop to model, goes to the `set-builder` agent with the place card. Then `build.py` and `check.py`. Fix every `errors` line and every `framing` warning (30°, 180°, eyeline, stairs) before rendering, or mark a deliberate break (`jump`, `cross`, `match: false`, `scene`).
5. **Look at the contact sheet** (`out/sheet.png`) twice. First the shots: subject framed, captions clear of faces, nothing black or blocked by a car or wall. Then the picture: go through [the realism checklist](../vibe-video/references/realism-checklist.md) and write seen, not here or missing for all 15 at the end of the place card, each with the time it was seen at. Fix what is missing and re-check; don't start the final render with anything missing among the ones that apply to every place.
6. **Sound**: `render.py … --sfx` by default (a `--draft` render is enough to hear it); voices with `scripts/voices.py` when characters speak; the `audio` skill for a mixed, loudness-checked soundtrack.
7. **Pace check** before the final render: `python ../shorts/scripts/pace.py out/clip.src.html --timeline out/voices/timeline.json` (shorts skill). Fix every FAIL (a fade-in at 0, a line that starts too late) and read every WARN; a minute here saves a wasted render.
8. **Render** the final MP4 with `render.py … --sfx` (it always renders through Remotion on the GPU, `--ss 2`; see vibe-video "Final master"). Look at one full-size still first. Confirm the log says the WebGL renderer is the GPU, not SwiftShader.
9. **Review**: have the `clip-reviewer` agent review the page and the MP4 (give it the paths, the place card, the shot list and the aspect). Fix every critical and major finding, re-render, and re-review once. Then deliver the MP4 with the file tool, plus the credits file when it lists third-party music. Offer the playable page as an artifact if the user wants to tweak it.
10. **Package** with the `shorts` skill: the top three titles linted against the clip (`package.py --clip`), the cover frame's time and its at-most-three words, the post caption and 3–5 hashtags (for Instagram, lint the full caption with `caption.py --job A`), in one block the user can copy. Nothing is uploaded or posted; end with "ปล่อยเลย หรือแก้ก่อน?".

Finish with the clip, one line on what it shows, and one concrete next step (for example another aspect ratio, a different style, or a voice-over).


## Vibe Studio motion graphics

When directing a Vibe Studio clip, choose one visual anchor per beat and specify camera, cut and word timing. Use the [motion graphics skill](../motion-graphics/SKILL.md) for implementation and review.


## Connected episodes

For recurring characters, clue reveals or crossovers, use [cinematic-universe](../cinematic-universe/SKILL.md) before storyboarding. Check the release order and hand off the generated beats to the director.
