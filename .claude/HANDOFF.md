# Handoff: shadow video finished (part 5)

## 1. Goal
Roblox-style Short "What Would You Do If Your Shadow Got Up and Left?" = DONE and sent to the user 2026-12-23 07:45 UTC. The user's last message was "eta?". Now: wait for their verdict, fix what they name, or start the next video.

## 2. Where it stands
Branch `claude/great-goodall-1t7ca9`, merged to `main` (579d854). `S = .claude/skills/shorts-video/`, `D = S/out/shadow-walked-out/`.
Checked: 1080x1920, 24 fps, 60.5 s, no black / frozen / silent parts, -16 LUFS, contact sheet of every shot and a 30-picture sheet looked at. Not checked: nobody has watched it in full motion with sound (Claude sees stills only).

## 3. Next step
Tell the user in 3 lines: the video is done and was sent in the old chat, tell me what to change, or give me the next idea. Then stop and wait.
If a shot must change: fix `D/blender/shotNN.py`; `bash S/scripts/setup_blender.sh`; get the old frames with `cd S && bash scripts/lead_pull.sh shadow-walked-out`; move the bad ones to `D/renders/tmp/old/shotNN/`; render (`scripts/render_slice.sh`), then `blender/mix_sfx.py D`, `blender/assemble.py D`, `CRF=20 STYLE=word python3 scripts/subtitles.py D`.

## 4. Waiting on the user
Their verdict on the video. Nothing blocks.

## 5. Decisions
Said no to: compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sounds. Helper branches are fixed names `claude/frames-a..i`, reused. Shots 09, 10 and 13 have small accepted oddities (see STATUS.md).

## 6. User rules
`CLAUDE.md` (caveman replies), `S/ROBLOX.md`, `S/HELPERS.md`. After a usage stop start again at once at 4:30 am Central. No PR, one merge to main at delivery.

## 7. Files that matter
`D/STATUS.md` (log), `D/script.md` (upload text at the end), `D/sfx.json`, `S/ROBLOX.md`, `.claude/KNOWLEDGE.md`.

## 8. Still running
None. Helpers A-H are archived, the 4:30 restart is deleted (work done).

## 9. Traps
- Frames of all shots are on `claude/frames-a..i` (12 and most of 10 on `-i`). `short_phone_subs.mp4` itself is gitignored: the copy sent to the user is the one that lasts.
- Context watcher: the hook does fire now. `list_events` on a helper costs 30k tokens; use `get_session`.
- `db` in sfx.json is an average: check peaks of short clicks in `sfx_only.wav`.

## 10. How to check it works
`ROBLOX.md` "Build" step 7.
