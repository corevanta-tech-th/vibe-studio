# Camera and composition

Write shots as `shot: {...}` instead of `cam`/`look` numbers. The kit frames the named rig every frame (it follows the rig as it moves) and applies the rules below. Use `cam`/`look` only for set pieces with no character (a sign, the sky, an explosion seen from far away).

```js
{ t: [2.6, 3.8], shot: { size: 'mcu', on: 'hero', angle: 'low', side: 40, lens: 50, move: 'push' }, caps: [...] }
```

| key | values | what it does |
|---|---|---|
| `size` | `ews` `ws` `fs` `mls` `ms` `mcu` `cu` `ecu` `two` `ots`, or a number (frame height ÷ rig height) | how much of the body is in frame. The cut lines come from the rig's own anatomy, so chibi heads work too: ms = waist, mcu = chest, cu = shoulders, ecu = the eye band |
| `on` | rig name, or `['a', 'b']` | the subject. With two names, both fit with a margin (a two-shot) |
| `over` | rig name (with `size: 'ots'`) | over the shoulder: the camera sits behind and beside this rig's head |
| `angle` | `eye` `low` `high` `bird` `worm` `ground`, or degrees (+ looks down) | camera height. Low makes the subject strong; high makes it small or vulnerable |
| `side` | degrees around the subject from where it faces: 0 front, 25 (default), 35–45 for 3/4, 90 profile, 160 from behind | screen direction. `side` is measured from each subject's own facing, so for two characters **facing each other** the 180° rule needs **opposite signs** (hero `35`, partner `-35`); the lint checks the real camera positions |
| `lens` | mm, or `[from, to]` | 24 = wide (deep space, close-up distortion, fast moves), 35 ≈ the default 55° view, 50 = natural, 85 = flattering close-ups with a compressed background. `[24, 70]` = dolly zoom: the framing holds while the background warps |
| `move` | `static` `push` `pull` `truck` `crane` `orbit` (+ `amount`) | slow push = tension or a realisation; pull = isolation or a reveal; orbit = a big moment; crane = scale or a reveal |
| `roll` | degrees, or `[a, b]` | Dutch angle (unease, chaos). 10–20° is enough |
| `room` | 1 (default), 0 off, 1.5 more, `'short'` or a negative number | look room: the subject is moved away from the side it faces. `'short'` = short-sided (see below) |
| `eyes` | 0–1 from the top | eye line override. Defaults: 1/3 (MS, MLS, OTS), .32 (MCU), .28 (CU, forehead cropped) |
| `protect` | `'9:16'`, `'4:5'`, … | center-safe for this shot (see Aspect ratios); `?protect=9:16` or `kit.run({ protect })` sets it for every shot |
| `jump` / `cross` / `match` | `true` / `true` / `false` | silence the lint on purpose: `jump` = a deliberate jump cut, `cross` = a deliberate jump over the 180° line, `match: false` = a reverse shot that changes size or lens on purpose |
| `height` | world y | fixes the camera height |
| `avoid` | `true` (default) | swings 25–80° around the subject if a tree, wall or the other character hides anyone (toward the side the shot already chose first, so it keeps the 180° line), and moves in front of the blocker only as a last resort |

Shot-level keys still work: `scene: true` (a new scene: the 180° lint starts over), `whip`, `shake`, `fadeIn`/`fadeOut`, `black: true` (no picture, the sound and captions go on; a `fadeOut` takes the sound with it), `dof`/`focus`/`rack` (the focus defaults to the `on` rig), plus `lens`, `fov` and `roll` on plain `cam`/`look` shots.

Check composition with `?guides=1`. It draws the rule-of-thirds grid, red bands where the platform puts its UI for the current aspect (9:16 Shorts/Reels/TikTok: 108 px top, 320 px bottom, 120 px right, 60 px left of 1080×1920 · 1:1 and 4:5 feed: 5% margin + bottom 12% · 16:9: 5% title-safe margin + bottom 15% for player controls) and, with `protect`, the protected strip in yellow. Example: `assets/example-shots.src.html` is a reel of every shot type.

## Rules the kit applies (and the reasons)

- **Rule of thirds and eyes on the upper third.** In a medium shot the eyes sit on the top third line. Too little headroom feels cramped; too much makes the subject weak.
- **Headroom shrinks as the shot gets closer.** MS / MLS / MCU / OTS always keep the whole head plus air (a guard widens the frame if a big chibi head would be cut); a CU puts the eyes a little higher and may crop the forehead, but keeps half the head above the eyes; an ECU crops freely. Deliberate moves (`push`) may still tighten past this.
- **Look room and lead room.** Leave more space in front of where a character looks or moves than behind it. The kit shifts the subject a sixth of the frame width away from the side it faces.
- **180° rule.** Imagine a line through the two characters and keep every camera on one side of it, so that screen directions stay consistent across cuts. With `shot:`, `side` is relative to each subject's facing: two characters facing each other stay on one side of the line with opposite signs (`35` on one, `-35` on the other); two characters facing the same way (walking side by side) use the same sign. Don't trust the sign by eye: the lint measures where each camera really is. To cross on purpose, cut to a **buffer shot on the line** (`side: 0`) first, so the viewer sees the change of viewpoint, or mark the shot `cross: true` (deliberate disorientation).
- **30° rule.** When you cut back to the same subject at the same size, move the camera at least 30° (`side`), or change the size. Anything less reads as a jump cut.
- **Stage conversations with room for the camera.** Put the line between the characters along open space (along a street, not facing a wall) so every camera has somewhere to stand on the chosen side.
- **Eyeline match.** In shot / reverse shot (singles of the two speakers, back to back) keep the size, the camera height (`angle`) and the lens the same, with mirrored `side` values (35 / −35 when they face each other), so the two looks meet. Change one of them only when the change is the point (one character dominates: lower the angle on them).
- **Short siding (a deliberate break).** `room: 'short'` puts the face near the edge it looks toward and leaves the space behind the head: the character is trapped, cornered or urgent. Use it for a beat, never as the default.
- **The kit checks the first three.** On load the page poses itself at the middle of every shot and measures the real camera and character positions (so raw-`cam` shots and moving characters count too), then logs `[vibe-lint]` warnings for 30°, 180° and eyeline problems in composed shots, and `check.py` prints them under `framing:`. Fix them or mark them `jump` / `cross` / `match: false` / `scene`; a demo reel can turn the lint off with `kit.run({ lint: false })`.
- **Safe zones.** On 9:16 social video the UI covers the top strip, a tall bottom band (captions, buttons) and a right column (like, comment, share). Keep faces and captions in the middle. The examples put captions at 70% of the height on 9:16, 80% on 1:1 / 4:5 and 83% on 16:9 (the lower third), above the platform UI.

## Aspect ratios

Render any page at `--aspect 9:16 | 4:5 | 1:1 | 16:9` (render.py and check.py). The camera, the framing maths and the guides follow the frame; the example pages move captions by CSS `aspect-ratio` queries.

- **9:16 (Shorts, Reels, TikTok): stack, don't spread.** Keep the subject in the middle band (about 30–70% of the height), build depth front to back instead of side to side, and let the kit's width fit do its job (an MCU of a chibi can show the whole body).
- **4:5 and 1:1 (feed posts): faces.** Square suits close-ups and single characters; a central composition is fine here. Wide vistas lose their scale, so keep the shot that shows the place close too, and don't open on it.
- **16:9 (YouTube, TV): use the width.** Put two characters in one frame instead of cutting between singles, give look room generously (a third of the frame), and lead the eye with horizontal lines (roads, pipes, shop fronts). Wide shots read better here than anywhere else.
- **One shoot, several ratios (center-safe).** `?protect=9:16` composes every shot inside a 9:16 strip in the middle of a wider frame, so the same page renders a 16:9 hero and a 9:16 cut without losing the subject. The width fit and look room use the strip; the yellow box in `?guides=1` shows it. Keep key props inside the strip too.

## Choosing shots (story)

- **Open close, go wide later.** In a vertical clip the first frame is an MCU or closer (or one odd object, big), lit and already moving: a wide reads as an empty set on a phone. Show where people are with the WS / EWS from the second or third shot on, once there is a question to hold the viewer. Then size follows the emotion (MS → MCU → CU), and a wide resets it. Opening on a wide is for 16:9, or for a wide that holds the odd thing itself (director's `references/hooks.md`).
- Angles carry power: eye level is neutral, low means strong or threatening, high means small or exposed, and a Dutch angle means something is wrong.
- Lenses carry intimacy: a wide lens close up feels in-your-face and comic, while a long lens (85 mm) isolates a face against a soft, compressed background. Pair it with depth of field.
- Movement needs a motive: follow a character, reveal something, or push in on a realisation. Unmotivated movement on every shot loses its effect. Whip pans add energy between beats.
- For a conversation, use a two-shot, then OTS / reverse OTS or singles at the same size; when they face each other the singles take mirrored `side` values (35 / −35).
- For action, show the anticipation (wind-up) and the impact in a shot that already holds the target, and change angle right after a big hit. Hit-stop and VFX do the rest.

## Shots per clip (Shorts)

Use about 6-10 shots in 15-20 s, 1.5-3 s each; a quiet scene or a held peak may run to 4 s. The first shot must read in under a second: one subject, big, centred in the safe zone. The last shot holds about half a second longer for the punchline.

Sources: [LibreTexts — Video Composition](https://human.libretexts.org/Courses/City_College_of_San_Francisco/Video_Production_Handbook_I/08:_Video_Aesthetics/8.05:_Video_Composition) · [UNC — Video Concepts](https://guides.lib.unc.edu/media-design-center/video-concepts) · [No Film School — composition rules](https://nofilmschool.com/2017/12/how-bypass-5-common-composition-rules-filmmaking) · [B&H — shot types](https://www.bhphotovideo.com/explora/video/tips-and-solutions/filmmaking-101-camera-shot-types) · [Adobe — shots and angles](https://www.adobe.com/vn_en/creativecloud/video/discover/types-of-shots-in-films.html) · [PremiumBeat — focal lengths](https://www.premiumbeat.com/blog/various-focal-lengths-for-images/) · [Videomaker — lens compression](https://www.videomaker.com/how-to/shooting/composition/what-is-lens-compression/) · [In Depth Cine — camera moves](https://www.indepthcine.com/videos/4-camera-moves-every-filmmaker-needs-to-know) · [No Film School — shot sizes and emotion](https://nofilmschool.com/2016/12/watch-beginners-guide-camera-angles-and-shot-sizes) · [PostPlanify — safe zones 2026](https://postplanify.com/blog/social-media-safe-zones-2026-complete-guide) · [Wikipedia — 180-degree rule](https://en.wikipedia.org/wiki/180-degree_rule) · [Wikipedia — headroom](https://en.wikipedia.org/wiki/Headroom_(photographic_framing)) · [UVM — 30° rule, shot/reverse shot](https://site.uvm.edu/tutortips/?p=3043) · [Melies — short siding](https://melies.co/cinematic-techniques/composition/short-siding) · [Videomaker — composing for 16:9](https://www.videomaker.com/article/12985-composition-tips-for-169) · [Adobe — aspect ratio](https://www.adobe.com/uk/creativecloud/video/discover/aspect-ratio.html) · [TV Technology — dual framing 9:16 / 16:9](https://www.tvtechnology.com/features/going-vertical-resistance-is-futile)
