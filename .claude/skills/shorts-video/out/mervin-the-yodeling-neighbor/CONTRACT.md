# CONTRACT — Mervin, the Yodeling Neighbor (low-poly)

Approved look: `renders/shot01-a_look.png` (shot 1, first frame) and `renders/mervin_face.png`. Low-quality retro low-poly
(PS1-style): few-hundred-triangle models, flat shading, tiny pixel textures (Closest), fog, emission floor, no outlines.
Kit: `.claude/skills/shorts-video/blender/lowpoly.py` (LP). Video world + cast: `blender/world.py` (W). Example: `blender/shot01.py`.

## Format
- Render 540x960 (`LP.LORES`), Cycles 16 spp, no pixel filter. Assemble with `LOWRES=1 python3 blender/assemble.py out/<slug>`:
  glow + vignette + 6-bit colour, nearest x2 -> 1080x1920, 24 fps.
- Keys in 12 fps units: FRAMES = round(len x 12) (table below). `T.render_anim` stretches to 24 real fps.
- Snappy timing: one action = 4-8 key frames, 1-2 frame anticipation, small overshoot, hold. Chain 2-4 actions per shot.
- Camera never parked: always a slow drift/push/orbit (`LP.cam_key`). Characters quick, camera slow.
- Faces: `c.expr(kind, wink=)` (neutral, smile, open, yell, sleep, wide, laugh); googly pupils `c.look_at(dx, dz)`. Keyed by `c.key(f)`.
- Call `LP.finish()` after all keys (faces step, flakes/smoke linear, the rest eased).
- No captions, subtitles, logos or words. Only numbers on props: 7 (duck tag), 3:00 (clocks), 1-4 (tap handles), -31 (thermometer).

## World layout (night unless noted; `W.setup(spp, pct, 'night'|'day')`, `W.street()`)
- Street along X. Road y -11..-7, sidewalk y -6.4..-5, front yards y -5..-3. Houses face -Y.
- Your house: centre (-7, 0), beige plank walls 7.5 x 6 x 3.2, brown roof (ridge along X), blue door, porch with 2 posts,
  porch thermometer right of the door (`st['your']['set_temp'](t, f)` keys the red column), blue mailbox.
- Mervin's house: centre (5.5, 0), tall crooked purple house 6 x 6 x 6 + 4.5 roof (ridge along Y, front gable), green door,
  yellow window frames, round attic window, leaning brick chimney with the 3:00 clock, purple mailbox.
  Stand on the roof ridge at `st['mervin']['ridge']`. Doors: `st['mervin']['door']` / `st['your']['door']` are hinge empties (rotate Z to open).
- Fence between the yards at x -1.3. Neighbour houses down the street (lit windows: `st['nb_windows']`), a back row at y ~34,
  snowy low-poly pines, lamp posts. Snow on every roof with icicles.
- Sweater (shots 6, 7, 9, 12 exterior): `W.street(sweater=True)` or `W.sweater_on(st['mervin'], show)`; root 'Sweater' at the ridge,
  scale Z 0 -> 1 pulls it down over the house. Red knit with white snowflakes, sleeves on the sides, chimney pokes out.
- Interiors (built far from the street, own lights): Mervin's kitchen `W.mervin_kitchen()` at x 200 (4 brass taps numbered 1-4
  at x 198.8 / 199.6 / 200.4 / 201.2, drips in `['drips']`, goose bed, duck pictures);
  your kitchen `W.your_kitchen()` at x 300 (open sink cabinet, copper pipe `['pipe']` / `['pipe_pts']`, clock at 3:00, window
  onto Mervin's purple wall). Build new rooms (your bedroom, Mervin's living room) with `W.room()` in your kit file.
- Day (shots 6-7): `W.setup(..., 'day')` = grey snowy afternoon with clouds, no stars.

## Cast (fixed builders, never change their look)
- `W.mervin()`: tall, lanky, egg head, googly eyes, huge nose with red tip, jug ears, wild dark brown hair tufts, bushy brows,
  curly dark brown moustache, forked dark brown beard in two braids with yellow beads, blue-white checked shirt with puffy
  sleeves, brown leather lederhosen, green embroidered suspenders, green-striped socks, chunky boots, 7-duck hat (`c.ducks`,
  sway with `W.duck_wobble(c, f, amp, phase)`). Identifying colour green.
- `W.you()`: short, round, blue striped pyjamas, floppy blue nightcap with pompom, messy brown hair, dark eye bags.
  Identifying colour blue. (Uses painted eyes; fine to pass googly via LPChar if a shot needs big eyes — keep consistent: do NOT.)
- `W.goose()`: fat white goose, orange beak/feet, green bow tie. `g.pose(neck, head, turn, beak, wings, lean, step)`, `g.key(f)`.
- `W.neighbour(i)`: blocky neighbours in muted pyjamas, one detail each (curlers, glasses, beard, sleep mask).
- Heights: Mervin ~2.2 m + ducks, You ~1.5 m, goose ~0.75 m. Root = feet on the ground (`c.place(loc, rot_z_deg)`; 0 faces -Y).

## Continuity
- Shots 1-5 night (3 a.m. for 1-4). Shot 3-4: Mervin still wears the duck hat; you carry the spoon of snow from shot 3 into 4.
- Shot 5: Mervin's kitchen at night; taps 1-4 start dripping (drips keep falling in shot 11).
- Shots 6-7: grey snowy day; sweater goes on in 6 and stays on for the rest of the video.
- Shot 8 night, your kitchen, frost on the pipe. Shot 9 night blizzard, thermometer -2 -> -31, sweater house glowing behind.
- Shot 10 your kitchen, clock 3:00, pipe bursts. Shot 11 Mervin's kitchen, calm drips, goose asleep on the counter.
- Shot 12 Mervin's living room (fireplace): you asleep on the couch wearing a duck hat (use `LP.duck_tower` on your head),
  goose yodelling on the armrest, Mervin knitting; pull back out of the window to the sweater house in the snow.

## Timings (12 fps keys)
| Shot | Time (s) | Frames | Narration |
|---|---|---|---|
| 1 | 0.00-5.09 | 61 | Your neighbor Mervin yodels on his roof at 3 a.m., wearing 7 rubber ducks as a hat. |
| 2 | 5.09-8.95 | 46 | You just want one night of sleep, but Mervin keeps the whole street awake. |
| 3 | 8.95-12.47 | 42 | So you pound on his door, and Mervin hands you a spoonful of snow. |
| 4 | 12.47-16.13 | 44 | "Mervin, the only thing freezing tonight is my patience," you yell. |
| 5 | 16.13-20.57 | 53 | Mervin just winks, and his goose turns all 4 kitchen taps to a slow drip. |
| 6 | 20.57-23.84 | 39 | Then Mervin knits a giant sweater, and pulls it over his house. |
| 7 | 23.84-27.43 | 43 | "Nice sweater, Mervin. Does your house get cold feet too?" you laugh. |
| 8 | 27.43-31.18 | 45 | But that night, a line of frost creeps along the pipe under your sink. |
| 9 | 31.18-35.32 | 50 | Then the big freeze hits, and your porch thermometer drops to minus 31. |
| 10 | 35.32-37.61 | 27 | At 3 a.m., your pipes burst. |
| 11 | 37.61-42.53 | 59 | You see, a dripping tap keeps water moving and lets pressure escape, so the pipe won't burst. |
| 12 | 42.53-47.11 | 55 | So you sleep in Mervin's sweater house, in a duck hat, as the goose yodels. |
