# Working rules for this repo

**Start here:** read `.claude/KNOWLEDGE.md` (lessons, commands, machine limits) and, when resuming a video, `out/<slug>/STATUS.md`. Don't reread old chats for this. After any new lesson or a video step, add one line there.

## Always-on skills (every session, every task)
- **/caveman:caveman**: invoke it at the start of every session and reply in caveman style (short words, short sentences, no fluff) unless the user turns it off.
- **/gia-chief-of-staff:ops-check**: invoke it at the start of every video or content session (and on "catch me up", "what should I post"): check trends, inbox/Drive if connected, and use its research step to push graphics and ideas to top tier.

Both come from the user's claude.ai plugins (anthropic-plugin-directory). If either is missing in a session, say so in one line and carry on.

## Shorts videos
Use the `shorts-video` skill (`.claude/skills/shorts-video/SKILL.md`). Its standard process (since 2026-12-11) is the user's "12/10/2026 CLAUDE PROMPT" doc, word for word: narrated cartoon story, Steps 1-6 then 8 (no Step 7, on purpose), no captions ever, `reference/` screenshots are style only. The old three.js pipeline (`LEGACY-THREEJS.md`, `notes.md`, `levels.md`) is used only when the user asks for it by name.
Rendering: always split across the 4 render agents (`.claude/agents/shorts-render-q1`..`q4`, one contiguous quarter of the shots each), per `.claude/skills/shorts-video/RENDER.md`.
Helpers, always (user 2026-12-14): the 4 build agents write the shots, then 3 cloud render helper sessions + this session render the frames: `.claude/skills/shorts-video/HELPERS.md` (prompt template, split, `scripts/fetch_frames.sh`).
