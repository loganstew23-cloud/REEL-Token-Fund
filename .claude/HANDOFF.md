# Handoff: The Phone, realistic stickman motivation Short (part 3), 2026-12-24

## 1. Goal
A finished vertical Short (1080x1920, 24 fps, 44.5 s, silent), slug `the-phone`. One building cut open: TOP flat = a man who builds a robot every night, BOTTOM flat = the same man who scrolls on his phone. Last request, word for word: **"Ok so don't ask me for approval for anything, i expect to see a finished video in the morning, make your own twist on it, Show a deep advancement in their life"**. Just before it: "I give you permission to make the whole video, have a slight header at the top that says something and also have a little more separation between the two lifestyles, just a little more".

## 2. Where it stands
`V` = `.claude/skills/shorts-video/out/the-phone/`, branch `claude/nifty-archimedes-8i8tny`. Story: `V/CONTRACT.md` (9 shots). Kit: `V/blender/life.py` + `world.py`.
- Built and looked at by the lead: shots 01, 03, 04, 09 (good). All 9 shots are built and merged. NOT looked at by the lead: 02, 05, 06, 07, 08.
- Header "Same 2 hours. Every night." + day counter in the wider gap: `V/finish.py`, tested on one still.
- Frames: being rendered by helper sessions, section 8. Quality 100% / 20 samples.

## 3. Next step
1. Setup: `python3 -m venv /opt/bpy && /opt/bpy/bin/pip install -q bpy==5.3.0 pillow`, then the two `ph_raw.py` lines in `V/render.sh`.
2. Look at every shot not yet looked at: `cd V/blender && timeout 110 /opt/bpy/bin/python shotNN.py -- strip 10 40 6` (about 40 s) -> `V/renders/tmp/key/sNN_strip.jpg`. Check: action readable, limbs through things, hand-overs 7->8->9 match CONTRACT.md, hands touch. Fix small flaws yourself.
3. Start the render of each good shot not yet in section 8: a new helper on the next free branch (`claude/frames-f`..`-h`), or a message to a finished one. Prompt = copy the one in section 8. Frames = seconds x 24: 02 = 96, 05 = 120, 06 = 108, 07 = 120, 08 = 132.
4. Collect: `cd .claude/skills/shorts-video && bash scripts/fetch_frames.sh out/the-phone claude/frames-a` for each branch (do NOT use lead_pull.sh, it counts frames differently). Then `python3 scripts/lead_check.py out/the-phone/renders/tmp/shotNN` and read the contact sheet of each. "jump" at light changes (lamp dies, door opens) is normal.
5. `python3 V/finish.py` (Pillow in system python) -> `V/the-phone.mp4`. It refuses to run with missing frames. Look at about 30 pictures from the finished file, check 1080x1920, 24 fps, 44.5 s, header readable, days right.
6. Send the mp4 (SendUserFile, plus a push notification if that tool exists) with a title + description. Update `V/STATUS.md`, one line in `.claude/KNOWLEDGE.md` (the function-of-time kit `life.py`), commit, push, ONE merge to main, archive the helper sessions, remove leftover worktrees.

## 4. Waiting on the user
Nothing, carry on. The user is asleep: ask nothing, name the choices in the final message.

## 5. Decisions
- Days 1, 30, 100, 365, 1000, 3650, 10000; both men grow old. Twist: the builder's robot brings the old scroller the pencil; he draws his first line, his room turns to blueprint, the calendar falls to day 1 = same picture as the start, so it loops.
- Camera never moves; hard cuts; black, navy, white-blue only; plain figures without faces. The user rejected a boat. No voice, no music ("no music anywhere", earlier MOTIVATION rule): the file is silent.
- In shot 1 both flats are identical grey rooms on purpose.

## 6. User rules said in this chat
None new.

## 7. Files that matter
`V/CONTRACT.md`, `V/AGENT_BRIEF.md`, `V/blender/life.py` (docstring = API), `V/blender/shotNN.py`, `V/render.sh`, `V/finish.py`, `V/sheet.py` (test pictures side by side).

## 8. Still running
Helper sessions (tag `the-phone-render`, model sonnet), each pushes to its branch; a branch commit older than 2026-12-24 08:30 UTC is an old video:
- a `session_01CmyU1o13E2sEf5N2753ynR` -> `claude/frames-a`: shot 01, frames 1-132
- b `session_01CmyU1oEXLoa4K5KgoCV1pR` -> `claude/frames-b`: shot 09, 1-144
- c `session_01CmyU1pHw1dmA7z1G1QNY6r` -> `claude/frames-c`: shot 04, 1-120
- d `session_01CmyU1nZoBxkhKLHUfV3rxJ` -> `claude/frames-d`: shot 03, 1-96
- e -> `claude/frames-e`: shot 05, 1-120
Not started: shots 02, 06, 07, 08, and 01/09 again after the fix.
They end their own chat with counts; they do not message the lead. Check with `git ls-remote origin 'refs/heads/claude/frames-*'` or `get_session`.
Helper prompt: "You are a render helper for "The Phone" short. Only render frames and push them; do not change code. 1. `git fetch origin claude/nifty-archimedes-8i8tny`, `git checkout -B work FETCH_HEAD`; check that blender/shotNN.py exists. 2. In the background (2-hour timeout), once: `bash .claude/skills/shorts-video/out/the-phone/render.sh "NN 1 COUNT"`; it must print DONE, else run again. 3. `git add -f` only `.../the-phone/renders/tmp/shot*/f_*.jpg`, commit; `git fetch origin BRANCH && git merge -s ours --allow-unrelated-histories --no-edit FETCH_HEAD` (never force); `git push -u origin HEAD:BRANCH`. 4. End with count, minutes, hash. No pull request."

## 9. Traps
- MATCH shot 09 to the real end of shot 08 before rendering 09 again (do both fixes in one go): B's pencil is scale 1.7 (normal size was invisible), at the end of 08 held with `hold(B,'rh', off=(0,.02,.055), rot=(5,0,0))`, tip up, then it must turn to the wall for the drawing (rot about 78,0,0); B starts at yaw -35; the robot below starts with turn 42, nod 8; K holds a normal pencil (`rh`, rot (80,0,0)). Consider the same 1.7 pencil in shot 01. Compare still 08 at 5.45 s with 09 at 0 s.
- Weak spots the builders named in 07/08: the robot walks in below too fast (about 2.4 m/s), the top robot covers K during the hand-over, A's pointing down is small, hand-overs checked on stills only. Look at these first.
- PENCIL FIX: shots 01 and 09 had the pencil pointing backwards (hold rot x -70, right is +78). Fixed in the code after helpers a and b had started. Check two stills (01 at 4.2 s, 09 at 4.0 s), then render 01 frames 58-132 and 09 frames 1-144 again: move the old ones away first (delete them in the helper's own folder too, or render.sh skips them; fetch_frames.sh never overwrites a frame that is here).
- Limb skin glows orange on thin limbs when lit from behind (subsurface): shot 05 sets it to 0 for the visitor; check shot 08 and 09 at the open door.
- `eyes=0` on a robot still glows a little; about -.021 is off. `Man` ignores `turn`.
- Always `cd` with the full path first: the shell folder changes by itself.
- Never judge a helper by its branch alone, old videos live there too.

## 10. How to check it works
`python3 V/finish.py` prints the length 44.5; ffprobe shows 1080x1920 at 24 fps; a sheet of 30 pictures tells the story with no sound.
