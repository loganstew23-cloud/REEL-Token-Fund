# CONTRACT — Taller Every Month, Part 1 (17 shots, 58.54 s, Roblox-style)

Folder `D = .claude/skills/shorts-video/out/taller-every-month/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B: Roblox block people, poses, faces, sunny sky, clouds) on `S/blender/toolkit.py` (T), and this video's
`D/blender/world.py` (W: the suburb, interiors, props, cast). Read world.py's docstring first. NEW video: nothing from other videos' worlds.

## Look (Roblox style)
- Roblox block people (B.Blocky via W builders): decal faces, no outlines. Sunny low-poly suburb, soft sky, puffy clouds.
- Motion blur ON (B.reset), DOF on close shots (B.cam(..., focus=, fstop=2.8..6)).
- Camera: energetic, ALWAYS moving (track, push, orbit, crane, whip), eased; 18-35 mm, 50-85 mm only for close-ups. 9:16: keep the subject
  in the middle 60% of the width. B.shake only on impacts.
- Day in 01-14 (W.sky()); 01 and 05 are indoor morning light. 09 = late afternoon: W.sky(elev=24, azim=-70). 15-17 = dusk: W.sky(dusk=True).
- No captions, no words. Writing allowed: the height-mark labels (W.height_marks) and '16' on the balloon. Nothing else.

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Snappy acting: an action = 4-8 key frames with 1-2 frames of anticipation + small overshoot, then a hold. Chain 2-4 actions per shot.
`B.finish()` after all keys; `B.shake` after B.finish. Land the key visual ON its words: `D/words.json` = [{w, s, e}] in video seconds;
key frame = round((word_s - cut_in) * 12) + 1.
Render cost: a frame at `-- <f> 60 12` single-thread (`taskset -c 0`) must stay < ~90 s. Build only what the camera sees
(`W.town(downtown_on=False, school_on=False, x0=.., x1=..)`).

| shot | cut_in-cut_out | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00-4.14 | 4.14 | 50 | Every month since I turned sixteen, I've grown exactly five inches. | q1 |
| 02 | 4.14-8.12 | 3.98 | 48 | Before that, I was five foot nothing, and the whole town let me know. | q1 |
| 03 | 8.12-11.11 | 2.99 | 36 | My friends only kept me around because I made a good armrest. | q1 |
| 04 | 11.11-13.67 | 2.56 | 31 | Even the barber still sat me on the booster seat. | q1 |
| 05 | 13.67-16.58 | 2.91 | 35 | Then on my birthday, my feet were hanging off the bed. | q2 |
| 06 | 16.58-20.33 | 3.75 | 45 | Month two, five ten, and girls start saying hi in the hallway. | q2 |
| 07 | 20.33-24.45 | 4.12 | 49 | Month three, six three, and suddenly everybody wants a picture with me. | q2 |
| 08 | 24.45-27.06 | 2.61 | 31 | I don't really say much. Tall guys don't have to. | q2 |
| 09 | 27.06-31.09 | 4.03 | 48 | Month four, six eight, and the basketball coach is following me home. | q3 |
| 10 | 31.09-35.29 | 4.20 | 50 | Month six, seven six. I start ducking under every door. | q3 |
| 11 | 35.29-39.36 | 4.07 | 49 | Month eight, eight four. My mom moves my bed into the garage. | q3 |
| 12 | 39.36-43.71 | 4.35 | 52 | Month twelve, ten feet. I ride to school in the back of a truck. | q3 |
| 13 | 43.71-46.55 | 2.84 | 34 | The kids who called me short need a ladder to talk to me. | q4 |
| 14 | 46.55-50.45 | 3.90 | 47 | Month eighteen, twelve six, and I don't fit in my house anymore. | q4 |
| 15 | 50.45-54.10 | 3.65 | 44 | Then the doctor finally calls back, and he doesn't sound calm. | q4 |
| 16 | 54.10-56.87 | 2.77 | 33 | He says five inches a month was the slow part. | q4 |
| 17 | 56.87-58.54 | 1.67 | 20 | Follow for part two. | q4 |

## HEIGHT (the whole story): `W.hero(month)`, height `W.hero_h(month)`
Cartoon scale (5'10" = 1.75 m, 3.5 cm per inch): m0 1.40 | m1 1.575 | m2 1.75 | m3 1.925 | m4 2.10 | m6 2.45 | m8 2.80 | m12 3.50 | m18 4.55 m.
Friends 1.73-1.80, girls 1.63-1.69, mom 1.68, barber 1.75, coach 1.86. Doors 2.1 m, ceilings 2.7 m (house 3.0), garage opening 2.6 m.
Months per shot: 02-04 m0 | 05 m1 (birthday morning) | 06 m2 | 07-08 m3 | 09 m4 | 10 m6 | 11 m8 | 12-13 m12 | 14-17 m18.
From month 8 his wrists and ankles show (outgrown clothes) — built in. B 'lift' values are metres: scale them with his height.

## Sets (world.py docstring has every number)
- TOWN: `W.town(...)`: Maple Street along X (y 0), sidewalks |y| 4.7..7.2 (top z 0.12). HERO HOUSE x -7..7, front y 17, front door x -2.0
  (`W.H['door']` hinge, rotation z 0 -> -rad(100) opens inward), porch (-2.0, 16.3, 0.2); GARAGE x 7..13 (`W.H['garage_door']`:
  location.z 0 -> 2.45 opens), driveway x 7.3..12.7; back yard y 28..45. DOWNTOWN shops x 60..150 (fronts y 12), barber pole x 84.
  SCHOOL x -150..-96 (front y 30, doors x -123), schoolyard court x -150..-128, y 10..26, hoop `W.H['hoop']`.
- BEDROOM `W.bedroom()` centre (0, 300); BARBER `W.barber_shop()` centre (80, 300); HALLWAY `W.hallway()` centre (0, -300), along Y.
- Props: `W.truck(name, loc, rot_z)` (bed top z 1.0, local y 0.45..2.65), `W.ladder`, `W.phone`, `W.basketball`, `W.clipboard`,
  `W.balloon`, `W.tarp`, `W.hold(c, prop, side, local, rot)` (prop to a hand).

## Cast (fixed — never change their looks)
- ME `W.hero(month)` — narrator: black messy hair, ORANGE hoodie (hood, pocket, white cords), navy jeans, white sneakers with red soles.
  Nonchalant from month 2 on: faces 'chill' / 'meh' (half-lidded), poses 'pockets', 'cool', slow nods. Months 0-1: 'meh', 'frown', 'flat'.
- FRIENDS (the bullies) `W.friend(0)` TYLER red cap + blue tee, `W.friend(1)` JAY spiky blond + green tee, `W.friend(2)` MARCUS purple + gold chain.
- GIRLS `W.girl(0..2)`; MOM `W.mom()` (purple top, cream apron, bun); BARBER `W.barber()` (bald, moustache, white smock);
  COACH `W.coach()` (red tracksuit, white cap, whistle); TOWN `W.townie(0..7)` (1 = old lady); `W.extras(specs, f0, f1)` = living crowds.

## Continuity
- Balloons / gifts exist only in 05 (hide or delete them in 01). The bed sits in the bedroom in 05, in the garage in 11.
- Mom drives the red truck in 12. The ladder in 13 stays leaning by the hero. The tarp (blanket) on his lap in 15-17.
