# CONTRACT: Sneeze Town (15 shots, 52.51 s, Roblox-style)

Folder `D = .claude/skills/shorts-video/out/sneeze-town/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B: block people, POSES incl. NEW 'ah', 'achoo', 'hold_nose'; faces incl. NEW 'ah', 'achoo', 'strain';
sneeze FX: `B.sneeze(c, f, ...)`, `B.puff`, `B.grow(obj, f, factor)`, `B.ring`, `B.mouth_world`, `B.facing`),
`S/blender/blocky_town.py` (BT: walls, gable, window, room, tree, bush, car, lamp, mailbox, fence, house, hold),
`S/blender/blocky_act.py` (A: plant (soles on the ground), walk, reach / reach_grid / arm_rest, face_to, key_obj, pop, linear,
lean_paths, render_block), this video's `D/blender/world.py` (W: the town, interiors, props, animals, cast). Read world.py's docstring.

## Look (Roblox style, approved 2026-12-20: `D/renders/look/hook.jpg`)
- Block people with decal faces, no outlines. Sunny low-poly town, soft sky, puffy clouds. Motion blur ON (B.reset), DOF on close shots.
- Camera: energetic and ALWAYS moving (track, push, orbit, crane, whip), eased; 20-35 mm, 40-60 mm for close-ups. 9:16: keep the action in
  the middle 60% of the width. B.shake only on sneezes/impacts (amp <= 0.03, freq <= 8).
- Day in 01-13 (`W.sky()`). 14-15 = night bedroom (`W.sky(night=True)` + `W.bedroom()`), dim but readable.
- No captions, no words anywhere. Numbers allowed (clock, calendar). The no-flowers sign is icon-only.
- THE SNEEZE (every one): build-up 'ah' (head + chest back, eyes heavy, 4-8 frames), snap 'achoo' (head whips forward, white puff blast
  from the mouth toward the target), then the target GROWS 10x with `B.grow` (squash, overshoot 1.18x, settle). Use `B.sneeze`.
  Growth always from the object's base (origin at its base / hand) so it never sinks into the ground.

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Snappy acting: an action = 4-8 key frames with 1-2 frames of anticipation and a small overshoot, then a hold. Chain 2-4 actions per shot.
`B.finish()` after all keys; `B.shake` after B.finish. Land the key visual ON its word: `D/words.json` = [{w, s, e}] in video seconds;
key frame = round((word_s - cut_in) * 12) + 1.
Render cost: a frame at `-- <f> 60 12` single-thread (`taskset -c 0`) must stay < ~90 s. Build only what the camera sees
(`W.town(square_on=, street_on=, next_town_on=, statue_on=)`, or call `W.ground(fields=False)`, `W.square()`, `W.south_street()` yourself).

| shot | cut_in-cut_out | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00-6.22 | 6.22 | 75 | In this town, every time someone sneezes, whatever's in front of them gets ten times bigger. | q1 |
| 02 | 6.22-9.41 | 3.19 | 38 | So nobody covers their mouth. We aim. | q1 |
| 03 | 9.41-13.47 | 4.06 | 49 | My dad sneezed at a pizza once. We ate it for a month. | q1 |
| 04 | 13.47-17.61 | 4.14 | 50 | The gym guys sneeze at their arms, which honestly isn't fair. | q1 |
| 05 | 17.61-20.62 | 3.01 | 36 | But you learn fast where not to point your face. | q2 |
| 06 | 20.62-24.79 | 4.17 | 50 | My neighbor sneezed at his cat. Now the cat owns the house. | q2 |
| 07 | 24.79-29.19 | 4.40 | 53 | So this town has one rule. No flowers. Ever. | q2 |
| 08 | 29.19-32.85 | 3.66 | 44 | Then this spring, the wind blew in from the next town over. | q2 |
| 09 | 32.85-35.19 | 2.34 | 28 | And it smelled like flowers. | q3 |
| 10 | 35.19-38.43 | 3.24 | 39 | The whole town sneezed at the exact same time. | q3 |
| 11 | 38.43-42.57 | 4.14 | 50 | Mailboxes the size of houses. Pigeons the size of planes. | q3 |
| 12 | 42.57-45.05 | 2.48 | 30 | Mrs. Patterson sneezed at a bee. | q3 |
| 13 | 45.05-47.01 | 1.96 | 24 | Nobody goes outside anymore. | q4 |
| 14 | 47.01-49.54 | 2.53 | 30 | I've been holding mine in for three days. | q4 |
| 15 | 49.54-52.51 | 2.97 | 36 | And right now, I'm looking at you. | q4 |

## Sets (world.py docstring has every number)
- SQUARE (origin): plaza x -20..20, y -22..20, top z 0.05 (stand people at z 0.05). Statue (0, 0). North row fronts y 20 (donut shop
  x -18..-8, door x -16.2; pharmacy; bakery x 2..11), clock tower (15.5, 23); gym row east (front x 20, y -1..13), hardware (y -16..-3);
  town hall west (front x -20). Benches, lamps, bins, trees. FITNESS CORNER around (12, -14) (mat top z 0.09, pull-up bar (10, -12.8),
  bench (13.5, -14.2) top z 0.56, dumbbells H['dumbbells']). NO-FLOWERS SIGN (-6, -21) facing -Y (board centre z 2.65).
- SOUTH STREET: road along X at y -30, sidewalks top z 0.12 at y -36.5..-34.2 and -25.8..-23.5. BUS STOP (7, -37.5) facing +Y,
  seat H['bus_seat'] = (7, -37.2, 0.59). Houses fronts y -42 facing +Y; mailboxes at (x-3.5, -37.2). NEIGHBOUR HOUSE (24, -42), roof
  ridge H['roof_ridge'] = (24, -46.5, 5.0); DOGHOUSE (21, -39) with its hole facing +Y.
- HILLS north from y 45 (`W.hill_z(x, y)`); NEXT TOWN around (0, 250) on the hill with flower fields; windmill hub H['windmill'].
- KITCHEN (0, 300): table top H['table_top'] (0, 300.3, 0.78); seats H['seats'] [(x, y, seat z, rot_z)] (0-1 south facing +Y,
  2-3 north facing -Y, 4 west, 5 east); calendar H['calendar'], pages H['cal_pages'] (hinged at the top: flip = rotation_euler.x
  0 -> -rad(170), front page = index 0, numbers on them). Window north.
- BEDROOM (80, 300): night, curtains drawn, bed east wall (mattress top z 0.55), desk + lamp north-west, tissue box, used tissues.

## Cast (fixed: never change their looks)
- ME `W.me()`: narrator teen 1.62 m, RED-and-white STRIPED tee, khaki pants, brown messy hair, blue wristband (right).
  Dry, nonchalant; faces 'meh' / 'flat' / 'smirk'; scared only in 05 and 14-15.
- DAD `W.dad()` (blue polo, belly, moustache), MOM `W.mom()` (green top, long red hair), SIS `W.sis()` (1.2 m, yellow top, bun).
- GYM BROS `W.gym_bro(0)` BRAD (black tank, red headband), `W.gym_bro(1)` CHAD (yellow tank, black cap); bare skin arms.
- NEIGHBOUR `W.neighbour()` MR. GRUBER (purple bathrobe, white hair + moustache, slippers).
- MRS. PATTERSON `W.patterson()` (pink cardigan, grey bun, gold glasses, pearls, red handbag in her left hand).
- COP `W.cop()`, KID `W.kid()`, TOWN `W.townie(0..9)`, `W.extras(specs, f0, f1)` for living crowds.
- Animals: `W.cat(name, s)` (+ `W.cat_lie`), `W.pigeon(name, s)`, `W.bee(name, s)`; wings flap with `W.flap(p, f0, f1, per, amp)`.
  Props: `W.donut`, `W.pizza`, `W.coffee`, `W.gnome`, `W.tulip`, `BT.mailbox`, `W.tissues`, `W.dumbbell`. Hold with `BT.hold(c, obj, side, local, rot)`.

## Continuity
- Grown things stay grown: after shot 10 the town has giant mailboxes, a giant pigeon, giant gnome; the giant cat lies on the neighbour
  roof from shot 06 on; the giant donut from 01 can sit on the square (by the donut shop) in 10-13.
- Mrs. Patterson's bee is 10x (body ~3 m) from shot 12 on and is in 13.
- 14-15: night, same bedroom, me alone.
