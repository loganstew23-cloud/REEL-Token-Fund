# dave-xbox: brief for the build agents
D = `.claude/skills/shorts-video/out/dave-xbox/`. Read first: `D/CONTRACT.md` (your shots), `D/blender/world.py` (all of it: rig, props, room, helpers), `D/blender/shot01.py` = the PATTERN, `D/blender/looks.py` (gary, cat). Look at `D/renders/look/*.jpg` and shot 1's sheet (path in your prompt).
## Script
`D/blender/shotNN.py`: `args()`, `setup`, `begin(__file__)` (F, at), set, `T.anim_setup(F)`, acting keyed EVERY key frame (1..F+2, a function of f; pose -> stretch -> sit/place -> reach -> expr -> key), camera with `cam_path`, last line `W.run(__file__, F, (a, b, c))`. Several cuts in one shot: one camera per cut + `cuts((1, camA), (20, camB))`; everybody is keyed on every frame and jumps at the cut frame (the kit removes the smear). Things that must appear/vanish at a cut: key `hide_render`, it snaps.
Your helpers and new props: `D/blender/kit_qN.py`. Edit no shared file; tell the lead about bugs.
## Quality bar
- First AND last frame of every shot are strong pictures. Faces lit, big, readable on a phone. Subject inside the middle 80 % of the width; keep the band at 62-74 % of the height free of the key thing (captions sit there in one version).
- Snappy: anticipation, hit ON the word's frame, overshoot, settle, always a little alive (breathing, wobble). No long dead holds, except shot 5's joke.
- Every shot has at least one thing that is impossible and creepy-funny, played straight. Invent more small ones in the background (a picture that breathes, a chair leg that scratches itself) but keep the main action clear.
- House never level: camera roll 4-9 degrees, slowly changing. Wide lens (17-24) for people, 30-50 for macro.
- At least one warm and one cool colour in each frame. Night shots stay READABLE. No grey, flat or empty frames.
- Hands really touch, feet planted (`g.walk` prints a warning when the stride is too long), nothing cuts through anything, nothing blocks the lens, no floating parts, no popping. Walls between camera and action: `room(hide=...)` or hide the furniture as in shot01.
- Known: `expr()` sets the mouth: 'teeth' is the too-wide grin. `reach`/`step` need the pose set before. Lids at .3-.5 = normal Dave.
- Speed: no bpy.ops in loops, at most 6 real lights, under 25 s to build the scene.
## Check
`cd D/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- 1,6,12,18,24,30 25 6` = contact sheet `D/renders/tmp/sheetNN.jpg` (about 3-5 s a frame). READ it, judge the MOTION, fix, repeat. At the end one denser sheet around the fastest action, and a, b, c at 50 12: read them full size, hunt flaws, fix. 4 cores are shared by 6 agents: ONE Blender at a time each, RTHREADS=1. Never run `anim`. Never kill a process you did not start.
## Git
Own worktree and branch. First: `git merge --ff-only claude/dreamy-newton-9x7139`. Commit only your `shotNN.py`, `kit_qN.py` after EACH finished shot. No push, no merge to others. No `__pycache__`.
## Hand back (short)
Branch, worktree path, commit, absolute sheet + abc paths, flaws found and fixed, kit bugs, what is still weak.
