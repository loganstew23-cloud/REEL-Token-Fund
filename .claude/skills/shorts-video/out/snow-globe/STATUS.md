**DELIVERED 2026-12-21**: `short_phone_subs.mp4` (58.5 s, word captions) sent. Helper frames came from branches claude/snow-globe-frames-a..f.

# Snow Globe: status (2026-12-21)
"In This Town, The Sky Is Made of Glass". Roblox-style, 15 shots, 58.56 s. Voice: Will +1.5 st (calm, a little enthusiastic). Darker dusk + Christmas town (user).
Restart check: send_later 2026-12-21 14:00 CT (trig_01AES3C82vSS9xJCiWxZ14DT).

## Done
- script.md, voice.mp3, shots.json (merged per voice line: scripts/merge_shots.py), words.json.
- blender/world.py: globe (glass sky + glare, fog shell, base), Christmas town (lights, wreaths, plaza tree), GN snow, cast, dog, kitchen, giant bedroom, carpet, giant kid.
- Look frame renders/look/hook.jpg APPROVED (2026-12-21). CONTRACT.md, AGENT_BRIEF.md, prompts.md written.
- 4 build agents launched (q1 01-04, q2 05-08, q3 09-12, q4 13-15); all hit the usage limit ~16:00 UTC, resumed 20:00 UTC.
## Next
- Agents hand back -> review key frames -> push -> 3 render helpers + local (HELPERS.md) -> fetch -> assemble -> STYLE=word subtitles -> send.
- 20:50 UTC: q2 (05-08) + q4 (13-15) done, reviewed, pushed (0b4d270). q4 fixed the shot 15 nose. q3 sent back: giant face readability (09/10) + me after landing (12).
- Render helpers: A = 05 06 (session_01CmyU1rbzWTKfgXQbE9o4uE, claude/snow-globe-frames-a), B = 07 08 (session_01CmyU1qNjkVAge7ibJ8F9Nd, -b), C = 13 14 15 (session_01CmyU1oRB3a1ds3cKnfDbBP, -c), D = 01 02 (session_01CmyU1omFnvVrDEXe8Bj97J, -d), E = 03 04 (session_01CmyU1qze1S3C5msqHzVejB, -e), F = 09 10 (session_01CmyU1oSMjF36hAwbqN8pYe, -f). Lead renders 11 12 locally.
- All 15 shots built and accepted (b5d7bc0). Still to come: render those (more helpers + local) -> fetch_frames.sh a/b/c/... -> assemble -> STYLE=word subtitles.
