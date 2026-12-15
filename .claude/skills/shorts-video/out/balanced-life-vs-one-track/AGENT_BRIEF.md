# Balanced Life vs One Track: build brief (MOTIVATION style #2, stick2d 2D)

30 s vertical Short, **silent: no music, no voice**. Split screen. LEFT = the BALANCED person, who makes time for health,
family, friends AND work. RIGHT = the ONE-TRACK person, who lives only for work, wins at work for a while, then falls
behind in everything else. 8 beats of 3.75 s (`Z.DUR`), with an internal rhythm of `Z.BEAT` = 0.625 s. Hard cut between beats.
The user: "this one should be your best work yet... we will grow to be the best motivation channel". And: **"don't make it look stupid"**.

## Tone: serious, grown-up, cinematic
- Calm, deliberate, believable acting. No goofy hops, no flailing, no cartoon bounces, no comedy. Small honest gestures read best: a head that drops, a slow turn, a hand that pauses, a long hold.
- Let poses breathe: hold key poses 0.4 s or more. Few moves per beat, each one clear at phone size with the sound off.
- Light carries the feeling. LEFT = warm (sun, lamp, warm floor light, grows over the video). RIGHT = cold blue screen light; the room gets dimmer each beat (`Z.ROOM` -> `Z.ROOM_DIM` -> `Z.ROOM_DARK`).

## The look (fixed)
- Super dark grey rooms, plain light stick figures with solid round heads: no faces, no clothes, no hair (`S.PLAIN`).
- Props come only from `stick2d/motiv.py` (window with sky/sun/moon, clock, lamp, floor_glow, glow, desk, laptop, chair, table, plate, bed, dumbbell, phone, cup, coffee_cups, zzz, sweat, heart, chart, door, box, gift, cal...). Set them up with `Z.home(P, 'L'|'R', sky=, sun=, moon=, hour=, light=, room=)` and `Z.workdesk(P, x, glow, cups)`.
- **Camera: always `Z.CAM`** (set by `Z.home`). The only allowed move is a slow push to `Z.CAM_PUSH` across a beat. No other zooms, so the size never jumps between beats. Visible world x is -30..570; keep every head, hand and prop inside 0..540.
- The **top of the screen is the HUD**: the life meters (drawn by render.py, don't draw them) and, in beats 1-2, the message. Keep world y < 230 empty except lamp cords.
- **No words anywhere.** Only the clock, the calendar and chart lines.
- Cast: `Z.balanced` / `Z.grinder` (h 560), `Z.partner` (515), `Z.kid` (330), `Z.friend(x, h=500..530)`. Who is who comes from the side of the screen, so keep each lead on its own side.

## Engine notes (read these, they cost time when missed)
- **Key every property you animate at t=0 (or right before it starts moving).** A Track holds its first value from -infinity and eases from there, so an x keyed only at 1.5 s drifts during 0-1.5 s.
- `dir` now snaps (no squash on turns). `rot` (degrees about the feet) exists for lying down: lying on a bed = `rot=-90` (head to the left) plus the right `y`/`x`.
- Sitting: pose `'sit'` (fixed: shins down), with `y = M.seat_y(fig)` for a chair (`M.SEAT_Y`) or `M.seat_y(fig, M.BED_TOP)` for a bed edge (clamp with `min(S.FLOOR, ...)`).
- New poses: `phone` (head down at a phone), `stretch`, `tall` (calm, chest up), `type` (hands on a keyboard). Others: see `POSES` in stick2d.py. Pose tweaks: `('sit', dict(head=20))`.
- Things held in a hand: an `S.Fn` that draws at `fig.hand(t, 'b')` (see the phone in beat 1).
- `beats/beat1.py` is the reference: copy its structure and its quality.

## Files and checks
- Each `beats/beatN.py` defines `build()` returning `S.Scene(Z.DUR)`. Don't edit `sets.py`, `render.py`, `stick2d.py`, `motiv.py` or other agents' beats. Put extras in `beats/kit_qN.py`.
- Preview: `python3 render.py png N 0.3 1.0 1.8 2.6 3.5` (includes the HUD), plus in-between times. Look at every PNG at full size. Fix overlaps, limbs through heads or bodies, floating or sinking feet, hips not on seats, anything outside the panel, and unclear or silly acting. Then re-check. Run `python3 render.py beat N` once at the end to be sure it renders.

## Beats (L = balanced, R = one-track). The meters change on their own about 2.2 s into each beat; time the key moment near there.
| # | start | LEFT (warm) | RIGHT (cold) |
|---|------|------|-------|
| 1 | 0.00 | DONE. 6:00 sunrise: sits up, stands, slow stretch, stands tall at the window. | DONE. Hunched over his lit phone, gets up still staring at it, shuffles off. |
| 2 | 3.75 | HEALTH, 7:00, day sky. A calm workout: slow dumbbell curls (dumbbell in hand), sets it down, a deep breath, standing tall. Warm light. | At the desk (`Z.workdesk`) since dawn, typing; a 2nd coffee cup appears; he stops, rubs his stiff neck, goes straight back to typing. A sweat drop. |
| 3 | 7.50 | FAMILY, 18:30, dusk sky (`M.SKY_DAWN`). Dinner at a table with partner and kid: he sets down the plates, sits with them; the kid leans into him; one small heart rises. | Still at the desk. His phone on the desk buzzes with a heart icon (family). He looks at it, turns it face down, keeps typing. |
| 4 | 11.25 | FRIENDS, 20:00, night sky. Two friends arrive at the door; warm greetings (handshake into a half-hug); they stand together, gently laughing (small `bob`). | A friend opens his door and beckons him. Without turning around, he raises one hand: not now. The friend lingers, then leaves; the door closes. |
| 5 | 15.00 | WORK, 10:00, day. Focused at the desk; a wall chart (green) climbs steadily; at the end he closes the laptop, satisfied, and stands. | WORK. He works hard and fast; his wall chart climbs steeper and higher than the left one. For now he is winning. He leans back, proud (`proud`). |
| 6 | 18.75 | NIGHT, 23:00, moon. Asleep in bed (lying, `rot`), slow breathing, `zzz`, soft warm night light. | 3:00, moon, `Z.ROOM_DIM`. Still at the desk, 5 cups; his head nods down, snaps up, keeps going. The laptop is the only light. |
| 7 | 22.50 | THE PAYOFF, later in life, warm and full (light 1.8): partner, kid and two friends around him, together; he puts an arm around the partner; the kid by his side; calm warmth. | THE COST, `Z.ROOM_DARK`. He stands up from the desk, a hand to his chest, sways and steadies himself on the desk. A red wall chart crashes. His lamp flickers and dies. Alone. (His meters crash here.) |
| 8 | 26.25 | ENDING, FULL WIDTH (panel `F`, 1080 wide, camera cx 540, same zoom as `Z.CAM`): `sc.split` 1 -> 0 over 0.3-1.1 s. Cold left side: the one-track person alone at his desk. Warm right side: the balanced person and his people. He slowly closes his laptop (the glow dies), stands and turns towards the warm side. The balanced person walks over and puts a hand on his shoulder. Together they turn and walk a few steps towards the warm light, and the warm light spreads over him. Hold calm for the last 0.8 s. | (same) |
