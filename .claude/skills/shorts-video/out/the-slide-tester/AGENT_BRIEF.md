# Build agent brief — The Slide Tester (Roblox-style)

Folder `D = .claude/skills/shorts-video/out/the-slide-tester/`, skill `S = .claude/skills/shorts-video/`.
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (style sheet, cast, YOUR shots' prompts), `D/script.md`, `D/blender/world.py`,
`S/blender/blocky.py` (rig: poses, faces, B.run/B.walk, sit_at, finish, shake). Look tests: `D/blender/looktests/*.py` and
`D/renders/look/park.jpg` (approved look), `lineup.jpg` (cast), `ride_drop.jpg`, `ride_top.jpg`.
Pattern for a shot script (header, argv, FRAMES, KEYF, render block): `S/out/we-never-leave-the-boat/blender/shot05.py` — copy ONLY its
structure, never its sets or story. This is a brand-new video: water park only.
The user wants it funny in a dry way: clear, readable physical comedy, faces that sell each beat, no clutter.

## Order in every script
`s = B.reset(spp=spp, pct=pct)` -> `W.sky(...)` (BEFORE any material) -> `H = W.park(detail=..., kiddie=..., twisty=...)` -> story props
(your kit file `D/blender/kit_q<N>.py`) -> `T.anim_setup(FRAMES)` -> keys -> camera keys (`T.cam_key`) -> `B.finish()` -> `B.shake` -> render block.
Args `-- <mode> <pct> <spp>` (default spp 16). Modes: a / b / c key frames (-> `D/renders/shotNN-x.jpg`), `<frame>`, `anim`.

## Your job
For each of your shots write `D/blender/shotNN.py`:
1. Build only what the camera sees. Nothing floating, everything touching what it touches (feet on the deck, props in hands,
   riders IN the trough, splashes on the water surface z -0.15).
2. Key the whole shot over FRAMES; act out every verb of the narration AND the prompt action. Snappy timing. Faces change with the beat.
   Land the key visual on its words (`D/words.json`).
3. Camera always moving, smooth, 9:16 framing.
4. Check key frames a b c at `-- a 40 12` (one Blender at a time, never `anim`), plus contact frames. Read every render. Time one frame per
   shot at `-- <f> 60 12` under `taskset -c 0`: must be < ~90 s, else simplify (detail=0.5, kiddie=False, twisty=False, fewer extras).
5. Hunt and fix flaws unasked after every render: floating/buried feet, clipping through slides, faces hidden, props not in hands,
   camera inside walls/slides, unreadable action, empty frames, numbers/text that shouldn't be there. Fix, re-render, re-check.

## Rules
- Do NOT edit `world.py`, `blocky.py`, `toolkit.py` (others import them). Work around bugs in your kit file and report them.
- Never change the cast's looks. No words anywhere; numbers only '90' and '200'.
- No git, no `render_queue.sh`. One Blender process at a time (4 agents share 4 CPUs, 15 GB). Finish within ~75 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, and your found-and-fixed list.
