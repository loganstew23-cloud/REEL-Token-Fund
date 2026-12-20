# CONTRACT — The Giant's Hand (12 shots, 47.0 s, Roblox-style "BOAT" look)

Folder `D = .claude/skills/shorts-video/out/the-giants-hand/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B: block people, sky, clouds, mats) on `S/blender/toolkit.py` (T), this video's `D/blender/world.py`
(W: lava sea, giant, the hand + town, cast; it also exposes the boat short's builders as `W.BW`: house, bld_mat, roof_props, palm,
lounger, umbrella, drink, floatie, crowd, extras). Look tests (approved direction): `D/renders/look/wide.jpg`, `wrist.jpg`, `tip.jpg`,
built by `D/blender/looktests/look.py` (a working example of building + posing + cameras in hand space).

## Look
Same as the user's last video ("We Never Leave the Boat", `out/we-never-leave-the-boat/renders/look/*.jpg`): Roblox blocky people with
black decal faces, toy-plastic materials, no outlines; fast smooth drone camera, motion blur, DOF on close shots (B.cam(..., focus=, fstop=4..6)).
World: hazy orange dusk sky with soft smoke clouds (`W.lava_sky()` + `W.smoke_clouds()`), glowing faceted lava sea with dark crust
(`W.lava(1, FRAMES)`), `W.bubbles(...)`, `W.lava_splash(...)`. Shot 3 is NIGHT: `W.lava_night()` instead of `W.lava_sky()`.
The giant `W.giant()` (stone head with glowing eyes, behind the hand at y -760; `lids` = 2 pivots: rotation x +34 = drooping tired, -35 = open (fixed: earlier text had it reversed)).
The hand `H = W.hand(crowd_n=...)`: everything on it is parented to `H['root']` (pivot at the wrist top). Hand space: wrist y -60..0,
palm y 0..170 (z 0 = street level, feet at z 0.4), fingers to y ~330 (middle finger x 22 is the longest), Toby's shack `H['shack']`,
Mayor's balcony `H['balcony']` (he faces -Y, down the hand), gold `H['tower37']` (has '37' on its -Y face) on the middle fingertip.
Place cast in hand space: `c.root.parent = H['root']` then `c.at(f, (x, y, 0.4), rot_z, pose, expr)`. Cameras are world space:
use `H['root'].matrix_world @ Vector(...)` at the frame's hand pose, or build the camera after keying the hand and frame_set.
Cast (fixed looks): `W.toby()`, `W.mayor()`, `W.rich(i)` (0-5), `W.folk(i)` (poor wrist families, 0-5). rot_z 0 = facing -Y.

## Hand pose per shot (key `H['root']` location.z and rotation_euler.x; default x = 9 deg). Lava top = W.LAVA_Z (-26).
| shot | hand z | tilt x (deg) | note |
|---|---|---|---|
| 01-02 | 0 | 9 | held high: wrist 26 m above the lava, forearm rising out of the lava |
| 03 | -14 -> -17.5 (sinks during the shot) | 9 | NIGHT; ruler marks 1 2 3 on the wrist's -x side face meet the lava at '3' |
| 04-07 | -18 | 9 | |
| 08 | -18 -> -21 | 9 -> 13 | lava waves splash up onto the wrist top over the red line |
| 09 | -21 -> -30 | 13 -> 24 | tips hard; wrist dips into the lava; people/carts/floats slide toward the wrist |
| 10 | -30 | 24 | Toby on the middle fingertip shoves tower 37 off the end; it falls into the lava (big splash) |
| 11 | -30 -> -8 | 24 -> 9 | relief: the giant's lids lift, he exhales smoke; the arm straightens |
| 12 | -8 -> 0 (overshoot +2) | 9 | springs back up; tower 37 sinks/melts in the lava below the fingertip |
Red line (from shot 4 on): `T.box('RedLine', (120, 1.2, 0.12), (0, -52, 0.47), M('RedPaint', '#e0231c'))` parented to H['root'].
Tower 37 exists in shots 01-10 on the middle tip; from shot 10's fall on it is in the lava (shot 12: half-sunk, glowing, melting).

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Order: `s = B.reset(spp=spp, pct=pct)` -> `W.lava_sky()` (or `W.lava_night()`) BEFORE any material -> build -> `T.anim_setup(FRAMES)` -> keys
-> `B.finish()` -> optional `B.shake` -> render block (copy the block from the boat's shots: a|b|c|anim|<frame>, writes renders/tmp/shotNN).
Render budget: a frame at `-- <f> 60 12` with `taskset -c 0` under ~90 s. Use `crowd_n` 200-600, `NOCROWD=1` env for quick tests.

| shot | cut_in | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00 | 5.40 | 65 | In this world, the ground is always lava, so 9,000 of us live on a giant's hand. | q1 |
| 02 | 5.40 | 4.22 | 51 | The rich live up on his fingertips, and Toby's family lives down by the wrist. | q1 |
| 03 | 9.62 | 3.76 | 45 | Every night, the hand sinks 3 inches closer to the lava. | q1 |
| 04 | 13.38 | 3.53 | 42 | So Toby paints a red line on the wrist and counts the gold towers. | q2 |
| 05 | 16.91 | 4.22 | 51 | The mayor laughs from his balcony, "Relax, kid, giants don't get tired." | q2 |
| 06 | 21.13 | 1.37 | 16 | Toby keeps counting. | q2 |
| 07 | 22.50 | 5.26 | 63 | Then the rich build solid gold tower 37 and cheer, "Our gold weighs less than your worrying!" | q3 |
| 08 | 27.76 | 4.58 | 55 | Meanwhile, lava splashes over Toby's red line, and the hand starts to tilt. | q3 |
| 09 | 32.34 | 3.83 | 46 | Then the hand tips, and the whole city slides toward the boiling wrist. | q3 |
| 10 | 36.17 | 3.62 | 43 | Toby climbs the top finger and shoves tower 37 into the lava. | q4 |
| 11 | 39.79 | 2.96 | 36 | You see, even a giant can only hold up so much weight. | q4 |
| 12 | 42.75 | 4.27 | 51 | The hand springs back up, and the rich watch their gold party melt away. | q4 |
Numbers on props only: '9,000' (wrist gate sign, H['n9000']), ruler '1 2 3' (wrist side), '37' (tower 37). No other words anywhere.
