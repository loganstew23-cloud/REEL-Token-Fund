# Build agent brief: Sneeze Town (Roblox-style)

Folder `D = .claude/skills/shorts-video/out/sneeze-town/`, skill `S = .claude/skills/shorts-video/`.
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (YOUR shots), `D/script.md`, `D/blender/world.py`, `S/blender/blocky.py`
(rig, POSES, faces, and the SNEEZE FX at the end: sneeze / puff / grow / ring), `S/blender/blocky_act.py` (plant, walk, reach,
render_block). Look: `D/renders/look/hook.jpg` (approved), `lineup.jpg`, `square.jpg`, `street.jpg`, `kitchen.jpg`, `bedroom.jpg`;
look-test scripts in `D/blender/looktests/`.
Pattern for a shot script (header, argv, FRAMES, KEYF, render block): `S/out/taller-every-month/blender/shot01.py`; copy ONLY its
structure (use `A.render_block` / `A.lean_paths` from blocky_act instead of its kit), never its sets or story.
The user wants it funny in a dry, natural way: clear physical comedy, faces that sell each beat, every sneeze readable (build-up ->
blast -> 10x growth pop), every verb in the narration acted out on screen.

## Order in every script
`s = B.reset(spp=spp, pct=pct)` -> `W.sky(...)` (BEFORE any material) -> sets -> props / cast (story-only helpers go in your kit file
`D/blender/kit_q<N>.py`) -> `T.anim_setup(FRAMES)` -> keys -> camera keys (`T.cam_key`) -> `B.finish()` -> `B.shake` -> `A.render_block(s, mode, KEYF, __file__)`.
Args `-- <mode> <pct> <spp>` (default spp 16). Modes: a / b / c key frames (-> `D/renders/shotNN-x.jpg`), `<frame>`, `anim`.
Header: `sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))`, then `import world as W` (it puts S/blender on sys.path),
then `import toolkit as T, blocky as B, blocky_town as BT, blocky_act as A`.

## Your job
For each of your shots write `D/blender/shotNN.py`:
1. Build only what the camera sees. Nothing floating, everything touching what it touches (feet on the plaza z 0.05 / sidewalks z 0.12 /
   floors z 0 (use A.plant), props IN hands (BT.hold), sitters ON seats (c.sit_at), the cat ON the roof).
2. Key the whole shot over FRAMES; act out every verb of the narration AND the prompt action. Faces change with the beat.
   Land the key visual on its word (`D/words.json`).
3. Camera always moving, smooth, 9:16 framing; the camera never inside a wall, head, or the giant objects.
4. Check key frames a b c at `-- a 40 12` (one Blender at a time, never `anim`), plus the sneeze/contact frames. Read every render.
   Time one frame per shot at `-- <f> 60 12` under `taskset -c 0`: must be < ~90 s, else simplify (fewer buildings, `fields=False`).
5. Hunt and fix flaws unasked after every render: floating/buried feet, clipping, faces hidden, props not in hands, puff not reaching the
   target, growth sinking into the floor, camera inside walls, unreadable action, empty frames, any writing that shouldn't be there.

## Rules
- Do NOT edit `world.py`, `blocky.py`, `blocky_town.py`, `blocky_act.py`, `toolkit.py` (others import them). Work around bugs in your kit
  file and report them.
- Never change the cast's looks. No words anywhere (numbers only).
- No git, no `render_queue.sh`. One Blender process at a time (4 agents share 4 CPUs, 15 GB). Finish within ~75 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, your found-and-fixed list.
