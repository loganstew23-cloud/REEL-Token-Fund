# Build agent brief: Shadow Walked Out
`S = .claude/skills/shorts-video/`, `D = S/out/shadow-walked-out/`. Read first: `D/CONTRACT.md`, `D/prompts.md` (your shots + neighbours), `D/words_by_shot.txt`, `D/blender/world.py` (whole docstring, then the sets you use), `D/blender/shot01.py` (STRUCTURE to copy), `D/blender/looktest.py` (example calls), "Characters" in `S/ROBLOX.md`, `S/blender/blocky.py` (rig, POSES), `S/blender/blocky_act.py` (plant, walk, reach). `W.S` = stolen-sun kit, `W.V` = volcano kit, `W.K` = ocean kit: helpers only, never their places.
Look examples: `D/renders/shot01-?.jpg`. Match that colour, light and sharpness. Other sets: render `looktest.py` once.
## Each script `D/blender/shotNN.py`
Args `-- <a|b|c|frame|anim> <pct> <spp>`. Your helpers and own sets go in `D/blender/kit_q<N>.py`.
- Camera from a `path(f)` keyed every 2 frames up to F+2: smooth, eased, one direction, calm. Clear lane: nothing brushes or blocks the lens. No motion blur, no DOF.
- Every verb lands on its word frame. Hands really hold props (check the far hand). Faces change with the beat and are lit. Moves of a shadow person: big, clear, readable silhouettes (arms away from the body, profile or 3/4 steps).
- Shadow person: for flat/lying ones key `W.lay` and keep its root at (0, 0, 0). A small neon or lamp straight behind it helps the rim.
- At least one warm + one cool colour in every frame. Fill the lower third (portrait frames show a lot of floor): props, reflections, people.
- Small life everywhere: lanterns sway, steam, crowd bounces, water moves. Nothing pops in without an action.
- Speed: scene build < 25 s; a 75% / 16 spp frame < 60 s with `RTHREADS=2`. Never bpy.ops in loops, never closest_point_on_mesh/ray_cast on objects: use W.join / W.put. At most 6 real lights.
- blocky trap: `B.finish()` sets all keys to Bezier; for linear motion key past both ends. `body` lean tilts the legs: use `A.plant`.
## Check (all of it)
Key frames a b c plus two in-betweens at `-- <f> 36 8`. READ every render yourself. Then an 8-frame strip across the shot for motion. Fix unasked: empty foreground, floating/buried feet, hidden or dark faces, blocked view, clipping, flat or grey frames, wrong sides, writing, popping. Then final a b c at 60 16.
## Rules
Own worktree + branch. Step 1: `git merge --ff-only claude/great-goodall-1t7ca9`. Commit only your own files (`shotNN.py`, `kit_qN.py`, `renders/shotNN-*.jpg`, `git add -f` if ignored), after EACH finished shot. Never push or merge elsewhere. Do not edit world.py or shared kits: override in your kit and report the bug. 4 cores shared by 4 agents: ONE Blender process at a time each, `RTHREADS=1` or 2, every command under 2 minutes; never kill processes you did not start. Temp files only in the scratch subfolder you are given.
The strongest picture of the shot must be in its last 4 frames. Finish the polish BEFORE you hand over.
## Hand back (short)
Branch, commit, shots, key frame paths, seconds per frame, found-and-fixed list, kit bugs.
