# Handoff, 2026-12-29: Pigeon 05 "The Funeral", look test stage (part 20 -> 21)
## Goal
Make the fifth PIGEON Short to the finished, sent video. User's last message, word for word: "5. Have other things from the other ideas incorporated into this video tho, Make sure to include swear words and shit" (5 = The Funeral).
## Where it stands
Branch `claude/sweet-hopper-ix10u1` (holds everything of `claude/cool-davinci-0x0ryr`; `main` does not have this work yet). V = `.claude/skills/shorts-video`, P = `V/out/pigeon-05`.
- Done and checked: script (`P/script.md`, shown to the user), voice 69.36 s + word times + mouth curve, 37 cuts (`P/shots.json`).
- Done, first look only: `P/blender/world.py`, `props5.py`, `sheet.py`. All 5 test pictures render without errors (`P/pics/look_test1.jpg`, 40 % size).
- Not started: shot01, brief, agents, render, sound, captions.
## Next step
1. New machine: `cd V && bash scripts/pigeon_setup.sh afrikaans_church_interior church_museum chapel_day white_chapel`.
2. Fix what the first test showed (`P/pics/look_test1.jpg`):
   - Faces are far too dark (bright windows behind): more light from the camera side (higher `sun` strength in PLACE, or a soft area light near the camera in `run`), maybe slightly lighter skins.
   - Unc's face points at the ceiling and is dark: turn it more to the camera (head yaw / roll in `unc()`, `lie` up to about 35). His fork was not readable: check it close up. Blanket over his belly is missing in the test.
   - Pans: walls look white with a dark front, noodles read as crumbs from far: more yellow-orange, more visible noodles, plain light foil.
   - `person()` belt stripe (`st` colour) shows through suits: set `st` = `top` for suited people, or cover it. Preacher: check that robe and stole sit outside the body.
   - Ghost reads well. Robber mask reads well. Door wall works but floats small in the church at y = 4: check scale and that its foot stands on the floor.
   - Untested: places `altar`, `church2`, `church3`; `unc(up=1)`, `sitter`, `mourners`, `hanky`, `tears`, `blanket`, `spray` close up, `coffin(wheels=1, lid=0)`.
   Test: `cd P/blender && RTHREADS=1 /opt/bpy/bin/python sheet.py -- still 40 10 1` (1 box, 2 people, 3 ghost + robber, 5 door; 4 food with `PL=food`). Run up to 4 at the same time.
3. `shot01.py` = the look (pattern: `V/out/pigeon-04/blender/shot01.py`). Look at it at full size. No design question to the user.
4. `brief_text.md` + `make_brief.py` (copy from `V/out/pigeon-04/`, change names and continuity), commit, push.
5. 6 `shorts-render` agents in worktrees (r1 02-07, r2 08-13, r3 14-19, r4 20-25, r5 26-31, r6 32-37), then 8 render helpers (`V/HELPERS.md`, branches `claude/frames-a..h`), this session renders too.
6. `make_sfx.py`, mix, `assemble.py`, `subtitles.py`, checks, send, `POST.md`, one merge to main.
## Waiting on the user
Nothing for the video: carry on. Open side question, do not stop for it: which profile picture 1-6 (`V/out/pigeon-pfp/v2/options.png`, sent) and should it move.
## Decisions
- User turned down all five first ideas (Wedding, Airport, Gym, Museum, Hospital) with "New ideas". Batch 2: Bank, Drone son, Haunted House, Hat, Funeral; picked Funeral. Mixed in: robber yelling "where the bread at" (Bank), ghost (Haunted House), man faking it for free food (Hospital).
- Look is final (clay bodies, realistic faces, talking beak, photo world). No design questions, no test clips. Swearing stays, no slurs. No Kevin or Denise in 05.
- Loop: last line "I always open with..." -> first line of the video.
## User rules said in this chat
None new.
## Files that matter
`P/SHOTPLAN.md` (all 37 shots), `P/STATUS.md`, `P/blender/world.py` + `props5.py`, `V/PIGEON.md` (series rules), `V/HELPERS.md`, `V/out/pigeon-04/` (brief_text.md, make_brief.py, make_sfx.py, POST.md, blender/shot*.py) = the pattern, `V/pigeon2d/clay.py` + `claybody.py` (long: read only the docstrings and the parts you need), `.claude/KNOWLEDGE.md`.
## Still running
Nothing. No helpers, reminders, PRs or jobs.
## Traps
- `world.py` of 05 imports `props.py` and `p3_r*.py` from `../pigeon-04/blender` by path; those old kits do `from world import *` = 05's world.
- `cdn.polyhaven.com` is blocked here; `dl.polyhaven.org` works (1k and 8k files), so no permission is needed.
- `eleven.py` wants a key in the env: `export ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY:-sk_dummy}` (the proxy puts in the real one).
- Do not print `clay.py`, `claybody.py`, `props.py` whole: they filled this chat.
- Memory note "pitched ideas log": a line about batch 2 was sent, not confirmed yet.
- The chat may be too many handoffs deep to start sessions. Test `create_session` with the first helper early; if refused, ask the user to open a fresh chat on this branch.
- Never `git push --force`; helper branches `claude/frames-a..i` are fixed and reused. Do not run `.claude/hooks/context_watch.py` without input. Repo is public.
## How to check it works
1080x1920, 24 fps, about 69.4 s, -15 to -16.5 LUFS, no black / frozen / silent parts, `lead_check` clean, one picture per shot with captions looked at, last frame matches the first.
