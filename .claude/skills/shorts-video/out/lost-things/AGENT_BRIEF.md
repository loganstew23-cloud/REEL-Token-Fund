# Build agent brief: Lost Things
`S = .claude/skills/shorts-video/`, `D = S/out/lost-things/`. Read first: `S/ROBLOX.md`, `D/CONTRACT.md`, `D/prompts.md` (your shots + neighbours), the docstring of `D/blender/world.py`, `D/blender/shot01.py` and `D/blender/looktest.py` (STRUCTURE to copy: argv, F, KEYF, path(), acting, render block). Then only docstrings and grep, never whole big files: `S/blender/blocky.py` (rig, POSES, EXPR), `S/blender/blocky_look.py`, `S/blender/blocky_act.py` (plant, walk, reach), `S/blender/blocky_town.py` (hold). `W.N` = shadow-walked-out kit (sky, crowd, umbrella, hill), code only, never its places. Older kits listed in `.claude/KNOWLEDGE.md` "Reusable kits" may lend code.
Look to match: `D/renders/shot01-a.jpg`, `-b`, `-c`.
## Each script `D/blender/shotNN.py`
`W.setup(look, spp, pct)` -> sets (only what is seen) -> cast/props -> `T.anim_setup(F)` -> keys -> camera -> `W.finish()` -> `A.render_block(s, mode, KEYF, __file__)`. Args `-- <a|b|c|frame|anim> <pct> <spp>`. Your helpers go in `D/blender/kit_q<N>.py`.
- Camera from a `path(f)` keyed every 2 frames up to F+2: smooth, eased, one direction, calm. Nothing brushes or blocks the lens. If the camera has any roll or looks steeply: `.to_euler('XYZ', prev)`.
- Every verb acted, landing on its word frame. Feet on the ground, hands really hold props (check the far hand too). Faces change with the beat and are lit: `W.face_light` near faces at night.
- Fast legs and arms can flip on half frames: look at odd half frames too (frame arguments may be 10.5).
- Light: at least one warm + one cool colour per frame. Dark shots stay readable on a phone.
- Speed: scene build < 25 s; a 75% / 16 spp frame < 60 s with `RTHREADS=2`. No bpy.ops in loops. At most 6 real lights. `emission_sampling = 'NONE'` on non-glow materials.
## Check (all of it)
Key frames a b c plus two in-betweens at `-- <f> 36 8`. READ every render yourself. Then an 8-frame strip across the shot for motion. Fix unasked: bare foreground, floating or buried feet, hidden or dark faces, blocked view, things cutting through each other, flat or grey frames, wrong sides, writing, popping. One frame from behind for any new character, one with eyes shut for the main face. Then render final a b c at 60 16.
## Rules
Step 1: `git merge --ff-only claude/dreamy-newton-9x7139` (your worktree starts from the default branch). Own worktree + branch, commit only your own files there (`shotNN.py`, `kit_qN.py`, `renders/shotNN-*.jpg` with `git add -f`). Never push or merge anything else. Do not edit world.py or shared kits: override in your kit and report the bug. The machine has 4 cores shared by 6 agents: ONE Blender process at a time each, `RTHREADS=1` or 2; never kill processes you did not start (no `pkill`). Temp files only in the scratchpad subfolder you are given. No `__pycache__` in commits. Commit after EACH finished shot. No model names in commits or files.
## Hand back (short)
Worktree path, branch, commit, shots, key frame paths, seconds per frame at 75 16, found-and-fixed list, kit bugs.
## Learned earlier
- The last 4 frames must show the strongest picture of the shot.
- Finish the polish BEFORE you hand over.
- A reused figure from another set brings its lights along: delete them.
- Hard-edged light pools crossing a person look like a light switch: soften.
