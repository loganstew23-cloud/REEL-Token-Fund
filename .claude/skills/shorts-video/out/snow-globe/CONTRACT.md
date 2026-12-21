# Snow Globe: shared contract (all 4 build agents)

Look: approved `renders/look/hook.jpg` (script `blender/looktests/look.py`). Roblox-style blocky toy people (blocky.py) with decal faces,
soft plastic materials, dusk-blue mood with warm windows + Christmas lights, motion blur ON, DOF on close shots. Outside the globe:
dark night bedroom, warm desk lamp, cool moonlight. No captions, no words anywhere (numbers only: clock faces, toy blocks).

## World (blender/world.py: read its docstring; DO NOT edit it, work around bugs in your kit file and report them)
- Start every script with `s = W.setup('globe' | 'room', spp=spp, pct=pct)` (replaces B.reset + sky), then `W.globe()`, `W.town()`.
- GLOBE: `W.H['globe']` = empty at the sphere centre (world (0,0,-14)). Shake / tilt / flip the whole world by keying ITS location +
  rotation (pivot = sphere centre). `W.H['town']` = base plane; town ground z = 0 (flat inside r 38). Glass radius 48 (top z 34,
  meets ground at r 45.9). `W.glass_z(x, y)`, `W.ground_z(x, y)`. Fog: `W.fog_reveal(f, v)` (0 fog .. 1 clear).
- Anything that must move WITH the town (people, props, cameras locked to the town) is parented to `W.H['town']`
  (set `obj.parent = W.H['town']` right after creating it, positions are then town-local = world at rest).
- Clock tower at (0,0), roof platform top z = W.PLAT_Z (31.9), rail at its edge; glass 2.1 m above the platform at the centre.
- Plaza r < 10 (cobbles, z 0.06); Christmas tree `W.H['xtree']` at (0, -7.2) (gifts `XTree_gift0..6`); ring road r 14.5-18;
  lamps r 13.6 every 30 deg from 15 deg; houses `W.H['houses']` = [(root, dict(a, r, w, d))]: inner ring r 26 (a = -90 + 36k),
  outer r 37.5 (a = -70 + 40k). MY HOUSE `W.H['my_house']` = house0 at (0, -26), front faces north (+Y) to the tower; porch post
  `W.H['porch_post']`, porch deck/roof in front of the door (door at house-local x -1.5).
- Houses have 4 tie-down ropes (`house{i}_rope0..3`) that STRETCH live when a house moves. Ropes that must SNAP: hide them
  (`B.show(o, f, False)`) at the snap frame + a small flick.
- Grandpa's bench `W.H['bench']` at (0, 40.0) facing north toward the glass (seat top = ground + 0.53).
- Snow: `W.snow(...)` then `W.snow_fall(f0, f1, speed, swirl)` AFTER the globe keys (falls in world space: upside-down globe =
  snow falls toward the glass sky). Close-up snow: a second `W.snow('SnowNear', n, size, half=6-8, centre=(x, y, 14+z))`
  (centre is in GLOBE space: town z + 14). Keep n modest (whole globe <= 30000, near <= 1500).
- Kitchen: `W.kitchen()` at (300, 0, 0) (cereal bowl `W.H['bowl']`, table top z 0.78).
- Outside: `W.outside(room=True, kid=...)` AFTER globe/town (switches haze; builds the bedroom). Globe on the desk (desk top z
  W.DESK_Z = -22.5); floor z W.FLOOR_Z = -472.5; scale S = 600 (1 real m = 600 m). Giant kid `W.giant_kid()` h 1300 (pose like any
  Blocky; seat him on a giant chair you build, or kneel). Giant dog `W.dog('bigdog', 600, coat='#4a4038', harness=False)`.
  Carpet tufts `W.carpet(centre, r, pile=7)` on the rug (rug top z FLOOR_Z + 6). Use `room` mode setup for shots fully outside.
- Lights: `W.face_light(target, frm, energy, size)` = soft key on a face (the dusk sun is a low warm side light from +X).
- Camera far clip: 20000 (T.camera default) is enough; for shots with the giant room raise `cam.data.clip_end = 60000`.

## Cast (fixed looks, never change)
- ME (narrator, teen 1.62 m): `W.me()` BLUE puffer jacket with a white zip line, RED beanie, brown hair, dark jeans, white sneakers.
- GRANDPA: `W.grandpa()` white beard, brown cardigan, green scarf.  MOM `W.mom()` green sweater, red hair.  DAD `W.dad()` red flannel, moustache.
- Townies `W.townie(i)` (scarves, beanies); background people `W.extras(specs, f0, f1)`.
- THE TOWN DOG: `W.dog('dog', 1.0)` tan, red harness + red collar, seatbelt `W.seatbelt(name, W.H['dog_belt'], anchor_empty)`.
- GIANT KID: `W.giant_kid()` green pyjamas, messy black hair (Roblox kid). GIANT DOG: dark grey-brown, NO harness.

## Continuity
Shots 1-4: calm town at dusk (1 = the yearly shake, ends calm). 5: kitchen breakfast -> the shake starts. 6: day two, globe tilts ~70 deg.
7: day three, globe upside down. 8: globe slammed upright again, the crack. 9-10: fog clears -> bedroom + giant face. 11: shatter.
12-15: on the giant carpet (night bedroom, room lighting), pieces of the town scattered, giant kid, giant dog.
Darker as it goes: 1-4 dusk, 5-8 darker + shaking, 9-15 night room. Emotion: calm narration, so faces carry it (shock, worried, open).
