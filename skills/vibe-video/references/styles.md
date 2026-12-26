# Style presets

A style is only switches on the same scene (`STYLES` in kit.js):

| key | meaning |
|---|---|
| `lowRes` | short side of the render target in px (`0` = native resolution) |
| `smooth` | 1 = bilinear upscale + linear texture filtering; 0 = nearest (chunky pixels) |
| `snap` | 1 = vertices snapped to the low-res pixel grid (PS1 wobble) |
| `affine` | 1 = no perspective correction on UVs (PS1 texture swim) |
| `dither` | 1 = 15-bit colour (31 levels) + 4×4 Bayer dither in post |
| `bands` | 0 = smooth light; 2–4 = cel-shaded light steps |
| `outline` | 1 = inverted-hull black outline on character parts |
| `poseFps` | character pose update rate (0 = every frame) |
| `fog` | `[near, far]` in world units |
| `shadow` | sun shadow strength 0..1 (0 = no shadow pass) |
| `pcf` | shadow softness: 0 hard pixel edge, 1–2 soft |
| `spec` | specular highlight strength |
| `smoothN` | 1 = smooth normals (rounded shading), 0 = faceted |
| `key` / `fill` | sun gain / ambient gain (contrast) |
| `post` | 1 Game Boy, 2 VHS (special colour treatments) |
| `spread` | widens the soft-shadow blur (1 = tight, 3 = very soft) |
| `rim` | rim / back light on characters, 0..1 (default .35, `gameboy` 0): a lit edge plus soft terminator and a warm skin tint, so round bodies read as 3D |
| `ao` | screen-space ambient occlusion: darkens creases, corners, under overhangs (0..1) |
| `bloom` | warm glow around bright areas (sunlit walls, sky, lamps) |
| `dof` | depth of field strength 0..1: the shot's look target stays sharp, nearer and farther things blur (clean .35, soft .6, pastel .5, clay .9 for a miniature look, real .7, noir .6; pixel styles always 0) |
| `filmic` `sat` `contrast` `vig` `grain` `bw` | grading: tone curve, saturation, contrast, vignette, film grain, black & white |
| `shTint` / `hiTint` | `[r,g,b]` multipliers for shadows / highlights (split toning, e.g. teal shadows + warm highlights) |

## Built-in

| preset | lowRes | smooth | snap | affine | dither | bands | outline | poseFps | feel |
|---|---|---|---|---|---|---|---|---|---|
| ps1 | 240 | 0 | 1 | 1 | 1 | 0 | 0 | 15 | wobbly, swimming textures, dithered, 1997 |
| n64 | 240 | 1 | 0 | 0 | 0 | 0 | 0 | 20 | blurry-soft, heavy fog, 1998 |
| toon | 0 | 1 | 0 | 0 | 0 | 3 | 1 | 12 | cartoon explainer, closest to "3D story" Shorts |
| clean | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | modern flat low-poly, soft shadows, light AO and spec |
| real | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | smooth shading, strong soft shadows, AO, bloom, filmic, teal/orange grade |
| soft | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | "SOFT 3D": modern Thai-Shorts render look — faceted models, very soft shadows, AO, light bloom, gentle warm grade |
| pastel | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | low contrast, desaturated, bright fill, faint shadows |
| clay | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 12 | stop-motion claymation: smooth matte, heavy AO, grain, 12 fps poses |
| anime | 0 | 1 | 0 | 0 | 0 | 2 | 1 | 12 | 2-band cel shading, outlines, blue shadows, saturated, bloom |
| noir | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | black & white, hard contrast, grain, vignette |
| gameboy | 160 | 0 | 1 | 0 | 1 | 4 | 0 | 10 | 4 greens (post 1) |
| vhs | 360 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | chroma shift, scanlines, noise (post 2) |

## More presets to add (copy a row, tweak)

- **dreamcast** — `lowRes:480, smooth:1`, fog off, saturated palette.
- **paper/cutout** — `bands:2, outline:1`, characters as billboard rig (characters.md) with paper-texture canvases.
- **noir** — `clean` + post greyscale with contrast curve; hard key light (`uLight` low and from the side).

Post treatments are branches on `uMode` in the post fragment shader (1 Game Boy, 2 VHS); add new ids there instead of a second pass.

## Palette tips

- Fog colour = sky colour = scene `background`; that single colour sets the mood (peach desert noon, `#1b2440` night, `#cfd8e3` snow, `#a8d0a0` forest haze).
- Retro styles only (`ps1`, `n64`, `gameboy`): textures of 16–64 px with 4–8 colours; high-res textures kill that look. Every other style gets full-size PBR materials (`kit.pbrProc`, `parts.M`, `kit.pbr`).
- Night: `buildScene(name, 'night')` dims light and fog; lamps/screens use `mat(c, map, {unlit:true})`, windows `{glow:true}`.

## Light and shadow (all styles)

- One sun (directional, casts a 4096² shadow map with PCF) + hemisphere ambient (sky colour from above, ground bounce from below) + optional specular.
- Time of day = scene variant: `day`, `golden` (low warm sun from behind-left of a camera looking down −z, blue-ish shadow fill, warm haze, clouds lit gold — the look of popular Thai 3D story Shorts), `night` (moon + lit windows), `snow`.
- Outdoor sets get a sky dome (gradient + clouds, stars at night) that follows the camera.
- Output is sRGB-encoded in the post pass, so hex colours in `mat()` / textures appear as authored.
- Each place returns its light (`light: {sun, sunColor, sky, ground}`); `night` swaps to blue moonlight, `snow` brightens the bounce.
- Change it live: `kit.U.uLight.value.set(x,y,z).normalize()`, `kit.U.uSunColor/uSky/uGround.value.set('#hex')`, `kit.U.uDiff/uAmb.value` (lamps against moonlight during a power cut, for example).
- Drama: low sun (y ≈ .4) = long shadows; sun from behind the subject (z < 0 when the camera is at +z) = rim light and shadows towards camera.
- Objects that must not cast (ceilings, glass, light panels): `kit.noCast(mesh)`.
- Shadows cover 60 m ahead of the camera and fade out at the edge; things further off get none (fog hides it).

**Real skies.** `kit.environment(ASSETS.sky)` lights the set from a Poly Haven HDRI: the sun's direction, colour and strength come from the photo, the sky light is the photo's own colours (blue from above, warm bounce from the ground), and the backdrop is the photo. Pick the HDRI for the beat (clear noon, overcast, sunset) instead of hand-tuning `kit.U`; `rotate` turns it to put the sun where the shot needs it. The style still applies on top (toon bands, grain, palette).

## Night, lamps, rain and wet streets

`kit.buildScene(PLACE, 'rain')` is a rainy night: overcast (no moon shadows), very little fill, wet ground, rain with ripples, and the place's own `lamps` (street lamps, one of them the `shadowLamp`, strip lights, a lit window). `'night'` gets the same lamps on dry ground. Best with `style: 'real'` or `'soft'`; it also works in PS1, toon and the rest.

**Lamps.** `kit.lamp({ pos, color, intensity, range, dir, cone, shadow, bulb, beam })`, up to 8. Light falls off with distance squared inside `range`; `dir` + `cone` (degrees) make a spot with a soft edge; `shadow: true` (one lamp) casts real shadows from the bulb, replacing the sun's/moon's shadow; `bulb` draws the glowing bulb (on by default); `beam: 0–1` shows the light shaft in the fog or rain. Rough intensities: street lamp 20–30 (7 m up), shop strip light 5–8, window or phone screen 1–3. `kit.lamps` lists them; change fields then `kit.updateLamps()`. `kit.clearLamps()` removes all (`buildScene` does it too).

**Wet ground.** `kit.wet({ amount, puddles, ripples })` (`kit.wet(false)` to dry). Street-level floors get darker and glossy, puddles (`puddles` 0–1) become mirrors, and rain rings ripple across them (`ripples`). Reflections are real: the scene, characters included, is rendered mirrored each frame (about 12% slower renders). A low camera sees the strongest reflections (fresnel), as in real rainy streets; from above they fade.

**Lighting night scenes like a film:**
1. **Light the actors on purpose.** A night set lights the street, not the faces: put the character under or beside a lamp, or add a `kit.lamp` near them as the key (a shop window, a phone, a sign). A face exactly under a lamp gets a dark top-light (a cap brim hides it); a lamp to the side reads better.
2. **Lamps should dominate.** If the ambient fill is close to the lamp's light, shadows disappear. The night variants keep the fill low for that reason.
3. **Shoot low for reflections.** Puddle-level cameras (0.3 m) see lamps mirrored in the street; that's what sells "wet".
4. **Keep parked cars out of the lens.** Leave the camera's lane clear when you place them.
5. **Shadows on wet ground are softer** (the dark surface and its reflections cut the contrast); dry `night` shows them strongly.

Example: `assets/example-rain.src.html` (puddle-level walk under the lamps, side-lit close shot, crane up).
