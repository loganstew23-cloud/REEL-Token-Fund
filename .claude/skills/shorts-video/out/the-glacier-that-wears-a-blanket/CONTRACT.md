# CONTRACT — The Glacier That Wears A Blanket

Every render agent builds to this file so the 4 quarters match. Shared code: `blender/world.py` (import it; never copy or edit it) on top of the skill toolkit (`W.T` = `blender/toolkit.py`). Assets: the skill's `blender/fetch_assets.py` + this video's `blender/fetch_assets.py` (already fetched). Run Blender scripts with `/opt/bpy/bin/python shotNN.py -- <mode> <pct> <spp>` (bpy 5.3, Cycles CPU + OpenImageDenoise). Worked example: `blender/shot01.py` (done by the lead; the approved look).

## Format
- 1080x1920, 9:16. Timings: `shots.json` (cut_in / cut_out); video = 50.59 s, exactly the voice length. Frames = round(len x 12) in 12 fps key units; `T.render_anim` renders 24 real fps (keys stretched x2, 2x files). Snappy timing per BLENDER.md "Timing".
- No captions, subtitles, logos or words. The only writing: numbers on props, made with `W.num_sign(name, '3', loc, rot_z, size)` (3 in shot 1, 9 on a wall calendar in shot 8, 70 in shot 10).
- Colour: `T.reset(exposure=-1.0)`; toon/glow emission auto-scaled by `T.gain()`.

## World (Z up, metres) — `H = W.build(...)` builds it all; flags turn parts off for speed (forest, hotels, near_trees, caves, fleece_on, far)
- Valley along Y. Meadow floor y < 0, |x| < 112; granite walls beyond with snow high up; far peaks all round (`far=True`).
- Glacier tongue (`Glacier`) fills the valley; steep ~15 m ice front at y ~ 0 (`W.SNOUT_Y`), surface rises north (+Y) with the bed slope 0.28.
- HER half: x < `W.SEAM_X` (-1.5) is covered by the white fleece (`Fleece`, strips 4.5 m wide running downhill, seams on x = SEAM_X - k*4.5, grey sandbags on the seam edge and front). HIS half (x > -1.5) is bare blue-grey ice.
- Caves: round tunnels bored into the ice front, radius `W.CAVE_R` 3.2 m, tilted with the bed, timber door frame, glowing blue ice shell, plank floor, lamps. HER cave at x = `W.HER_CAVE_X` (-18), HIS at `W.HIS_CAVE_X` (+18). Objects `her_cave*`, `his_cave*` (root empties `H['her_cave']`, `H['his_cave']`, local +Y = into the ice).
- Hotels on the meadow: HER hotel `W.HER_HOTEL` (-44, -40): cream walls, red shutters. HIS hotel `W.HIS_HOTEL` (44, -40): lilac walls, purple shutters, wooden front balcony (deck top ~4.5 m above ground, rail at front y ~ -47.6). Both face -Y (towards the usual camera). Gravel road up the middle (x = 0); boardwalks from each hotel to its cave.
- Sun: summer, `W.SUN_ELEV` 50, `W.SUN_AZIM` -18 (behind the usual camera, slightly left). Add `T.key_light(target, direction)` on the characters in every shot.
- Heights: `W.bed(x, y)` (rock/meadow), `W.ice_z(x, y)` (analytic ice top), and ALWAYS `W.surf_z(x, y, names=(...))` for feet and props: it ray-casts the evaluated meshes (booleans included). Meadow: names=('Terrain',); bare ice: ('Glacier',); fleece: ('Fleece',); boardwalk: ('her_walk', 'his_walk').

## Cast (fixed builders in world.py; never change their look)
- Hotel owner `W.owner()`: 1.62 m, red puffer coat, red knit bobble hat (white bobble), mustard-yellow scarf. Identifying colour red.
- Rival `W.rival()`: 1.95 m, round belly, purple suit, slicked black hair, big black moustache. Identifying colour purple.
- Tourists `W.tourist(i)`: bright summer jackets, each with one detail (hat, glasses, scarf, beard) and their own height. Use different i for every extra.
- Look: big round white head, dot eyes, simple mouth and brows, flat-colour body, thin black stick limbs, small black hands and shoes, thick black ink. Faces: `t.expr('smile'|'grin'|'laugh'|'sad'|'worried'|'angry'|'proud'|'squint'|'neutral')`, `T.happy_laugh(t)`, `T.look(t, du, dv)`; head tilt `T.neck_rig(t)` then `T.key_head(t, f, back, turn, side)`.
- Root at the feet, facing -Y. `t.place(loc, rot_z)`; limbs with `T.pose_true(t, armL=(elbow, hand), ...)` in root space; walk `T.walk_legs_stride`, `T.walk_arms`, `T.run_keys`; `t.key(f)` every frame you pose.

## Story continuity
- Shots 1-10: her half under fleece (shot 1: the last strip x -24..-19.5 is still being laid); his half bare. Shot 6: her fleece looks lumpy, a little grubby (`W.fleece(..., grime=0.25)` is fine), still white.
- Shot 8-9: heatwave: hotter, whiter light (raise sun energy to ~5.5, warmer colour), heat shimmer is optional. His cave collapses in shot 9 (only his cave; hers stays perfect). A muddy brown meltwater river runs out of his cave from shot 9 on.
- Shot 11 is next summer: his cave mouth rebuilt (timber frame new, a mud patch below it), he is laying/sewing fleece strips over HIS half above his cave (part-laid: `W.fleece(x0=..., x1=..., y0=..., y1=..., name='RivalFleece')`).

## Checks before handing back (every key frame)
Nothing floating or sunk (feet, props, signs, sandbags: use `W.surf_z`), no ink covering faces, nothing clipping through the ice or the fleece, faces visible (eyes not hidden by hats/hair), each verb of the narration visibly acted, numbers readable, no stray words. List what you found and fixed.
