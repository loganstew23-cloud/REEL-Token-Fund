# Handoff: build the shadow video (part 3)

## 1. Goal
Build the Roblox-style Short "What Would You Do If Your Shadow Got Up and Left?" to the end. The user's last request, word for word:
> for A B and C , if you don't need them anymore, then go for it and delete them, but if we use them for things then obviously don't delete it. As for the script, it looks good, and you can build the video.

## 2. Where it stands
Branch `claude/great-goodall-1t7ca9` = `main` (default branch now `main`).
- DONE + tested: characters look 2, planted walk, script standard, trimmed notes, context watcher file.
- DONE: A (Free Claude Code app) and B (old three.js engine) deleted.
- C (69 `claude/*-frames-*` branches): user said yes, but a cloud session gets 403 on branch deletes. Told the user. Do not try to get round it.
- NOT STARTED: the video. Only the approved script exists.

## 3. Next step
`out/shadow-walked-out/STATUS.md` (in `.claude/skills/shorts-video/`), step 1: `pip install elevenlabs`, then the voice. The ElevenLabs key is added by the proxy, no key needed. On a new machine Blender needs `bash scripts/setup_blender.sh` (about 2 min; start it in the background first).

## 4. Waiting on the user
Nothing, carry on. Optional, theirs only: delete the old branches on github.com, switch off unused account plugins, make the repo private.

## 5. Decisions
- Look of new videos = look 2 (user on the before/after picture: "good job"). `BLOCKY_LOOK=1` only to re-render an old video.
- Said no to: compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sound effects.
- 2026-12-23: wanted "a quick whatever" to see changes, not a long clip. For progress send ONE picture fast.

## 6. User rules
`CLAUDE.md` (caveman replies), `ROBLOX.md`, `HELPERS.md`. Short answers, hunt flaws unasked, no approval per merge, no PR.

## 7. Files that matter
In `.claude/skills/shorts-video/`: `ROBLOX.md` (bar, script, characters, build), `out/shadow-walked-out/` (script, STATUS), `blender/blocky_look.py` docstring, `blender/charsheet.py`, `out/stolen-sun/` (`CONTRACT.md`, `AGENT_BRIEF.md`, `prompts.md`, `blender/world.py`, `shot01.py` = templates). `.claude/KNOWLEDGE.md`.

## 8. Still running
Nothing. No helpers, no scheduled tasks.

## 9. Traps
- The context watcher did NOT fire in part 2 (chat started before the hook file existed, and its start folder was `/home/user`, not the repo). Check your own size at every milestone: load `used()` from `.claude/hooks/context_watch.py` and run it on the newest `/root/.claude/projects/*/*.jsonl`. Hand off at 230k. Read big files in pieces: `blocky.py` + `world.py` whole cost ~60k.
- Never run stills while a clip renders: 4 cores, both time out. One 75%/16 spp city frame = 25-55 s with the machine to itself.
- Build test for all shots without rendering: replace `T.render` / `T.render_anim` with no-ops and `runpy` the script (2-3 s per shot).
- `git push` answers "repository moved": harmless. Changing repo settings: 403.

## 10. How to check it works
`python3 blender/assemble.py`, then ROBLOX.md "Build" step 7: 1080x1920, length = voice, no black / frozen / silent parts, about -16 LUFS, 30-picture sheet with captions looked at.
