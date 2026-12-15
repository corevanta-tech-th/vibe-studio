# Characters

All rigs are built by `kit.makeCharacter({rig})` and share joint names, so every pose works on every rig. Face +z. Auto-scaled to 2.5 units tall.

## Rig types

| rig | build | best for |
|---|---|---|
| block | boxes for head/torso/limbs, one joint per limb (no elbows/knees) | Minecraft-ish, fastest |
| chibi | sphere head (10×8), egg body = sphere scaled (1, 1.25, 0.82), 6-sided cylinder limbs, sphere hands/feet; hips at 0.95, head ≈ 40% of height | cute mascots, matches "round-head story" clips |
| human | template: pelvis, chest (cyl 0.23→0.165, depth 0.62), neck, oval head, shoulder→elbow→hand, hip→knee→boot; ~7.5 heads; `hero.scale 1.35` | PS1 survival-horror / MGS look, realistic stories |
| psx | low-poly skinned GLB base mesh (`body: 'male'` or `'female'`, from `assets/models/psx-*.glb`) re-posed with its limbs down and skinned to the kit joints with the model's own weights (one mesh that bends at shoulders, elbows, hips and knees; skinning runs in the kit shader, so every style, shadow and reflection works; no `outline` in toon/anime); parts coloured from `skin` `hair` `topColor` `sleeve` `pants` `shoes` (no texture), kit face on a card on the front of the head; `hat` defaults to `none` | PS1 / PSX look with real body shapes, male and female |
| paper | flat cut-out puppet: disc head with black rim, egg body disc, stick limbs; unlit; turns to camera every frame; forward swings become in-plane | exact cartoon look of 2D-in-3D Shorts |

## Adding another GLB base mesh (rig `psx`)

Drop `<name>.glb` into `assets/models/`; `build.py` embeds every model there, and `makeCharacter({ rig: 'psx', body: '<suffix>' })` loads `psx-<suffix>`. The cutter expects one skin with bones named like `pelvis spine_01 spine_02 neck head clavicle_l upper_arm_l lower_arm_l hand_l thigh_l calf_l foot_l` (+ `_r`, a trailing `_NN` is ignored), any T- or A-pose and any unit: it stands the model on y = 0, scales it to 1.8, turns it to face +z, swings the limbs straight down and moves each bone's weights to the kit joint it maps to. Other skeletons (Mixamo names) need a name map added to `KEY` in `meshModel()`. Credit CC-BY models in `assets/models/LICENSE.txt` and in the clip's credits.

## Human proportions (units before auto-scale)

- hips y 0.96 · thigh 0.44 · shin 0.43 · boot 0.08
- spine joint +0.10 · chest 0.52 tall · shoulders x ±0.25 at +0.50 · upper arm 0.29 · forearm 0.26 · hand 0.10
- neck +0.57 · head pivot +0.60 · head radius 0.11 scaled (0.92, 1.18, 1.02)
- Female: shoulders ±0.21, chest top radius 0.20, hips/pelvis radius 0.18. Kid: scale 0.7 and head radius 0.14.
- Outfits are options: `top` (vest shirt suit hoodie), colours, `hat` (hard cowboy cap none), `moustache`, `belly`.

## Faces

Drawn once on a 16×16 grid by `drawFace()`; human/chibi get it wrapped onto a 64×32 sphere texture (front block x 8–24, hair on top/back), block/paper get it flat. Kinds: idle smug happy laugh shocked angry (redder skin) sad think wink, built from layers (brow × eyes × mouth). Switch with `rig.face(kind)`; eyes blink on their own, `rig.look(dx)` moves pupils, `rig.talk(true)` (or a `{who}` caption) runs lip-sync. Gag extras: purple angry = pass `angrySkin: '#a874e0'`; comic steam = two small white spheres beside the head scaling 0→1.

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

Changing pose over time: `rig.act(T, [[t, pose, face?], …], { mass })` or a keyed `pose` channel — both blend with weight (references/animation.md "Pose changes with weight"); never switch with a bare `if (T > t) rig.pose(...)`. Held props: `rig.carry(prop, { use: 'look' | 'show' | 'call' | 'side' })`. Custom moves: call `rig.pose(base, t)` then set joint rotations yourself. For complex actions write keyframes `[{t, joint:{x,y,z}}]` and interpolate; past ~6 distinct actions consider a Mixamo GLB (`GLTFLoader` + `AnimationMixer.setTime(t)`).
