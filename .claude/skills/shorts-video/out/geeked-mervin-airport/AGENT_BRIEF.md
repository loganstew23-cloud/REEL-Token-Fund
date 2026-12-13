# Render agent brief — Geeked Mervin at the airport

Folder: `.claude/skills/shorts-video/out/geeked-mervin-airport/` (below: `D/`). Skill: `.claude/skills/shorts-video/` (below: `S/`).
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (your shots: style sheet, character sentences, setting, camera, action),
`D/script.md`, `D/blender/world.py`, `out/geeked-mervin-bouncing-house/blender/shot01.py` (finished example from the last
video), `S/blender/lowpoly.py` (kit). Look at `out/geeked-mervin-bouncing-house/renders/shot*-b.jpg` (approved look) and this video's
`D/renders/test_*.jpg` (set tests). The user pre-approved everything: never ask, just make it great. Make it LOUD, OBNOXIOUS,
STUPID and funny on purpose (extra dumb background gags), and play Mervin 'geeked' (slow, floaty, giggly, red-eyed).

## THIS VIDEO IS NOT THE DEFAULT TOON LOOK
Ignore the DEFAULT-look parts of RENDER.md / BLENDER.md / your agent file (outlines, toon stick figures, depth of field,
Poly Haven textures). This video is low-quality retro LOW-POLY: build only with `lowpoly.py` (LP) + `world.py` (W):
flat-shaded few-hundred-triangle models, pixel textures via `LP.mat(name, rgb, LP.pix_*(), scale)`, `LP.glow_mat` for lights,
fog, no ink outlines, no DOF. Timing, keys, file layout and the a/b/c/anim/<frame> modes are the same as the template.

## Your job
For each of your shots write `D/blender/shotNN.py`, modelled on `shot01.py` (same header, argv, FRAMES, KEYF, render block):
1. Build the set from W (hall / kitchen / security / gate / plane) plus new story props in `D/blender/kit_q<N>.py` (your quarter number):
   low-poly, pixel textures, nothing floating, everything sitting on what it touches.
2. Key the whole shot over its FRAMES (CONTRACT table). Act out every verb in the narration AND the prompt action
   (yell = lean in + 'yell' face + pointing/fist shake; laugh = bend + knee slap + 'laugh'; giggle = shoulders bounce + 'smile' +
   half-shut eyes; scream = mouth wide + 'yell' + arms/legs clamp; freeze = stiff snap + tremble; ride the belt = slide on the belt with boots waving). Snappy timing per CONTRACT.
   Use `c.walk(...)` for walks.
3. Camera always moving (drift / push / orbit) with `LP.cam_key`; frame for 9:16 (subject within the middle 60% of the width).
4. `LP.finish()` after all keys. Args `-- <mode> <pct> <spp>`; default spp 16.
5. Check: render key frames `a b c` at 100% 16 spp (each takes ~5-15 s), ONE render at a time, never `anim`. View them through
   the post: `bash S/blender/lowres_post.sh D/renders/shotNN-a.jpg /tmp/<you>_a.png` then Read the png.
   Also test single frames at contact moments (`-- <frame>`): sword coming out, Mervin entering the tunnel, wing bending, take-off, etc.
6. Hunt and fix flaws unasked after every render: floating or buried parts/feet, clipping, faces hidden, props not touching
   hands, camera inside walls, unreadable action, wrong number on a prop, dark or washed frames. Fix, re-render, re-check.

## Rules
- Do NOT edit `lowpoly.py`, `world.py`, `cast.py`, `prev_k*.py`, `gk*.py` or other agents' files (others import them). Work around bugs in your kit file and report them.
- Never change the cast's look (builders in W). The hero "you" uses `W.you()`.
- No words anywhere. Numbers only on props as listed in CONTRACT.
- Do not run git and do not run `render_queue.sh` (the lead renders all frames). Delete your own scratch renders when done.
- Keep CPU fair: one Blender process at a time.

## Hand back (final message, short)
Per shot: script path, key frame paths, FRAMES, one line on anything off-spec, and your found-and-fixed list.
