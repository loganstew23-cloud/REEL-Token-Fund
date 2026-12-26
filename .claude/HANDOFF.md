# Handoff, 2026-12-26: DAVE XBOX short (part 6 -> 7)
## Goal
A 55 s vertical low-poly video from the user's own script about Dave who just wants to play Xbox. Last requests, word for word: "okay just make his eyes red and then we're good, make it obscure" and "not just the eyes the whole build should be obscure".
## Where it stands
Branch `claude/dreamy-newton-9x7139`. All in `.claude/skills/shorts-video/out/dave-xbox/` (= D). 15 shots, 1332 frames, frames per shot = round(len*12)*2 from `shots.json`.
- Accepted (sheets read by the lead): 01, 10, 11, 12, 13.
- Built by agents, NOT yet reviewed by the lead: see the list below.
  - 04, 05, 06: agent says done (06 has a 3rd cut at 20.02).
  - 03, 07, 08: agent committed as done. 14, 15: committed; 14 was being changed to the `kit_q5` props of shot 13 (check that it matches 13's last picture).
  - 02 and 09: saved in the middle of the work, may be unfinished or missing: check they exist and run; build what is missing from `CONTRACT.md`.
- Sounds: `sfx/`, `sfx.json` (32 events, levels measured, not heard). No frame is assembled yet.
## Next step
1. New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`; `/opt/bpy/bin/python -m pip install pillow`.
2. Review the unreviewed shots: `cd D/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- 1,7,13,... 25 6` -> sheet `D/renders/tmp/sheetNN.jpg`; run up to 4 shots at once. Judge against `CONTRACT.md` + `AGENT_BRIEF.md`. Fix or finish what is weak (yourself or with a `shorts-render` agent). Commit + push.
3. Start more render helpers (max 8 in all; prompt template in `HELPERS.md`, model sonnet, branches `claude/frames-c` .. `-h`, tag `dave-xbox-render`). Shots 10 (74 frames) and 11 (110) can go AT ONCE, before the review. Split so each has about 140 frames; this machine renders too (about 30 s a frame at PCT=75 SPP=16).
4. Collect: `bash scripts/lead_pull.sh dave-xbox` (from `.claude/skills/shorts-video`), read every contact sheet.
5. Check `sfx.json` times against the real action (cuts moved: 08, 12, 13, 14), `python3 blender/mix_sfx.py out/dave-xbox`, `python3 blender/assemble.py out/dave-xbox`, `CRF=20 STYLE=word python3 scripts/subtitles.py out/dave-xbox`.
6. Send the user both versions (captions + clean), one merge to `main`, one line each in `KNOWLEDGE.md` and `STATUS.md`.
## Waiting on the user
Nothing, carry on.
## Decisions
- "Obscure" = strange, surreal, played straight. Nothing from the Mervin videos. The look is approved: do not ask again.
- Script wording, swears included, stays as written. No Xbox logo, no words on screen, only numbers.
- Agents' additions accepted: cat opens its third eye in 12, Gary's hat has eyes, 13 has 3 cuts and Dave comes out of the TV into the game.
## User rules said in this chat
none new
## Files that matter
- `D/CONTRACT.md` (shot plan, continuity), `D/AGENT_BRIEF.md` (quality bar), `D/blender/world.py` (rig, room, `gaze`, `stretch`, `walk`, `cuts`, `cam_path`, `run`), `D/blender/shot01.py` (pattern), `D/blender/kit_q4.py` (`clock_patch`, `dead_fish`), `kit_q5.py` (`fighter`, `island`, `game_moon`), `D/mkshots.py`
## Still running
- Helper a: session_01CmyU1qcpLCm4P8j4tJBirt, branch `claude/frames-a`, shots 01 + 13. Helper b: session_01CmyU1pZrihiV6nrtVeCQKu, branch `claude/frames-b`, shot 12. They render an older `world.py`: in blinks an eye glint pokes through the shut lid (few frames, tiny); redo those frames of 01 only if it shows. Both can take more shots by message.
- The 6 build agents ended with the old machine; their work is merged.
- No scheduled tasks or PRs.
## Traps
- `eleven.py align` splits this script wrongly: `shots.json` comes from `mkshots.py`.
- `Guy.pose` lean > 0 = forward, nod > 0 = chin down. Order: pose, stretch, sit / place, reach, expr, key.
- `Cat`: side eyes look 14 degrees outwards in close-ups, turn `c.eye[1]`, `c.eye[-1]` in; neck lifts open a hole at the collar.
- Commit no `__pycache__`. The repo is public: no private details.
## How to check it works
Final video 55.5 s, 1080x1920, each word matches its picture on the contact sheets, no jumps inside a shot except planned cuts.
