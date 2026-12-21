# Build agent brief: Snow Globe (Roblox-style)

Folder `D = .claude/skills/shorts-video/out/snow-globe/`, skill `S = .claude/skills/shorts-video/`.
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (YOUR shots + camera language), `D/script.md`, `D/blender/world.py`,
`S/blender/blocky.py` (rig, POSES, faces: smile grin open scream frown flat worried angry sleep smirk shock tired happy),
`S/blender/blocky_act.py` (plant, walk, reach, key_obj, render_block, lean_paths), `S/blender/blocky_town.py`.
Look: `D/renders/look/hook.jpg` (APPROVED; its script `D/blender/looktests/look.py` shows globe/town/snow/people/camera usage),
`D/renders/look/set_wide.jpg`, `set_outside.jpg` (`looktests/sets.py`). Structure pattern for a shot script:
`S/out/sneeze-town/blender/shot01.py` (copy ONLY its structure: argv, FRAMES, KEYF, render block; never its sets or story).
The user wants this to be THE BEST ONE YET: insane but smooth camera moves, crazy visuals, every verb acted out, faces that sell
each beat, Christmassy town, darker as it goes. Hook (shot 1) must be wild from frame 1.

## Order in every script
`s = W.setup('globe'|'room', spp=spp, pct=pct)` -> `W.globe()` + `W.town()` (or room sets) -> props / cast (story-only helpers in
your kit `D/blender/kit_q<N>.py`) -> `T.anim_setup(FRAMES)` -> keys (globe, houses, people) -> `W.snow_fall(...)` (after globe keys)
-> camera (`T.cam_key(cam, f, loc, look, lens=..., focus=...)` + roll if needed) -> `B.finish()` -> `B.shake(...)` ->
`A.render_block(s, mode, KEYF, __file__)`.
Args `-- <mode> <pct> <spp>` (default spp 16). Modes: a / b / c key frames (-> `D/renders/shotNN-x.jpg`), `<frame>`, `anim`.
Header: `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))`, `import world as W` (puts S/blender on sys.path), then
`import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A`.
Camera roll: T.cam_key aims the camera; apply roll AFTER aiming each key (e.g. rotate the camera's local Z: build the
rotation from look + roll yourself in your kit and keyframe rotation_euler), or parent the camera to a keyed empty.
Note `B.finish()` eases every object key (Bezier); for the snow node keys snow_fall sets LINEAR already.

## Your job
For each of your shots write `D/blender/shotNN.py`:
1. Build only what the camera sees. Nothing floating: feet on ground (town z 0 inside r 38; `W.ground_z`), plaza z 0.06, seats,
   props IN hands (BT.hold), people that move with the town parented to `W.H['town']`.
2. Key the whole shot over FRAMES; act out every verb of the narration AND the prompt action; land key visuals on their word frames
   (listed in prompts.md). Faces change with the beat.
3. Camera always moving, the shot's signature move from prompts.md, smooth, 9:16 framing.
4. Check key frames a b c at `-- a 40 12` (ONE Blender at a time, never `anim`), plus impact/contact frames. Read every render.
   Time one frame per shot at `-- <f> 60 12` under `taskset -c 0`: must be < ~120 s, else simplify (fewer snow flakes, hide far
   houses not in view, `A.lean_paths(s)`).
5. Hunt and fix flaws unasked after every render: floating/buried feet, clipping, hidden faces, camera inside glass/walls/heads,
   empty frames, washed-out or black frames, unreadable action, any writing that shouldn't be there.

## Rules
- Do NOT edit `world.py`, `blocky.py`, `blocky_town.py`, `blocky_act.py`, `toolkit.py`. Work around bugs in your kit; report them.
- Never change the cast's looks. No words anywhere (numbers only).
- No git, no `render_queue.sh`. One Blender process at a time (4 agents share 4 CPUs, 15 GB). Finish within ~90 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, found-and-fixed list.
