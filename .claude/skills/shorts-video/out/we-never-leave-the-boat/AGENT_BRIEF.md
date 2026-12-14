# Render agent brief — We Never Leave the Boat (Roblox-style)

Folder: `.claude/skills/shorts-video/out/we-never-leave-the-boat/` (below: `D/`). Skill: `.claude/skills/shorts-video/` (below: `S/`).
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (style sheet, cast, your shots' prompts), `D/script.md`, `D/blender/world.py`,
`S/blender/blocky.py` (kit), `D/blender/shot01.py` (finished example: header, argv, FRAMES, KEYF, render block).
Look at the approved look: `D/renders/look/ext.jpg` (ship + sea), `boil.jpg` (boiler room + Louis), `deck.jpg` (sun deck), `face.jpg` (cast),
`D/renders/shot01-a/b/c.jpg`, and the user's reference frames `D/reference/ref_sheet.jpg` (match its camera energy and look).
Scripts that made the look tests: `D/blender/looktests/*.py` (examples of building each set and posing people).
The user is asleep and pre-approved everything: never ask, just make it great and interesting.

## THIS VIDEO IS NOT THE DEFAULT TOON LOOK
Ignore the DEFAULT-look parts of RENDER.md / BLENDER.md / your agent file (stick figures, ink outlines, Poly Haven textures).
Build with `blocky.py` (B) + `world.py` (W) + toolkit primitives (T.box/cyl/sphere/tube/tri_obj, T.cam_key). Timing, keys, file layout
and the a/b/c/anim/<frame> modes are the same as the template.
Order in every script: `s = B.reset(spp=spp, pct=pct)` -> `B.sunny(...)` or `B.night()` (or W.boiler_room, which sets its own world)
-> build -> `T.anim_setup(FRAMES)` -> keys -> `B.finish()` -> optional `B.shake` -> render block. (Sky/haze must be set BEFORE materials are made.)

## Your job
For each of your shots write `D/blender/shotNN.py`, modelled on `shot01.py`:
1. Build the set from W plus new story props in `D/blender/kit_q<N>.py` (your quarter number): low-poly toy look, nothing floating,
   everything sitting on what it touches (feet on floors, cups in hands, chairs on tiles).
2. Key the whole shot over its FRAMES. Act out every verb in the narration AND the prompt action with B.Blocky poses
   (`c.at(f, loc, rot_z, 'pose', expr, **overrides)`, `B.run`, `B.walk`, `c.sit_at`, `c.lie_at`, presets in `B.POSES`, add your own
   poses as dicts). Snappy timing (anticipation, overshoot, hold). Faces change with the emotion (`c.face(f, 'scream')` etc.).
   Land the key visual on its words (D/sentences.json has word-level sentence times; subtract cut_in).
3. Camera always moving, fast and smooth (T.cam_key with 3-6 keys; push / orbit / fly-through / whip), 9:16 framing (subject within the
   middle 60% of the width). Motion blur is on; DOF on close shots.
4. `B.finish()` after all keys. Args `-- <mode> <pct> <spp>`; default spp 16.
5. Check: render key frames `a b c` at 40% 12 spp (`-- a 40 12`, ~10-30 s each), ONE render at a time, never `anim`, then Read them.
   Also test single frames at contact moments (`-- <frame> 40 12`). Time one frame at `-- <f> 60 12` with `taskset -c 0` once per shot:
   must be under ~90 s (else simplify: fewer objects, detail=0.6 ship, smaller ocean rep, fewer lights).
6. Hunt and fix flaws unasked after every render: floating or buried parts/feet, clipping, faces hidden, props not touching
   hands, camera inside walls, unreadable action, dark or washed frames, empty boring frames. Fix, re-render, re-check.

## Rules
- Do NOT edit `blocky.py`, `world.py`, `toolkit.py` or `shot01.py` (others import them). Work around bugs in your kit file and report them.
- Never change the cast's look (builders in W). Louis is always `W.louis()`.
- No words anywhere. Numbers only on the props listed in CONTRACT.
- Do not run git and do not run `render_queue.sh` (the lead renders all frames). A low-priority render of shot 01 may be running: ignore it.
- Keep CPU fair: one Blender process at a time. Finish within ~75 minutes.

## Hand back (final message, short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, and your found-and-fixed list.
