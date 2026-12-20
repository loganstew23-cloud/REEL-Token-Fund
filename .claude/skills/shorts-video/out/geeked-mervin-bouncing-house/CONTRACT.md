# CONTRACT — Geeked Mervin: the house that bounced (low-poly sequel)

Sequel to `out/mervin-the-yodeling-neighbor/` (same look, same cast builders). The user is asleep and pre-approved everything:
no questions, just build it well. Look reference: `out/mervin-the-yodeling-neighbor/renders/shot01-a_look.png` and
`out/mervin-the-yodeling-neighbor/progress_frames.png` (approved low-poly look), and this video's `renders/shot01-*.jpg` once there.
Kit: `.claude/skills/shorts-video/blender/lowpoly.py` (LP). Video world + cast: `blender/world.py` (W). Lead example: `blender/shot01.py`.
Earlier video's finished shot scripts are good templates: `out/mervin-the-yodeling-neighbor/blender/shot02.py` ... `shot12.py`.
Copies of its kits live here as `blender/prev_k1.py` ... `prev_k4.py` (import them, e.g. `import prev_k1 as K1`).

## Format
- Render 540x960 (`LP.LORES`), Cycles 16 spp, no pixel filter. Assembled with `LOWRES=1 python3 blender/assemble.py out/<slug>`
  (glow + vignette + 6-bit colour, nearest x2 -> 1080x1920, 24 fps).
- Keys in 12 fps units: FRAMES = round(len x 12) (table below). `T.render_anim` stretches to 24 real fps.
- Snappy timing: one action = 4-8 key frames, 1-2 frame anticipation, small overshoot, hold. Chain 2-4 actions per shot.
- Camera never parked: always a slow drift/push/orbit (`LP.cam_key`), except where a shot wants a hard SHAKE (8, 9, 11).
- Faces: `c.expr(kind, wink=)` (neutral, smile, open, yell, sleep, wide, laugh); googly pupils `c.look_at(dx, dz)`. Keyed by `c.key(f)`.
- Call `LP.finish()` after all keys.
- No captions, subtitles, logos or words. Only numbers on props: 40 (lawn sign), 7 (duck tag, garbage truck doors),
  3:00 (clock), 6.8 (porch radio), 1-7 (elephant blankets).

## Known kit gotchas (found last video)
- `LP.LPChar.pose` signs are REVERSED vs its docstring: `lean>0` bends BACKWARD, `nod>0` tilts the head BACK (face up).
- `LP.smoke` drifts off the chimney in long shots: use `prev_k1.smoke_loop(name, base, frames)`.
- `LP.gable_house(ridge='x')` leaves the gable triangles open: call `prev_k1.fix_gables()` in exterior shots where visible.
- Mervin's nose is huge: a straight-on front camera hides his mouth/eye. Use a three-quarter view from his left (camera at
  head + (-0.9, -1.1, -0.1) or wider) for face shots.
- Check where things land in frame before rendering (`bpy_extras.object_utils.world_to_camera_view`): saves test renders.

## World layout (`W.setup(spp, pct, 'day'|'night')`, `st = W.street()`)
- AUTUMN now (no snow): brown-green grass, orange leaf piles, autumn trees + plain pines, hazy grey-gold day sky / blue moon night.
- Street along X. Road y -11..-7, sidewalk y -6.4..-5, front yards y -5..-3. Houses face -Y.
- Your house: centre (-7, 0), beige 7.5 x 6 x 3.2, brown roof (ridge X), blue door, porch with 2 posts, porch rail (y ~ -4.7)
  with a glass of water `st['your']['glass']` (+ water disc `['water']`), a red radio on the porch `['radio']` showing 6.8,
  a brick chimney `st['your']['chimney']` (pivot at its base: rotate to topple it), blue mailbox.
- Your small blue car: `st['car']` root at (-1.8, -3.4) facing +X between the houses: body, cabin empty `Car_cabin`
  (scale Z ~0.45 to crumple), wheels `Car_w0..3`, headlamps.
- Mervin's house: centre (5.5, 0), tall crooked purple 6 x 6 x 6 + 4.5 roof, green door, yellow frames, round attic window,
  brick chimney with a clock at 3:00. It sits on 40 shiny red rubber balls with a white band each (`st['mervin']['balls']`,
  `Ball00..Ball39`, r 0.6): the whole house hangs from the empty `st['mervin']['float']` ('MervinFloat', at (5.5, 0, 1.1)):
  rotate/shift it to wobble/roll the house; roll balls by rotating them. Floor level z = W.LIFT (1.1). Front door sill
  `st['mervin']['door_sill']`, crate steps `['steps']` up to the door. Ridge `['ridge']`, chimney smoke base `['smoke_base']`.
- Fence at x -1.3 between the yards. Neighbour houses down the street (`st['nb_windows']` lit windows), back row at y ~34.
- New props in W: `W.garbage_truck(name, loc)` (green, faces +X, 7 on doors, wheels `<name>_w0..5`),
  `W.Elephant(name, number, s, loc, rot_z)` (faces +X; `.trot(f, phase)`, `.trumpet(f)`, `.pose(...)`, `.key(f)`; 2.6 m shoulder),
  `W.raccoon(name, loc, rot_z, s)` (faces +X; dict root/head/tail), `W.circus_wagon(name, loc, rot_z)` (doors `<name>_doorL/R`),
  `W.car(name, loc, rot_z)`, `W.living_room(origin=(400,0,0))` (Mervin's purple living room, camera looks +Y; back window onto a
  night street backdrop on empty `['outside']` you can shake; couch `['couch']`, armchair `['chair']`, lamp cord pivot `['lamp']`).

## Cast (fixed builders, never change their look)
- `W.mervin()`: same Mervin as last video, now GEEKED: bloodshot pink-red eyes with heavy droopy lids (built in). Lanky, egg head,
  googly eyes, huge nose with red tip, dark brown hair/moustache/forked braided beard, blue-white check shirt, lederhosen, green
  suspenders, green-striped socks, boots, 7-duck hat (`c.ducks`, sway with `W.duck_wobble(c, f, amp, phase)`). Act him slow,
  floaty and giggly: slow blinks, half-shut eyes, swaying, delayed reactions, goofy grin.
- `W.you()`: short, round, blue striped pyjamas, floppy blue nightcap, messy brown hair, dark eye bags (day scenes too: you
  never changed out of your pyjamas).
- `W.goose()`: fat white goose, orange beak/feet, green bow tie. `g.pose(neck, head, turn, beak, wings, lean, step)`, `g.key(f)`.
- `W.neighbour(i)`: blocky neighbours in muted pyjamas, one detail each. Raccoons x3, elephants x7 (blankets 1-7).

## Continuity
- Shots 1-6 DAY (Sunday). Shots 7-11 NIGHT. Shot 12 at dawn inside (warm lamp light, a little grey-blue dawn through the window).
- The house is on its balls in every exterior shot. The 3 raccoons live in the gaps between the balls (shot 3) and end on your lap (12).
- Shot 8: your chimney falls onto your car; from then on the car is crumpled with bricks on it (if seen).
- Shots 9-11: elephants on the street. Shot 10 and 12: Mervin's living room (`W.living_room()`).

## Timings (12 fps keys)
| Shot | Time (s) | Frames | Narration |
|---|---|---|---|
| 1 | 0.00-4.34 | 52 | Your geeked neighbor Mervin jacks his house up onto 40 giant rubber balls. |
| 2 | 4.34-7.94 | 43 | You want a quiet Sunday, but Mervin is too geeked to rest. |
| 3 | 7.94-12.37 | 53 | "Mervin, that's not a house, that's a bouncy castle for raccoons," you yell. |
| 4 | 12.37-14.99 | 31 | Mervin giggles, too geeked to explain. |
| 5 | 14.99-18.87 | 47 | When a garbage truck rumbles past, Mervin's house wobbles like jelly. |
| 6 | 18.87-22.27 | 41 | "Even your house is geeked," you laugh, and the street laughs. |
| 7 | 22.27-26.85 | 55 | But that night, your porch water glass ripples, like Mervin's geek is spreading. |
| 8 | 26.85-31.57 | 57 | At 3 a.m., a 6.8 earthquake hits, and your chimney crashes onto your car. |
| 9 | 31.57-35.70 | 50 | Then the shaking frees 7 circus elephants, who stampede down your street. |
| 10 | 35.70-39.83 | 50 | But Mervin's house rolls gently while Mervin naps, too geeked to notice. |
| 11 | 39.83-44.28 | 53 | You see, rubber bearings let the ground shake, so the house above barely moves. |
| 12 | 44.28-49.25 | 60 | So you sleep in Mervin's bouncy castle, between 7 elephants and 3 raccoons. |
