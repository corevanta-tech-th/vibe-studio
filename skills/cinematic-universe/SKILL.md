---
name: cinematic-universe
description: Plan and validate connected original series, recurring characters, sets, crossovers, clue payoffs and post-credit scenes in Vibe Studio. ใช้เมื่อวางจักรวาล ซีรีส์หลายตอน ตัวละคร เบาะแส และแผนคอนเทนต์ข้ามเรื่อง
---

# Cinematic Universe

1. Read the project brief, published cuts and existing schedule. Mark releases as locked. Keep proposals separate from confirmed story facts. Give each series, character, location and clue a stable ID. Keep private voices, assets and story data in the project.
2. Group release days into phases. Each episode needs a standalone hook, action and payoff. Give each crossover a reason the leads need each other. Track what viewers know separately from what each character knows. Record flashbacks explicitly.
3. Store UTF-8 JSON with characters and locations as ID-to-description maps. Include appearance, voice role, limits on knowledge, set layout and reusable camera anchors. Episodes use day, id, cast (IDs), place, hook, action, payoff, and optional plant, resolve (lists of clue IDs), requires (earlier episode IDs), tag (post-credit action), locked (boolean).
4. Run the checker below before scripting. A day may have multiple episodes. Same-day dependencies follow list order. Review unresolved threads with the author. Never add a retroactive clue to a locked episode. Check costumes, props, knowledge, sight lines and dates manually against the approved cut.
5. Pass the generated beat sheet to director and vibe-video. Reuse cast and set IDs for rendering. Use motion-graphics for a motivated match cut. For a tag, reserve the suggested duration after the credits, time sound to its reveal and keep the logo visible. Watch each episode alone and in release order. Update records after approval.

Run `python scripts/universe.py story.json --days 90 --out beats.md` from this skill directory. Omit --days for a partial season. The checker validates declared dependencies and generates production notes, not rendered footage.
