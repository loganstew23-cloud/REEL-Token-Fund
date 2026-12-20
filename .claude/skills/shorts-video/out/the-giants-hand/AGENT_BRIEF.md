# Build agent brief — The Giant's Hand (Roblox-style, BOAT look)

Folder `D = .claude/skills/shorts-video/out/the-giants-hand/`, skill `S = .claude/skills/shorts-video/`.
Read first, in full: `D/CONTRACT.md` (layout, hand pose per shot, timing table), `D/prompts.md` (style, cast, YOUR shots' prompts),
`D/script.md`, `D/blender/world.py`, `S/blender/blocky.py`, `D/blender/looktests/look.py` (working example), and one finished boat shot
for the script layout + render block: `S/out/we-never-leave-the-boat/blender/shot12.py`. Look at `D/renders/look/*.jpg` and
`S/out/we-never-leave-the-boat/renders/look/*.jpg` (the cast/face look to match).
The user pre-approved everything and wants it to look COMPLETE and great the first time: never ask, make it great and interesting.

## THIS IS NOT THE DEFAULT TOON LOOK
Ignore the DEFAULT-look parts of RENDER.md / BLENDER.md / your agent file (stick figures, ink outlines, Poly Haven). Build with B + W + T primitives.

## Your job
For each of your shots write `D/blender/shotNN.py` (header docstring with the shot's time and action, argv modes a|b|c|anim|<frame> [pct] [spp],
FRAMES from CONTRACT, KEYF a/b/c, render block like the boat shot):
1. Build the set from W (+ new story props in `D/blender/kit_q<N>.py`, your quarter number). Nothing floating, feet on the street (z 0.4 in
   hand space), hands touching what they hold, buildings on the ground. Follow the CONTRACT hand pose table exactly (continuity).
2. Act out every verb of the narration AND the prompt action with B.Blocky poses (`c.at(f, loc, rot_z, pose, expr, **overrides)`,
   `B.run`, `B.walk`, presets in `B.POSES`, your own pose dicts). Snappy: anticipation, overshoot, hold. Faces change with emotion
   (`c.face(f, 'grin'|'scream'|'frown'|...)`). Land the key image on its words (cut_in + word time from the voice: use the shot's
   proportion of the sentence; FRAMES = whole sentence).
3. Camera always moving, smooth and fast (T.cam_key 3-6 keys; push / orbit / fly-through / whip), 9:16 framing with the subject in the
   middle 60% of the width, `cam.data.clip_end = 30000`. Motion blur is on; DOF on close shots. Show the hand reading as a HAND (fingers,
   thumb, forearm out of the lava, the giant's face behind) in every wide.
4. `B.finish()` after all keys (it eases; re-linear anything that must stay linear, like the lava drift).
5. Check: key frames `-- a 40 12`, `-- b 40 12`, `-- c 40 12`, ONE Blender at a time, never `anim`; Read every render at full size.
   Test contact moments with `-- <frame> 40 12`. Time one frame at `-- <f> 60 12` with `taskset -c 0`: must be < ~90 s.
6. Hunt and fix flaws unasked after every render: floating/buried feet or props, clipping, faces hidden or facing away when they should
   face camera, camera inside geometry, unreadable action, too dark / washed out, boring empty frames. Fix, re-render, re-check.
   Your shots must be final quality: the user will not review drafts.

## Rules
- Do NOT edit `blocky.py`, `toolkit.py` or `world.py` (others import them). Work around bugs in your kit file; report them.
- Never change the cast's look. No words anywhere; numbers only as CONTRACT lists.
- No git, no `render_queue.sh` (the lead renders). Other agents run Blender too: one process at a time each. Finish within ~70 minutes.

## Hand back (short)
Per shot: script path, key frame paths, FRAMES, the 60% single-thread frame time, found-and-fixed list, anything off-spec.
