# CONTRACT — Geeked Mervin at the airport (SAME look: Mervin series low-poly)

Third Mervin video (look = SAME, see SKILL.md). Earlier ones: `out/mervin-the-yodeling-neighbor/`, `out/geeked-mervin-bouncing-house/`.
Look reference: `out/geeked-mervin-bouncing-house/renders/shot01-a.jpg`, `shot06-b.jpg`, `shot10-b.jpg` (approved) and this video's
`renders/test_*.jpg` (set tests). The user wants everything LOUD, OBNOXIOUS AND STUPID ON PURPOSE (tacky colours, oversized dumb
props, extra-dumb background gags), funnier and weirder than the last video. Mervin is GEEKED: red droopy eyes, slow, floaty, giggly.
Kit: `S/blender/lowpoly.py` (LP). World + cast: `blender/world.py` (W; it re-exports the earthquake video's cast via `cast.py`).
Templates: the earthquake video's `blender/shot01.py` ... `shot12.py` (same header/argv/FRAMES/KEYF/render block).
Kits from earlier videos are importable here: `prev_k1..4` (yodel video) and `gk1..gk4` (earthquake video, e.g. `gk3.fix_elephant`).

## Format
- Render 540x960, Cycles 16 spp. Keys in 12 fps units: FRAMES = round(len x 12) (table). `T.render_anim` stretches to 24 fps.
- Snappy timing: one action = 4-8 key frames, 1-2 frame anticipation, small overshoot, hold. Chain 2-4 actions per shot.
- Camera never parked (`LP.cam_key` drift/push/orbit). Frame for 9:16: subject in the middle 60% of the width.
- Faces: `c.expr(kind)` (neutral, smile, open, yell, sleep, wide, laugh); googly pupils `c.look_at(dx, dz)`; `c.key(f)`. `LP.finish()` last.
- No captions or words. Numbers only on props: suitcase stickers 1-10, departure board 17 + countdown 40 (`W.show_count`),
  sword tag 4, gate 17 (wall + sign), plane tail 17.
- Scene: `s = W.setup_inside(spp, pct)` (day, exposure -0.2) for every shot, inside or out.

## Known kit gotchas
- `LPChar.pose` signs are REVERSED: `lean>0` bends BACKWARD, `nod>0` tilts the head BACK.
- Mervin's nose is huge: a straight-on camera hides his mouth/eye; use three-quarter views from his left for face shots.
- Check placement in frame with `bpy_extras.object_utils.world_to_camera_view` before rendering.
- The lime/pink carpet is very loud: keep the camera above floor level and frame characters, not carpet.

## Sets (`blender/world.py`; each returns a dict of handles, see docstrings)
- `W.hall()` at HALL (0,0,0), camera looks +Y: sliding glass doors in the back wall y +12 (`doorL/doorR`, slide along X),
  check-in desks left (x -9.5), departure board hanging right at (5.5, 7, 4.6) showing 17 and a red countdown
  (`W.show_count(h['count'], f, value)`, values 40..30), pineapple posters, ceiling tubes (`W.flicker(tube, frames)`).
  `W.luggage_tower(name, loc, rot_z)`: trolley + tower of 10 suitcases (1 at the bottom, stickers 1-10; leopard, neon, duck-shaped,
  fish tail sticking out of #4); `W.tower_wobble(tw, f, amp, phase)` sways it. `W.suitcase(name, n, ...)` single case.
- `W.kitchen()` at MK (200,0,0): Mervin's purple kitchen + fridge-freezer at MK+(-2.4, 1.75) with duck magnets; freezer door
  pivot `door` (rotate Z +, opens to camera-left), `tray` (ice tray with a giant ice cube `cube` holding the passport `passport`).
- `W.security()` at SEC (100,0,0): metal-detector arch at SEC+(-2.5, 2) (walk through along X; `W.alarm_on(sec, f, on)`),
  X-ray tunnel at SEC+(2.6, 2.5), belt top z 0.85 from x SEC+0.15 to SEC+6.95 (things slide -X into the tunnel), rubber
  flaps `flaps` (pivots, swing them), monitor on a desk at SEC+(0.6, 0.4) with `screen` (empty at the screen centre, faces -Y),
  `W.xray_skeleton(screen)` = glowing green Mervin+goose skeleton with 7 duck skulls and 2 red eyes. Grey bins, red rope line.
  `W.guard(0)` tall thin guard, `W.guard(1)` short wide guard (orange vests). `W.sword(name, loc, parent, rot)` 4-foot sword
  (origin at the grip, blade +Z, tag 4). Travellers: `W.neighbour(i)` (they are in muted pyjamas: fine, it's dumb).
- `W.gate()` at GATE (300,0,0): window wall at y GATE+7 (mullions, no glass), pink chair rows left, big orange 17 on the left wall,
  sign 17 + jet-bridge door right, dented trash can `can` at GATE+(1.5, 3.5) (`W.trash_can` for more). Outside: tarmac, runway
  lines, the `Plane` (`g['plane']`: fuselage along X, nose +X, parked at GATE+(4, 24); near wing reaches towards the glass;
  `plane.bend(f, deg, side=None)` curves the wings (tip up +deg), `plane.root` moves it (take-off: roll +X then pitch up),
  `plane.windows` = near-side window objects).
- `W.passport(name, loc, parent, rot)`, `W.trash_can`, `W.poster`.

## Cast (fixed builders, never change their look)
- `W.mervin()` (geeked red droopy eyes built in, 7-duck hat `c.ducks`, `W.duck_wobble(c, f, amp, phase)`), `W.you()` (blue pyjamas,
  nightcap: you travel in your pyjamas; give yourself a dumb neck pillow if you like), `W.goose()` (Mervin's goose, green bow tie).

## Continuity
- Day all through. Shots 1-2 hall, 3 kitchen, 4-8 security, 9-10 gate (inside), 11 outside on the runway, 12 plane leaving.
- The 10-suitcase tower stays with Mervin in shots 1-2 (and can sit in the background at security). The sword appears in 4-5.
- The goose: with Mervin everywhere; rides the belt in his arms (7), on the X-ray (8), in the plane's window seat with tiny
  sunglasses and a flower lei (12). Mervin hugs the trash can in 10 and still in 12.

## Timings (12 fps keys)
| Shot | Time (s) | Frames | Narration |
|---|---|---|---|
| 1 | 0.06-4.48 | 56 | Your geeked neighbor Mervin shows up at the airport with 10 suitcases and no passport. |
| 2 | 4.84-9.32 | 58 | Your Hawaii flight leaves gate 17 in 40 minutes, but Mervin is too geeked to hurry. |
| 3 | 9.74-12.78 | 41 | So you race home, and his passport is frozen in the ice tray. |
| 4 | 13.16-17.30 | 54 | Then the metal detector screams, and guards pull a 4-foot sword from Mervin's pants. |
| 5 | 17.68-20.72 | 42 | "Sir, this is an airport, not a castle," a guard jokes. |
| 6 | 21.20-23.34 | 31 | Mervin giggles, too geeked to explain. |
| 7 | 23.80-27.10 | 44 | Then he rides the X-ray belt himself, hugging his goose like luggage. |
| 8 | 27.38-30.68 | 43 | "Even his skeleton is geeked," you laugh at the red-eyed X-ray. |
| 9 | 31.02-34.98 | 51 | But at gate 17, Mervin sees the wing bending in the wind and freezes. |
| 10 | 35.30-38.98 | 48 | He hugs a trash can, screaming the plane is broken, too geeked to board. |
| 11 | 39.38-43.30 | 52 | You see, airplane wings are built to bend, so they flex in wind instead of snapping. |
| 12 | 43.72-47.56 | 57 | So the plane leaves for Hawaii, carrying only Mervin's goose in your window seat. |
