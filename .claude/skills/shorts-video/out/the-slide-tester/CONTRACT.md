# CONTRACT — The Slide Tester (16 shots, 50.54 s, Roblox-style)

Folder `D = .claude/skills/shorts-video/out/the-slide-tester/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B: Roblox-style block people, sunny sky, clouds, toy materials) on top of `S/blender/toolkit.py` (T),
and this video's `D/blender/world.py` (W: the water park, slides, props, FX, cast). Read world.py's docstring first.
This is a NEW video: nothing from other videos' worlds is used (no ships, boats, towns). Only the B rig + sky come from the kit.

## Look (Roblox style, NOT the DEFAULT toon look)
- Roblox-style blocky people (B.Blocky via W builders): decal faces, NO ink outlines, NO stick figures.
- Sunny low-poly water park: `W.sky()` (gradient sky, cirrus, puffy clouds, warm sun), cream tiled deck, glossy pools, candy slides.
- Motion blur ON (B.reset does it), DOF on close shots (B.cam(..., focus=, fstop=2.8..6)).
- Camera: fast, energetic, ALWAYS moving (drone chase, whip, push, orbit, fly-back), eased; wide lenses 18-35 mm, 50-85 mm only for close-ups.
  9:16: keep the subject inside the middle 60% of the width. Small B.shake on impacts only.
- Day everywhere. Shot 15-16 = next morning: `W.sky(elev=28, azim=-60)` (warmer, longer shadows).
- No captions, no words. Numbers on props only: '90' (W signs), '200' (stair foot sign). Nothing else written anywhere.

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Snappy acting: one action = 4-8 key frames with 1-2 frame anticipation + small overshoot, then a hold. Chain 2-4 actions per shot.
`B.finish()` after all keys; `B.shake` after B.finish. Land the key visual ON its words: `D/words.json` has every word's start/end
in video seconds; key frame = round((word_s - cut_in) * 12) + 1.
Render cost: a frame at `-- <f> 60 12` single-thread (`taskset -c 0`) must stay under ~90 s. Use `W.park(detail=0.5, kiddie=False,
twisty=False)` etc. when those areas are off screen; never build sets the camera can't see.

| shot | cut_in-cut_out | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00-3.82 | 3.82 | 46 | My summer job is going down every water slide before the kids are allowed to. | q1 |
| 02 | 3.82-9.67 | 5.85 | 70 | Most days it's easy, just the lazy river, the baby slide, and the tube that smells like feet. | q1 |
| 03 | 9.67-12.75 | 3.08 | 37 | Then my manager Greg walks me over to the new one. | q1 |
| 04 | 12.75-16.95 | 4.20 | 50 | It's ninety feet tall, and the lifeguard at the bottom is wearing a helmet. | q1 |
| 05 | 16.95-18.91 | 1.96 | 24 | Greg says it's totally safe. | q2 |
| 06 | 18.91-21.23 | 2.32 | 28 | Greg is standing really far away. | q2 |
| 07 | 21.23-24.01 | 2.78 | 33 | So I climb all two hundred stairs. | q2 |
| 08 | 24.01-27.17 | 3.16 | 38 | I cross my arms, and the floor just drops. | q2 |
| 09 | 27.17-30.58 | 3.41 | 41 | For about two seconds, I'm pretty sure I left my body. | q3 |
| 10 | 30.58-31.79 | 1.21 | 15 | Then there's a loop. | q3 |
| 11 | 31.79-33.53 | 1.74 | 21 | Nobody told me about the loop. | q3 |
| 12 | 33.53-37.58 | 4.05 | 49 | I go upside down, lose a flip-flop, and fly out the bottom way too fast. | q3 |
| 13 | 37.58-41.07 | 3.49 | 42 | I skip across the pool like a rock and land face first in the nachos. | q4 |
| 14 | 41.07-45.29 | 4.22 | 51 | Greg walks over, looks at me, looks at the slide, and writes something down. | q4 |
| 15 | 45.29-47.87 | 2.58 | 31 | Next day, it's the most popular ride in the park. | q4 |
| 16 | 47.87-50.54 | 2.67 | 32 | Greg moved the nacho stand closer. | q4 |

## World layout (world.py docstring has every number)
- Deck top z = 0; pool water z = W.WATER_Z (-0.15). Main pool x -7.5..10.5, y -9..9.
- BIG SLIDE: `H = W.park(...)` (or W.big_slide()) fills `W.SLIDES['big']`; marks (arc length m): drop_end 34.6, loop_start 39.6,
  loop_top 58.5, loop_end 77.5, lip 86.0 (L). `W.at_s(s)` -> (centre, tangent, floor normal); `W.ride(c, f0, f1, s0, s1, power=, arms=)`
  keys a rider lying feet-first (back on the floor, arms crossed or 'up'; `over=` pose overrides) every frame. Lip point (1.5, 10.5, 2.55),
  heading -Y: after the lip the rider flies free (key him yourself).
- Capsule floor/trapdoor: H['capsule'] = (-1.5, 41.5, 27.4); H['trap'] = [left pivot, right pivot]: key `.rotation_euler.y` 0 -> +rad(95)
  (left, index 0) and 0 -> -rad(95) (right). Stairs: H['stairs'] = 200 step-top points in climbing order; H['stair_foot'], H['stair_top'].
  Bridge from the stair top (x 4.4) to the platform at y 41.5. Signs: H['sign90'] (stair tower front, z 5), H['sign200'].
- Twisty tower (26, 50): `W.SLIDES['red']` (L 44.8, ends over the twist pool at (22.6, 41.5, 1.3)) and 'yellow'. Twist pool centre (26, 41.5) 11x8.
- Kiddie: `H['lazy']` (centre (-34, 4), mid radius 10.75, tubes), `H['baby']` (top/bottom points), `H['tube']` (mouth, mouth_dir, stink lines).
- Snack bar: `H['snack']` (counter front-top point (1.5, -15.15, 1.15), tray = main nacho tray root); `W.snack_bar(loc=..., name=...)` to place
  another (shot 16). Lifeguard chair seat top (12.6, 6.0, 2.05) facing -X (sit: `lg.sit_at(Vector((12.6, 6.0, 2.11)), 90, 'sit', f=..)`).
- Entrance gate (0, -62) (Greg far away in 05/06). Queue ropes x 9.4..15.4, y 30..38 (+ `W.rope_line` for more).
- FX: `W.splash(name, loc, f, size)`, `W.flipflop(name)`, `W.clipboard()`, `W.pen()`, `W.rescue_tube()`, `W.nachos(name, loc)`,
  `W.hold(c, prop, 'L'|'R', local, rot)` parents a prop to a hand. `W.extras(specs, f0, f1)` = cheap living background people.

## Cast (fixed — never change their looks)
- ME `W.hero()` — narrator: messy light-brown hair, TEAL tank top (bare arms), RED board shorts (white stripe), YELLOW flip-flops
  (`hero.flip['L'|'R']` = the soles; shot 12 loses the RIGHT one: hide `hero.flip['R']` + its strap `hero.ffsR` with B.show, then the
  flip-flop is missing in 13, 14 and 16).
- GREG `W.greg()` — belly, dark-teal polo, khaki shorts, teal cap, sunglasses, whistle; clipboard in his LEFT hand in 03/05/06/14/16.
- LIFEGUARD `W.lifeguard()` — white crash helmet, red tank + shorts.
- KIDS `W.kid(i)` i = 0..7 looks; GUESTS `W.guest(i)` i = 0..5. Snack vendor = `W.guest(4)` (red top, white cap).

## Continuity
- Me's tank top stays dry-looking (toy plastic). After shot 13 a nacho chip sticks on his head (14, and in 16 he has none).
- The soul (09) = a copy of W.hero() with every material swapped for one white emissive, alpha ~0.45 (make it in your kit file).
