# Working rules for this repo

**Start here:** `.claude/KNOWLEDGE.md` (lessons, commands, machine limits). Carrying on from another chat: `.claude/HANDOFF.md`. Resuming a video: `out/<slug>/STATUS.md`. Don't reread old chats. After a new lesson or a video step, add one line there.

## Always
- Reply like a caveman: short words, short sentences, no fluff. Code, files and scripts stay normal. (Off only when the user says so.)
- Never compact. Context cap 250k: when the watcher says "Handoff time", run the `handoff` skill and give the user the link to the new chat.
- Do the work yourself with your own judgement. Add no skill, plugin or helper unless it beats doing it directly.

## Shorts videos
Use the `shorts-video` skill. ROBLOX style: read its `ROBLOX.md` first.
Always split the build: 4 `shorts-render` agents write the shots (one quarter each), then cloud render helpers + this session render the frames (`RENDER.md`, `HELPERS.md`).
The old three.js pipeline (`LEGACY-THREEJS.md`, `notes.md`, `levels.md`) is used only when the user asks for it by name.
