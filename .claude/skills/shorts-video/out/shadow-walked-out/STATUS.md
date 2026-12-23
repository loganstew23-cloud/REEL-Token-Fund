# Shadow Walked Out: status
- 2026-12-23 script APPROVED by the user: "it looks good, and you can build the video". Build to the end without asking again. Nothing built yet: no voice, no world, no shots.

## Order (recipe = `ROBLOX.md` "Build"; copy the shape of `out/stolen-sun/`)
1. Voice: `python3 scripts/eleven.py voice out/shadow-walked-out/script.md out/shadow-walked-out/voice.mp3 --target 60 --voice nPczCjzI2devNBz1zQrb` (Brian, the voice of the last videos; pitch 0). script.md has only `## Voice script`: add a `## Narration` section with the same words, no tags, before `align`. Then `align`, `merge_shots.py` (one shot per Voice-script line = 15), `words.py`. Listen by numbers: length ~55-60 s, no long gaps.
2. `blender/world.py`, `CONTRACT.md`, `AGENT_BRIEF.md`, `prompts.md`, hook shot 01. Send the user the hook picture as news, do not wait.
3. 4 `shorts-render` agents in worktrees, then cloud helpers (max 9) + lead, `lead_pull.sh`, sfx, assemble, captions STYLE=word, checks, send `short_phone_subs.mp4` + upload text, one merge to main, archive helpers.

## Look
- New place: warm neon city at night after rain. Not the stolen-sun tower city, not a beach. Small bathroom (2, 15 = same camera frame), kitchen (3), sunny crossing (4), elevated station + train (5, 6), dance hall with a glowing floor (7, 14), noodle bar in the rain (8), giant lit suspension bridge (9-13, sunrise in 13), evening street (1).
- The shadow = a Blocky, flat jet black, no face, with a hat and a thin bright rim so it always reads; always put it against a light or neon background. In 1 it peels off the pavement and stands as tall as a house (hook "wow"). When attached it is a real-looking floor shadow; from shot 2 to 12 ME has NO shadow (turn off `visible_shadow` on every part of me).
- Me: new narrator look, own colours and one unique item, NOT the stolen-sun mint hoodie boy. Shoulders and knees shake in 12; dance is stiff in 7, awful but happy in 14 while the floor shadow dances perfectly.
- Last picture: the reflection in the mirror folds clothes into a suitcase while real me stands still with the toothbrush. Reflection = a second Blocky behind the "glass", not a real mirror.
- 2026-12-23 voice (Brian, 60.5 s), shots.json, words.json, words_by_shot.txt done. NEXT: world.py + hook shot 01.
- 2026-12-23 05:35 UTC world.py, CONTRACT, AGENT_BRIEF, prompts.md, hook shot 01 done. NEXT: 4 build agents (02-04, 05-08, 09-12, 13-15) in worktrees, then helpers.
- 05:45 UTC 17 sounds + sfx.json + mix.wav recipe done (sfx/make.txt = prompts). 4 build agents running (q1 02-04, q2 05-08, q3 09-12, q4 13-15). Helper A renders shot 01 -> branch claude/frames-a. TODO lead: fit sfx times to the final acting (click in 15, cheer in 07).
- Render helper A = session_01CmyU1qLjwqL4GYsRw5ypxh -> claude/frames-a (shot 01; first test of the reused branches). PLAN: this chat is over its context cap; it only waits for the 4 build agents (they live on this machine), merges + pushes their shots, then runs the handoff skill; the next chat hands out renders and finishes.
- USER 2026-12-23: if work stops on the usage limit, start again at once at 4:30 am Central (10:30 UTC). Scheduled task set for this chat; at a handoff make the same one for the new chat and delete this one.
- 06:10 UTC shot 01 rendered + checked (branch reuse works). Merged: 02, 05, 07 (looked at, good). Renders given out: A 02 (2-58), B 07 (2-75), C 07 (76-147), D 05 (2-52), E 02 (59-115), F 05 (53-103), each to claude/frames-<letter>. q4 fixes 13 + 15 (sent back), builds 14; q1 03, 04; q2 06, 08; q3 09-12.
- Helper sessions (send_message for the next job; each pushes only to its own branch): A session_01CmyU1qLjwqL4GYsRw5ypxh · B session_01CmyU1oq9hNpU32ijrwxM89 · C session_01CmyU1pHDbgbiwPFi5c69GY · D session_01CmyU1p9KptuKREeE1hNtB1 · E session_01CmyU1oYsu4d4rYcmd9Tpyb · F session_01CmyU1rAFweebXb7UxxXVvP. Up to 3 more allowed (G H I). Speed: ~26 s a frame per helper (2 workers).
