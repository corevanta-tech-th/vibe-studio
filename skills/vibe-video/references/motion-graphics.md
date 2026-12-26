# Motion graphics in Vibe Studio

For explainers, launches and short videos built from moving type, Thai kinetic captions, orbit cameras and match cuts. A logo animation, a 2D canvas piece or a Blender scene belongs to the animation-director skill.

## Order of work

1. Pick the subject, outcome and visual style from the brief. For stories keep the character as the focus. For product videos anchor each shot on a real feature or result.
2. Plan the first readable frame, key actions in seconds, shared object across cuts, sound cues and closing hold. Align words to available voice timing.
3. Choose one [motion personality](motion-personality.md) from the brief (playful, premium, corporate, energetic) and set it once with `kit.run({motion})`. Keep all motion a function of frame time: no CSS timers, no incremental updates.
4. Before rendering, run the seven-question check in the motion personality reference on the draft.
5. Build and render like any other clip. Keep the project's own logo, audio and privacy rules. Look at the exported video and say what was only checked in the preview.

For style exploration and beat planning: [Awesome Claude gallery](https://awesomeclaude.ai/claude-motion-graphics) and [its skill](https://awesomeclaude.ai/claude-motion-graphics-skill.md). Use original scenes and authorized assets.

## Setting up the page

Start with [the vertical example](../assets/example-motion.src.html). Build using the normal vibe-video build script. Use a literal `const DUR = 6.5;` and `kit.run({duration:DUR,frame})` for compatibility with older renderers. All times are absolute seconds. Use one motion cue per beat and leave a hold after each reveal.

## Motion library

`const m = kit.motion;` gives access to pure, seekable presets. Sample `m.pose('stamp', t, 1.8, .32)` for x, y, scale, rotation in degrees and opacity. Apply all values to the starting transform each frame. Choose rise for a title, pop for an emphasis, whip for an entrance, stamp for confirmation or fade for quiet transitions. Set `kit.state.calm=true` for reduced motion.

Pick one motion personality for the whole video with `kit.run({…, motion:'premium'})` (playful, premium, corporate or energetic). Then `pose` takes its easing, duration palette and overshoot budget, and `m.ease(kind, t, start, 'standard')` gives the same house style to anything else you draw. See [motion personality](motion-personality.md) for the table, the rules and the check.

## Camera and matching cuts

Call this from frame(t) after moving the subject. Let one function own the camera on any given frame.

```js
m.move(t, {start:0, duration:2, from:[0,.2,5], to:[0,.2,4],
  target:[0,0,0], orbit:.55, roll:.03});
const source = m.project(mesh.getWorldPosition(new THREE.Vector3()), 1080, 1920);
const disk = m.match(t, {start:2, duration:.6, arc:70,
  from:{...source,width:140,height:140,radius:70},
  to:{x:540,y:960,width:2280,height:2280,radius:1140}});
```

Camera angles are radians. Change from/to distance for a push, translate both camera and target using endTarget for a truck, or orbit around the target. Use world coordinates for project. Check source.visible at the cut. Freeze the source at the handoff and use its actual projected diameter as in the example. Match returns center coordinates, size, radius, rotation and mix from 0 to 1. Draw the shared object over the cut and switch scenes at full coverage.

## Kinetic Thai captions

```js
const words = [
  {text:'เห็น', start:.2, end:.52},
  {text:'ใคร', start:.52, end:.96},
  {text:'ไหม?', start:.96, end:1.4}
];
// Sample inside the frame callback using narration time.
kit.motion.caption(element, words, t, {emphasis:['ใคร'],color:'#ffda39'});
```

Keep one stable word array per line. Use the real audio timing where available. Use complete Thai words, preserving spaces and combining marks. Keep the renderer's speech clock separate from any visual slow motion. With Vibe Studio scripts/voices.py a dialogue line can opt in with `"kinetic":true` and `"emphasis":["ใคร"]`. With older skill copies call the helper directly. Use quiet captions for dialogue and reserve stronger movement for changes in meaning.

Review first frame, source lock, cut midpoint, settled title and final frame at phone size. Scrub backwards and replay to verify timing, legibility and contrast. Match sound to the action. The example has a procedural soundtrack when rendered with --sfx.
