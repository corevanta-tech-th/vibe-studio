# Lighting and Color

Load this file when a scene needs a lighting design, a time-of-day decision, a palette or color script, grading direction, or when shots disagree about where the light is coming from.

Framing, lens, angle and move belong to [cinematic-language.md](cinematic-language.md). This file owns the reasoning: which light, why, and how to keep it.

## The core rule: name the source, not the mood

A mood word leaves the builder to guess. A named source gives position, direction, quality, color and falloff, which are exactly the arguments of a lamp. It also fixes the era. "Moody" gives none of that.

```text
BEFORE (mood): Dramatic moody lighting, intense atmosphere, a man at a desk at night.
AFTER (source): A man at a desk at night. Single green-shaded desk lamp camera-left at
head height, hard, shadow side of his face about two stops under, tungsten warm. The room
behind him falls to black within a metre. No other light source.
```

In vibe-video the AFTER line is one call plus a low ambient, and it holds for every shot of the scene because the lamp does not move (vibe-video `references/styles.md`, "Night, lamps, rain and wet streets"):

```js
kit.lamp({ pos: [-.6, 1.4, .3], dir: [.6, -.5, -.2], cone: 60, color: '#ffb46b', intensity: 3, range: 3, shadow: true });
```

## Setup vocabulary

| Role | What it does | Drop it and you get | In vibe-video |
|---|---|---|---|
| Key | Sets direction, ratio and the shape of the face. The only light that must be motivated | No scene. Ambient only; subject flattens into the background | the sun (`kit.U.uLight`, or the set's variant), or a `kit.lamp` aimed at the actor |
| Fill | Controls the ratio, i.e. how much detail lives in the shadow | Ratio jumps to the practical maximum. Shadow side goes black. Reads noir whether or not you wanted noir | the ambient: `fill` in the style, `kit.U.uAmb.value` live |
| Back / rim | Separates subject from background; edge on hair and shoulder | Subject merges into a dark background. The most common cause of a muddy night frame | `rim` in the style (default .35), or a lamp behind the subject |
| Kicker (three-quarter back, opposite the key, hard) | Sculpted edge along jaw and cheek on the shadow side | Shadow side reads soft and unformed; face loses structure | a narrow-`cone` lamp behind and to the shadow side |
| Eye light | Small source near the lens axis; puts a catchlight in the eye | Dead eyes. The face reads lifeless even when everything else is right | a weak lamp near the camera, `bulb: false` |
| Background / separation | Sets background value relative to subject | Background sits at the same value as the subject; the frame reads flat and depthless | a lamp on the wall or street behind; at most 8 lamps in all |

Three working approaches, in order of usefulness:

- Single-source naturalism: one motivated source plus whatever bounces. Everything else is falloff. The best default: there is exactly one direction to keep constant across a scene, so continuity has one job instead of three.
- Available light: take what the location gives; control exposure and where the actor stands, not fixtures. Right for documentary, handheld, contemporary realism. In vibe-video this is the set's own variant (`'day'`, `'golden'`, `'rain'`…) or a real sky with `kit.environment(ASSETS.sky)`.
- Three-point (key + fill + back): a teaching diagram, not a location plan. Use it for interview and product. Reads slightly artificial by design. The back light is the one most often forgotten, so write it into the plan.

## Lighting ratios

Ratios below are lit side : shadow side measured on the subject's face — the same convention the `lighting.key_ratio` field in the director style modules uses. Some departments quote key : fill instead, which gives a smaller number for the same face: a 4:1 lit-to-shadow face is 3:1 key-to-fill. The number alone is therefore ambiguous, so always write what it looks like as well.

| Ratio | Stop difference | Emotional read | Home genre | What you see |
|---|---|---|---|---|
| 1:1 | 0 | Nothing hidden; also nothing interior. Exposure without revelation | Comedy, sitcom, news, corporate, clinical horror | Even light on both sides of the face, no shadow side |
| 2:1 | 1 | Ordinary, warm, unremarkable. The everyday setting | Daytime drama, romance, most TV | Shadow side one stop under; the shadow reads as tone, not darkness |
| 4:1 | 2 | The character has an interior you are not being shown all of | Feature drama, thriller, period | Shadow side clearly darker but still holds detail |
| 8:1 | 3 | The character is withholding something | Noir, horror, interrogation, crime | Shadow side nearly black, only the edge of the cheek catches light |
| 16:1 | 4 | The character is barely present; the frame is a shape, not a person | Expressionist, horror climax, myth | Only a sliver of the face is lit; everything else falls to black |

Ratio is a continuous dial and the interesting work is moving it inside a scene: open a scene at 2:1 and close it at 8:1 as one character stops telling the truth. In vibe-video the ratio is the key against the ambient: raise the lamp's `intensity` or lower `kit.U.uAmb.value` for a steeper face. Check it on every close-up; a ratio that reads in the wide can look flat, or black, up close.

## Key direction

Use two frames of reference and keep them apart. Where the lamp **is** gets written once, in world space, because it does not move between shots. What a shot **shows** gets written relative to camera, per shot. The same goes for faces: write "the camera-left cheek", never "his left cheek"; for a subject facing camera, anatomical left is screen right.

| Direction | What it does to a face | What it does to a lie |
|---|---|---|
| Frontal (on axis) | Erases texture, age, and modeling. Open, flat, unguarded | Undetectable. There is no shadow for the audience to project doubt into. Use when you want the audience deceived alongside the scene partner |
| 45° three-quarter front | Nose shadow, both eyes lit, a lit triangle on the shadow cheek. The narrative default | Legible. Enough shadow to suggest reserve, enough light to read intent |
| 90° side | Splits the face into a lit half and a dark half; one eye lit | Divided. Reads as a decision not yet made, or a person being two things |
| Three-quarter back | Face mostly in shadow with a rim on the far cheek and hair | Withheld. The audience knows something is being kept and cannot see what |
| Full back (silhouette) | Identity removed, shape retained | Irrelevant — this is no longer a person, it is an arrival or a threat |
| Top | Eye sockets go to pits, cheekbones catch, mouth in shadow | Judged. Institutional, hollowed, no interiority granted |
| Under | Inverts the shadow pattern of every face the audience has ever seen | Wrong on sight |

The under-light rule: for a lifetime, every face a person has looked at has been lit from above — sun, sky, ceiling, streetlight. Under-lighting flips every shadow, so the audience reads *wrong* before they can say why. That is why it is the campfire-ghost-story light, the monster light, the dashboard light, and the phone-screen light. It is a strong effect and it is one note; use it once per project, on the beat that earns it.

## Quality and falloff

Hard versus soft is not a fixture type, it is the apparent size of the source seen from the subject. The sun is enormous and casts hard shadows because from here it is half a degree wide. A one-metre frame at half a metre is soft; the same frame at ten metres is hard. Working rule: apparent source width comparable to or larger than the subject reads soft; much smaller reads hard.

- To get hard: a single small source, a bare bulb, direct unfiltered sun. The proof is a sharp shadow line across the wall or the window frame's edge on the floor. In vibe-video: a low `pcf` and `spread: 1` in the style, one lamp with `shadow: true`.
- To get soft: overcast, a north-facing window, light bounced off a white wall. The proof is that shadow edges are indistinct or gone. In vibe-video: `spread: 3`, `pcf: 2`, a lower `shadow`, more `fill`.

Falloff follows the inverse-square law for anything small enough to act as a point source, and the practical consequence is about distance *ratios*, not absolute distance. A face half a metre from a candle loses two stops by stepping back to one metre — doubled distance, quarter the light. A face five metres from a window loses about half a stop stepping back to six. Very large sources (a wall of window, an overcast sky) fall off far more slowly than inverse-square at close range. So:

- Near a small source: movement is exposure. A character can hide by taking one step back. The background stays black no matter what.
- Far from the source, or under a large one (overcast, a wall of window): movement changes nothing. There is no refuge in the frame.

Choose falloff by whether the scene should offer somewhere to hide. Then build it: one candle on the table, her face bright and the wall two metres behind her black, is one weak lamp with a short `range` and almost no ambient. Raise the ambient "so we can see the room" and you get an evenly amber room with no falloff at all.

## Two faces in one frame

A two-hander is one lighting design, not two. The rule that makes the coverage cut: one key direction in the room, true for both faces; what differs per face is the ratio. Give each actor their own independently placed key and you get two people standing in different weather, and no reverse will reconcile them.

Which face carries which ratio is the dramatic decision. Matched ratios say the scene is between equals; a two-stop spread says one of them is being read and the other is doing the reading. When the balance shifts mid-scene, move the spread, never the direction.

| Setup | Geometry, in world space | Per-face ratio | What it says | In vibe-video |
|---|---|---|---|---|
| Cross-key | Two sources upstage of the line between them, one past each shoulder; each is a three-quarter front key on the far face and a kicker on the near one | Matched, usually about 3:1 on both | Two people of equal standing; the negotiation, the interview, the argument nobody is winning yet | two spots (`dir`, `cone`), one behind each person, each aimed at the other's face |
| One shared key off the end of the line | A single source beyond one of them — window at her back, doorway past his shoulder | Fixed asymmetry: the one facing the source reads near-frontal at about 2:1; the one with their back to it carries a rim and sits about 6:1 on the camera side | Status, and it does not swap on the cut, so it reads as a fact about them rather than as coverage | one lamp or the sun beyond one of them, `shadow: true` |
| Source between them | A practical on the axis itself — candle, table lamp, fire, laptop | Both keyed from the inside of the frame, shadow sides falling outward to the frame edges | Conspiracy, intimacy, a shared secret; the light belongs to the pair and not to the room | one lamp on the table with no `dir`, so it lights both; `intensity` 1–3 |
| Split pool | One body inside a pooled source, the other at its edge or outside it | 2:1 against 8:1 or steeper | One of them is available and one is withholding; the frame has already picked a side | one spot with a tight `cone`; put its edge on the table or the floor between them |

On the reverse, nothing in the room changes and every camera-relative word does: a key that reads camera-left on her single reads camera-right on his, same lamp, opposite half of frame. Check one thing on every reverse — whichever face was the darker of the two must still be the darker one. The ratio spread is the identity of the setup; if it swaps, the audience reads a scene change nobody wrote.

Light the two-shot first, get it right, then check both singles against it instead of relighting each one.

Worked, a kitchen at night, split pool, on the beat where one of them decides to answer:

```text
One bulb over the sink, nothing else in the room switched on. She stands
in the pool at frame-left, shadow side about one stop under. He is at the table a metre and
a half deeper into the room, outside the pool: only the spill off her shoulder and off the
white fridge door reaches him, his shadow side is three stops under, and his lit edge is a
thin line down the cheekbone facing her. No fill. Nothing lights him from his own side of
the room. The edge of the light falls across the table between them.
```

```js
kit.lamp({ pos: [-1, 2.1, 0], dir: [0, -1, .15], cone: 55, color: '#ffcf8a', intensity: 7, range: 5, shadow: true });   // over the sink, the only light on
```

Cut to his single and the bulb becomes camera-right; the lamp itself is not touched. His ratio is the only thing allowed to move, and it moves once, from three stops under to one and a half, on the line where he answers: he leans in toward the pool.

## Motivation: the practicals catalogue

Every entry locks an era. Choosing a practical is a production-design decision disguised as a lighting decision — a sodium lamp puts you between roughly 1960 and 2015 in most Western cities whether you meant to go there or not.

| Practical | Color character | Quality | Falloff | Era / place it locks |
|---|---|---|---|---|
| Oil lamp | Deep amber, unstable | Small source, steadier and slightly larger than a candle; a frosted globe softens it | Extreme; usable to about a metre | Pre-electric, rural, power-out |
| Candle | Orange, flickering | Small source; crisp on skin up close, soft overall | Steepest of all | Pre-electric, ritual, blackout |
| Gas lamp | Warm with a green cast, steadier than open flame | Soft globe with a halo | Moderate, pooled | Roughly 1810s–1930s streets and halls |
| Tungsten bulb | Warm orange, steady | Bare bulb hard; shaded soft | Steep when bare | Any electrified interior, 1900s on |
| Fluorescent tube | Green-cyan, faint flicker | Very soft, wraparound, near-shadowless | Almost flat across a room | Institutional, roughly 1940s on |
| Sodium street lamp | Low-pressure sodium is genuinely monochrome and kills every other hue; high-pressure sodium is amber but still renders some color | Soft pool, hard-edged on the ground | Strong pools with black gaps between | Roughly 1960–2015 streets; absent in LED-retrofit cities |
| Mercury vapor | Cold blue-green | Hard-ish, from height | Even at distance | Mid-century to 1990s yards, lots, industry |
| Neon | One saturated hue per tube; magenta, cyan, red | Weak on faces, strong in reflections | Very steep; decorative, not functional | 1920s on; city night |
| CRT screen | Blue-white, hue and level jumping with picture content; often pushed cyan-green in the grade | Soft, from low-front; a rolling bar if the shutter is not synced | Steep | Roughly 1950–2005 |
| LCD / phone screen | Blue-white, hue shifts with content | Very soft, small, close | Extremely steep | Contemporary only |
| Headlight | Warm yellow-white for tungsten and sealed-beam lamps; blue-white only for HID and LED | Hard, near-parallel, long shadows | Moderate, but sweeps | Electric headlights 1910s on; the blue-white read only from roughly 2000 on, so it dates a shot instantly |
| Firelight | Orange-red, irregular | Soft-ish, from low, flickering | Steep | Any era |
| Lightning | Near-daylight blue-white, instantaneous | Hard, through whatever opening exists | None; fills the room | Any era |
| Moonlight (convention) | Cool blue-grey — a convention, not a measurement; real moonlight is neutral and simply too dim to see color by | Hard and single (the moon is about half a degree wide, like the sun); height varies with the hour, so pick one and hold it across the scene | None | Any era |

If a practical is visible in frame, the light explains itself. If it is off-screen, show at least one consequence of it: a lit edge, a shadow on the wall, a reflection.

In vibe-video a practical is a `kit.lamp`: `color` from the color column, `range` from the falloff column, `dir` + `cone` for anything that points (headlight, street lamp), `beam` for a shaft in fog or rain. Rough intensities: street lamp 20–30 at 7 m up, shop strip light 5–8, window or phone screen 1–3. For a flicker or a sweep, change the lamp's fields over time, then `kit.updateLamps()`. The kit's fire and lightning effects bring their own flickering light; moonlight is the set's `'night'` variant.

## Time of day

| Window | Direction | Quality | Color | Contrast | Real duration | Register | Get it right |
|---|---|---|---|---|---|---|---|
| Pre-dawn | None; sky dome | Flat, soft | Blue-grey, desaturated | Very low | 30–45 min | Sleeplessness, vigil, aftermath | No sun and no visible source, sky glow only; not night with a blue filter |
| Dawn | Very low, from the horizon | Soft with haze | Pale gold into pink; cool shadows | Mid | 20–40 min | Beginning, or exhaustion after a night | Decide which side the sun is on relative to camera; backlight is not the only choice |
| Golden hour | 0–10° elevation | Warm, long hard shadows | Amber key, blue sky fill | Mid-high | 30–60 min mid-latitude; ~20 min near the equator; hours near the poles | Romance, memory, endings | The most overused look there is. Low sun, long hard shadows, warm key and cool sky fill, no orange haze over everything |
| Mid-morning | 30–50° | Moderately hard | Neutral-warm | Mid | 2–3 h | Work, procedure, the ordinary | The most continuity-safe sunlit condition. Still state a direction |
| Midday | Steepest of the day: 70–90° in the tropics and at mid-latitude summer, but as low as 20–25° at mid-latitude midwinter — check your story's latitude and month before writing "overhead" | Hard, top | Neutral white | High and unflattering | 1–2 h | Heat, exposure, nowhere to hide | Short hard shadows, dark eye sockets; if it looks pretty it is no longer midday |
| Late afternoon | 20–35° | Hard, warm | Warm neutral | Mid-high | 1.5–2 h | Decline, waiting, the day slipping | Good compromise between shape and continuity safety |
| Dusk (just after sunset) | Warm band low on one horizon, no direct sun | Soft | Orange band, blue everywhere else | Mid | 10–20 min | Parting, curfew, last chance | Name the side of the orange band relative to camera |
| Blue hour (civil twilight) | None; the sky is the source | Very soft, omnidirectional | Deep blue sky; practicals read strong against it | Low in the sky, high between sky and practicals | 15–30 min, immediately after dusk | Threshold, transition, melancholy | Best way to shoot night and keep detail: sky still deep blue, street lights on. "Magic hour" means both this and golden hour, so don't write it in a plan |
| Night-for-night | Practicals only | Pools with black between | Whatever the practical is | Very high | All night | The real world after dark | Keep the ambient very low; black between the light pools |
| Moonlight | Single, hard; elevation varies with the hour — choose one and hold it | Hard, low level, cool | Blue-grey | High in shape, low in level | All night | Fable, exposure, exteriors without electricity | A convention. Keep the level low, or it is daylight with a blue grade |
| Overcast | None; the sky is one softbox | Extremely soft, shadowless | Cool neutral blue-grey | Very low, 1:1 to 2:1 | Hours | Grief, realism, procedural bleakness | The safest exterior: direction cannot flip between shots because there is no direction |
| Storm | Flat base plus hard spikes | Soft base, hard intermittent | Dark blue-grey, white flashes | Momentarily extreme | Variable | Crisis | Two elements: the base condition, and the flash as a separate event with a direction |

In vibe-video: `kit.buildScene(set, 'day' | 'golden' | 'night' | 'rain' | 'snow')` covers the common windows. For the others, start from the nearest and set `kit.U.uLight.value.set(x, y, z).normalize()` (a low y is a low sun), `kit.U.uSunColor`, `kit.U.uSky` and `kit.U.uAmb`, or light the set from a sky photo of that hour with `kit.environment(ASSETS.sky, { rotate })`.

## Contrast schemes

| Scheme | Definition | When it is the right answer | The cliché it invites |
|---|---|---|---|
| High-key | Fill close to key, 1:1–2:1, bright background | Comedy, romance, corporate, and clinical horror where brightness itself is the threat | Reads as advertising by default. Break it with one deliberately dark object in frame |
| Low-key | 8:1 or steeper, most of the frame below middle grey | Noir, thriller, interrogation, secrecy | "Generic moody." The cure is naming one specific practical and letting the rest be falloff |
| Chiaroscuro | High ratio with a hard-edged pool and shadows that still hold detail | Period, moral weight, painterly interiors | Baroque candle pastiche. Avoid by keeping the source modern or industrial |
| Flat / uniform | Even ambient across the whole frame, no modeling | Bureaucracy, institutions, surveillance, deadpan comedy | Reads as accidental unless the space itself is designed to be looked at |
| Silhouette | Subject four or more stops under a bright background | Arrival, anonymity, myth, reveal-by-withholding | Sunset-with-arms-raised. Use an ugly background — a doorway, a screen, a fog bank |
| Notan | Two-value graphic design, midtones removed | Animation, graphic thrillers, title sequences | Collapses into flat vector art. Anchor it with a real material and real grain |

Worked, taking the hardest one to do without cliché — a silhouette that is not a sunset:

```text
Wide. She stands in an open freight-elevator doorway. The corridor behind her is lit by
overhead fluorescent tubes and sits about four stops over her; her face and coat carry no
detail at all, only the outline of her shoulders and the bag hanging at her camera-right side.
Foreground floor unlit. No rim, no fill, no sky.
```

The scheme is specified by its stop difference and its background material, not by the word "silhouette", which on its own gets you a person on a hill against an orange sky. In vibe-video: lamps in the corridor, none on her, low ambient, and a copy of the style with `rim: 0`, because the default rim light would draw her edge.

## Color

Palette systems, each with a usable example:

| System | Structure | Concrete example |
|---|---|---|
| Monochrome | One hue across values and saturations | A submarine interior in graduated greens; skin is the only other hue in frame, which is exactly the point |
| Analogous | Two or three adjacent hues | Amber, orange and red in a firelit tavern; the shadows carry the red end, the flame the amber |
| Complementary | Two opposed hues | Sodium-amber street pools against a blue-black sky and blue-black windows |
| Split-complementary | A base plus the two neighbors of its opposite | Warm skin key against cyan and violet neon; softer than a straight complementary and harder to make look automatic |
| Triadic | Three evenly spaced hues | A red exit sign, a green fluorescent corridor, a blue monitor, all present in one wide; only works with strong value separation |

The teal-and-orange trap: it is a complementary scheme where the warm side is exactly skin tone and the cool side is exactly everything else, so it can be applied to any footage without anyone making a design decision. That is why it is everywhere and why it costs nothing and buys nothing. It also destroys color as an information channel — if every scene is warm-skin-against-cool-world, color can no longer tell the audience where they are or how the character is doing. Four alternatives that keep the warm/cool separation but say something:

1. Amber against deep green — sodium light on foliage or painted plaster. Same split, era-locked, and the green side has texture the teal side never has.
2. Warm-neutral skin against desaturated blue-grey — get it by pulling saturation out of the cool side rather than pushing orange into the warm side. Restrained, contemporary, and it leaves headroom to introduce a saturated color later as an event.
3. Magenta against cyan — the neon split. Reads as contemporary night rather than as "a film".
4. Monochrome plus a single reserved accent hue that belongs to one story object. The most information-efficient scheme available: the moment the accent appears, the audience knows what the scene is about.

In vibe-video the `real` style already grades toward cool shadows and warm highlights. To take one of the four routes instead, set the split yourself: `kit.grade({ shadows: [r, g, b], highlights: [r, g, b], sat })`, or `shTint` / `hiTint` in a copy of the style.

A color script moves the palette with the emotional arc instead of applying one look to everything. Worked five-beat script for a short about someone losing a place they belong:

| Beat | Palette | Saturation | Contrast | What the shift says |
|---|---|---|---|---|
| 1. Setup — home interior, evening | Tungsten warm, wood browns, one soft blue window | Mid | 2:1 | This is the baseline the audience will measure everything against |
| 2. Disruption — a caller at the door | Same tungsten, plus one cold blue-white source entering from the doorway | Mid | 4:1 | The outside has a color and it is not this room's color |
| 3. Escalation — the street at night | Sodium amber, saturation pushed | High | 6:1 | The warm from beat 1 has returned corrupted: same hue family, wrong source, no shelter |
| 4. Crisis — a lot, a corridor, an office | Mercury-vapour green; skin desaturated; no warm anywhere in frame | Low on skin, mid on environment | 8:1 | The character's own color has been taken out of the palette |
| 5. Resolution — dawn, outdoors | Overcast blue-grey; one small warm window far in frame | Low overall, one saturated accent | 2:1 | The warm exists again, but small, and at a distance |

Two techniques that hold a color script together:

- Color as character state. Assign each principal one hue and one material (rust-red wool, bottle-green enamel). Track both in the [continuity bible](continuity-bible.md). When the character changes, change what surrounds their hue — do not change the hue itself, because at clip length the audience knows a character by that color, and a costume change reads as a different person.
- Saturation strategy. Pick one of three and hold it: global desaturation with a single saturated object per frame; saturation tracking emotional temperature scene by scene; or saturation as a period marker (older stock reads lower-saturation in the cools and higher in the warms). Mixing two of these looks like a grading accident.

## Grading language

Lift, gamma and gain are shadows, midtones and highlights. In plain terms: lift moves the black point, gamma moves the middle without moving either end, gain moves the white point. What that buys you:

- Lifted (milky) blacks — the darkest part of the frame is grey, not black. Reads photochemical, aged, or nostalgic. Also reduces perceived contrast, so pair with a strong ratio or the image goes limp.
- Crushed blacks — shadow detail clipped to pure black. Reads contemporary and hard. Costs you everything happening in the shadows, which is often the point.
- Rolled-off highlights — bright areas compress instead of clipping. Reads photographic; hard clipping reads video.
- Split tone — the standard is warm highlights with cool shadows. Reverse it (cool highlights, warm shadows) for a look the audience cannot name but reads as unwell.

Looks worth naming in the plan, with the kit's switch where there is one:

| Look | In vibe-video |
|---|---|
| Fine or heavy grain | `grain` |
| Halation (red bloom at bright edges, reads photochemical) | nearest is `bloom`, with a lower `threshold` to widen it |
| Milky lifted blacks / crushed blacks | lower / higher `contrast` |
| Bleach-bypass | low `sat`, high `contrast` |
| Cross-process (cyan shadows, yellow highlights) | `shadows`, `highlights` tints |

All of these are fields of `kit.grade({ … })`. A call replaces the automatic grade of a realistic set, so pass every field you care about.

The stacking warning: use at most two. Three or more average into an undefined haze, the "filter collapse" where every shot looks like the same beige soup. If a shot's key decision is light direction, leave the grade out of that shot and set it once for the scene.

## Worked example: the doorway scene

The control scene the director style modules and [genre-playbooks.md](genre-playbooks.md) share, lit end to end: *a person stands at a closed apartment door holding something they intend to give away, hesitates, and leaves without knocking.*

| Decision | Choice | Why this and not the neighbour |
|---|---|---|
| Time window | Night-for-night, no daylight anywhere in frame | Daylight would make the visit an errand; she does not want to be seen doing this |
| Motivation | One caged bulkhead lamp high on the stairwell wall behind her, plus a warm tungsten strip leaking under the door | Two sources with opposed color and opposed meaning: the corridor she is in, and the room she will not enter |
| Ratio | About 6:1 at the door (two and a half stops), opening to 3:1 as she turns to leave | She is withholding, then stops. The ratio move is the beat |
| Direction | Lamp on the stairwell wall opposite the door, above head height — three-quarter back on the door-facing setups; the door face itself throws nothing | Her face stays mostly shadow while she faces the door and only fills in on the turn |
| Quality and falloff | Small caged source, hard, steep — the stairwell behind her goes black inside two metres | She needs somewhere to disappear to, and the falloff supplies it |
| Grade | Crushed blacks, fine grain. Nothing else | Two descriptors, per the stacking rule above |

The scene lighting invariant goes in the director's book once. No camera-relative word appears in it, which is why it is true for every angle:

```text
Lighting: single caged bulkhead lamp high on the stairwell wall opposite the door, well above
head height, small and hard, cool green-white, shadow side about two and a half stops under,
plus a thin warm tungsten strip spilling under the door onto the concrete. No fill.
Stairwell falls to black within two metres.
```

As lamps, set once after `kit.buildScene` and never moved (here the door is at z = 0 and the stairwell wall at z = 2), with the ambient (`kit.U.uAmb.value`) kept low:

```js
kit.lamp({ pos: [-.5, 2.6, 1.9], dir: [.1, -.5, -.85], cone: 65, color: '#dff2e4', intensity: 7, range: 5, shadow: true });
kit.lamp({ pos: [0, .04, .05], color: '#ffb46b', intensity: .6, range: .8, bulb: false });
```

Shot 2, the MCU of her face at the door, adds only its per-shot line: what the camera should see from here. The lamp is out of frame behind her camera-right shoulder, three-quarter back. A hard edge of light runs down her camera-right cheekbone and jaw, the camera-left half of her face holds no detail, and the warm strip lights only the toes of her shoes.

The reverse, with the camera behind her shoulder looking at the door, is where this scene would normally break. That same lamp is now behind and to the left of camera, so it is no longer a back light at all: it becomes a near-frontal key from camera-left, the back of her coat and the door face carry it, and her body throws a hard shadow across the door toward camera-right. The lamp does not change; only the per-shot line is rewritten. It is derived from the world-anchored fact stored once in the [continuity bible](continuity-bible.md), not from memory of the last shot.

## Before and after

Each pair isolates one decision in a lighting note.

| Decision | Before | After |
|---|---|---|
| Ratio and key direction on a close-up | Tense, dramatic lighting, she looks up slowly | The window is out of frame camera-right; hard daylight strikes the camera-right side of her face and the camera-left side sits about three stops under, holding only the edge of her cheek. No fill. She looks up slowly into the light. Background dark and unlit |
| Night exterior | Moody night street, cinematic atmosphere, he walks toward camera in the rain | Low-pressure sodium street lamps every thirty metres, monochrome amber pools with black gaps between them. No ambient fill. He passes through three pools; his face brightens and goes black three times. Wet asphalt holds the amber reflections |
| Grading restraint | Bleach bypass, heavy grain, halation, crushed blacks, cross-process, teal and orange, an interrogation room | Single fluorescent fixture directly overhead, green-white, near-shadowless, eye sockets dark. Fine grain, crushed blacks. No other grade |
