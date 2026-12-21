# Build agent brief: Ocean Drained
`S = .claude/skills/shorts-video/`, `D = S/out/ocean-drained/`. Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (your shots), `D/script.md`, `D/blender/world.py`, `D/blender/deep.py`, `D/blender/shot01.py` (STRUCTURE to copy: argv, FRAMES, KEYF, path(), clear lane, render block), `S/blender/blocky.py` (rig, POSES, EXPR), `S/blender/blocky_act.py` (plant, walk, reach, render_block), `S/blender/blocky_town.py` (car, hold).
Look examples: `D/renders/look/*.jpg`. Match that colour and sharpness.
## Each script `D/blender/shotNN.py`
setup -> sets (only what is seen) -> cast/props -> `T.anim_setup(FRAMES)` -> keys -> camera -> `B.finish()` -> `A.render_block(s, mode, KEYF, __file__)`. Args `-- <a|b|c|frame|anim> <pct> <spp>`. Your helpers go in `D/blender/kit_q<N>.py`.
- Camera from a `path(f)` function keyed every 2 frames: smooth, eased, one direction. Print height above ground + distance to big props; keep a clear lane so nothing blocks or brushes the lens. NO motion blur, no depth-of-field smear (user: moving video must be as clear as the stills).
- Every verb acted, landing on its word frame. Feet on the ground, hands really hold props. Faces change with the beat.
- Scene build must stay under 25 s and a 70% / 16 spp frame under 90 s on ONE thread pair (`RTHREADS=2`). Never use bpy.ops in loops or closest_point_on_mesh/ray_cast on objects (each forces a full scene refresh, cost us 100 s): use W.join/W.put.
## Check
Key frames a b c plus two in-betweens at `-- <f> 36 8`. READ every render. Then a 6-frame strip across the shot for motion. Fix unasked: bare or blurry foreground, floating/buried feet, hidden faces, blocked view, dark or flat frames, wrong sides, writing.
## Rules
Own worktree + branch, commit only your own files there (`shotNN.py`, `kit_qN.py`, `renders/shotNN-*.jpg`). Never push or merge. Do not edit world.py, deep.py or shared kits: work around and report. Two Blender processes at most, one when others are busy. No words on screen.
## Hand back (short)
Branch name, shots, key frame paths, time per frame, found-and-fixed list, kit bugs.
