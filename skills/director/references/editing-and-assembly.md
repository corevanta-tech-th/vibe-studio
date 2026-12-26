# Editing and Assembly

Load this file when the deliverable is a cut plan, a shot count for a target duration, a transition choice, or the pacing of a clip (Step 9, Mode I). Fillable template: [edit-timeline-template.md](../assets/edit-timeline-template.md). Audio layers, pre-laps and music tempo live in [sound-and-dialogue.md](sound-and-dialogue.md); shot sizes, angles and screen-direction geometry live in [cinematic-language.md](cinematic-language.md).

Times are seconds. The edit is the `t: [in, out]` of each entry in `SHOTS`: every shot looks at the same world on the same clock, so re-cutting is changing numbers, and a movement that runs across a cut carries on by itself.

## Pacing math

### Average shot length by cutting register

ASL is the mean, not the metronome. Use it to size the job, then distribute unevenly.

**Vertical social clips: 1.5–3 s a shot, about 6–10 shots in 15–20 s.** A quiet scene or a held peak may run to 4 s. Other formats use the bands below.

This is the plugin's one shot-length rule. In a vertical social clip it wins over a genre's number and over every band in the table. Elsewhere, [genre-playbooks.md](genre-playbooks.md) gives an ASL per genre and **a loaded genre's number wins**; the table is for when none is loaded, or when a sequence runs at its own tempo, such as a chase inside a drama.

| Register | ASL | Shots per 30 s | Longest hold |
|---|---|---|---|
| Long-take / contemplative | 15–40 s | 1–2 | the whole scene |
| Observational | 8–15 s | 2–4 | 30 s |
| Conventional scene | 5–12 s | 3–6 | 20 s |
| Tightening / suspense build | 3–6 s | 5–10 | 14 s (the hold is the device) |
| Dialogue comedy | 2–5 s | 6–15 | 8 s, plus the reaction hold |
| Rapid action | 0.8–2.5 s | 12–38 | 5 s |
| Sell / product | 0.8–2.0 s | 15–38 | 6 s (the product hold) |
| Montage, mid-intensity | 1.2–2.5 s | 12–25 | 4 s |
| Montage, terminal | 0.4–1.0 s | 30–75 | 1.5 s |
| Vertical social | 1.5–3 s | 10–20 | 4 s |
| Tempo-locked | 1–2 bars per shot | set by the BPM table in [sound-and-dialogue.md](sound-and-dialogue.md) | 1 bar past the ASL |

### Procedure: target duration to shot count

1. `N = duration / ASL`, rounded to a whole number.
2. Reserve one anchor shot at 2–3× ASL. Every sequence needs one place the audience can rest or dread. Take the low end when N is small and the target is tight.
3. Reserve one shortest shot at 0.25–0.5× ASL. Contrast is what makes the anchor read as long.
4. Distribute the rest so the **median lands below the ASL**. Real shot-length distributions are right-skewed: a few long shots pull the mean up, and most shots sit under it. About 15% long (1.5–3× ASL), 40% near ASL (0.9–1.2×), 45% short (0.4–0.8×). That mix averages back to roughly 1.0× ASL; an even spread around ASL does not, because the anchor drags the mean above target.
5. Sum, reconcile to target ±1 s by shortening the shots near ASL, never the anchor.

Worked: 30 seconds, tightening register, ASL 3.5 s. `N = 30 / 3.5 = 8.6 → 9 shots`. Anchor 9.0 s (2.6× ASL), shortest 1.2 s (0.34× ASL), remaining seven sum to 19.8 s — 4.6 / 3.5 / 3.4 / 3.0 / 2.2 / 1.7 / 1.4.

Total 30.0 s across 9 shots. Mean 3.33 s, median 3.0 s — the median sits below the mean, which is the check that step 4 was applied. The plan now has a shape rather than an average.

Worked, vertical: 18 seconds, ASL 2.25 s, 8 shots. Here the anchor stops at 4 s and the shortest at 1.5 s, whatever the multiples in steps 2 and 3 say: 1.5 / 1.8 / 2.0 / 2.5 / 1.6 / 2.2 / **4.0** / 2.4. Mean 2.25 s, median 2.1 s, and the peak sits past 60 % of the clip.

## Cut motivation taxonomy

If you cannot name the motivation, the cut is arbitrary and the audience feels it as a slideshow.

| Motivation | Where to cut | Correct when | Cliché it invites | Note |
|---|---|---|---|---|
| Cut on action | About one third into a movement in A; B picks it up in progress | Continuous physical business; the default for invisible cutting | Cutting on every door, every sit, every handshake | See Cutting on movement below |
| Cut on look | Just after the eyeline settles off-screen | Establishing what a character knows or wants | The mechanical look / POV / look-back triplet on every beat | The POV shot needs no character in it |
| Cut on sound | 0.2–0.5 s after the sound arrives | Redirecting attention; motivating a location change | A whoosh on every transition | Joins shots that share nothing visually. See pre-lap in [sound-and-dialogue.md](sound-and-dialogue.md) |
| Cut on idea | Wherever the thought completes, regardless of motion | Essayistic, montage, irony, thematic rhyme | Hourglass-to-crowd "time passes" matches | The only motivation that survives a total visual mismatch |
| Cut on emptiness | When the frame has nothing left to give | Holding longer would be about the director, not the scene | The meaningful stare held 4 s past its meaning | An empty frame held on purpose is a device: see the empty-frame hold in [blocking-and-staging.md](blocking-and-staging.md) |
| Cut on impact | On the hit, land or slam, or just after it | Violence, comedy falls, doors, decisions | Cutting on every punch to conceal that nothing connects | If the hit has an impact frame, the shot holding it starts at least 0.15 s before contact; change angle after it |
| Cut on juxtaposition of two lines | Leave line A on its question, before its outcome; land in line B on its own live moment | Two lines of action running at once in story time: cross-cutting, a threat against its target | The intercut ticking clock on a metronome; the rescuer who is always exactly halfway there | See Cross-cutting two lines below |

Five of the seven appear in the worked example at the end of this file. Cut on impact is absent because nothing in that scene lands, and juxtaposition because the scene follows one line throughout.

## Cutting on movement

Cut mid-motion, not at rest. A cut between two still frames invites the eye to compare them; a cut during movement gives it a direction to follow. Place the cut where the subject is moving fastest.

Because both shots read the same tracks at the same clip time, the movement is neither repeated nor skipped, and there is nothing to line up. Put the boundary of the two `SHOTS` entries inside the key pair, about a third of the way in, and change the size or the angle.

## Choosing the transition

| Transition | Use it when | In vibe-video |
|---|---|---|
| Hard cut | Always, unless you can say why not | Two `SHOTS` entries that meet |
| Match cut | Two shots share a shape, a movement or a place on screen, and the likeness means something | A hard cut with the shared thing in the same spot; compare the frames either side with `check.py` |
| Whip | Energy between two places or beats, in a clip that already moves like that. Once or twice, not a habit | `whip: 1` or `-1` |
| Dip to black or white | A real break: time has passed, or the audience is denied a moment | `fadeOut` on A, `fadeIn` on B, `fadeColor` for white. They sit inside the shots and take their time from them. A `fadeOut` takes the sound down too |
| Black, sound goes on | The audience should imagine it | A shot with `black: true`, 2 s at most |
| Fade up at the start | A middle scene of a longer piece only. A clip opens lit and moving | `fadeIn` |

There is no cross-dissolve. Where you would reach for one, use a match cut, or a dip if time passes. A transition never repairs a cut without a motive.

## Rhythm patterns as reusable devices

| Pattern | Beat structure | Durations | Use |
|---|---|---|---|
| Accelerating sequence | Each shot roughly 0.7× the previous, then one long release | 4.0 / 2.8 / 2.0 / 1.4 / 1.0 / 0.7, then 5–8 s | Pressure toward a decision or a collision. The release shot is mandatory or the sequence has no landing |
| Long hold, sudden cut | One held shot, then one very short one | 8–14 s, then 0.5–1.0 s | The disproportion is the whole effect. Do not precede it with any other long shot |
| Three-beat comedy | Setup, reinforcement, turn, then the hold | 3.0 / 2.5 / 1.2, then a hard cut to a 2.0–2.5 s reaction with no music | The laugh lives in the hold, not the turn. Cutting away from the reaction kills it |
| Horror delay | Hold a reveal-worthy frame past comfort, then either nothing or the event | Hold 3–5 s longer than feels right; if the event comes, land it at an unpredictable point inside a 2–6 s window | The audience must not be able to count to it. Alternate delivering and withholding across the film |
| The breath | One held near-empty shot immediately after a shock | 2.5–4.0 s, ambience only, no music, no cut inside it | Without it the shock is not remembered. This is the shot everyone cuts for time and should not |
| Rule-of-three escalation | Three shots at the same size, same angle, same length, one element escalating; break on the fourth | 3 × 1.5–2.5 s, then a shot of different size and different length | Works identically for comedy and dread. The break is the payload; the repetition is the setup |

In a vertical social clip, keep the shape and fit the numbers to its rule: an accelerating run of 3.0 / 2.4 / 1.9 / 1.5, then a 4 s release; a long hold of 4 s, then a 1.5 s cut.

### Cross-cutting two lines

Which line a beat belongs to is decided upstream, in the `thread` column of [beat-sheet-template.md](../assets/beat-sheet-template.md). The cut plan inherits that assignment; it does not invent it.

1. **Each line must be identifiable from its own first shot** — different location, different light level, different lead body. If the audience needs a second shot of a line to know which line it is in, you have one confusing scene rather than two.
2. **Each line carries its own ASL, and both tighten toward the convergence.** Start them apart — say 5 s against 2.5 s — and bring both down to the tighter number as the beat approaches. Two lines cut at the same ASL throughout read as one scene shot in two places.
3. **Alternate in shortening blocks**: 3 shots / 3 shots, then 2 / 2, then 1 / 1. Block length is the tension gauge, and the audience reads it without being told.
4. **The convergence beat is the first shared frame or the first shared sound** — a phone answered in both lines, a door opened from both sides, one siren audible in each. Name it before you write either line, because every duration upstream is timed to it.
5. If the lines never converge you have not cross-cut, you have interleaved two scenes, and the audience will spend both of them waiting.

Worked, 32.7 s. Line A, a woman driving: WS/MS, six shots, 6.0 / 5.0 / 4.0 / 3.0 / 2.0 / 1.5. Line B, a phone ringing in an empty kitchen: ECU/MCU, six shots, 3.0 / 2.5 / 2.0 / 1.5 / 1.2 / 1.0. Blocks 3/3, then 2/2, then 1/1; both lines land on 1.0–1.5 s at the end. Convergence is sound — her ringtone starts in the car under the last kitchen shot, 0.3 s before the picture cuts to her. Twelve shots, no frame containing both.

In vibe-video: one page holds one place, so build both corners in it, out of each other's sight, and tell them apart with lamps and props, since they share the sky. Put `scene: true` on a shot that changes line, so the 180° check starts over. The ambience is one bed for both.

### Montage and time compression

A run of shots reads as time passing rather than as a list only when it is measurable.

1. **Name one monotonically advancing variable the audience can read** — light from dawn to dusk, a page stack growing, snow accumulating, a bottle emptying, a wound closing. One variable. Three variables cancel out and the audience tracks none of them.
2. **Hold composition at the head and the tail.** Same size, same angle, same framing on the first and last shot of the run, so the change in the variable is measured against a fixed frame. Everything between those two is free.
3. **The thing that tells the audience time passed is the sound bed, not the pictures.** One continuous piece of music or one unbroken ambience across the whole run, its own accents landing off the picture cuts — see [sound-and-dialogue.md](sound-and-dialogue.md). Re-trigger the bed at a cut and the run collapses into a list of separate facts. Give every shot of the run the same `mood`.
This is what separates a montage from the fast slideshow the rules below warn about. A slideshow is a run with no advancing variable and a bed that restarts or is absent, so every shot is a new fact and nothing accumulates. Test: hide the last shot of the run and the audience can still predict roughly what it shows. If they cannot, there is no variable and no compression.

Worked, 10 s, five shots at ASL 2.0 s: a man relearning to walk along a hospital corridor rail. Head and tail are the same WS from the same camera mark; the variable is how far along the rail he has got — 1 m, 3 m, 6 m, 9 m, the full length. Shots 2–4 are free to be MCU hands, ECU feet, MS back. One piano cue runs under all five with no cut in it. Hide the fifth shot and the audience already knows what it shows.

In vibe-video: give the variable one value per shot, stepped at each cut (`ease: 'hold'` on its key), and add a small movement inside each shot. Check the first and last frame of the run side by side before keying the rest.

## Anti-slideshow rules at the edit stage

The slideshow feeling is created at the cut. Enforce all eight:

1. **Overlap motion across the cut.** Something must be moving in A's last 0.5 s and something moving in B's first 0.5 s, in the same general direction.
2. **Break the size, the angle, or both — and break them big.** On the same camera axis, change size by at least two rungs (WS to MCU, not WS to MS). If the angle also moves 30° or more around the subject, one rung is enough. Ladder and the 30-degree rule are owned by [cinematic-language.md](cinematic-language.md).
3. **Never place two same-size, same-angle shots adjacent**, unless the repetition is the device (rule-of-three).
4. **One continuous audio bed under the whole sequence**, never re-triggered at a cut. See the continuity-glue rule in [sound-and-dialogue.md](sound-and-dialogue.md). This does more for the sequence than any picture fix.
5. **Let a movement start in A and finish in B.** A hand reaches in A; the object is already held in B. The audience stitches the two shots into one event.
6. **Vary shot length.** If three consecutive cuts land within 0.3 s of each other, the sequence starts to tick like a metronome and reads as a template. When cuts are locked to a musical bar, let the lengths jump by whole bars or beats.
7. **Change the axis or the direction of travel at least once every four shots**, within the geometry rules.
8. **Never open two consecutive shots on a static frame.** If B has to start still, give A a moving exit.

## The edit plan

The blank table is in [edit-timeline-template.md](../assets/edit-timeline-template.md). What matters most in it is the last column: why each cut happens.

Worked example: "Unlocked", 8 shots, 35.0 s, tightening register, ASL 4.4 s. A woman returns to her flat at night and finds the door already open. It is a middle scene of a longer 16:9 piece, so it has no hook and may fade up on a wide.

| Shot | In | Out | Dur | Transition in | Sound | Why |
|---|---|---|---|---|---|---|
| 1 | 0.0 | 5.5 | 5.5 | Fade up 1 s | Bed in: street and rain | EWS street, she crosses L→R to the entrance |
| 2 | 5.5 | 8.5 | 3.0 | Hard cut | Bed crossfades street → interior over 0.7 s; steps | MS stairwell, her back, climbing away from camera. Cut on action, on her passing the doorframe. The ambience carries the change of place, so there is no interior establishing shot |
| 3 | 8.5 | 10.7 | 2.2 | Hard cut | Keyring at 8.2, 0.3 s ahead of the picture | ECU keyring turning in her hand. Cut on sound |
| 4 | 10.7 | 17.2 | 6.5 | Hard cut | Cloth; music in at 14.0 | MCU her face at the door, she stops, looks down. Cut on action: her hand rises out of frame in shot 3. 1.5× ASL, the second-longest shot |
| 5 | 17.2 | 18.4 | 1.2 | Hard cut | 0.25 s of hard silence at the cut, then bed only | ECU door edge, a 2 cm gap, black inside. Cut on look. Shortest shot, 0.27× ASL |
| 6 | 18.4 | 22.8 | 4.4 | Hard cut | One breath; music rising | MCU her face, one breath, then her eyes go down. Cut on idea. Same size as shot 4, but shot 5 sits between them, so the repeat reads as a return rather than a stutter |
| 7 | 22.8 | 26.4 | 3.6 | Match on the down-move | Key rattle stops mid-move | ECU keys lowering out of frame, slow. Cut on action, started in shot 6: her eyes go down, the keys go down, and nothing else is matched |
| 8 | 26.4 | 35.0 | 8.6 | Hard cut | Music cut dead at 33.4; last 1.6 s bed only | WS from behind, static, she stands facing the dark gap. Cut on emptiness. Anchor, 2× ASL |

Check before building: each `In` is the `Out` of the row above, and the last `Out` is the clip's duration. Every adjacent pair here differs by at least two rungs on the size ladder; no three consecutive durations fall within 0.3 s of each other; one bed runs under all eight, crossfading once where the place changes.

After building, measure the cut with the **shorts** skill's pace check before the final render.
