# Render agent brief — The Glacier That Wears A Blanket

Folder: `.claude/skills/shorts-video/out/the-glacier-that-wears-a-blanket/` (below: `D/`).
Read first, in full: `D/CONTRACT.md`, `D/prompts.md` (your shots' prompts: style sheet, character sentences, setting, camera, action), `D/blender/world.py` (shared world + cast), `D/blender/shot01.py` (a finished example: build, per-frame acting, surface sampling, camera rig, modes) and look at `D/renders/shot01-a.jpg` (the approved look). Toolkit reference: `.claude/skills/shorts-video/blender/BLENDER.md` and `toolkit.py`.
Blender: `cd D/blender && /opt/bpy/bin/python shotNN.py -- <mode> <pct> <spp>` (bpy 5.3, Cycles CPU, installed; assets fetched).

## The user's decisions (do not change)
- DEFAULT look: flat 2D cel characters (big round white heads, dot eyes, thick black ink outline, thin black stick limbs) on rich lit 3D sets with depth of field. No captions or words anywhere; the only writing is a number on a prop (`W.num_sign`).
- Motion is keyframed IN BLENDER (no GPU, no image-to-video). Keys, key stills and frame counts stay in 12 fps units (frames = length x 12, table below); `T.render_anim` stretches every key x2 and renders 24 real fps (every frame a new picture). Timing is snappy, never floaty (BLENDER.md "Timing"): one action = 4-8 key frames with a 1-2 frame anticipation and a small overshoot, then a hold; chain 2-4 actions per shot; ease only on start/stop; camera slow, characters quick. Every verb in the narration and the prompt's action is visibly acted out (walk = alternating legs with planted feet, laugh = head back + shoulders bounce, dig = pickaxe swings with ice chips, sew = needle in and out along a seam, wave = arm arcs, run = run_keys). The camera keeps moving smoothly (drone feel), never static.

## Your job
For each of your shots write `D/blender/shotNN.py` (copy the structure of shot01.py: modes `a|b|c|anim|<frame>`, args `-- mode pct spp`, KEYF a=1, b=middle, c=last, outputs `D/renders/shotNN-a.jpg` …, `anim` -> `D/renders/tmp/shotNN/` via `T.render_anim`).
1. Build with `H = W.build(...)` (turn off what the shot never sees, e.g. `forest=False`, `far=False` inside a cave, to save memory and time) plus the shot's own props. Story-only builders go in `D/blender/kit_q<N>.py` (your quarter number). Never edit `world.py`, `shot01.py` or the toolkit; if world.py has a bug, work around it in your kit and report it.
2. Keyframe the whole shot. Put `bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1` in every script (agents share 4 cores).
3. Test at 30% and 8 spp (single frames: `-- 1 30 8`, `-- 24 30 8`). At most ONE render at a time. NEVER run `anim` (the lead renders all frames in one queue).
4. Then render your key frames a, b, c at 60% and 24 spp and look at each at full size. Hunt and fix problems unasked: floating or sunk feet/props (use `W.surf_z`), clipping, faces covered, hats over eyes, black or missing faces, props not touching what they touch, washed-out or grey colour, a verb not visibly acted, a needed prop missing or off-screen, framing that crops a face. Re-render after fixes. Keep a found-and-fixed list.
5. Do not run git (the lead commits).

## Hand back (your final message)
Per shot: script path, frame count, key frame paths, a one-line note on anything off-spec, and your found-and-fixed list. Keep it short.

## Timings (frames in 12 fps key units; rendered at 24 fps = 2x files)
| Shot | Time (s) | Frames | Narration |
|---|---|---|---|
| 1 | 0.00-5.04 | 60 | A hotel owner wrapped a melting glacier in white blankets the size of 3 football fields. (DONE by the lead) |
| 2 | 5.04-9.83 | 57 | She and the rival owner next door each dig an ice cave, fighting for the same tourists. |
| 3 | 9.83-14.52 | 56 | The rival owner laughs from his balcony, "Careful, your glacier might catch a cold." |
| 4 | 14.52-19.16 | 56 | She says nothing and keeps stitching blanket after blanket across the ice above her cave. |
| 5 | 19.16-23.72 | 55 | Meanwhile, he waves tourists toward her hill: "Come see the world's biggest bed!" |
| 6 | 23.72-28.53 | 58 | All summer his bare cave stays packed, while hers hides under lumpy white sheets. |
| 7 | 28.53-33.09 | 55 | But each morning, her cave's walls are still blue, sharp and bone dry. |
| 8 | 33.09-35.43 | 28 | Then the 9-day heatwave hits. |
| 9 | 35.43-40.29 | 58 | His cave's ceiling drips, sags, then crashes down into a muddy brown river. |
| 10 | 40.29-45.40 | 61 | You see, the fleece reflects sunlight and blocks warm air, cutting melt by up to 70 percent. |
| 11 | 45.40-50.59 | 62 | So next summer, the rival kneels on the ice, sewing a giant bed for his own cave. |
