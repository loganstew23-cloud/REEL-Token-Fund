# Render agent brief — The Mirror That Gave a Village Sunlight

Folder: `.claude/skills/shorts-video/out/the-mirror-that-gave-a-village-sunlight/` (below: `D/`).
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (your shots' prompts: style sheet, character sentences, setting, camera, action), `D/blender/lib.py` (shared builders), `D/blender/shot01.py` (a finished example: scene build, staging, key frames, camera), and look at `D/renders/shot01-a.jpg` (the approved look).
Assets are already in `D/blender/assets/` (run `python3 D/blender/fetch_assets.py` only if missing). Blender: `/opt/bpy/bin/python script.py -- args` (bpy 5.3, Cycles CPU, already installed).

## The user's decisions (do not change)
- Look approved: shot 1 frame. DEFAULT style = flat 2D cel characters (big round white heads, dot eyes, thick black ink outline, thin black stick limbs) on rich lit 3D sets with depth of field.
- Motion is made IN BLENDER (keyframed characters, props and camera), not with an image-to-video model: this machine has no GPU. Cartoon motion on twos: 12 fps. Each shot's frame count = its length x 12 (table below).
- No captions or words anywhere. The only writing allowed: a number on a prop (83 on the chalk board in shot 3; 40 on the mirror sign).

## Your job now (motion is NOT rendered yet: the user first approves a 1-shot motion preview)
For each of your shots write `D/blender/shotNN.py` (NN = 02..12) that:
1. Builds the shot's set from lib.py (same world, sun, village, town, ledge, mirror as CONTRACT.md) plus any new props you need.
2. Keyframes the whole shot over its frame count with `toon.place/pose/expr` + `toon.key(frame)`, prop/camera `keyframe_insert`, `lib.anim_setup(frames)`. Every verb in the narration and prompt action is visibly acted out (walk = alternating legs, laugh = head back + shoulders, wave = arm arcs, drive = wheels + car moving). The camera keeps moving smoothly (drone feel), never static.
3. Takes args `-- <mode> <pct> <samples>`: mode `a`/`b`/`c` renders that key frame (start, middle, end of the shot) to `D/renders/shotNN-a.jpg` etc.; mode `anim` renders all frames to `D/renders/tmp/shotNN/` (do not run `anim` now).
4. Render your 2-3 key frames per shot at 100% and 48 samples. Test at 40% and 12 samples first.
   Share the CPU: put `bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1` in every script (4 agents share 4 cores).

## Rules
- Do NOT edit `lib.py` or `shot01.py` (other agents import them). Put new builders (helicopter, cars, café, crowd, chalk board, sunglasses box, beam of light, etc.) in `D/blender/kit_q<N>.py` (your quarter number). If lib.py has a bug, work around it in your kit and report it.
- Use the fixed character builders: `lib.mayor()`, `lib.rival()`, `lib.villager(i)`. Never change their look. Townspeople = villagers with brighter coats is fine (`lib.Toon(...)` with the same proportions).
- Story continuity: the mirror ledge shows an EMPTY A-frame (no panel) in shot 4 (mirror not built yet); the panel is up from shot 7 on. Shot 9: townspeople wear sunglasses pushed up on their heads. Village is always in blue shadow until shot 11; in shots 11-12 a warm golden patch of reflected light covers the village square (a big warm spot/area light from the mirror's direction, or an emission-free light patch).
- Hunt and fix problems unasked, always: after every render look at it at full size and fix floating or clipping parts, faces covered by ink, feet not on the ground, props not touching what they rest on, grey or washed-out colour, anything the shot needs that isn't visible. Keep a "found and fixed" list.
- Do not run git (the lead commits).

## Hand back (your final message)
Per shot: key frame paths, the script path, frame count, a one-line note on anything off-spec, and your found-and-fixed list. Keep it short.

## Timings (12 fps)
| Shot | Time (s) | Frames | Narration |
|---|---|---|---|
| 1 | 0.00-4.19 | 50 | A village mayor bolts a 40-square-meter mirror onto the mountain above his town. |
| 2 | 4.19-9.26 | 61 | Across the valley, a rival mayor's sunny town steals his village's last young families. |
| 3 | 9.26-13.43 | 50 | Each winter, his village sits in shadow for 83 straight days. |
| 4 | 13.43-17.42 | 48 | The rival laughs, "A mirror? Next he'll hang a lamp on the moon." |
| 5 | 17.42-20.84 | 41 | The mayor says nothing and flies steel panels up by helicopter. |
| 6 | 20.84-24.15 | 40 | Meanwhile, two more families drive off to the sunny town. |
| 7 | 24.15-27.76 | 43 | The rival hands out sunglasses: "For when that disco ball works." |
| 8 | 27.76-31.85 | 49 | But at noon, a thin stripe of light flickers across the church bell tower. |
| 9 | 31.85-36.42 | 55 | Then the darkest day arrives, and the rival brings a crowd to watch the mirror fail. |
| 10 | 36.42-38.42 | 24 | The mirror slowly turns. |
| 11 | 38.42-42.75 | 52 | You see, a computer tilts the mirror with the sun, so its light lands on the square. |
| 12 | 42.75-47.40 | 56 | So the rival squints in the sunlit square and puts on his own joke sunglasses. |
