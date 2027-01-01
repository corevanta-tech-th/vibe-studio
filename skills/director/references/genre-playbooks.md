# Genre Playbooks

Load this file when the clip has a genre or format but no named director lens, or to check a genre's default before you leave it. These are the looks and sounds of a genre; how its story is written (who knows what, the turn, how people talk) is in [story-genres.md](story-genres.md), loaded earlier, with the beats. Read "How to use a playbook" and the one genre you need.

## How to use a playbook

A playbook is a set of ready decisions for one genre. It goes into the director's book (step 5) and carries through blocking (6), the shot list (7), sound (8), the edit (9) and the translation to vibe-video (10). You argue each decision once per clip instead of once per shot.

Precedence, highest wins:

1. What the user said ("shoot it flat, no push-ins").
2. The director lens chosen at step 4 (`director_styles/`), on every field it defines. If the lens sets `key_ratio: "2:1"` and horror says 8:1–16:1, shoot 2:1. The genre still supplies the engine and the contract, which no lens carries.
3. This file's genre defaults.
4. The defaults in `SKILL.md`.

**Vertical shorts: shot length.** When the clip is a vertical short, use 1.5–3 s a shot, about 6–10 shots in 15–20 s; a quiet opening of a scene or a held peak may run to 4 s. This wins over the genre's own ASL (average shot length): the ASLs below are for longer pieces. A lens or a genre may still ask for a longer hold on purpose; log it. The rule is owned by [editing-and-assembly.md](editing-and-assembly.md).

Who owns what:

- **The format owns the container:** aspect ratio, safe margins, total length, and the beat structure (commercial: hook, demonstration, claim, end card; vertical short: hook, change, change, payoff; trailer: premise, escalation, barrage, button). Where the format and the genre both propose a structure, the format's blocks win and the genre fills them.
- **The director lens owns the craft:** the seven dials below. When its composition rules assume a wider frame than the delivery aspect (its `aspect_bias`), restate the rule for that aspect and log it: `lens rule at <aspect_bias> → restated as <rule> at <delivery aspect>`.
- **The genre owns the drama:** engine and contract, always. It sets the seven dials only when no lens is loaded or the lens is silent.
- **A genre is a starting position, not a cage.** Leave a default freely, but log `genre default X → chosen Y because Z`. More than three of the seven dials changed means you have chosen another genre or a hybrid: say which, and start from that playbook.

Worked, format × genre. A vertical horror short keeps horror's 8:1–16:1 key, its empty space and its silence. It takes vertical's 9:16 frame, safe margins, face in the upper-middle third and 1.5–3 s shots. The build uses the long end of that range and may hold to 4 s once, on the shot where nothing happens; the strike uses the short end.

Worked, format × lens. A lens whose signature is a figure at 8–15% of frame height, 12–22 m away ([19_michael_mann.md](director_styles/19_michael_mann.md), made for wide frames), shows the same figure at about half that height at 9:16, lost between sky and floor. Restate it: make the person small by **depth down a subject that is itself vertical** (stair core, ramp, alley) and by a reflection that lays the city over the face, not by backing away. Everywhere else go one size tighter, per the vertical rules in [cinematic-language.md](cinematic-language.md). The point was a small person against a bright field, and depth still gives that.

Every genre has the same ten fields, in this order:

- Two are drama, kept when you re-register a scene: **Engine** (what keeps producing scenes) and **Contract** (what the viewer is owed).
- Seven are the craft dials: **Camera** (framing and lens bias in mm), **Move**, **Light** (quality, motivation, key ratio), **Palette**, **ASL** (the pacing dial, with its pacing signature), **Sound**, **Blocking**.
- One is a warning: **Amateur mistake**.

Two genres carry extra lines: Period has `Avoid` (what must not be in the frame), and Social vertical has `Contract under a lens` and `Platform habits`.

Focal lengths are full-frame equivalents. Before you commit, check the genre against "What vibe-video cannot do" in `SKILL.md`: fashion leans on cloth, war on crowds, drama and romance on fine facial acting. Carry those with silhouette, distance, timing, light and sound.

Shot sizes, angles, moves and coverage: [cinematic-language.md](cinematic-language.md). Staging: [blocking-and-staging.md](blocking-and-staging.md). Light setups: [lighting-and-color.md](lighting-and-color.md). Sound: [sound-and-dialogue.md](sound-and-dialogue.md).

## The playbooks

### Horror

- Engine: withheld information plus a violated safe space. Tension comes from the gap between what the frame knows and what the character knows.
- Contract: you will be made to wait, and the wait will be paid at least once early. Pay it, or they stop waiting.
- Camera: locked wide with a load-bearing area of dead space kept deliberately empty: nothing in it moves or catches light until the reveal. Lens bias 24–35mm — you need depth that can hide things behind the actor. 85mm+ compresses that depth away.
- Move: none, then one slow push that tightens the frame 15–25% over 6–10 s — which makes it one of the long shots in the build, not an average one — or an unmotivated pan that reveals.
- Light: single-source low-key, key ratio 8:1 to 16:1, motivated by a visible practical (lamp, TV, phone, moon through blinds). Subject 2 stops above background; steep falloff is the whole effect.
- Palette: desaturated blue-green base, one warm practical, blood or rust as the only saturated accent.
- ASL: 3–8 s in the build, 0.5–1.5 s in the burst. Pacing signature: long, long, longer, then divide shot length by about five on the strike (6 s becomes 1.2 s).
- Sound: sound leads picture. Low bed at 30–60 Hz, room tone that stops just before the reveal. Silence is the loudest cue you have. For phone and laptop speakers, double the bed an octave up (60–120 Hz) or nobody hears it.
- Blocking: keep the actor off-center, near an exit that is blocked, with their back to open space.
- Amateur mistake: showing the threat in the first minute, and scoring the scare instead of scoring the dread.

### Psychological thriller

- Engine: an unreliable interior. Scenes come from the mismatch between a character's account and the evidence visible in frame.
- Contract: you will be given enough to suspect and never enough to be sure, until one late confirmation.
- Camera: eye level, slightly tight, subject just off geometric center; repeat framings exactly so any change registers. Lens bias 40–75mm, one fixed focal per recurring location so a change of distance reads as a change of state.
- Move: drift, not moves: 5–10% of frame over the whole shot, about half a metre of dolly. The audience should not be able to name what moved.
- Light: soft key at 3:1 with one hard practical inside the frame; keep faces half-lit at decision points.
- Palette: near-monochrome and narrow, with one recurring object color that carries meaning.
- ASL: 5–12 s. Pacing signature: even and slightly too long. The discomfort is that nothing cuts away.
- Sound: dialogue dry and close; ambience thinner than the location deserves, so the audience feels the missing sound without locating it.
- Blocking: reflections, glass, doorways; two characters in one frame at unequal depths (one at 1.2 m, one at 4 m).
- Amateur mistake: staging paranoia with Dutch angles and stingers. Paranoia reads as repetition and asymmetry, not tilt.

### Crime and noir

- Engine: a transaction that goes wrong. Every scene is somebody trying to get paid, get told, or get out.
- Contract: the world is corrupt and competence is the only virtue; you will be shown the procedure in detail.
- Camera: observer positions — across the room, through a doorway, from inside a car. Lens bias 35mm for the room, 100mm+ for surveillance; the focal states whether you are present or watching.
- Move: motivated dolly with a walking character, then a hard stop. No float, no drift.
- Light: hard sidelight at 8:1, one hard source plus a legible shadow shape (blinds, signage, streetlight); plan the shadow as geometry, such as level bars about 8 cm apart across his chest. Blacks go true black.
- Palette: sodium amber against blue-green night; skin allowed to run warm.
- ASL: 4–9 s on dialogue, 2–4 s on procedure. Pacing signature: dialogue in twos, action in threes.
- Sound: a city bed that never fully stops; music sparse and instrument-specific (upright bass, one horn); gunshots short and dry, no tail.
- Blocking: power by height and door control — who stands, who sits, who is between the other and the exit.
- Amateur mistake: rain, neon, and a trench coat standing in for a plot with money in it. Second offense: voice-over narrating what the picture already said.

### Drama

- Engine: an unresolvable want between two people who both have a case.
- Contract: nothing will be explained to you; you will read faces and infer.
- Camera: shoulder height, patient, coverage that lets the scene play in two or three sizes. Lens bias 40–50mm at 1.5–2.5 m — ordinary human distance.
- Move: reframing only. The camera follows the performance; it never leads it.
- Light: soft key at 2:1 to 3:1, window-motivated, consistent with the hour across the whole scene.
- Palette: real-world, low saturation, no signature color. Costume carries what color there is.
- ASL: 6–15 s. Pacing signature: hold two beats past the line, on the listener as often as on the speaker.
- Sound: no score under dialogue on the first pass. Ambience full and specific to that room, including its refrigerator, its street, its clock.
- Blocking: give people a task to do while they talk. The task is the subtext meter — when the hands stop, the line landed.
- Amateur mistake: cutting on every line. The scene lives in the shot where nobody speaks.

### Romance

- Engine: the obstacle between two people who want to be closer. Scenes come from proximity denied.
- Contract: you will be paid in closeness — physical distance must shrink measurably across the film.
- Camera: matched shot/reverse, slightly past the shoulder, camera close to the axis so eyelines nearly hit lens. Lens bias 50–85mm at T1.8–2.8, focus on the eyes, background rendered as light rather than information.
- Move: a gentle arc, or a slow push on the person **listening**, not the person speaking.
- Light: soft wraparound key at 2:1, hair backlight, warm practicals defocused behind.
- Palette: warm skin against a desaturated surround, plus one shared accent color both characters end up wearing.
- ASL: 5–10 s, and longer on the reaction than on the line. Pacing signature: the reverse arrives one beat late. The delay is the feeling.
- Sound: intimate room tone with audible breath; music enters late and stays under.
- Blocking: measure proxemics in centimeters and write them down — 120 cm at the top of the scene, 40 cm at the turn. That number is the scene's plot. Place a touch at the cut, or in an insert.
- Amateur mistake: playing romance with the score and the sunset instead of with the blocking distance.

### Comedy

- Engine: a person fully committed to a plan the situation will not support.
- Contract: the frame will be honest with you — you will be shown the whole joke, not told where it is.
- Camera: wider than feels right, and locked. The frame is the container the joke happens inside. Lens bias 27–40mm with deep focus, so the reactor at the back of the room is as sharp as the speaker. Shallow focus kills comedy: it decides for the audience where to look.
- Move: none during the joke. A move steals the timing.
- Light: fairly flat at 2:1, high base level. You must be able to see every face at once.
- Palette: saturated, clean, high key. Production design does joke work; let it be legible.
- ASL: 2–5 s across the scene, but the joke shot itself is held long. Pacing signature: set-up, cut, hold, hold past comfortable, then cut. Leaving 4–8 frames early puts the audience slightly ahead of you and buys the bigger laugh; leaving half a second late buys the awkward one. Try both.
- Sound: no score under the punchline, and an ambience that does not pre-announce that something funny is coming.
- Blocking: put the reactor in the same frame as the actor. Two-shots, not singles.
- Amateur mistake: cutting to the reaction by default. A cut points at the joke and tells the audience when to laugh; keeping the reactor in the same frame lets them find it. Cut to the reaction only when the reaction *is* the joke.

### Action

- Engine: a physical objective with a clock and a geography.
- Contract: you will always know where everything is and what happens if it fails.
- Camera: establish geography in a wide before any coverage, then hold screen direction (see [cinematic-language.md](cinematic-language.md)). Lens bias 21–35mm inside the fight for impact, 85–135mm for the threat approaching.
- Move: whip pan, track at subject speed, or lock. Handheld shake is not a substitute for choreography.
- Light: high contrast but bright enough to read silhouettes — hard key at 4:1 with separation on **both** bodies, not just the hero.
- Palette: two-team color coding, environment desaturated so bodies read at speed.
- ASL: 0.8–2.5 s inside the sequence, 4–8 s at the geography beats. Pacing signature: shot lengths accelerate into the beat, then one long shot holds on the win or the loss.
- Sound: impacts carry the cut; music is rhythmic and cuts with picture, not under it.
- Blocking: choreograph in beats of three moves. Each shot shows one beat and ends in a pose the next shot starts from.
- Amateur mistake: shake plus fast cutting to hide that no choreography exists. If it cannot be cut slow, it does not exist.

### Science fiction

- Engine: one changed rule, followed honestly to a human cost.
- Contract: the world will be internally consistent, and you will learn its rules by watching them used, not by being told.
- Camera: architectural for the system — wide, level, symmetrical; human framing for the person inside it. Lens bias 21–28mm for scale and single-point perspective, 75–100mm to isolate the person.
- Move: slow, mechanical, motorized. Constant velocity through the body of the move, with short equal ramps at each end and no other easing: the flat middle is what reads as machine.
- Light: sourced from the technology itself — screens, light strips, indicator LEDs. Key ratio 6:1 with heavy negative fill.
- Palette: one cold system color plus one warm human color. Scarcity of hue *is* the world-building.
- ASL: 5–12 s for world, 2–4 s in crisis. Pacing signature: hold on the machine long enough for the audience to learn what it does before you need them to know.
- Sound: designed machines with a distinct pitch identity per system, so the audience can hear which thing is failing. Music textural and low.
- Blocking: person small inside a designed frame; let the architecture do the staging.
- Amateur mistake: panel-and-prop soup with no rule behind it. One changed rule beats twenty gadgets.

### Fantasy

- Engine: a world with a price. Every power costs something the audience can see.
- Contract: the impossible will be photographed as though it were ordinary.
- Camera: ground the fantastic — put a human eye level and a normal lens on it. Lens bias 32–50mm as standard; save 18–24mm for one scale reveal per act. Keep a human-height object in frame to give the scale, and keep the creature far off or half hidden until the reveal.
- Move: boom up or crane back for the reveal, then settle and hold. One large move per sequence, earned.
- Light: naturalistic sources scaled up — sun, fire, moon — at 4:1 outdoors and 2:1 to 3:1 in interior naturalism, plus one impossible source that obeys its own consistent rule every time it appears.
- Palette: earth base, so a single magic hue reads as an event rather than decoration.
- ASL: 4–10 s. Pacing signature: hold the reveal one beat past comfort so the audience concludes it exists rather than that it was shown.
- Sound: organic materials over synthesizers. Magic should have a material (stone, water, breath), not a whoosh, and one simple physical behaviour.
- Blocking: physical labor. Climbing, carrying, hauling, riding. Weight is what makes an invented world real.
- Amateur mistake: everything is astonishing, so nothing is. Second offense: costume without weather.

### Period and historical

- Engine: a person constrained by the rules of their time, which they cannot simply refuse.
- Contract: the world will be materially specific and will not wink at you.
- Camera: compose in the era's own image culture — its painting and photographic formats — and stage rather than cover. Lens bias 32–58mm; modern ultra-wide distortion reads as contemporary no matter what is in frame.
- Move: dolly and static only. Handheld reads as now.
- Light: period sources only — window, candle, oil, gas, early tungsten. Key ratio 3:1 to 4:1 at a window, 8:1 or steeper by candle, because a small source falls off fast: a face moved from 0.5 m to 1 m off the flame loses 2 stops. Use that falloff.
- Palette: dye- and pigment-limited. Choose 5–7 colorants the period could actually produce and refuse the rest.
- ASL: 7–16 s. Pacing signature: let entrances and departures take their real duration.
- Sound: strip the modern floor first — no distant traffic hum, no fluorescent buzz — then add correct material weight (iron, wood, heavy cloth).
- Blocking: formal. Status decides who moves and who is moved toward.
- Amateur mistake: costume-shop accuracy worn with modern posture, modern haircuts, and clean teeth.
- Avoid: plastic, zippers, wristwatches, modern eyewear, printed labels, electric fixtures. List the instances for your period and check every shot against the list; "nothing modern" is too vague to check.

### War

- Engine: a small task performed under fire, where the objective is minor and the cost is total.
- Contract: you will be shown consequence, not glory.
- Camera: from inside the unit — subjective height, restricted view, obstructed frames. Lens bias 24–35mm handheld at close proximity; long lens only for what the character cannot reach.
- Move: reactive handheld. The camera flinches and re-finds the subject half a second late; that lag is the point.
- Light: available only. Flat overcast, or hard sun at 6:1 with no fill. Flare is allowed. Play an explosion as an off-frame light change plus sound; let smoke, ash and debris carry the motion.
- Palette: mud and ash, desaturated, one flesh tone. Fire is the only saturation in the film.
- ASL: 1.5–4 s under contact, 8–20 s in the waiting. Pacing signature: waiting is 80% of the runtime and contact is short. That ratio is the genre.
- Sound: dynamic range is the entire strategy — near-silence, then an impact 20–30 dB above it, then dampened ringing. Do not ride it flat, and do not let a loudness-normalized delivery target flatten it for you.
- Blocking: cover to cover. One soldier and one action per shot. Never let a body stand in the open without a reason someone paid for.
- Amateur mistake: continuous action. Without the waiting, the contact has no scale.

### Documentary and verite

- Engine: whatever actually happens while the camera is present.
- Contract: nothing has been staged for you. The frame will be imperfect, and the imperfection is the proof.
- Camera: operator-found. Reframe visibly, arrive a step behind the event, let the subject drift off-center and correct late, let a foreground shoulder cross the frame. A camera built in code is too clean by default, so leave one framing or focus error in every shot. Lens bias 24–70mm, one zoom range with the focal change left visible: the zoom proves someone stood there deciding.
- Move: handheld with real body weight. Walk and follow, never glide.
- Light: available. Whatever the room gives — expect anything from 2:1 to 10:1 inside one scene and do not normalize it. Leave mixed color temperature uncorrected: tungsten and daylight in one frame reads as true.
- Palette: whatever is there. Grade for consistency only, never toward a look.
- ASL: 4–12 s, with deliberate over-long holds. Pacing signature: the truth arrives after the subject stops performing. Hold past the end of the answer.
- Sound: as if recorded on the spot, with room, wind and mic handling left in. No music under the hardest answer.
- Blocking: none that shows. The camera chooses a position; nobody plays to it.
- Amateur mistake: treating "documentary style" as a filter — adding shake to a perfectly framed, perfectly lit shot. Verite is about imperfect *information*, not imperfect stabilization.

### Music video

- Engine: the track's structure. Each section gives you a scene; you cut to the arrangement, not to a story.
- Contract: one image idea per section, and a payoff on the last chorus.
- Camera: one strong idea repeated with variation — a fixed format, a single move type, or a single lens. Lens bias: commit one focal per section so focal change marks verse and chorus (for example 35mm verse, 85mm chorus).
- Move: on-beat. A move starts on a downbeat and ends on a bar line, or it does not happen.
- Light: unmotivated is allowed here. The workhorse is one hard source at 8:1 or steeper, so the color reads as a graphic field, not as a room. Color changes hard on the section boundary.
- Palette: 2–3 saturated hues. Change the whole palette at the chorus, never gradually.
- ASL: verse 2–4 s, chorus 0.5–1.5 s, bridge 4–8 s. Pacing signature: the bar structure *is* the edit. Lay the timeline out in bars first.
- Sound: fixed. Everything else obeys the track's tempo map, which you build before the first shot.
- Blocking: performance to lens is allowed and usually wanted; narrative blocking is secondary. Where the mouth will not match the sung line, use profile, backlight or a hidden mouth, or lay the line over other images.
- Amateur mistake: pretty images cut freely "to the vibe" instead of to the bar grid.

### Commercial and product

- Engine: a single claim, made visible in one action.
- Contract: you will be told what this does inside the first few seconds and then shown proof.
- Camera: product at or slightly below its own eye level, with macro-capable framings. There are no casual angles. Lens bias 50–100mm macro on product, 35mm for lifestyle context.
- Move: the light moves; the camera and the product hold. Where the camera does move at all, motion-control feel — constant-velocity slider or turntable, easing out only into the end card.
- Light: controlled studio — one large soft source plus a hard edge kicker. 3:1 lit side to shadow side on skin; shaping the specular on the product is the entire job.
- Palette: brand palette. The background is a value, not a place.
- ASL: 0.8–2 s. Pacing signature: for a 30 s cut — 5 s hook, 18 s demonstration, 4 s claim, 3 s end card. In a vertical short the hook shrinks to the first 1–1.5 s and the claim moves forward with it. Do not scale these blocks down for a 15 s or 6 s cut: plan those as different structures, with fewer blocks.
- Sound: sound design sells texture — the click, the pour, the fabric. Music is a bed with one hit on the logo.
- Blocking: hands, not faces, for demonstration. Hero the operative surface of the product.
- Amateur mistake: beauty shots with no claim. If the viewer cannot repeat the claim afterward, the spot failed regardless of how it looks.

### Fashion

- Engine: silhouette in motion. A scene exists to reveal how a garment moves and what it does to a body.
- Contract: this is about surface. You will be shown weave, drape and edge, and how the garment behaves when the body moves.
- Camera: full figure has priority. The frame must respect the silhouette's edges — head and toe room is a rule, not a preference. Lens bias 85–135mm for the look-book register, 24mm at ground level for attitude. A full figure with head and toe room needs roughly 7 m at 85mm and 11 m at 135mm, so make the set that deep.
- Move: slow lateral track, or a locked frame the model moves through. Camera and body must not both move fast.
- Light: one hard source for texture and edge at 6:1, or one very large soft source for skin against a black surround. Pick one; do not blend.
- Palette: garment-led. Everything else drops to neutral so the fabric is the only chroma event in frame.
- ASL: 1–3 s cuts set against 8–15 s holds. The contrast between them is the style. Pacing signature: repetition with escalating scale — the same move shown at three sizes.
- Sound: no dialogue. Rhythmic and non-melodic, with fabric and footstep sound pushed well above natural level.
- Blocking: walk toward and past camera; turn at the frame edge; hold still, then release one gesture. No fast turns: cloth is not simulated, so walking, settling and light raking across the weave have to sell it.
- Amateur mistake: cropping the silhouette to get a "closer look". The silhouette is the product.

### Corporate and explainer

- Engine: a problem the viewer recognizes, then the mechanism that fixes it.
- Contract: your time will not be wasted. Every 15 s advances understanding by one step you could name.
- Camera: locked, or a minimal slider. Interviews at eye level, slightly off-axis. Lens bias 50–85mm on the speaker at T2.8–4 — shallow enough to separate, deep enough that the background stays readable.
- Move: a 5–10% push across a 20 s answer, and nothing more.
- Light: soft key at 3:1, background separated with one color accent. No mystery, no mood.
- Palette: brand plus neutral interior. Keep skin natural — corporate grades that tint faces read as amateur immediately.
- ASL: 3–6 s on B-roll; interview blocks run 8–20 s. Pacing signature: one idea per 15 s, with a visible change at every idea boundary.
- Sound: voice-over is the spine. Clean and close, music bed 15–20 dB under it and high-passed. Mix for laptop and phone speakers and check it once at low volume.
- Blocking: hands visible, one gesture per point. B-roll shows the specific thing being described, not people typing: if the line says "pick-and-pack station", build that, not "logistics".
- Amateur mistake: stock abstraction — handshakes, glowing networks, rotating globes — that illustrates nothing and costs credibility.

### Trailer

- Engine: escalating promise. This is a structure, not a story.
- Contract: you will be told the premise, shown the scale, and denied the ending.
- Camera: borrow the feature's grammar, but bias one shot size tighter — a wide becomes a medium wide, a medium becomes a close — because trailers are watched small. Lens bias: whatever the feature uses. A trailer that invents new lensing is lying about the film.
- Move: one large move per act of the trailer. More than that reads as desperation.
- Light: the feature's, with contrast pushed slightly for small-screen legibility.
- Palette: the feature's, with hero-to-background separation boosted.
- ASL: act one 3–6 s, act two 1.5–3 s, act three 0.4–1 s, final button 3–5 s. Pacing signature: premise 0–35%, escalation 35–80%, barrage plus button 80–100%.
- Sound: audio drives everything. Risers and hits land on cuts, and there is one full stop of silence before the last act. Without that silence the barrage has no scale.
- Blocking: never let the subject read smaller than about a quarter of frame height. Below that the figure vanishes on a phone.
- Amateur mistake: showing the third act. Close second: a montage with no silence in it. Third: a hero whose look changes between shots, which shows more here than in a scene because the shots sit side by side; lock one look per character ([continuity-bible.md](continuity-bible.md)).

### Social vertical short-form

- Engine: a question posed in the first second, and a new reason to stay before the thumb moves; the answer comes at the payoff.
- Contract: this pays off fast and stays legible at arm's length on a phone.
- Contract under a lens: some items always survive: a hook inside the first second, a visible change by 3 s, a reason to keep watching at the loop point. Others may go when a lens forbids them: sound-off legibility, a text hook, high saturation, front-biased light. A lens's `no text in frame` rule covers the picture; captions can still go over it at the edit. Where captions would be wrong for the tone, pay the hook and the change in picture instead. Log each item you drop.
- Platform habits: completion rate drives reach, so the claim lands inside the first 1.5 s, not at a commercial's second 5. Openings that work for products: the problem before the product, a swatch, before and after, a texture macro, unboxing. A personal recommendation (first person, one benefit) and a brand ad are different contracts: pick one per clip, because the switch is what reads as an ad.
- Camera: 9:16 with the face in the upper-middle third. Keep faces and text out of the platform's button zones (vibe-video `references/camera.md`; `?guides=1` draws them). Lens bias 24–35mm equivalent, close. Wide-and-near, never far-and-long.
- Move: snap or whip transitions, or nothing. Slow moves die on this surface.
- Light: bright and front-biased at 2:1. Assume a small screen viewed outdoors.
- Palette: high saturation, high contrast, aggressive figure/ground separation.
- ASL: 1.5–3 s, about 6–10 shots in 15–20 s; a quiet opening of a scene or a held peak may run to 4 s ([editing-and-assembly.md](editing-and-assembly.md)). Pacing signature: hook at 0–1 s, change at 3 s, change again at 7 s, payoff at or after 60 % of the clip, with a rehook before it from 15 s up ([body-and-rehook.md](body-and-rehook.md)).
- Sound: legible with sound off, rewarding with sound on. Captions burned in; the first frame carries a text hook.
- Blocking: subject moves toward camera, and all meaningful action stays in the center-safe column.
- Amateur mistake: shooting 16:9 and cropping. The composition has to be born vertical or it will look borrowed.

### Animation-styled

For a clip that should look hand-drawn, not for every clip built in 3D.

- Engine: whatever the story is; the medium is the multiplier. It licenses caricature of physics, scale, and time. If the scene would play the same in live action, find the beat that only a drawn frame can hold.
- Contract: the rules are drawn, and they will stay consistent for the whole runtime.
- Camera: treat it as a chosen frame. Pushes and pans are graphic moves, so make them deliberate and linear. Lens bias 35–50mm, or 24mm for exaggerated convergence; no depth of field.
- Move: flat moves only (pan, tilt, push, whip) unless the style wants parallax. Orbits and arcs give the 3D away.
- Light: as if painted. Flat fills, two-tone shadows with no gradient, plus a hand-placed rim and one deliberate shadow shape. Ratios here are design choices, not measurements.
- Palette: strict, limited, and script-mapped — a fixed palette per sequence, changed only at emotional turns.
- ASL: 2–6 s, holding on key poses. Pacing signature: anticipation, action, settle. Every action gets its anticipation frames or it reads as a glitch.
- Sound: everything is foley. Silence is total unless you design something into it.
- Blocking: silhouette first. If the pose does not read as a black shape, it is not a pose yet.
- Amateur mistake: applying live-action coverage logic — realistic shot/reverse with shallow depth of field — to a graphic medium.

## Cross-genre comparison

One row per genre. ASLs are for longer pieces; a vertical short uses the shot length above.

| Genre | ASL | Dominant camera | Key ratio | Palette | Sound lead |
|---|---|---|---|---|---|
| Horror | 3–8 s / 0.5–1.5 s burst | Locked wide with empty dead space | 8:1–16:1 | Desat blue-green + one blood accent | Low bed and silence |
| Psychological thriller | 5–12 s | Static eye level, imperceptible drift | 3:1 | Near-monochrome + one object color | Dry close dialogue, thin ambience |
| Crime / noir | 4–9 s / 2–4 s procedure | Observer position through doorways | 8:1 | Sodium amber vs blue-green night | City bed, sparse instruments |
| Drama | 6–15 s | Shoulder height, reframe only | 2:1–3:1 | Real-world low saturation | Full specific ambience, no score |
| Romance | 5–10 s | Matched near-axis shot/reverse | 2:1 | Warm skin, desat surround | Room tone and breath |
| Comedy | 2–5 s | Locked wide two-shot | 2:1 | Saturated high key | Clean, no score on the punchline |
| Action | 0.8–2.5 s | Track at subject speed | 4:1 | Two-team coding, desat ground | Impacts on the cut |
| Science fiction | 5–12 s | Symmetrical wide, motorized move | 6:1 | One cold system + one warm human | Machine pitch identity |
| Fantasy | 4–10 s | Human eye level, one earned boom | 4:1 sun or fire, 2:1–3:1 interior | Earth base + single magic hue | Organic materials |
| Period / historical | 7–16 s | Staged static and dolly | 3:1–4:1 window, 8:1+ candle | 5–7 period colorants | Material weight, no modern floor |
| War | 1.5–4 s / 8–20 s waiting | Reactive handheld, obstructed | 6:1 no fill | Mud and ash, fire only | Dynamic range, 20–30 dB swings |
| Documentary / verite | 4–12 s | Operator-found handheld | Available, 2:1–10:1 uncorrected | Uncorrected mixed temperature | Production sound with room |
| Music video | 0.5–8 s by section | One repeated idea, on-beat | Design choice, often 8:1+ hard | 2–3 saturated hues per section | The track's tempo map |
| Commercial / product | 0.8–2 s | Static; the light moves, slider if any | 3:1 skin, shaped specular | Brand palette on a value | Texture design + logo hit |
| Fashion | 1–3 s vs 8–15 s holds | Locked full figure, slow lateral | 6:1 hard, or large soft on black | Garment-led, neutral surround | Rhythmic, fabric pushed up |
| Corporate / explainer | 3–6 s, 8–20 s interview | Static, 5–10% push | 3:1 | Brand + neutral, natural skin | Voice-over spine |
| Trailer | 3–6 s → 0.4–1 s | The feature's, one size tighter | Feature's, +contrast | Feature's, +separation | Hits, risers, one silence |
| Social vertical | 1.5–3 s | Close 9:16, snap transitions | 2:1 front-biased | High saturation, high contrast | Captions first, audio second |
| Animation-styled | 2–6 s | Graphic frame, linear moves | Painted, not measured | Fixed per-sequence palette | Total foley |

## Tone dial: change three dials, change the genre

Genre is not a subject; it is a configuration. The fastest way to re-register a scene is to move exactly three of the seven craft dials — camera, movement, lighting, palette, pacing, sound, blocking — and hold the other four. Moving one is a nudge; three is a genre change; five or more is a different film. This re-registers a scene that is already written; to write the premise as another genre, the events change too ([story-genres.md](story-genres.md)).

All four shifts below use the same control scene as the director style modules: *a person stands at a closed apartment door holding something they intend to give away, hesitates, and leaves without knocking.* Engine and contract are held in all four: craft carries the register, and the action does not change by a word. Shot lengths here are for a longer piece.

### Shift 1 — drama to horror

- Drama baseline. Camera: 50mm MS at 2 m, shoulder height. Movement: none. Lighting: soft corridor window key, 2:1. Palette: real-world, low saturation. Pacing: one 8 s shot. Sound: corridor ambience. Blocking: she stands square to the door, 60 cm from it.
- Moved 1, camera: the 50mm MS becomes a 28mm wide from the same position, which brings the unlit stretch of corridor behind her into the right third and keeps it empty.
- Moved 2, lighting: the soft 2:1 window becomes a single stairwell practical at 12:1, her face two stops above the wall behind her.
- Moved 3, sound: corridor ambience becomes a 40 Hz bed (doubled at 80 Hz for phone playback) that cuts out the instant she turns to leave.
- Held: movement (still none), palette, pacing (still one 8 s shot), blocking.

### Shift 2 — comedy to tragedy

- Comedy baseline. Camera: 32mm locked wide holding her, her door, and a neighbor's door that opens once. Movement: none. Lighting: flat 2:1, high base level. Palette: saturated, clean. Pacing: one unbroken 14 s take. Sound: one banal off-frame domestic noise. Blocking: both doors in frame, she is not centered.
- Moved 1, movement: the locked frame becomes a push on the same 32mm, from 4 m to 2.8 m across the hesitation, so the neighbor's door leaves frame and she is alone in it by the end. Stop short of 2 m — at 32mm that close, wide-angle distortion arrives and starts making its own joke.
- Moved 2, pacing: the single 14 s take becomes four shots averaging 3.5 s, plus a 3 s hold on the closed door after she has gone — a shot with nobody in it, which comedy never allows.
- Moved 3, sound: the banal noise is removed and one sustained low string enters on her turn.
- Held: camera (same 32mm, same start frame), lighting, palette, blocking. The push and the aftermath hold do all the work.

### Shift 3 — commercial to verite

- Commercial baseline. Camera: 100mm on the object in her hands. Movement: constant-velocity slider. Lighting: large soft source camera-right plus hard edge kicker, 3:1. Palette: two brand colors on a neutral value. Pacing: 1.2 s cuts with a macro insert. Sound: designed texture — the object's click, a music bed. Blocking: hands hero, face secondary.
- Moved 1, lighting: studio soft-plus-kicker becomes available light only, mixed corridor tungsten and stairwell daylight left uncorrected.
- Moved 2, movement: the motion-control slider becomes handheld at the same long focal, visibly hunting for the object and correcting focus late — long lenses magnify handheld motion, and here that is the signature rather than a fault.
- Moved 3, pacing: 1.2 s cutting plus insert becomes one 12 s hold with no insert at all.
- Held: camera (still long on the object), palette, sound, blocking. Keeping the designed sound is deliberate: it is what stops this becoming documentary. It is a commercial shot verite-style, not a fake documentary.

### Shift 4 — thriller to romance

- Thriller baseline. Camera: 40mm at 2.5 m, she reads small in frame, off-center, eyeline away from lens. Movement: 5% drift. Lighting: hard practical half-lighting her face at 6:1. Palette: near-monochrome. Pacing: one 10 s shot. Sound: thin ambience. Blocking: she stands 1.5 m back from the door with her back to open corridor.
- Moved 1, camera: 40mm at 2.5 m becomes 85mm at 1.5 m at T2.0, centered, and the camera moves down the corridor in the direction she will leave, so her turn brings the eyeline within 10° of lens for the last two seconds. The corridor behind her becomes light rather than information.
- Moved 2, lighting: hard 6:1 half-light becomes a soft 2:1 wrap plus a hair backlight from the stairwell window.
- Moved 3, blocking: 1.5 m back with open space behind her becomes 40 cm from the door, hand resting on the frame, her back to a closed wall. The door stands in for the person behind it, so write the distance down in centimeters; that number is the change, not the mood.
- Held: movement (same 5% drift, which now reads as tenderness instead of surveillance), palette, pacing, sound. Nothing about the object or the decision to leave changes.

Working method: write the three moved dials into the director's book as `dial: from → to` lines before you build. If a shot renders in the wrong register, one of those three is at fault: fix that dial, not the scene. If you want a fourth, check whether you have really chosen a different genre.

## Hybrid and subverted genre

A hybrid is not an average. Averaging two playbooks gives a scene with no contract, which reads as a mistake. Two rules:

- **Split by domain, not by shot.** Assign each of the seven craft dials to one parent genre and write the assignment down. Pacing ownership is never shared — a scene can only have one rhythm. Worked example, crime-horror: crime takes camera (observer position through a doorway), movement (motivated dolly, hard stop), palette (sodium amber against blue-green), and blocking (door control, who is between whom and the exit); horror takes lighting (12:1 off one practical, inside its 8:1–16:1 band), pacing (3–8 s build collapsing to under 1.5 s), and sound (bed plus cut-to-silence). Engine and contract stay crime's — somebody is still trying to get paid. Seven dials, two owners, none shared.
- **Subvert exactly one dial.** A subversion only registers as intentional against an otherwise correct baseline. Run the genre straight on six of the seven craft dials and break the last one hard.

Worked subversions that hold up:

- Horror lit like a commercial: keep every horror dial except lighting — large soft source, 2:1, bright and even. The dread now has nowhere to hide, which is worse. This is why bright horror works and why "bright plus flat plus handheld plus fast cutting" does not: bright and flat are one dial, but handheld and fast cutting add movement and pacing, and three dials moved is a genre change, not a subversion.
- Comedy at drama's pacing: keep comedy's locked wide, flat light, and two-shot blocking, and move only pacing — ASL from 2–5 s up into drama's 10–15 s. The joke stops being a joke somewhere in the hold; that is the effect you are buying.
- Action with documentary movement: keep action's geography discipline, screen direction, 4:1 separation, and choreographic beats; change only movement to operator-found handheld that arrives late. Do not also strip the geography: that is action's contract.
- Period with contemporary sound: keep period's lenses, staging, colorant-limited palette, and 7–16 s ASL; change only sound to a score the period could not produce. The picture stays honest, so the anachronism reads as commentary rather than as error.

Check in review: if you cannot name the genre the scene subverts, you did not move one dial, you dropped the playbook. Restore the other six dials from the genre's block and try again.
