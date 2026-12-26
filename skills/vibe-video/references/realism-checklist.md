# Realism checklist: the standard every new clip is held to

This is the one list for looking at frames: `/clip`, `vibe-video`, `set-builder` and `clip-reviewer` all use it.

## Look at the shots

Before the techniques, on the contact sheet:

- the subject is in frame, lit and readable in a second; nothing black, blown out or hidden by a wall, a car or a pole;
- the peak is plainly the biggest moment and quiet shots are quiet; every link of an event chain can be seen;
- captions are clear of faces and of the platform's buttons;
- the same people face the same way across cuts, and `check.py` says `framing: ok` (or the break is marked on purpose);
- fire, smoke, dust and sparks move: look at 6-10 frames 0.1-0.2 s apart. Flames lick and tear, smoke rolls and leans with the wind, sparks arc and go out, dust runs out low and settles;
- nobody snaps from one pose to another, slides on the floor or stands frozen while others act.

## The 15 techniques

There is no example scene to match: a clip is good enough when these are **visible in its own frames**, at the size of a phone. `/clip` plans against the list, `set-builder` builds against it and `clip-reviewer` marks the finished frames with it.

Give every item one of three marks, with the shot it was seen in:

- **seen**: you can point at it in a frame (`t=4.2 s, moss on the north side of the wall`). Having called the function is not enough.
- **not here**: the place has nothing it applies to (no water, no bare ground or wind indoors), or the style can't draw it (see below). Say which in a few words.
- **missing**: it applies and can't be seen. That is a fix, not a note.

## What must be seen

A clip ships with nothing missing among these. The rest are marked too, but only count where the place and the style have them.

| Style | Everywhere | Also outdoors |
|---|---|---|
| `real` (the default) | 2, 4, 5, 6, 7, 13, 14, 15 | 1 |
| `noir` | the same, with 13 "not here" (black and white) and 15 read as clear steps from black to white | 1 |
| `soft`, `clean`, `pastel`, `clay` | 2, 4, 7, 14, 15 | 1 |
| `toon`, `anime` | 2, 4, 15 | 1 |
| `ps1`, `n64`, `gameboy`, `vhs` | 2, 4, 15 | 1 |

Outdoors is any place with ground, earth or rock in shot; a room, a shop or a car is not. An indoor clip that looks out on a garden needs 1 for the part that is seen.

| # | Technique | What the frame must show | How in the kit |
|---|---|---|---|
| 1 | **Noise displacement** | ground, rock and earth that rise, dip and break; no table-flat floor outdoors, no ruler-straight edge | move the vertices of `kit.plane(…, [segX, segZ])`; `kit.rock({ rough, strata })` |
| 2 | **Procedural modelling** | things assembled from their real pieces: a chair has legs, a back and a seat; a roof has its sheets or tiles | `kit.parts`: `R` `C` `L` `B` `loft` `blob` put together in a `proto`; `kit.subsurf`, `kit.softBox` |
| 3 | **Fractal branching** | trees whose trunk splits into boughs, twigs and leaves; no cone or ball on a stick | `kit.foliage({ kind: 'tree', seed })`, several seeds |
| 4 | **Instancing** | plenty: leaves, grass, stones, bottles, tiles by the hundred, each turned, sized or tinted a little differently | `parts.builder().use(…)` in a loop, `kit.foliage`, `kit.undergrowth` |
| 5 | **PBR materials** | wood, stone, metal, cloth and plaster that can be told apart with the colour removed | `parts.M(kind, colour, …)`, `kit.pbrProc`, CC0 textures through `kit.pbr` |
| 6 | **Weathering** | age where age collects: chipped and peeling paint, rust under bolts, rain runs under sills, moss on the shaded side, worn floor where people walk | `peel` + `peelColor`, `weather`, `moss`, `damp`, `vary`; `parts.grime(b, 'stain' \| 'crack' \| 'tyre' \| 'run', …)` |
| 7 | **Ambient occlusion** | things sit on the ground and in their corners: soft dark under furniture, eaves and stones | the `real` style's own AO; `kit.shade` and `parts.grime` under big things |
| 8 | **Water refraction** | the bed, stones or fish bend under the ripples | `kit.clearWater`; for wet streets `kit.wet`, for a far or night mirror `kit.pool` |
| 9 | **Caustics** | nets of light moving on the bottom of sunlit water | `kit.clearWater({ caustics })` |
| 10 | **Subsurface scattering** | leaves, petals, paper lamps and curtains glow with the light behind them | `mat(…, { thin, thinColor })`; put the sun or a lamp behind them in at least one shot |
| 11 | **Wind** | branches, grass, cloth and cables move, something loose drifts | `sway`, `flutter`, `kit.ambience({ wind, leaves })`, `kit.petals`; smoke, fire and dust from `kit.vfx` lean with the same wind |
| 12 | **Volumetric light** | a shaft you can see in the air, with dust in it, where there is a gap for it to come through | `kit.air.beams`, `kit.air.motes`, `kit.air.puffs`, `kit.air.halo` |
| 13 | **Global illumination** | colour from the wall, floor or tree on whatever stands beside it; shade is tinted, never plain grey | `kit.gi({ min, max, step })` after the place, style and lamps are ready |
| 14 | **Depth of field** | the subject sharp, something soft in front of it or behind it; wide opening shots stay sharp | per shot `dof` and `focus`, a near object at the edge of the frame |
| 15 | **Colour grading** | one palette: warm light against cooler shade (or the reverse, on purpose), black that still holds detail | the `real` style grades by itself; `kit.grade({ shadows, highlights, … })` to push it |

## Faults that send a frame back

- **A box.** Any wall, prop, vehicle, tree or cloud that reads as a cube, a cone or a cylinder with hard edges.
- **An empty map.** More than about 3 m of bare ground in shot, a horizon with nothing on it, a wall with nothing against it.
- **A toy among real things.** A person with a pixel face, facets or box hands (rig `block`, `psx`, `paper`, or `look: 'pixel'`) in a realistic place, or a person whose size is wrong: next to a 2.1 m door an adult's head is about 40 cm below the top.
- **Flat colour.** A surface that is one even tone from edge to edge.
- **An old effect.** Hard cones for light beams, square particles, round cotton-ball puffs, a flat white flash over the whole picture, pixel textures, a black cartoon outline.
- **An effect that doesn't move.** Fire that only flickers in brightness, smoke that slides up as one piece, sparks that fade in mid-air, dust that hangs as balls. Look at 6-10 frames 0.1-0.2 s apart. Its techniques in the list above are 4 (plenty), 10 (light through smoke), 11 (leans with the wind), 12 (soft where it meets things), 13 (its light on the surroundings) and 15.
- **Something floating.** A gap or a missing contact shadow between a thing and what it stands on.
- **A place seen before.** The same layout, landmark things or palette as another recent clip of this person (their earlier place cards).

A style asked for by name excuses only what that style is made of:

- `ps1`, `n64`, `gameboy`, `vhs`: a box, a toy among real things (the size still counts), flat colour, pixel textures and square particles.
- `toon`, `anime`: flat colour and the black outline. `clean`, `clay`, `pastel`, `soft`: flat colour.

An empty map, a wrong size, an effect that doesn't move, something floating and a place seen before are faults in every style.
