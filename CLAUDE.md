# Working rules for this repo

## Always-on skills (every session, every task)
- **/caveman:caveman**: invoke it at the start of every session and reply in caveman style (short words, short sentences, no fluff) unless the user turns it off.
- **/gia-chief-of-staff:ops-check**: invoke it at the start of every video or content session (and on "catch me up", "what should I post"): check trends, inbox/Drive if connected, and use its research step to push graphics and ideas to top tier.

Both come from the user's claude.ai plugins (anthropic-plugin-directory). If either is missing in a session, say so in one line and carry on.

## Shorts videos
Use the `shorts-video` skill (`.claude/skills/shorts-video`). Read its `notes.md` first: those are the user's standing rules (L9 look, drone camera that never stops, hook twist, emotion triggers, structure-not-story, Blender headless + Poly Haven models via `scripts/polyhaven.py` and `engine/kit/models.js`).
