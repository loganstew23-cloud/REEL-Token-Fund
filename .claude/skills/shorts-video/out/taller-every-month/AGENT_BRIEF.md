# Build agent brief — Taller Every Month (Roblox-style)

Folder `D = .claude/skills/shorts-video/out/taller-every-month/`, skill `S = .claude/skills/shorts-video/`.
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (style, cast, YOUR shots), `D/script.md`, `D/blender/world.py`,
`S/blender/blocky.py` (rig: POSES, faces, B.walk/B.run, sit_at, lie_at, finish, shake). Look tests: `D/blender/looktests/*.py`,
`D/renders/look/street.jpg` (approved look), `lineup.jpg`, `set_*.jpg`.
Pattern for a shot script (header, argv, FRAMES, KEYF, render block): `S/out/the-slide-tester/blender/shot03.py` — copy ONLY its
structure, never its sets or story.
The user wants it funny in a dry, human way: clear physical comedy, faces that sell each beat, the HEIGHT always readable
(frame him next to doors, people, cars, the height marks), and him nonchalant once he is tall.

## Order in every script
`s = B.reset(spp=spp, pct=pct)` -> `W.sky(...)` (BEFORE any material) -> sets (`W.town(...)` / `W.bedroom()` / ...) -> props
(your kit file `D/blender/kit_q<N>.py`) -> `T.anim_setup(FRAMES)` -> keys -> camera keys (`T.cam_key`) -> `B.finish()` -> `B.shake` -> render.
Args `-- <mode> <pct> <spp>` (default spp 16). Modes: a / b / c key frames (-> `D/renders/shotNN-x.jpg`), `<frame>`, `anim`.

## Your job
For each of your shots write `D/blender/shotNN.py`:
1. Build only what the camera sees. Nothing floating, everything touching what it touches (feet on the sidewalk top z 0.12 / floors z 0,
   props IN hands, the sitter ON the seat, elbows ON the head).
2. Key the whole shot over FRAMES; act out every verb of the narration AND the prompt action. Faces change with the beat.
   Land the key visual on its words (`D/words.json`).
3. Camera always moving, smooth, 9:16 framing.
4. Check key frames a b c at `-- a 40 12` (one Blender at a time, never `anim`), plus contact frames. Read every render. Time one frame
   per shot at `-- <f> 60 12` under `taskset -c 0`: must be < ~90 s, else simplify.
5. Hunt and fix flaws unasked after every render: floating/buried feet, clipping, faces hidden, props not in hands, camera inside walls,
   unreadable action or height, empty frames, any writing that shouldn't be there. Fix, re-render, re-check.

## Rules
- Do NOT edit `world.py`, `blocky.py`, `toolkit.py` (others import them). Work around bugs in your kit file and report them.
- Never change the cast's looks. No words anywhere (height labels + balloon '16' only).
- No git, no `render_queue.sh`. One Blender process at a time (4 agents share 4 CPUs, 15 GB). Finish within ~75 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, your found-and-fixed list.
