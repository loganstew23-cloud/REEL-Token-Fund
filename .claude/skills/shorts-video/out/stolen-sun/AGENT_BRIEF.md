# Build agent brief: Stolen Sun
`S = .claude/skills/shorts-video/`, `D = S/out/stolen-sun/`. Read first: `D/CONTRACT.md`, `D/prompts.md` (your shots + neighbours), `D/blender/world.py`, `D/blender/shot01.py` (STRUCTURE to copy: argv, F, KEYF, path(), acting tables, render block), `S/blender/blocky.py` (rig, POSES, EXPR), `S/blender/blocky_act.py` (plant, walk, reach, render_block), `S/blender/blocky_town.py` (car, hold). `W.V` = the volcano kit (never its towns) (`S/out/every-volcano/blender/world.py`: lantern, garland, bridge, puff_mesh, crowd, NT shader helper), `W.K` = the ocean kit (ONLY join, put, two, n2, sm, hull: never its beach things).
Look examples: `D/renders/look/*.jpg` (hook_city_day, hook_city_dark, cloud, giants, baby). Match that colour, light, sharpness and mood (funny-calm, a little eerie).
## Each script `D/blender/shotNN.py`
`W.setup(mode, spp, pct)` -> sets (only what is seen) -> cast/props -> `T.anim_setup(F)` -> keys -> camera -> `W.finish()` -> `A.render_block(s, mode, KEYF, __file__)`. Args `-- <a|b|c|frame|anim> <pct> <spp>`. Your helpers go in `D/blender/kit_q<N>.py`.
- Camera from a `path(f)` keyed every 2 frames up to F+2: smooth, eased, one direction, calm. Keep a clear lane: nothing brushes or blocks the lens. No motion blur, no DOF.
- Every verb acted, landing on its word frame. Feet on the ground, hands really hold props (check the far hand too). Faces change with the beat and are lit: add a soft W.light near the faces when they are dark.
- Things that float bob gently. Cloth, scarf, ropes, flames, lava, plumes all move. Nothing pops in on screen without an action.
- Light: at least one warm + one cool colour in every frame. Dark shots stay READABLE on a phone: faces and main shapes clearly visible.
- Speed: scene build < 25 s; a 75% / 16 spp frame < 90 s with `RTHREADS=2`. Never bpy.ops in loops, never closest_point_on_mesh/ray_cast on objects: use W.join / W.put. Few real lights (<= 6).
## Check (all of it)
Key frames a b c plus two in-betweens at `-- <f> 36 8`. READ every render yourself. Then an 8-frame strip across the shot for motion. Fix unasked: bare foreground, floating/buried feet, hidden or dark faces, blocked view, objects cutting through each other, flat or grey frames, wrong sides, writing, popping. Then render final a b c at 60 16.
## Rules
Own worktree + branch, commit only your own files there (`shotNN.py`, `kit_qN.py`, `renders/shotNN-*.jpg` with git add -f if ignored). Never push or merge. Do not edit world.py, space.py or shared kits: override in your kit and report the bug. The machine has 4 cores shared by 4 agents: ONE Blender process at a time each, `RTHREADS=1` or 2; never kill processes you did not start. Temp files only in the scratchpad subfolder you are given. Commit after EACH finished shot.
## Hand back (short)
Branch name, shots, key frame paths, time per frame, found-and-fixed list, kit bugs.
## Learned last time
- Look at every character from behind and from the side too. Finish the polish BEFORE you hand over.
- A dark last frame = weak: the last 4 frames must show the strongest picture of the shot.
- `W.finish()` frosts every up-facing surface in 'city' mode except names with skin, Face, hair, Giant, Lamp, Ice, Star, Scarf, Hood, Cloud, '_' ; name your own unfrosted materials like that, or pass noFrost=('Name',).
