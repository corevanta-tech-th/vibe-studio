# Continuity Bible (Mode G)

Load this file when a clip has a recurring character, place or prop, when things change state during the story (wet, broken, carried, spilled), or when a new clip must match an earlier one.

In a clip built from code, a face, a costume and a wall don't drift: the same rig and the same place are drawn in every shot. What goes wrong is **state** (who holds what, what is wet, what already fell), **direction** (who faces where, where the light comes from) and **the next clip**, when somebody types the character again from memory.

## What to ask of every cut

| # | Ask | Goes wrong when |
|---:|---|---|
| 1 | Is the prop in the same hand, the same way round? | a pose changes across the cut, or the prop changes hands off screen |
| 2 | Is what broke, fell, spilled or opened still that way? | a key track ends and its value goes back; the shot was written before the event was added |
| 3 | Wet, dirty, snowed on: the same or more, never less? | the state is set per shot instead of from the time it happened |
| 4 | Do they face and travel the same way? | the camera crossed the line ([cinematic language](cinematic-language.md)) |
| 5 | Do the eyes point at where the other one really is? | the two differ in height; one of them moved in the last shot |
| 6 | Does each body start where the last shot left it? | tracks are written shot by shot instead of for the whole clip |
| 7 | Is the key light on the same side of the world? | a lamp was moved to flatter one shot |
| 8 | Same hour, same weather, same wind? | a variant or a sun position is changed for one shot |
| 9 | Is the clock on the wall, the candle, the food in the bowl later than before, not earlier? | a story detail nobody owns |

## How the page keeps it for you

- **State from the clock, never from the shot.** In `frameAt(T)` write `T >= HIT ? 'open' : 'closed'`, not "in shot 4 it is open". Then every later shot, and every still at `?t=`, agrees.
- **One track per body for the whole clip**, not one per shot. The next shot starts where the last one ended because it is the same track.
- **One place, one set of lamps.** Fix a dark face by moving the person or adding a lamp the place could have, seen or named, and keep it on for the whole scene.
- **Props through `rig.carry()`**; write every hand-over in the ledger below.

## Character card

Write one for anyone who will appear again. It holds the arguments of `kit.makeCharacter`, so the next clip starts from a paste and not from a description.

```yaml
name: ton                     # the name in lines.json, captions and shots
who: "19, shop boy, carries more than he says"
make: "{ rig: 'human', name: 'ton', height: 1.68, top: 'shirt', topColor: '#6f7f8c', hair: '#2a1c12', skin: '#c99a74' }"
always: ["left sleeve rolled higher than the right", "looks at hands before faces"]   # things to act, not just to wear
never: ["runs", "smiles with teeth"]
voice: "th narrator voice 2, quiet, a beat late"
state_at_end: "knows about the receipts; the bill is in his back pocket"
```

The options are in vibe-video `references/api.md` "Characters". The place has its own card (`references/scenes.md` "Place card"). A prop worth tracking needs four facts: what it is, how big, who holds it and in which hand, and what it looks like after the story has used it.

## State ledger

One row for each thing that changes. Write it before the build and check the frames against it.

| t (s) | What changes | From → to | Seen again in shots |
|---:|---|---|---|
| 5.9 | rice sack | on the shoulder → on the floor, spread | 5, 6, 7 |
| 6.2 | milk tin | on the shelf → on its side, dented, open | 5 (lying), 7 (back on the shelf, dent to the front) |
| 10.4 | school bill | between his teeth → right hand | 6 |

Three rules. A state moves forward only, unless a shot shows someone putting it right. A change that no shot shows needs a reason the viewer can guess. The end state of a clip is the start state of the next one.

## Series

For recurring casts, clues and crossovers, use the [cinematic-universe](../../cinematic-universe/SKILL.md) skill: it owns IDs, release order and what each audience already knows. Keep the character cards next to its schedule.
