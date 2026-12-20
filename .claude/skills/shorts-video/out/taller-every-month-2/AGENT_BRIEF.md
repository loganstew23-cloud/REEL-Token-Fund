# Build agent brief — Taller Every Month, Part 2 (Roblox-style)

Folder `D = .claude/skills/shorts-video/out/taller-every-month-2/`, skill `S = .claude/skills/shorts-video/`, Part 1 `P1 = S/out/taller-every-month/`.
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (style, cast, YOUR shots), `D/script.md`, `D/blender/world2.py` (docstring),
`P1/blender/world.py` (docstring), `S/blender/blocky.py` (rig: POSES, faces, B.walk/B.run, sit_at, lie_at, finish, shake).
Look tests: `D/blender/looktests/look2.py` and its renders `D/renders/look/day.jpg, night.jpg, class.jpg, mtn.jpg` (approved look).
Pattern for a shot script (header, argv, FRAMES, KEYF, render block): `P1/blender/shot09.py` — copy ONLY its structure.
Part 1's kits `P1/blender/kit_q1.py .. kit_q4.py` have tested helpers (plant feet on a surface, reach a hand to a target, arm_rest,
seated giant root solved for any scale, render_block with LEAN timing, haze_not_lights). Copy the helpers you need INTO your own kit
`D/blender/kit_q<N>.py` (don't import Part 1 kits).
The user loved Part 1: make Part 2 AS GOOD. Funny in a dry, human way, faces that sell each beat, the GIANT always readable against
houses / trees / people, and the night half tense and mysterious.

## Order in every script
`s = B.reset(spp=spp, pct=pct)` -> sky (`W.sky(...)` or `W2.night()`, BEFORE any material) -> sets -> props -> `T.anim_setup(FRAMES)`
-> keys -> camera keys (`T.cam_key`) -> `B.finish()` -> `B.shake` -> `W2.lean()` -> render.
Args `-- <mode> <pct> <spp>` (default spp 16). Modes: a / b / c key frames (-> `D/renders/shotNN-x.jpg`), `<frame>`, `anim`.

## Known rig facts (from Part 1, save yourself the time)
- `body` lean/side tilts the legs too: kneel / sit / lie poses must add the lean back onto `ll`/`rl`, then plant the feet.
- A giant's shoulders are ~0.78*h wide; arms can't reach the ear at full height: tilt the head into the hand.
- In blocky the `out` value barely moves a forward-raised arm: use twist to bring a hand toward the head.
- Ground: lawn z 0, sidewalk top z 0.12, porch 0.2, road 0. Lamps in world.py float 12 cm on grass (drop them to z 0).
- Front door in world.py opens with +100 deg, not -100. Garage door keying z pushes it through the roof.

## Your job
For each of your shots write `D/blender/shotNN.py`:
1. Build only what the camera sees. Nothing floating, everything touching what it touches.
2. Key the whole shot over FRAMES; act out every verb of the narration AND the prompt action. Faces change with the beat.
   Land the key visual on its words (`D/words.json`).
3. Camera always moving, smooth, 9:16 framing.
4. Check key frames a b c at `-- a 40 12` (one Blender at a time, never `anim`). Read every render. Time one frame per shot at
   `-- <f> 60 12` pinned to YOUR core (`taskset -c <q-1>`: q1 core 0, q2 core 1, q3 core 2, q4 core 3): must be < ~90 s, else simplify.
5. Hunt and fix flaws unasked after every render: floating/buried feet, clipping, faces hidden, props not in hands, camera inside walls,
   unreadable action or scale, empty frames, any writing that shouldn't be there. Fix, re-render, re-check.

## Rules
- Do NOT edit world.py, world2.py, blocky.py, toolkit.py (others import them). Work around bugs in your kit and report them.
- Never change the cast's looks. No words anywhere (tape-measure numbers and the helicopter 7 only).
- No git, no `render_queue.sh`. One Blender process at a time (4 agents share 4 CPUs, 15 GB). Finish within ~75 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the single-thread 60% frame time, anything off-spec, your found-and-fixed list.
