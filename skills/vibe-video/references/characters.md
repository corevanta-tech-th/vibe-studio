# Characters

All rigs are built by `kit.makeCharacter({rig})` and share joint names, so every pose works on every rig. Face +z. Scaled to `height`: 1.7 m by default in a place that returns `real: true`, 2.5 units in a retro one.

## Rig types

| rig | build | best for |
|---|---|---|
| block | boxes for head/torso/limbs, one joint per limb (no elbows/knees) | Minecraft-ish, fastest |
| chibi | smooth sphere head (40×30), smooth egg body = sphere scaled (1, 1.15, 0.85), rounded capsule limbs, round hands/feet, all with smooth normals in every style (a soft 3D toy, not facets); hips at 0.56, head ≈ 40% of height | cute mascots, matches "round-head story" clips |
| human | the default. In smooth styles one skinned body with rounded shoulders, hands with fingers, shoes, cloth with folds, hair and a sculpted head with a drawn face; in pixel styles the faceted template: pelvis, chest (cyl 0.23→0.165, depth 0.62), neck, oval head, shoulder→elbow→hand, hip→knee→boot; ~7.5 heads; `hero.scale 1.35` | PS1 survival-horror / MGS look, realistic stories |
| psx | low-poly skinned GLB base mesh (`body: 'male'` or `'female'`, from `assets/models/psx-*.glb`) re-posed with its limbs down and skinned to the kit joints with the model's own weights (one mesh that bends at shoulders, elbows, hips and knees; skinning runs in the kit shader, so every style, shadow and reflection works; no `outline` in toon/anime); parts coloured from `skin` `hair` `topColor` `sleeve` `pants` `shoes` (no texture), kit face on a card on the front of the head; `hat` defaults to `none` | PS1 / PSX look with real body shapes, male and female |
| paper | flat cut-out puppet: disc head with black rim, egg body disc, stick limbs; unlit; turns to camera every frame; forward swings become in-plane | exact cartoon look of 2D-in-3D Shorts |

## Two looks on one rig

`human` and `chibi` are drawn in one of two ways on the same joints, so poses, IK, `carry`, walking, blinking, looks and lip-sync are identical:

| look | styles | what it is |
|---|---|---|
| **smooth** (`assets/people.js`) | `real` `anime` `pastel` `clay` `noir` | no hard edges and no pixels: smooth skin, drawn eyes, brows and lips, cloth texture with seams and folds. This is what a new clip gets |
| **pixel** | `ps1` `n64` `gameboy` `vhs` `toon` `clean` `soft` | the faceted body, 16×16 face and clothes these styles are made of |

`makeCharacter({ look: 'smooth' })` gives the smooth one in any style (for example a `soft` clip without pixels), `look: 'pixel'` the other. `block`, `paper` and `psx` have only their retro look: in a realistic clip they are a fault unless the person asked for them by name. The smooth people are stylised, like a good animated film, not photographs. For a real modelled person use `kit.actor` below.

## Adding another GLB base mesh (rig `psx`)

Drop `<name>.glb` into `assets/models/`; `build.py` embeds every model there, and `makeCharacter({ rig: 'psx', body: '<suffix>' })` loads `psx-<suffix>`. The cutter expects one skin with bones named like `pelvis spine_01 spine_02 neck head clavicle_l upper_arm_l lower_arm_l hand_l thigh_l calf_l foot_l` (+ `_r`, a trailing `_NN` is ignored), any T- or A-pose and any unit: it stands the model on y = 0, scales it to 1.8, turns it to face +z, swings the limbs straight down and moves each bone's weights to the kit joint it maps to. Other skeletons (Mixamo names) need a name map added to `KEY` in `meshModel()`. Credit CC-BY models in `assets/models/LICENSE.txt` and in the clip's credits.

## CC0 characters (rigged, animated GLB: Quaternius, Kenney, …) — `kit.actor`

For real modelled people and creatures with their own animation clips, import a rigged pack once and drive it with `kit.actor`. The files stay in the asset cache (`VIBE_ASSET_CACHE`), never in the repo.

1. Download the pack's **glTF / GLB** version yourself (these packs have no download API). CC0 packs that fit: Quaternius *Universal Base Characters* (bodies, glTF) + *Universal Animation Library* (120+ clips on the same rig, GLB), Kenney *Animated Characters*. Check the pack's own page says CC0 before you use it.
2. Import it (a zip, a folder or one file; FBX/OBJ/Blend files are skipped, static props too):
   ```
   python3 scripts/cc0.py import-character ~/Downloads/UBC_glTF.zip --source "Quaternius Universal Base Characters"
   python3 scripts/cc0.py import-character ~/Downloads/UAL_GLB.zip --source "Quaternius Universal Animation Library"
   python3 scripts/cc0.py characters        # names, bones, clips and the guessed idle/walk/talk clips
   ```
   `--licence` records another licence (default CC0); `build.py` then writes it into `<page>.credits.txt` and warns that the list must stay with the clip.
3. Use it in a page:
   ```js
   // names and clip names as `cc0.py characters` lists them (these are examples)
   const ASSETS = /*@ASSETS*/{"mali": "char:superhero-female", "moves": "char:ual1-standard"};
   const mali = kit.actor(ASSETS.mali, { anims: ASSETS.moves, name: 'Mali', at: [0, 2], yaw: Math.PI,
     clips: { idle: 'Idle_Loop', walk: 'Walk_Loop', talk: 'Talking_Loop' },        // optional: unmapped keys are guessed by name
     act: [[0, 'idle'], [2, 'walk'], [5, 'idle']] });                              // optional: posed every frame by kit.render
   // or pose it yourself each frame: mali.act(T, [[0, 'idle'], [2, 'walk']]) · mali.pose(T, 'wave', 3)
   // move it like a rig: mali.root.position.x = kit.keys(…)(T)
   ```

How it maps to the kit:

- **Clips → keys.** `idle walk run talk wave sit jump point yes no dance die` resolve to clip names by `clips:` first, then by name (shortest match, `*_Loop` preferred, variants like turn / carry / gun / crouch last). A key with no clip warns `[vibe-assets]` and holds the rest pose. Any clip name works as a key too (`mali.pose(T, 'Sword_Attack')`).
- **Animation files.** `anims:` takes one or more `char:` assets; their clips drive this skeleton by bone name (prefixes such as `mixamorig:` or `Armature|` are ignored), so a separate animation library works on bodies with the same rig.
- **Crossfades.** `act(T, steps)` is stateless (scrubbing and rendering give the same frame), blends `blend` seconds (0.25) between steps and loops each clip. `inPlace` (default on) drops the walk's root motion, so you move `actor.root` yourself.
- **Talking.** `name:` lets `{who}` captions and voices play its `talk` clip while it idles; with no talk clip the head nods with the voice level.
- **Shots.** `on: 'Mali'` frames it like a rig (head and hips bones are found by name). It has no kit face: pick packs with modelled faces, and use clips for expression.
- **Looks.** Skinning runs on the CPU into ordinary meshes with kit materials, so every style, shadow and outline works; `poseFps` steps the animation like the kit rigs. Models face +z and are scaled to `height` (1.7 m in a `real: true` place, else 2.5) with their feet on y = 0. CPU skinning costs time per vertex, so low-poly packs render fastest.

## Human proportions (units before auto-scale)

- hips y 0.96 · thigh 0.44 · shin 0.43 · boot 0.08
- spine joint +0.10 · chest 0.52 tall · shoulders x ±0.25 at +0.50 · upper arm 0.29 · forearm 0.26 · hand 0.10
- neck +0.57 · head pivot +0.60 · head radius 0.11 scaled (0.92, 1.18, 1.02)
- Female: shoulders ±0.21, chest top radius 0.20, hips/pelvis radius 0.18. Kid: scale 0.7 and head radius 0.14.
- Outfits are options: `top` (vest shirt suit hoodie, anything else = plain), `sleeves`, colours, `hat` (hard cowboy cap none), `moustache`, `belly`.

## Faces

The smooth look draws the same kinds, mouths, blinks and look directions as vectors at 1024 px (`people.js` `drawSmooth()`), on a head with a real nose, sockets and lips. The pixel look: drawn once on a 16×16 grid by `drawFace()`; human/chibi get it wrapped onto a 64×32 sphere texture (front block x 8–24, hair on top/back), block/paper get it flat. Kinds: idle smug happy laugh shocked angry (redder skin) sad think wink, built from layers (brow × eyes × mouth). Switch with `rig.face(kind)`; eyes blink on their own, `rig.look(dx)` moves pupils, `rig.talk(true)` (or a `{who}` caption) runs lip-sync. Gag extras: purple angry = pass `angrySkin: '#a874e0'`; comic steam = two small white spheres beside the head scaling 0→1.

## Poses — implemented in kit `pose()` (t quantised by style `poseFps`)

```
walk:  w=t*6, s=sin(w), c=cos(w)
  hipL.x=-s*.45  hipR.x= s*.45
  kneeL.x=.08+max(0, c)*.85   kneeR.x=.08+max(0,-c)*.85
  shL.x= s*.4   shR.x=-s*.4   elbow.x=-(.25+max(0,±s)*.35)
  hips.y=.96-|s|*.025   torso.y=s*.12   hips.rotY=-s*.06
run:   w=t*10, thigh ±.9, knee .2+max(0,c)*1.4, elbow -1.3 fixed, shoulder ±.8, torso lean x=.25, bob |s|*.06
idle:  contrapposto (weight on one leg, hip tilt), breathing chest, slow sway; head.rotY=sin(t*.7)*.15
point: shR.x=-1.45, shR.z=.15, elbowR.x=0 → hold
laugh: torso.x=-.15+sin(t*18)*.05, head.x=-.3, shL/R.x=-.3, face=happy
angry: head.z=sin(t*40)*.04, fists up shL/R.x=-.6, elbows -1.6
fall:  over 0.6 s rotate hero.x 0→-1.5 (onto back), hips.y→.2, limbs spread sh.z ±1.2
```

Changing pose over time: `rig.act(T, [[t, pose, face?], …], { mass })` or a keyed `pose` channel — both blend with weight (references/animation.md "Pose changes with weight"); never switch with a bare `if (T > t) rig.pose(...)`. Held props: `rig.carry(prop, { use: 'look' | 'show' | 'call' | 'side' })`. Custom moves: call `rig.pose(base, t)` then set joint rotations yourself. For complex actions write keyframes `[{t, joint:{x,y,z}}]` and interpolate; for a character with many different actions use an imported one with its own clips ("CC0 characters" above, `kit.actor`), never three.js's `GLTFLoader`: it is not in the page.
