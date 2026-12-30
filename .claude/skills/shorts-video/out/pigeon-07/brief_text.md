# Pigeon 07 "The Job": build brief (all agents)
Read first: `script.md`, `blender/shot01.py` (example = THE LOOK), `blender/world.py` (all: time helpers, hero7, kevin, kevindesk, worker, cubes, sitter, stander, stroll, floor, back, side), `blender/props7.py` (cast, lanyard, ties, mug, keys, cubicle, swivel, board, cooler, bossdesk, walls), docstrings of `../../pigeon2d/claybody.py` (person, pigeon) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. `../pigeon-06/blender/props6.py` (loaf, crumbs, glasses, desk) and `../pigeon-05/blender/props5.py` (hanky, tears, doorwall) are imported too. `../../PIGEON.md` = style + user rules. Never print clay.py, claybody.py or pigeon-04/blender/props.py whole. `blender/sheet.py` shows how each thing is placed.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam)`. `T0` = start of the shot in the VIDEO. The times in brackets in the picture column are VIDEO times: inside the shot = that minus T0. Beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- 9:16. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 45-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, weight shifts. The key action must be SEEN: not hidden behind a head, not tiny, not cut off.
- The office is BUSY in every wide picture: people behind, soft, each in another state, never in step, never a row staring the same way (except 02, 09, 14, 17, 18, where everybody does the same on purpose).
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5 to .56. He never understands and never jokes on purpose.
- HUMAN MOUTHS stay shut unless they speak: 04 HR man, 11 boss, 18 boss, 25 the two suits. There the human mouth gets `open=talk(T0 + t)['open']` on the quoted words and the hero's beak stays shut on them. 30 and 31: KEVIN's beak on the quoted words, hero's shut. 37: the new bird's beak on 'man', hero's shut.
- Hands touch what they hold; feet on the ground or on the seat; nobody inside a prop; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid. Nobody is hurt.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Floor, walls and window are 3D (`floor()` always, then `back(...)`, `side(...)`); the photo gives only light and ceiling, so never let the camera see the photo's floor or a gap between walls: check the edges. +y is ahead. Camera within about 1.5 m of the origin.
- No words, letters, signs, logos anywhere (badge, screens, boards, report, mug: pictures only).
- `st` mesh step: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- Moving feet: `stroll`, or `walk` with ph = distance / stride, so feet do not slide.
- A soft light rides with the camera (`fill=` of run: strength, side, up). White things burn out easily: lower it to about 1.6 if they do.
- Tears and water = a few loose drops with random size, speed and height, never an even string of beads.
- Nothing pokes through cloth or furniture; elbows round, no sharp cones. A person behind a desk: check that both hands lie ON it. Seeds must be whole numbers. Frames must not depend on the frame before (they render on nine machines).

## Continuity
- Hero: wet only in 01 and 02 (`wet`), lanyard (`hero7`) from 03 to the end, gold tie (`tie=1`) from 22 to the end. Spinning things swing his lanyard (`sw`).
- KEVIN (`kevin`, `kevindesk`: brown, gold chain, tiny RED tie, mug with a picture of himself) is hidden small in the back of 07, 09, 14, 18 and 33: he types, he sips; nobody notices, the hero NEVER looks at him. He must be findable: about a tenth of the picture high, not under the subtitles, not cut off. In no other shot before 27. 27 shows only feet, body, tie and shadow, never the face.
- Cast: `hr` green pullover, pink tie, all teeth. `boss` big woman, hot pink power suit, white glasses, gold earrings. `chart` yellow pullover, moustache (board dude). `bigman` huge red beard, light blue, red tie (cries in 15, carries his chair in 33). `water` orange bun, big gold earrings, teal. `suit1`, `suit2` dark suits (25). OFFICE = the crowd with bright ties. Dress them with `dress(who)` / `extra(F, who, o)` (stander, sitter, stroll do it).
- Walls: cream with a teal band, rainy windows with the dark city and yellow lights. The corner office (22 to 26, 28 to 32, 35, 36): windows behind and at one side, `bossdesk`, big red `swivel`. 27: `back('door')`.
- 35 to 37: NEW BIRD (`cast=NEW`, dark red, `wet` + `puddle`, no lanyard). He is not Kevin.
- 37 = picture of 01: `shot01.look_cam`, `shot01.room`, `shot01.bird`, `shot01.HERO`. LOOP: the last frame of 37 = `look_cam(0)`, `room(0)`, the new bird as `bird(0, 0)` at `shot01.HERO` yaw -84, puddle as at 0, nothing else in the picture. Kevin at his desk there is right.

## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-07/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props7.py, shot01.py, clay.py, claybody.py: report bugs.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. After that leave it alone unless the lead asks. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
