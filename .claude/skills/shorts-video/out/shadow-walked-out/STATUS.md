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
- 06:30 UTC merged + looked at: 03 04 08 10 11 12 13 14 (good). Received: 01, 05 (53-103). Given out: F 14 (2-83), G 04 (2-53), H 04 (54-105), I 08 (2-51). QUEUE for free helpers, in order: 08 (52-101), 11 (2-52), 11 (53-103), 13 (2-47), 13 (48-93), 03 (2-79), 10 (2-73), 12 (2-53), 15 (2-55), 15 (56-109), then 06, 09 when the agents have finished them.
- 06:33 UTC q4 done: 13 (hair + roof glare fixed by lead), 14, 15 final and merged. Helpers G session_01CmyU1mrVkK1azfy4ReXzZH, H session_01CmyU1pjHVdfwGoaPQ78qti, I session_01CmyU1qLvNA2RVzXsRbgdQd. Still building: q1 (finishing), q2 06, q3 09.
- 06:40 UTC q1 done + merged (02-04 final; no change after they were handed out). 09 merged, looks great. 06 looks good (code merged; q2 has not handed back yet). Left: q2 + q3 final reports, then handoff.
- 06:45 UTC q3 done + merged (09-12 final, pat in 11 checked close: reads as touching). Watch in 12: fast knee shake was only checked in stills, look at its motion after rendering. Only q2's final report is missing (06, 08 stills).
- 06:35 UTC q2 done + merged. ALL 15 shots final, build test ok. W.finish now sets steady speed for rain/cars/ball. Handed over to part 4: .claude/HANDOFF.md.
- 06:38 UTC part 4 (session_01CmyU1moYePDrVghZHJmLJy) leads. In: 01, 02 (2-58), 05 (53-103), 07 (2-75). Given out: B 08 (2-51), A 08 (52-101), this machine 12 (2-53). NEXT in the queue: 09 (2-63). Never use list_events on a helper (30k tokens); get_session is enough.
- 06:40 UTC C 09 (2-63). NEXT in the queue: 09 (64-125).
- 06:41 UTC E 09 (64-125), D 06 (2-55). NEXT in the queue: 06 (56-109).
- 06:53 UTC 09 (2-63) in. C 06 (56-109). NEXT in the queue: 15 (2-55).
- 06:58 UTC 08 (2-51) in. B 15 (2-55). NEXT in the queue: 15 (56-109).
- 07:00 UTC 04 (2-53) in. G 15 (56-109). NEXT in the queue: 11 (2-52).
- 07:01 UTC 09 full. E 11 (2-52). NEXT in the queue: 11 (53-103).
- 07:02 UTC 12 full. This machine 10 (2-73).
- 07:03 UTC 08 full. A 11 (53-103). NEXT in the queue: 13 (2-47).
- 07:04 UTC 04 full. H 13 (2-47). NEXT in the queue: 13 (48-93), then 03 (2-79).
- 07:05 UTC 14 full. F 13 (48-93). NEXT in the queue: 03 (2-40), 03 (41-79).
- 07:10 UTC 06 (2-55) in. D 03 (2-40). NEXT in the queue: 03 (41-79).
- 07:12 UTC 06 full. C 03 (41-79). Queue empty: next free helper takes the tail of 10 (50-73).
- 07:13 UTC 13 (48-93) in. F 10 (44-73).
- 07:18 UTC 11 (53-103) in. A idle (queue empty). Still out: B 15 (2-55), G 15 (56-109), E 11 (2-52), H 13 (2-47), D 03 (2-40), C 03 (41-79), F 10 (44-73), this machine 10. Sound fit: suitcase shuts at f48.7 = 60.0 s.
- 07:21 UTC in and looked at, good: all but 03, 10, 15. sfx.json fitted, mix.wav recipe final. Still out: G 15 (56-109), D 03 (2-40), C 03 (41-79), F 10 (44-73). A B E H idle. THEN: read sheets 03 10 15, assemble, captions, checks, send, merge to main, archive helpers, delete trig_01ERdXKbSJQB9ShTZArz7LKy.
- 07:45 UTC FINISHED: all 15 shots, sound, captions, checks good (60.5 s, 1080x1920, 24 fps, -16 LUFS). short_phone_subs.mp4 sent to the user. mix_sfx "db" is the average level: check the PEAK of short clicks in sfx_only.wav too (the click hit -3.5 dB).
