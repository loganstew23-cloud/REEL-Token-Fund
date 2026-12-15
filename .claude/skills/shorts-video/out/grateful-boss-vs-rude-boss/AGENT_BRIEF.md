# Grateful Boss vs Rude Boss: build brief (stick2d, 2D)

30 s vertical Short, music only (no voice), split screen. LEFT = a grateful owner who respects his staff and customers.
RIGHT = a rude rich owner who disrespects them because he thinks his money will never run out. 8 beats of 3.765 s
(6 music beats each, `Z.BEAT` = 0.6275 s). Hard cut between beats, on the music beat. Each beat is its own small scene.

## The look (user's words: "simplicity is the goal here, giving off a certain feeling to the audience")
- Super dark grey rooms, plain LIGHT stick figures with solid round heads. **No faces, no clothes, no hats, no hair** (`S.PLAIN = True`, set in sets.py).
- Feeling comes from **body language** (lean, head down, arms, speed) and **light**: the left lamp is warm amber and gets warmer and wider over the beats; the right lamp is cold blue, then dims and finally goes out.
- Few props, all from `sets.py`: counter, register, coins (gold), coin, heart (red), anger, cup, box, gift, cal (calendar number), stars, chart, door, lamp, floor_glow. Colour accents only: warm light, red hearts, gold coins, green/red chart line.
- **No words anywhere.** Only numbers on props (calendar 1, 30, 365) and symbols (heart, anger mark, stars). The one text in the video is the opening message drawn by `render.py` (0.5-6 s, top centre): keep screen y < 420 free of anything important in beats 1-2 (world y < ~470 at the default camera).
- Owners are the tallest figure (h 560), staff 480, customers 450. Owners stand left of the counter.
- Acting must be clear in one glance at phone size: big poses, hold each key pose for 0.3 s or more, every action reads with the sound off. Time the main hits to the music beats (`k * Z.BEAT`).

## Files
- `beats/beat1.py` is the reference: copy its structure. Each `beats/beatN.py` defines `build()` returning `S.Scene(Z.DUR)`.
- Use `sets.py` (`Z.good_shop(L, day=, warmth=)`, `Z.rude_shop(R, day=, chill=, coins_n=)`, cast `Z.good_owner/rude_owner/staff/customer`, `Z.find(P, Z.lamp)` to key a lamp) and `../../stick2d/stick2d.py` (`S.Fig` poses: see `POSES`; `.walk()`, `.bob()`, `.key(t, pose=, x=, dir=, lift=, alpha=)`, `S.Prop(fn, **kw).key(t, ...)`, `S.Fn(lambda c, t: ...)`, `Panel.camera(t, zoom=, cx=, cy=, shake=)`).
- **Do not edit** `sets.py`, `stick2d.py`, `render.py` or another agent's beats. Anything extra (a new pose or prop) goes in your own `beats/kit_qN.py`.
- Check: `python3 render.py png N 0.3 1.0 1.8 2.6 3.5` then look at every PNG at full size (Read tool). Fix overlap, figures walking through the counter, arms through heads, props floating, anything cut off by the panel edge (visible x 45..495 at the default camera) or unclear acting. `python3 render.py beat N` makes an mp4 of the beat.

## Beats (L = grateful, R = rude rich)
| # | time | LEFT | RIGHT |
|---|------|------|-------|
| 1 | 0.00 | DONE (reference). Day 1: owner waves, shakes the new worker's hand, heart. | Day 1: owner counts coins, worker offers a hand, owner turns away, worker's head drops. |
| 2 | 3.77 | Worker drops a cup (it falls, tips over). Owner walks over calmly, pats his shoulder, worker straightens, heart. | Worker drops a cup. Owner storms over, yell pose, anger mark pops, camera shake, points to the door; worker curls into cry pose. |
| 3 | 7.53 | A customer walks in. Owner hands over a steaming cup with both hands (give); customer does a happy little hop, heart. | A customer walks in and waits. Owner keeps stacking coins, ignores, then shoos him (point_out); customer walks out, head down. |
| 4 | 11.30 | Owner gives the worker a gift; worker cheers (hop with lift), two hearts. | Owner's coin stack grows; he flicks ONE coin onto the floor at the worker's feet; worker looks down at it, slump. |
| 5 | 15.06 | Day 30 (cal 30), warmth 1.4. 5 gold stars fill in one by one above; 3 customers queue, owner serves. | Day 30, chill 0.7. 1 star of 5; empty shop; owner alone on a stool-less sit_lazy pose, bored. |
| 6 | 18.83 | A new worker arrives; the team of three claps together (bob clap_a/clap_b). warmth 1.7. | The worker carries a box out of the door (door at the left, opens); owner shrugs; coin stack shrinks 8 -> 3. chill 0.5. |
| 7 | 22.59 | Day 365 (cal 365), warmth 2. Green chart line climbs; owner bows to his team and customers, who clap. | Day 365. Red chart line falls; coins gone; lamp flickers then goes out (chill 1 -> 0, ROOM_DARK); owner slumps, sits on the floor. |
| 8 | 26.36 | Ending, FULL WIDTH: `sc.split` 1 -> 0 over 0.3-1.1 s (divider slides away), then panel `F` (1080 wide, camera cx 540) is the warm shop at warmth 2 with the owner and team. The rude owner walks in slowly from the right, head down, stops and holds a beg pose (asking for a job). The grateful owner walks to him, pauses, then offers a handshake; he takes it; a heart rises. Slow push-in. Music fades out over the last 1.7 s: hold the final pose calmly. | (same) |

Build the panel `F` in beat 8 yourself (warm lamps, counter, team), matching the left shop's look. The split track: `sc.split.set(t, v, e)`.
