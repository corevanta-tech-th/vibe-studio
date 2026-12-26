---
name: motion-graphics
description: Design and render code-driven Vibe Studio motion graphics, Thai kinetic captions, orbit cameras and match cuts for explainers, launches and short videos, as pages built with vibe-video. For a logo animation, a 2D canvas or Blender piece, or an animation that looks flat, use animation-director. ใช้ทำโมชั่นกราฟิก ซับไทยตามจังหวะ และเปลี่ยนฉากต่อเนื่อง
---

# Motion graphics

Use this alongside the adjacent vibe-video skill. Read [the motion guide](../vibe-video/references/motion-graphics.md) and adapt [the runnable example](../vibe-video/assets/example-motion.src.html).

1. Pick the subject, outcome and visual style from the brief. For stories keep the character as the focus. For product videos anchor each shot on a real feature or result.
2. Plan the first readable frame, key actions in seconds, shared object across cuts, sound cues and closing hold. Align words to available voice timing.
3. Choose one motion personality from the brief (playful, premium, corporate, energetic; see [motion personality](../vibe-video/references/motion-personality.md)) and set it once with `kit.run({motion})`. Use kit.motion.pose, move, project, match, caption and ease as needed. Keep all motion a function of frame time. Avoid CSS timers and incremental updates.
4. Before rendering, run the seven-question check in the motion personality reference on the draft.
5. Build and render via vibe-video. Preserve project-specific logo, audio and privacy rules. Inspect the exported video and report any preview-only limitations.

Reference for style exploration and beat planning: [Awesome Claude gallery](https://awesomeclaude.ai/claude-motion-graphics) and [its skill](https://awesomeclaude.ai/claude-motion-graphics-skill.md). Use original scenes and authorized assets.
