# Balanced Life vs One Track: THE HOUSE. Build brief (MOTIVATION #2 v2, stick2d 2D)

30 s vertical Short, **silent**. Split screen, and **each side is a whole house seen in cutaway** (dollhouse view):
4 rooms per house. Upstairs: BEDROOM (left) and OFFICE (right), joined by an interior door. Downstairs: KITCHEN (left,
with stairs) and LIVING ROOM (right, with the front door).

The user (2026-12-16): "show a house for both sides and the rooms inside, show the balanced person doing things all
around the house, where the guy on the right never leaves his room, with his family knocking on his door and getting no
response, and stuff like that". Earlier: "don't make it look stupid", "this one should be your best work yet".

- **LEFT house, BALANCED:** he moves through every room over the day. Doors open, every room lit warm, the family is together.
- **RIGHT house, ONE-TRACK:** he **never leaves the OFFICE** (door shut, only his cold screen light) until the very end. The rest of his house is dim and gets darker each beat (`Z.dim(beat)`). His family lives around him: they knock on his door, wait, and walk away.

## Tone and look (fixed)
- Serious, calm, believable acting: small honest gestures, held poses (0.4 s or more), no goofy hops or flailing. Light carries the feeling.
- Plain light stick figures with solid heads: no faces, no clothes. Dark grey world. Props only from `stick2d/motiv.py` and `stick2d/house.py`. **No words**; numbers only on the clock and chart.
- The camera is fixed: the whole house is always in view (`house.CAM`, set by `Z.house`). Don't move it.
- The top of the screen holds the life-meter HUD and, in beats 1-2, the message (both drawn by render.py). Leave it alone.

## How to build (read `example_scene.py` first, then `../../stick2d/house.py` and `sets.py`)
- `HL = Z.house(sc.L, 'L', sky=, sun=, moon=, hour=, light={room: 0..1}, cups=n)` furnishes the house the same way on both sides: bed, desk + chair + laptop, table + 2 chairs, couch. `HL.props['laptop']`, `HL.props['cups']`.
- Put people and props on a floor stage with `HL.up.add(fig)` or `HL.down.add(fig)`. **Stage-local coordinates:** floor y = `S.FLOOR` (1500), x 0..900 across the house, interior wall/door at x 450 (left room 0..450, right room 450..900). Everything is drawn at 0.6 scale.
- Furniture (local x): bed 55..375 (pillow on the left); office chair 585, desk 590..860, laptop 760 (screen faces left); kitchen table 250..440 with chairs at 270 and 425; stairs 28..175; couch 485..765 (seat top `HS.COUCH_TOP`); front door 765..895. Sitting: pose `'sit'`, `y = M.seat_y(fig)` for a chair, `M.seat_y(fig, M.BED_TOP)` for the bed edge, `M.seat_y(fig, HS.COUCH_TOP)` for the couch.
- Doors: `H.door` (upstairs interior, local x 450) has keys `open_` 0..1 and `knock` 0..1 (knock rings on the bedroom side). `H.front` has keys `open_` and `light`. LEFT doors start open, RIGHT starts shut.
- Lights: `H.light(room, t, v)` with room = 'bedroom' | 'office' | 'kitchen' | 'living' and v 0 (dark) .. 1. Key the value at t=0 too.
- Window sky and clock: `H.windows[room].key(t, sun=..)` and `H.clock.key(t, hour=..)`.
- Cast (`sets.py`): `Z.balanced`, `Z.grinder` (h 470), `Z.partner` (440), `Z.kid` (290), `Z.friend(x, h=430..460)`.
- People change floors **only on a cut** (a new beat, or a hard cut inside a beat by keying `alpha` 1 -> 0 on one stage and 0 -> 1 on the other at the same instant). They walk between the two rooms of a floor through the doorway (x 450).

## Engine notes
- **Key every animated property at t=0, and again right before it starts to move.** A Track eases from its first key, so an unkeyed start drifts.
- `dir` snaps (no squash on turns). `rot` = degrees about the feet (lying in bed: `rot=-90`, head to the left, plus `x`/`y`). Poses: see `POSES` in stick2d.py (`sit`, `type`, `phone`, `stretch`, `tall`, `hug`, `pat`, `handshake`, `bow`, `slump`, `sad`...). Pose tweaks: `('sit', dict(head=20))`. A thing held in a hand: an `S.Fn` that draws at `fig.hand(t,'b')`.
- Your extras go in `beats/kit_qN.py`. Don't edit `sets.py`, `render.py`, `house.py`, `motiv.py`, `stick2d.py` or other agents' beats.
- Check: `python3 render.py png N 0.3 1.0 1.8 2.6 3.5` plus in-between times. Look at every PNG at full size; small figures must still read. Fix overlaps, limbs through bodies or heads, feet floating or sinking, hips not on seats, anything crossing a wall it shouldn't, and unclear or silly acting. Re-check. Finish with `python3 render.py beat N`.

## Beats (3.75 s each; the meters move about 2.2 s into each beat, so time the key moment there)
| # | start | LEFT house (balanced, warm, all rooms lit) | RIGHT house (one-track never leaves the office) |
|---|---|---|---|
| 1 | 0.00 | 7:00, dawn sky, sun rising. Bedroom: he sits up on the bed edge, stands, a slow stretch, then walks through the open door into the office. Downstairs, partner and kid are in the kitchen. | 7:00. He is already at the office desk typing (the bed is untouched). Downstairs, partner and kid have breakfast in the dim kitchen. |
| 2 | 3.75 | 7:30, day. Living room: he does a calm dumbbell workout; the kid copies him from the couch. The partner is in the kitchen. | Office: typing, 2nd cup appears, he rubs his stiff neck, back to typing. Downstairs the kid sits alone on the couch. |
| 3 | 7.50 | 18:30, dusk. Kitchen: dinner, all three seated at the table; the kid leans on him; a small heart rises. | The partner stands at his office door (bedroom side) and knocks (`knock`). He doesn't turn. She waits, lowers her hand, head down, walks away. The kid sits alone at the kitchen table. |
| 4 | 11.25 | 20:00, night. The front door opens with warm light; 2 friends come into the living room; a warm handshake and half-hug; they sit on the couch together. | The friends are at his front door; the kid opens it. Upstairs the partner knocks again for him. Nothing. The friends turn and leave; the door shuts. |
| 5 | 15.00 | 10:00, day. Office: focused work; a green wall chart climbs steadily; he closes the laptop, stands and walks out through the open door. | Office: he works hard and fast; his chart climbs steeper and higher. For now he is winning. The house around him is empty and dark. |
| 6 | 18.75 | 23:00, moon. The whole house is asleep: he and the partner in bed, low warm light, `zzz`. | 3:00, moon. Only the office glows. The kid, in pyjama-dark, comes to his door with a drawing (`HS.kid_drawing`), knocks softly, waits, leaves the drawing at the door and walks away. He keeps typing; his head nods. |
| 7 | 22.50 | Years later. Living room full and warm: partner, kid and 2 friends with him, together; an arm around the partner, the kid at his side. | He stands up in the office, a hand to his chest, sways, steadies himself on the desk; a red chart crashes; the screen light dies. The rest of the house is dark and EMPTY. The drawing still lies outside his door. |
| 8 | 26.25 | Hold the warm family at the kitchen table (calm, small movements). At the end, both houses glow equally warm. | **He opens the door, for the first time.** He picks up the drawing and holds it. Light comes back room by room (office -> bedroom -> stairs -> kitchen, warm). Hard cut at ~2.0 s (on the down stage): he sits at the kitchen table with the partner and kid; the kid leans into him. The last 0.8 s holds still. |
