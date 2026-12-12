# DEFAULT video format: Blender toolkit (since 2026-12-11)

Every new Short is built like the reference video `out/the-mirror-that-gave-a-village-sunlight/` (its `blender/shotNN.py`,
`CONTRACT.md`, `AGENT_BRIEF.md` and `prompts.md` are the worked example). Only the story changes; the structure, look and
pipeline below stay. Build any world, town, item or character from scratch with `toolkit.py`; put story-only code in the
video's own `out/<slug>/blender/` and move anything reusable back into `toolkit.py`.

## Look (fixed)
- Characters: flat toon stick figures (`character()` / `Toon`): big round white head (head radius 0.205 h), dot eyes, simple
  mouth, thin black limbs, flat-colour rounded torso, thick inverted-hull black ink. Material = 78% emission + 22% diffuse.
  Each lead gets ONE silhouette detail + ONE colour (see `EXAMPLE_CAST`); extras each get a distinct detail and height.
- Sets: rich 3D, Poly Haven CC0 PBR textures (box-projected), snow overlay by normal (`pbr(snow=...)`), aerial haze,
  instanced pine forests, real sun shadows, warm area key light on the foreground, depth of field.
- Colour: view transform Standard, look Medium Contrast, exposure -1.0, emission scaled by `gain()`.
- No captions, subtitles, logos or words ever; only numbers written on props.

## Format (fixed)
- 1080x1920 at 24 real fps (every frame a new picture; never 30). Keys, key stills and `frames` stay in 12 fps units
  (`anim_setup(frames)`, frames = round(shot length * 12)); `render_anim` stretches all keys x2 (frame 2k = key k, odd = in-between; Blender ignores time remap in renders),
  so the queue renders 2*frames files (frames 2..2*frames+1). `FPS=12` env renders/assembles the old on-twos way.
- Timing (snappy, never floaty): one action = 4-8 key frames (0.3-0.7 s) with a 1-2 frame anticipation and a small
  overshoot, then a hold; chain 2-4 actions per shot instead of stretching one move over the whole shot. Ease-in/out
  only on start/stop, not between every key; camera moves are slow, characters are quick.
  Helpers: `T.snap`/`T.chain` (anticipation + overshoot + hold), `T.step_jumps(objs)` after keying anything that respawns
  or pops (drops, stitches, walkers) so the x2 in-betweens never slide through the jump, `T.key_arc`/`T.hide_key` for
  thrown props, `T.chip_burst`/`T.dust_puff` impacts, `T.fix_hat(t)` for townsperson hats over the eyes.
- Render speed (4-core box): ~28-45 s per 24 fps frame at 60%/10 spp; `WORKERS=2 RTHREADS=2` beats 4x1 thread. A 50 s
  short (~1,200 frames) takes ~10 h, so lock every shot before the queue starts. Background jobs stop at 2 h: re-run
  the queue (resumable) in chunks until `ALL DONE`.
- Each shot = one script `shotNN.py` with modes `a|b|c` (key frames -> `renders/shotNN-x.jpg`), `<frame>` (single test frame),
  `anim` (all frames -> `renders/tmp/shotNN/f_####.jpg`). Args: `-- mode pct spp`. Copy `shot_template.py`.
- Final anim settings: `-- anim 60 12` (60% res, 12 spp + OpenImageDenoise), lean bounces (inside `render_anim`).
- Shot cuts follow the voice word timing (`scripts/eleven.py align` -> `shots.json`: cut_in, cut_out, len).

## Pipeline
1. Steps 1-6 of SKILL.md, then write `CONTRACT.md` (world layout, sun, cast, recurring props) + `AGENT_BRIEF.md`.
2. 4 render agents (RENDER.md) each write their quarter's shot scripts + check low-res key frames; motion is keyframed in
   Blender (no image-to-video). Agents never run `anim` and run at most 1 render at a time.
3. The lead runs ONE resumable queue for all anim frames: `bash blender/render_queue.sh out/<slug>` (4 single-thread
   Blender processes share each shot through placeholders; re-run after any restart, finished frames are skipped).
4. Review a contact sheet per shot as it lands; fix flaws unasked (re-render only the shots that changed).
5. `python3 blender/assemble.py out/<slug>` -> `out/<slug>/short_phone.mp4` (cut to the voice spans, voice.mp3 on top).

## Build anything from scratch (toolkit.py, `import toolkit as T`)
- World: `T.set_ground(fn)` with any `fn(x, y) -> z` (presets: `alpine_valley`, `rolling_hills`, `coast`, `dunes`), then
  `T.terrain(..., mat=...)`, `T.peaks()`, `T.forest(ter, keep_out=[((x, y), r)])`, `T.sky()`, `T.sun()`, `T.key_light()`.
- Towns: `T.village(center)` (stone, church, fountain, cobbled square), `T.sunny_town(center)` (pastel, campanile), or your
  own layout of `T.house(name, w, d, h, loc, rot, wall, roof)`, `T.church`, `T.fountain`, `T.cafe`, `T.road`, `T.lane`.
- Items: primitives `T.box / sphere / cyl / tube / tri_obj` + materials `T.pbr / toon / glow / plain / stripes` + `T.outline`
  for ink. Ready props: car, helicopter, steel panel, mirror on A-frame, hat, sunglasses, suitcase, crib, rocking horse, pram,
  chalk board, cardboard box, cat, cane, bistro table/chair/lamp/cup/plant, stone bridge, footbridge, river, brook, fence.
- Characters: `T.character(name, h, body, hair=, hat=, glasses=, scarf=, beard=, moustache=, chain=, sash=, belly=)`;
  `.expr()` faces, `.pose()` / `T.pose_true()` (real elbows), walk/run/dance helpers, `T.neck_rig` + `key_head`, `.key(f)`.
- FX: snowfall, breath puffs, snow puffs, light beam, light patch, flares, sun sprite, light stripe, LED blink, gears.
- Demo of a brand-new world: `examples/new_world_demo.py` (seaside town, lighthouse from primitives, new cast, car, cat).

## Hard-won rules (do not relearn)
- One Blender process with a full world is ~2.7 GB: 4 workers + 1 test render is the limit on 16 GB (more = OOM kills).
- Forest particles: `use_whole_collection=True`, tree built along +X (GLOB_Z hair maps +X up), else trees lie flat/scatter.
- Sky glow azimuth: `sun_rotation = 180 - azim` matches `sun(azim)`.
- Sun direction for shadow cards: use `rotation_euler`, not a stale `matrix_world`.
- Ink material: Backfacing -> black emission on input 1, transparent on input 2 (swapped = black heads).
- Limb curves are 3-point NURBS: they never reach the middle point; use `pose_true()` for real elbows/knees.
- Hide area key lights from glossy rays (`visible_glossy=False`) when a mirror or glass is in view.
- Keep feet on the ground: check with ray casts (`ground()`), never trust analytic height near props.
- Snow edge must be crisp (narrow map range), or slopes show a grey fog band.
