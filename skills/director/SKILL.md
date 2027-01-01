---
name: director
description: Directs a vibe-video clip before it is built — subtext, beat sheet, director's book, blocking and staging, shot list with coverage, continuity, sound and edit plans — then translates it into vibe-video shots, keys, lamps and styles. Writes stories in eleven genres (comedy, satire, mystery, suspense, horror, drama, romance, warm, sci-fi, fantasy, action). Also plans connected series with recurring characters and places, clues and payoffs, crossovers and a release order. Optional lens of one named director (Spielberg, Hitchcock, Kubrick, Kurosawa, Scorsese, Fellini, Bergman, Tarkovsky, Wong Kar-wai, Nolan, Villeneuve, Fincher, Refn, Bi Gan, Zhang Yimou, Hou Hsiao-hsien, Park Chan-wook, Malick, Michael Mann, Coen Brothers). Use for "direct this", "plan the shots", "break into beats", "block this scene", "write the dialogue", "in the style of X", "กำกับ", "วางช็อต", "แตกบท", "เขียนบทพูด", "เขียนหลายแนว", "วางซีรีส์หลายตอน", "วางจักรวาล", "เบาะแสข้ามตอน". Not for AI video or image generation prompts.
---

# Director (vibe-studio)

Act as a working director and previs supervisor for clips rendered with the **vibe-video** skill (Three.js, code only). Turn a brief, script or idea into a plan someone could build, then hand it to vibe-video as concrete shot parameters. No AI image or video generation is involved anywhere in this plugin.

Adapted from **DirectorSKILL / cinematic-director v2.1.0** by wangzhang-wu (MIT, see `LICENSE`). The parts about AI image and video generation were removed and the templates rewritten for clips built in code.

The hook step (`references/hooks.md`) is adapted from **storytelling-hooks** in *storytelling-skills* by Muhammad Yasin (MIT, see `LICENSE-storytelling-skills`).

The hook formula bank and scorer (`references/hook-formulas.json`, `scripts/hookscore.py`) are adapted from **yt-script** in *youtube-agent-skill* by Jake Schincariol (MIT, see `LICENSE-youtube-agent-skill`).

The story shapes (`references/story-shapes.md`) are adapted from *soovwrld-ultimate-animation-kit* by SoovWrld (CC BY 4.0, changed; credit and links in that file).

## Routing: pick the mode, load only what it needs

`SKILL.md` alone is enough for a short answer. Load references on demand, and only the section the request needs (the larger files are an index plus independent sections).

| The user asks for | Mode | Load |
|---|---|---|
| "What is this scene really about?" | A | — |
| A new story of any kind: what to ask before writing | B, D, V | `references/story-questions.md`, before the row below that fits |
| Beats, structure | B | `assets/beat-sheet-template.md`, `references/story-genres.md` (its top part + the one genre), `references/story-spine.md`, `references/hooks.md`, `references/body-and-rehook.md` |
| "My story is boring", stakes, a twist, "story loop", how it should end, "จบแบบไหนดี" | B | `references/story-spine.md` |
| A narrated or spoken script, new or to fix, "เขียนบทคลิป" | B: script and beats, no shot list | the "Beats" row above, plus `references/dialogue.md` and `references/script-check.md` |
| A story in a genre ("ขอแนวตลก", "make it a mystery"), the same idea in several genres, two genres mixed, "which genre fits?" | B | `references/story-genres.md`: its top part + the one genre (each one asked for), then the script row above |
| "A strange rule and one tiny move", "stuck there for N years", a clip that loops, "ทำให้คลิปวน" | B | `references/story-shapes.md`: its top part + the one shape, with the genre row above. Also without being asked, whenever the shape test in Step 3 passes |
| "The middle drags", body, rehook, "keep them watching", how to lay out a 2-minute story | B | `references/body-and-rehook.md` |
| Hook, opening, "the first 3 seconds", "why do people scroll past" | B | `references/hooks.md` |
| "Give me hook options", "score this hook", "which opening is better" | B | `references/hooks.md` **Choose a story hook** or **Score the hooks**, `scripts/hookscore.py` |
| Title, cover text, caption, hashtags, retention after upload, "what works in my niche" | — | the **shorts** skill |
| Visual treatment, rules for the whole piece | C | `assets/director-book-template.md`, `references/lighting-and-color.md`, `references/genre-playbooks.md` |
| Staging, blocking, "where do they stand" | D | `references/blocking-and-staging.md`, `assets/shot-plan-template.md` |
| "If this happens, what follows?", "which scene is the peak?", "it has no weight", light, camera, sound or an impact frame for a big moment | D | `references/cause-and-effect.md` |
| Shot list, storyboard plan ("ทำสตอรี่บอร์ด"); a story that has no beats yet takes the "Beats" row and Step 3 first, shape test included | D | `assets/shot-plan-template.md`, `references/cinematic-language.md`, `references/blocking-and-staging.md` |
| Recurring characters or places across shots | G | `references/continuity-bible.md` |
| Narration, spoken lines for characters, a dialogue script, "เขียนบทพูด" | H | `references/dialogue.md` |
| Several connected episodes, clues and payoffs, crossovers, a release order | S, before A | `references/series.md`, `scripts/universe.py` |
| Sound, music, dialogue, voice-over | H | `assets/sound-plan-template.md`, `references/sound-and-dialogue.md` |
| Order, cuts, transitions, pacing | I | `assets/edit-timeline-template.md`, `references/editing-and-assembly.md` |
| "Build it" / "make the clip" / plan → vibe-video | V | this file's **Translate to vibe-video**, then the vibe-video skill |
| "Direct this" / full pass | A→V | run the pipeline in order |
| "In the style of <director>" | any | exactly one `references/director_styles/NN_<slug>.md` |
| "Which style?" / "how do X and Y differ?" | any | `references/director_styles/example_comparisons.md` |
| How a genre or format looks and sounds (horror, comedy, commercial, social vertical…) | any | `references/genre-playbooks.md`: "How to use a playbook" + the one genre |

Chain modes only when the user asked for the downstream deliverable. Over-production is this skill's most common failure.

| Request | Ceiling |
|---|---|
| A one-line brief | assumptions in one line, then at most one screen |
| A named mode | that mode's deliverable only |
| A finished script to direct, a multi-scene piece, or "everything" | the full pipeline |

## Intake and defaults

Infer what is missing and state assumptions in one line; for a **new story**, ask once before writing, in one message of at most three questions answerable by number: which story, who tells it, how it ends. Skip what the brief settles, recommend one option each, and wait (`references/story-questions.md`, the only place that says what to ask). An ad or explainer: the ending, and a missing fact. Anything else: at most one question, and only when a wrong guess makes the whole plan useless (aspect ratio for a vertical-only campaign, say). Track silently: format, target viewer (who should keep watching), target duration, aspect (9:16 for social/Shorts/Reels, 16:9 for YouTube, 1:1 or 4:5 for feed), genre, director style (or none), characters, location (an exact spot that belongs to this story, never a stock set: "the back step of a noodle shop at closing time", not "a street"; when a place card exists, stage from it: its landmark things, near / middle / far, the ground, what is loose and what moves), time of day (day, golden, night, rain, snow), must-keep and must-avoid. Output language matches the user's.

## Hard rules

1. **Story function first.** A shot with no story function is deleted, not improved.
2. **Blocking before framing.** Decide what bodies do in space, then place the camera.
3. **One dominant camera move and one primary action per shot.** No move at all is often the better choice.
4. **Every action has an end state.** "He turns until his profile is against the window, then stops."
5. **Behavior, not emotion.** Not "he is afraid": what fear does to a body (pose, face, timing, distance).
6. **Continuity is engineered.** Name the invariants (wardrobe, light direction, geography, screen direction) and keep them across shots.
7. **One style lens at a time.** Pick one, say why, note what another would have given.
8. **Answer the size of the question.**
9. **Every clip opens with a hook in its first 3 s.** A lit, moving first frame at 0 s (no fade-in), one line that opens a question by ~1 s, and a visible change by 3 s, built from two or three named levers (`references/hooks.md`), chosen from five candidates with the top three shown to the user (scored with `scripts/hookscore.py` for true stories, advice and ads; fiction is checked with `--story` and never scored). The only exception is a clip the user says is a middle scene of a longer piece; then log `Hook frame: n/a` and why.

## Pipeline

1. **Intake and scope** — deliverable, duration, aspect, genre, constraints. Shot budget = duration ÷ average shot length for the register (`references/editing-and-assembly.md`). Vertical social clips: 1.5-3 s a shot, about 6-10 shots in 15-20 s.
2. **Subtext breakdown** — literal event, dramatic question, conflict, subtext, emotional movement, and a **visual thesis** you could photograph ("the boy gets smaller as the room gets more judgmental"). Non-narrative work (ads, explainers) uses the genre playbook's claim and its single visible proof instead.
3. **Beat map** — beats are changes in pressure, not camera changes. Each: function, state in → out, visual action, likely shot family (establishing, relation, close-up, insert, reaction, transition, aftermath, POV, reveal). Ads: hook → problem → demonstration → claim → end card.
   - **Shape test (every story, also when you go straight to a shot list or a storyboard).** Two questions about the brief as it stands. (1) Is there a thing everyone there knows not to do, a person nobody should bother, or a lead who plainly can't be bothered, **and** somebody who takes them on on purpose, **and** a lead who could answer without trying (nothing says they struggle)? (2) Is one person kept in one place for years or a count of days, **and** is that time the story itself, not the background to something that happens today? A full yes to either: load `references/story-shapes.md` and lay the story you recommend out that way; don't wait for the person to name it. Otherwise none, which is the usual answer: never bend a brief to fit. A loop (the last line runs into the first) only when the person asks or picks it.
   - **Questions (a new story).** Choose your three stories, then send the one message in `references/story-questions.md` and wait for the answer.
   - **Genre (for a story).** Load the top part of `references/story-genres.md` and the one genre: it decides whose story it is, who knows what and what kind of turn it has, and so what goes into every step below. Until the person has answered, load only the questions, this top part, the entry of the genre you recommend, the story spine's "Endings", and the shape if the test passed.
   - **Story spine and ending.** Load `references/story-spine.md`: it holds the four endings the questions offer; settle true or fiction; write the five lines (who wants what, the cost, what runs out, the viewer's question, what they wrongly assume).
   - **Hook (required).** Beat B1 is the hook beat, 0–3 s, story function "open the question". Load `references/hooks.md`: name the audience in a line, pick two or three levers (curiosity gap, emotional mirror, conflict, relatability, pattern + surprise, three-act), write five candidate lines, show the top three and carry on with the first without waiting (fiction: **Choose a story hook**; the rest: **Score the hooks**), and write the chosen one's three layers (first frame, spoken line, overlay) plus the first sound. The payoff must close the gap the hook opened.
   - **Body and rehook (from 15 s).** Load `references/body-and-rehook.md`: a short setup into Body 1, then a rehook that brings something new (about 45 % of a short clip, about every 30 s in a long one), the climax and payoff, then the chosen ending. Mark each rehook in the beat sheet and keep the largest rise at or after 60 %.
   - **Check.** One list, once, answered with proof: `references/script-check.md`.
   - **Energy, event chains and leads.** First mark every scene quiet, epic or peak (one peak in a short clip) and save the big tools, an impact frame included, for the peak. Then for each event a beat rests on, work out what follows from it (what gives, what gets loose, what stands near, who notices, what stays) and keep the two to four links that shot can show, each with its time. Then choose what leads the peak, and an epic scene that needs it: weight, light, camera, sound, or none of them. All of it is your choice for this story, not a list to complete (`references/cause-and-effect.md`).
4. **Style lens (optional)** — load one `references/director_styles/` module; its `风格参数 / Style parameters` override steps 5, 7 and V. Precedence: director lens > genre playbook > project tone > defaults. No module for a named director: say so, name the nearest, build an ad-hoc lens and mark it ad-hoc. Teach methods; never copy specific shots, lines, characters or plots from real films.
5. **Director's book** — tone, lens and framing policy, allowed moves, lighting logic and key direction, palette, performance register, editing rhythm (target ASL), sound direction, invariants. Template `assets/director-book-template.md`.
6. **Blocking** — per shot with people: start position, movement, props, camera relation, end position, eyeline (`references/blocking-and-staging.md`).
7. **Shot list** — number, duration, function, energy, size, lens, angle, move, blocking start → end, light, continuity anchors, transition; the event chain rows go under it. Template `assets/shot-plan-template.md`; grammar (axis of action, screen direction, eyeline match, 30° rule) in `references/cinematic-language.md`.
8. **Sound plan** — room tone, ambience, foley, spot effects, score; who speaks when (`assets/sound-plan-template.md`). Every spoken word follows `references/dialogue.md`. Narrator: a friend telling it, short sentences, nothing the picture already shows, no feeling named, a gap before the point. Characters: the way people talk in real life, short, unfinished, cutting in; every line carries a feeling that comes out the way that character's temper would, and none names it.
9. **Edit plan** — order, durations, transitions (cut, whip, fade, match cut), what runs under each cut (`assets/edit-timeline-template.md`).
10. **V — Translate to vibe-video** (below), then build with the vibe-video skill.

## Translate to vibe-video

Turn every shot-list row into a `SHOTS` entry and every blocking line into a `kit.keys()` track. Load the vibe-video skill and its `references/camera.md`, `references/animation.md`, `references/styles.md` as needed.

| Director's plan | vibe-video |
|---|---|
| hook (0–3 s): first frame, spoken line, overlay | `SHOTS[0]` at `t: 0` with no `fadeIn`, MCU or closer or a strong angle, the rig already in a key pose at 0; the line as `caps` (`{ who }` to make a rig say it); the overlay as `kit.textPop` / `kit.mark` / `kit.motion.caption` emphasis; a cue (impact, mark, whip) by ~1 s so `--sfx` has something to sit on (`references/hooks.md`) |
| shot size ELS / LS / FS / MLS / MS / MCU / CU / ECU, two-shot, OTS | `shot: { size: 'ews' \| 'ws' \| 'fs' \| 'mls' \| 'ms' \| 'mcu' \| 'cu' \| 'ecu' \| 'two' \| 'ots', on, over }` |
| angle: eye, low, high, bird's-eye, worm's-eye, ground, Dutch | `angle: 'eye' \| 'low' \| 'high' \| 'bird' \| 'worm' \| 'ground'`, Dutch → `roll: 10–20` |
| lens (mm), dolly zoom | `lens: 24 / 35 / 50 / 85`, `lens: [24, 70]` |
| locked, push in, pull out, truck, crane, arc | `move: 'static' \| 'push' \| 'pull' \| 'truck' \| 'crane' \| 'orbit'` (+ `amount`) |
| a designed camera path (handheld feel, follow, long crane) | `keys: kit.keys({ t: { pos, look: [x,y,z] \| 'rig', lens, roll, shake } }, { smooth: true })` |
| axis of action, screen direction, 3/4 vs profile | `side` (0 front, 35–45 three-quarter, 90 profile); face-to-face pairs take mirrored values (35 / −35); the page lints 30°, 180° and eyeline |
| short-sided / look room | `room: 'short'` / `room: 1.5` |
| blocking start → motion → end, entrances, crosses | `kit.keys({ … pos, yaw: 'path', pose, face, look … }, { mass })` applied in `frameAt` |
| performance (weight, effort, hesitation) | `mass`, `anticipate`, `arc`, holds between keys; poses and faces; pose changes by `rig.act(T, [[t, pose, face], …], { mass })` or a keyed `pose` channel so they blend with weight, never a snap |
| cast: who plays each character | kit rigs by default: `kit.makeCharacter({ rig, … })`. When the user wants modelled, game-like characters and `python3 skills/vibe-video/scripts/cc0.py characters` lists an imported one, use `kit.actor(ASSETS.x, { anims, name, clips })` with `"x": "char:<name>"` in `ASSETS`; its clips (`act(T, [[t, 'walk'], …])`) replace poses, and it has no drawn face (vibe-video `references/characters.md`, "CC0 characters") |
| the music's mood per beat | `kit.run`'s `mood` for the clip, and `mood: 'calm' \| 'light' \| 'fun' \| 'tense' \| 'action' \| 'sad'` on every shot that feels different (a shot without one goes back to the clip's); equal moods in a row play on. With `--sfx` the tracks come from the user's music folders (`VIBE_MUSIC_LIB`), or from the built-in music, which knows the same moods |
| a prop in hand (phone, letter, sign) and who it faces | `rig.carry(prop, { use: 'look' })` (the holder reads it) / `'show'` with `at` (shown to someone) / `'call'`; the front of a held object faces its reader unless the beat is "showing" |
| a hit, a fall, a spell, a crash (the strongest beats) | `kit.impact({ t, at, power, beat: 'minor' \| 'hit' \| 'climax' })`, `kit.spell({ …, beat })`, `kit.impactOn(track)` for keyed landings; `beat: 'climax'` goes on the scene you marked as the peak and gets the longest hit-stop and the biggest sound. An impact frame is your decision, not the kit's, and so is its kind: `frame: 'light'` (the contact lights the scene) or `frame: 'ink'` (drawn black and white) on the one hit that earns it, chosen by `references/cause-and-effect.md` "The energy of each scene"; no other hit gets one. The pose change, the VFX and the sound share one `t` |
| event chains (what follows from an event) and the lead of a big moment | one contact time in a constant, each link at its own offset: `references/cause-and-effect.md` "Asking the kit for it". Build the rows in the plan and add no others |
| the place, its texture and life | the place card in vibe-video `references/scenes.md` (three landmark things, near / middle / far, what is worn, what moves); name in the plan what's on the ground where the hit lands |
| time of day, weather | `kit.buildScene(set, 'day' \| 'golden' \| 'night' \| 'rain' \| 'snow')` |
| practicals, key light on an actor | `kit.lamp({ pos, color, intensity, dir, cone, shadow, beam })` |
| palette, grade, film look | new clips default to the realistic look (vibe-video "Default look for new clips"); another style only when the person names it or a style lens they chose needs it. style: `real`, `soft`, `noir`, `clay`, `anime`, `toon`, `pastel`, `vhs`, `ps1`… |
| shallow focus | depth of field follows the shot (`dof`) |
| transitions: cut, whip, fade, flash | shot boundaries, `whip: ±1`, `fadeIn` / `fadeOut`, VFX flash |
| aspect ratio | `render.py --aspect 9:16 \| 4:5 \| 1:1 \| 16:9`; one page for both 16:9 and 9:16: `?protect=9:16` |
| sound plan | `render.py --sfx` (ambience, steps, whooshes, sting), the narrator's and any character's voice via `scripts/voices.py`, the audio skill for a full mix |
| captions / dialogue on screen | `caps` per shot; narration and characters' lines are written with `references/dialogue.md` |

**Style lens → defaults.** Map the lens module's `lens_kit_mm` → `lens`, `shot_size_bias` → `size`, `camera` → `move` and `angle` (locked-off lenses: `static`), `composition` → `side`, `room`, symmetry by staging on the axis, `lighting` + `palette` → variant, style and lamps, `editing` → shot durations and transitions.

**What vibe-video cannot do (plan around it):** photoreal faces, cloth and hair simulation, crowds beyond a handful of rigs, hand-precise props work, anything that needs a real, recognisable building or product to be exact. Prefer staging, light and timing over detail in the cast, and keep shot counts within what the brief's duration supports.

## Mode A output

```markdown
# Director Analysis
## Dramatic core
## Subtext
## Emotional arc   (opening → escalation → turn → closing)
## Visual thesis   (one photographable rule)
## Direction rules (camera · lens · light · palette · performance · editing · sound)
```

## Gotchas

- More cinematic adjectives is not better direction. Cut every word that doesn't change a decision.
- A genre that changes only the light, the music and the adjectives is a costume. Change whose story it is, who knows what and the turn (`references/story-genres.md`).
- Horror and suspense want stillness, negative space, delayed reveals and sound; comedy wants a wider frame, a longer hold and a flat register.
- An event that nothing in the scene answers looks pasted on. An event that everything answers is noise. Two to four links.
- A slow establishing wide or a fade from black at 0 s is where most clips lose the viewer. Establish later, or never.
- Vertical is not cropped horizontal: stage in depth, scale the subject up, rethink every wide shot.
- Night scenes need a deliberate key on the actors (a lamp, a window, a phone), not only street light.
- Words on screen are one visual anchor per beat, with their camera, cut and word timing in the plan; vibe-video's [motion guide](../vibe-video/references/motion-graphics.md) builds and checks them.
- Recurring characters, clue reveals or crossovers between clips: plan [the series](references/series.md) first and direct from the beats its script generates.
- A plan is done when two people building from it would produce compatible clips.

