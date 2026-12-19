# Motion personality

Adapted from **motion-design-skill** by LottieFiles (MIT, see `../../motion-graphics/LICENSE-motion-design-skill`): the archetypes, duration palette, overshoot budget and checks below. Its UI-only rules (hover latency, a 500 ms stagger cap) are left out: in a video, the beat decides when things land.

Pick **one** personality per video and keep it for 90 % of the motion. Most "it looks cheap" and "it looks random" notes come from mixing easings: the same kind of thing should move the same way every time.

| Personality | For | Entrance | Overshoot | Quick / standard / slow |
|---|---|---|---|---|
| `playful` | kids, social, celebrations, onboarding | bounce in (back) | 10–20 % | .15 / .25 / .4 s |
| `premium` | finance, property, luxury, editorial | smooth decelerate, 98 → 100 % scale | **0 %** | .35 / .5 / .8 s |
| `corporate` | dashboards, B2B, explainers | decelerate, short slide | 0–3 % | .2 / .3 / .45 s |
| `energetic` | sport, music, gaming, launches | snap in (expo) | 15–30 % | .1 / .18 / .3 s |

Unsure: `corporate` for product UI, `playful` for illustration. A single moment may borrow another personality (a success pop in a premium film), never a whole scene.

## In the kit

```js
kit.run({ duration: DUR, frame, motion: 'premium' });   // or ?motion=premium on the URL, or m.use('premium')
const m = kit.motion;
m.pose('rise', t, 2.0);                 // no duration: the palette's standard step; curves follow the personality
m.pose('pop', t, 3.1, m.personality().quick);
const k = m.ease('enter', t, 4.0, 'slow');   // 0..1 for anything else you draw: enter | exit | move | pop
```

- `pose` uses the personality's entrance easing; `pop` overshoots by exactly the personality's budget (none for premium).
- `move` (camera) uses a symmetric ease-in-out. `caption` pulses softer for premium and harder for energetic.
- `?calm=1` still wins: no overshoot, no pulse.
- With no personality set, every function behaves as before, so old pages render the same.
- GSAP or CSS pages (HyperFrames, web): define the same five names once, `in`, `out`, `move`, `pop`, `amb`, and use only those, for example premium `power3.out / power2.in / power2.inOut / power3.out / sine.inOut`, energetic `expo.out / power3.in / power3.inOut / back.out(2.6) / sine.inOut`.

## Rules

- **Direction.** Entrances decelerate, exits accelerate (and run 65–75 % as long as the entrance), on-screen moves ease both ends, ambient loops use sine. Linear only for spinners, progress bars and ticker scrolls.
- **Duration by size.** Badge or icon .15–.25 s, card .2–.35 s, panel or sheet .3–.4 s, scene change .4–.6 s, hero reveal .6–1.2 s. Longer travel takes longer: 200 px ≈ 1.3×, 400 px ≈ 1.6×, the whole frame ≈ 1.8–2×.
- **Overshoot budget.** Errors 0 %, feedback 2–5 %, success 5–10 %, celebration 15–25 %. Above 25 % looks broken.
- **One hero per moment.** The hero gets the biggest move and the strongest easing; supporting elements enter from the same side, smaller and later. Stagger only the start times, never the curve.
- **Three layers.** Primary (the action), secondary (shadow, a reacting icon, content arriving 50–150 ms after its card), ambient (slow drift, a soft pulse). Missing secondary and ambient is what reads as flat.
- **Never opacity alone** for something that matters: pair it with a move or scale.
- **Breathing room.** Leave a hold after each reveal before the next motion starts.

## Check

Step through the draft and answer each with yes or no:

1. Is there one personality, and does every entrance, exit and pop use its curves?
2. Is anything linear that travels?
3. Does any pop pass its overshoot budget (premium: any at all)?
4. Are exits shorter than entrances?
5. Does each moment have a single hero, with the rest entering from the same side?
6. Is there a secondary and an ambient layer?
7. Does every reveal get a hold long enough to read twice?

Personality mistakes: playful where everything bounces; premium so subtle it is invisible or so slow it waits; corporate where every move is identical; energetic at maximum everywhere so nothing stands out.
