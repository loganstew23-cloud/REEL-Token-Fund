# CONTRACT — Taller Every Month, Part 2 (17 shots, 52.54 s, Roblox-style)

Folder `D = .claude/skills/shorts-video/out/taller-every-month-2/`, skill `S = .claude/skills/shorts-video/`.
Kits: `S/blender/blocky.py` (B) on `S/blender/toolkit.py` (T); Part 1's world `S/out/taller-every-month/blender/world.py` (W: suburb,
house, school, downtown, cast, props) and this video's `D/blender/world2.py` (W2: giant hero at any height, night, mountains + the
BREATHER, scientist, boy30, cat, van, helicopter, wheelbarrow + pancakes, tape measure, classroom, old photo, lean()).
`import world2 as W2; W = W2.W` gives both. Read BOTH docstrings first. Do NOT edit world.py / world2.py / blocky.py / toolkit.py.

## Look (same as Part 1, approved)
- Roblox block people, decal faces, sunny low-poly suburb, puffy clouds. Motion blur ON, DOF on close shots.
- Camera ALWAYS moving, eased; 16-35 mm, 50-85 mm only for close-ups. 9:16: subject in the middle 60% of the width. B.shake on impacts.
- The GIANT must always READ as giant: frame him with the house, trees, cars, people at his feet; low cameras looking up; haze on distance.
  Heights: 10 m (01), 12 m (02-09), 14 m (10-17). His face stays nonchalant ('chill'/'meh') in the day shots; at night he worries.
- Day 01-09: W.sky() (01 = early morning W.sky(elev=18, azim=-80)). Night 10-12, 14-17: W2.night() INSTEAD of W.sky, then W2.lamp_glow()
  after W.town. 13 = flashback, plain day W.sky() (the lead turns it sepia in post).
- No captions, no words. Writing allowed: numbers on the tape measure and the '7' on the helicopter.

## Format / timing
1080x1920, keys in 12 fps units (`T.anim_setup(FRAMES)`), rendered at 24 fps by the queue. FRAMES = round(len * 12).
Snappy acting: 4-8 key frames per action, 1-2 frames anticipation, small overshoot, hold. Chain 2-4 actions per shot.
`B.finish()` after all keys (helicopter: `W2.lin_after_finish('heli')` after B.finish), `B.shake` after. Land key visuals ON their words:
`D/words.json` = [{w, s, e}] in video seconds; key frame = round((word_s - cut_in) * 12) + 1.
Render cost: call `W2.lean()` right before rendering. A frame at `-- <f> 60 12` on a FREE core must be < ~90 s. Build only what the camera
sees (`W.town(downtown_on=False, school_on=False, x0=.., x1=..)`, `W2.mountains()` only when the north sky shows).

| shot | cut_in-cut_out | len | FRAMES | narration | quarter |
|---|---|---|---|---|---|
| 01 | 0.00-4.23 | 4.23 | 51 | The doctor was right. Now I grow a whole foot every single day. | q1 |
| 02 | 4.23-7.47 | 3.24 | 39 | By Friday, our house only came up to my belly button. | q1 |
| 03 | 7.47-10.10 | 2.63 | 32 | Mom makes my pancakes in a wheelbarrow now. | q1 |
| 04 | 10.10-14.02 | 3.92 | 47 | School still makes me show up. I just watch class through the window. | q1 |
| 05 | 14.02-16.97 | 2.95 | 35 | The kids who called me short? They call me sir now. | q2 |
| 06 | 16.97-20.60 | 3.63 | 44 | Then the old lady who used to pat my head asked me to get her cat down. | q2 |
| 07 | 20.60-23.17 | 2.57 | 31 | So I did. Then I patted her head. | q2 |
| 08 | 23.17-27.36 | 4.19 | 50 | Quick, guess how tall I am right now. Closest guess in the comments gets pinned. | q2 |
| 09 | 27.36-30.40 | 3.04 | 36 | The news sent a helicopter just to get my good side. | q3 |
| 10 | 30.40-33.68 | 3.28 | 39 | Then one night, a black van pulled up on our lawn. | q3 |
| 11 | 33.68-36.74 | 3.06 | 37 | A man in a lab coat got out and knocked on my shoe. | q3 |
| 12 | 36.74-40.56 | 3.82 | 46 | He said I'm not the first. It happened in this town once before. | q3 |
| 13 | 40.56-44.08 | 3.52 | 42 | Thirty years ago, a boy my age just kept growing. | q4 |
| 14 | 44.08-46.02 | 1.94 | 23 | I asked him where that boy is now. | q4 |
| 15 | 46.02-48.95 | 2.93 | 35 | He didn't answer. He just pointed at the mountains. | q4 |
| 16 | 48.95-50.76 | 1.81 | 22 | And one of them was breathing. | q4 |
| 17 | 50.76-52.54 | 1.78 | 21 | Follow for part three. | q4 |
