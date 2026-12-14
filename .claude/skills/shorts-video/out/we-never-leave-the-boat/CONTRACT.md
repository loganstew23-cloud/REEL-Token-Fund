# CONTRACT — We Never Leave the Boat (18 shots, 60.5 s, Roblox-style)

Folder `D = .claude/skills/shorts-video/out/we-never-leave-the-boat/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B: Roblox-style block people, sunny sky, clouds, materials) on top of `S/blender/toolkit.py` (T),
and this video's `D/blender/world.py` (W: ocean, ship city, sharks, boiler room, sun deck, cast). Finished example: `D/blender/shot01.py`.

## Look (match the user's reference video, NOT the DEFAULT toon look)
- Roblox-style blocky people (B.Blocky): rounded block torso/limbs, cylinder head, decal face (dot eyes, simple mouth). NO ink outlines, NO stick figures.
- Soft sunny low-poly Blender world: gradient blue sky + puffy low-poly clouds (B.sunny, B.cloud/B.clouds), warm sun, soft shadows,
  pastel colours, toy-plastic materials (B.mat). Faceted low-poly ocean (W.ocean) with the wake painted in.
- Motion blur ON (B.reset does it), depth of field on close shots (B.cam(..., focus=, fstop=4..6)).
- Camera: fast, energetic drone/hand-held feel like the reference: ALWAYS moving (push, orbit, fly-through, whip), eased, low angles
  near running characters, wide lenses 18-35 mm. A small `B.shake` on impacts only.
- Night shots (11-16 and 18): `B.night()` (deep blue, cool moon) + warm practical lights.
- No captions, no words on screen. Numbers on props only: `120°` (boiler sign), `14 HRS` (shift board).

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Snappy acting: one action = 4-8 key frames with 1-2 frame anticipation + small overshoot, then a hold. Chain 2-4 actions per shot.
Call `B.finish()` after all keys (eases limbs, snaps faces); `B.shake` after `B.finish`.
Render cost budget: a frame at `-- <f> 60 12` single-thread must stay under ~90 s. Keep W.ship_city(detail=0.6) when the ship is small/far,
ocean `rep`/`res` modest, no volumes, no huge particle counts.

| shot | cut_in-cut_out | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00-2.47 | 2.47 | 30 | In this world, we never leave the boat. | lead (done) |
| 02 | 2.47-9.07 | 6.60 | 79 | There's no land left. Just ocean, forever. And one giant ship carries the last city on Earth. | q1 |
| 03 | 9.07-12.22 | 3.15 | 38 | Behind us swim sharks the size of skyscrapers. | q1 |
| 04 | 12.22-16.69 | 4.47 | 54 | If the ship ever stops, they catch us. So the whole city works to keep it moving. | q1 |
| 05 | 16.69-19.87 | 3.18 | 38 | I'm Louis, and I live in the poorest part. The boiler room. | q1 |
| 06 | 19.87-24.52 | 4.65 | 56 | It's a hundred and twenty degrees down here. We shovel coal fourteen hours a day. | q2 |
| 07 | 24.52-27.86 | 3.34 | 40 | We drink what drips off the pipes. It tastes like rust. | q2 |
| 08 | 27.86-30.25 | 2.39 | 29 | We sleep in shifts, next to the furnace. | q2 |
| 09 | 30.25-32.73 | 2.48 | 30 | Way up top, the rich live on the sun deck. | q2 |
| 10 | 32.73-36.86 | 4.13 | 50 | They float in pools, sip cold drinks, and they've never even seen a shark. | q2 |
| 11 | 36.86-39.12 | 2.26 | 27 | Then one night, the furnace goes dark. | q3 |
| 12 | 39.12-42.12 | 3.00 | 36 | The ship slows. And the sharks start closing in. | q3 |
| 13 | 42.12-44.08 | 1.96 | 24 | Up top, the rich are screaming. | q3 |
| 14 | 44.08-46.86 | 2.78 | 33 | So I crawl into the coal chute, and find what's jamming it. | q3 |
| 15 | 46.86-49.34 | 2.48 | 30 | A golden pool chair. From the sun deck. | q4 |
| 16 | 49.34-53.68 | 4.34 | 52 | I rip it out, the fire roars back, and a jaw snaps shut right behind us. | q4 |
| 17 | 53.68-56.58 | 2.90 | 35 | The next morning, the rich threw a party to thank the captain. | q4 |
| 18 | 56.58-60.50 | 3.92 | 47 | But that chair didn't fall by accident. Somebody pushed it. | q4 |

Word timings inside each shot: `D/sentences.json` (sentence start/end in video seconds; subtract the shot's cut_in, x12 = key frame).
Land the key visual on its words (e.g. shot 16: fire roars at "the fire roars back", jaw snaps at "snaps shut").

## World layout (see world.py docstring)
- SHIP at the origin sailing +Y (bow +Y, stern y=-240), waterline z=0, main deck z 36.7, sun deck terrace top z 80.6 (y 60..200).
  Boiler district = stern (5 smokestacks `H['stacks']`), work city = middle, sun deck = bow top. 4 paddle wheels `H['wheels']` (spin with W.spin).
  The ship never moves; the water flows -Y (`W.ocean(flow=1.2)`) and the wake is painted into the sea (`W.sea_mat`).
- SHARKS: W.shark(name, length 120-160, loc, rot_z=180 to face the ship / follow it), behind the stern (y < -300). W.swim for the tail,
  W.snap_jaw for bites. Backs just under/at the surface (z -2..-4), dorsal fin out. Raise the head out of the water for bites.
- BOILER ROOM: separate set at its own origin (W.boiler_room(lit=)): furnace mouth (0, 3.85, 1.9) on the back wall, coal pile H['coal'],
  leaky pipe H['drip_from'], bunks H['bunks'] (feet-end points), gauge needle H['gauge_needle'], coal chute with hatch H['hatch'] (hinge,
  key rotation z) and H['chute_mouth'], chute axis H['chute_axis'] = (top A, bottom B). Fire light H['fire'] (key .data.energy), flames H['flames'].
- SUN DECK: separate set (W.sun_deck(night=)): pool H['pool'] (centre, size), water top z H['pool_z'], loungers along y -8.8 (gold ones in H['gold']),
  bar H['bar'], glass rail at y=-14 with the open sea beyond (add `W.ocean(..., z=-80, wake_foam=False)` far below for the view).

## Cast (fixed — never change their looks)
- LOUIS `W.louis()` — hero/narrator: skinny boiler kid, messy dark-brown hair, soot smudges, dirty white tee, grey-blue overalls, RED bandana.
- WORKERS `W.worker(i)` — drab browns/greys, soot, each a different hat/hair/height (i = 0..5).
- RICH `W.rich(i)` — pastels/white, gold chains, sunglasses, top hat / sun hat / crown (i = 0..5). rich(0) = top-hat man (the main rich face).
- CAPTAIN `W.captain()` — navy uniform, gold tie, white captain hat with navy band, grey hair, small belly.
- City workers for shot 04 can be built ad hoc with B.Blocky (chef with white hat = hat=('top','#ffffff'), doctor in white coat, etc.).

## Continuity
- Day: shots 01-10 and 17 (17 = morning: lower warm sun, elev 15). Night: 11-16, 18.
- The gold lounger that jams the chute = `W.lounger(name, loc, rot, gold=True)` — same model in shots 15, 16 and 18.
- Shot 18 twist: the pusher is a dark silhouette whose head shape is the CAPTAIN's hat (never show his face lit).
