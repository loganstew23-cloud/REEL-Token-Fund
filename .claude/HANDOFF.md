# Handoff, 2026-12-26 09:00 UTC: DAVE XBOX short (part 7 -> 8)
## Goal
A 55 s vertical low-poly video from the user's own script about Dave who just wants to play Xbox. Last requests, word for word: "okay just make his eyes red and then we're good, make it obscure" and "not just the eyes the whole build should be obscure".
## Where it stands
Branch `claude/dreamy-newton-9x7139`. D = `.claude/skills/shorts-video/out/dave-xbox/`. 15 shots, 1332 frames; frame files are `f_0002.jpg` .. (first number 2, half key frames are the ODD numbers).
- All 15 shot scripts accepted on sheets. Frames per shot: 86, 102, 36, 108, 48, 128, 62, 120, 108, 74, 110, 110, 50, 92, 100.
- Final frames made, contact sheet (10 pictures) read and good: 01, 13 (branch frames-a), 12 (b), 11 (c), 10 (d), 03 (e), 07 + 14 (g). Collected only on the old machine: pull them again.
- 02 (frames-e): made, but BROKEN frames 59, 63, 67, 69, 73 (a leg jumps under the couch for one frame).
- Still rendering: 04 + 05 (f), 08 (h), 06 (b: frames 2-62, a: 63-129), 15 (d: 2-51, c: 52-101).
- 09: rendered on the old lead machine; its finished frames (at least 92 of 108) are pushed to `claude/frames-i`.
- `sfx.json`: times checked against the shot code (levels measured, not heard). `mix_sfx.py` ran fine: mix -16.3 LUFS, peak -2.3 dB. No video is assembled yet.
## Next step
1. New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`; `/opt/bpy/bin/python -m pip install pillow`.
2. From `.claude/skills/shorts-video`: `bash scripts/lead_pull.sh dave-xbox` (all branches, says what is missing), then `PCT=75 SPP=16 bash scripts/render_slice.sh out/dave-xbox 09 2 109` (only fills what frames-i lacks).
3. Fix shot 02: the feet are keyed each key frame by `d.step(...)` with a pole and `toe` (`D/blender/shot02.py`, cut c, line ~52), and the leg rotation most likely flips between two key frames (not proven: seen only on half frames). Make the euler angles of the leg joints `make_compatible` with the key before, in shot02.py after the key loop. Test with half frames: `RTHREADS=1 /opt/bpy/bin/python shot02.py -- 29.5,31.5,33.5,34.5,36.5 25 6` in `D/blender` (file f_00NN = key frame NN/2). Then move the 5 bad frames to `D/renders/tmp/old/shot02/` and render them: `PCT=75 SPP=16 bash scripts/render_slice.sh out/dave-xbox 02 59 73`.
4. Look at the ODD frames of the other shots with fast legs or arms for the same flip (07 jump, 08, 14, 15, 06): `montage renders/tmp/shotNN/f_*[13579].jpg -resize 110x -tile 13x -geometry +1+1 x.jpg`. The normal sheets and lead_check do not catch it.
5. When every shot is full: read the sheets of 04, 05, 06, 08, 09, 15 in `D/renders/tmp/chk/`. Then `python3 blender/mix_sfx.py out/dave-xbox`, `python3 blender/assemble.py out/dave-xbox`, `CRF=20 STYLE=word python3 scripts/subtitles.py out/dave-xbox`.
6. Send the user both versions (captions + clean), one merge to `main`, one line each in `KNOWLEDGE.md` and `STATUS.md`.
## Waiting on the user
Nothing, carry on.
## Decisions
- "Obscure" = strange, surreal, played straight. Nothing from the Mervin videos. The look is approved: do not ask again.
- Script wording, swears included, stays as written. No Xbox logo, no words on screen, only numbers.
- Agents' extras accepted: third eye in 12, eyes on Gary's hat, Dave comes out of the TV in 13, the cat grins with glowing teeth at the end of 15 (`GRIN`).
## User rules said in this chat
none new
## Files that matter
- `D/STATUS.md`, `D/CONTRACT.md` (shot plan), `D/blender/world.py` (rig, `step`, `cuts`, `begin`), `D/blender/shot02.py`
- `.claude/skills/shorts-video/HELPERS.md`, `scripts/lead_pull.sh`, `scripts/render_slice.sh`
## Still running (helper sessions, tag `dave-xbox-render`; each pushes to its own branch `claude/frames-<x>`)
a session_01CmyU1qcpLCm4P8j4tJBirt · b session_01CmyU1pZrihiV6nrtVeCQKu · c session_01CmyU1pBWJSaAPf6gbqokzX · d session_01CmyU1nL5wHrsJLsT4hmkoK · f session_01CmyU1qadNcbTwF32BqiZzf · h session_01CmyU1rKs9H7hSwuReTVcFR
Free: e session_01CmyU1rGUWGZUL58yZBX5sL · g session_01CmyU1prQdQgwNsm7f2yWep. No scheduled tasks, no PRs.
## Traps
- `Guy.key()` shows the eye glints on every frame: hide `<name>_glL/_glR` after `key()` when the person is hidden (fixed in 06 and 09).
- Shot 01 was rendered with an older `world.py`: in blinks a tiny glint can poke through the shut lid; redo only if it shows.
- `eleven.py align` splits this script wrongly: `shots.json` comes from `mkshots.py`.
- Parallel tool calls share the shell folder: use absolute paths.
- Commit no `__pycache__`. The repo is public: no private details.
## How to check it works
Final video 55.5 s, 1080x1920, each word matches its picture, no jumps inside a shot except planned cuts, no single-frame flicker of limbs.
