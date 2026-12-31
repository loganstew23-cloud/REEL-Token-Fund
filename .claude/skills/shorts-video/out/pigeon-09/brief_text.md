# Pigeon 09 "The Dating App": build brief (all agents)
Read first: `script.md`, `SHOTPLAN.md` (story facts), `blender/shot01.py` (example = THE LOOK), `blender/world.py` (all: time helpers, dinner, lady, guests, courier, kevin, denise, home, appland, hearts, stander, sitter), docstrings in `blender/props9.py` (hawk, bib, bowtie, helmet, duck, lettuce, orange, plank, icon, heart, cell, fone, dbag, moped, rtable, rchair, dish, knife, glass, rosevase, butter, menu, cloche, star9, gdoor, gutterwall, twignest, flatpic), docstrings of `../../pigeon2d/claybody.py` (person, pigeon, dog) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. Older props are imported too: `../pigeon-08/blender/props8.py` (suitcase, phone, puff, feather), `props7.py` (mug, wet, puddle, plant), `props6.py` (loaf, crumbs, glasses), `props5.py` (fork_, tears, bird_tears, steam, table). `../../PIGEON.md` = style + user rules. Never print clay.py, claybody.py or pigeon-04/blender/props.py whole. `blender/sheet.py` shows how things are placed.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam, place='resto'|'night'|'cloud')`. `T0` = start of the shot in the VIDEO. The times in brackets in the picture column are VIDEO times: inside the shot = that minus T0. Beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- THE USER ASKED FOR ONE THING ONLY: "Make sure the quality is good." Look at your stills at FULL size, hunt for faults like a stranger who wants to laugh at them, fix them all.
- 9:16. Big, clear, funny, loud. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 45-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, weight shifts. The key action must be SEEN: not hidden behind a head, not tiny, not cut off. Real weight: wind-up, hit, follow-through, settle.
- Crowds: each in another state, never in step, never a row staring the same way (but 37: there they do, on purpose).
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5. He never understands and never jokes on purpose.
- MOUTHS and beaks stay shut unless they speak: 04 and 48 Denise, 19 hawk, 40 waiter, 44 Kevin get `open=talk(T0 + t)['open']` on the quoted words; the hero's beak stays shut on them. Chewing guests may open theirs a little.
- Hands and wings touch what they hold; feet on the ground (or clearly in the air); nobody inside a prop; an arm never covers its owner's face. Nobody is hurt, no blood. Butter and plate jokes stay silly food jokes, nothing sexual.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Restaurant photo: ground only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m; +y is ahead; table top z .78 at y 2.15. `yaw=` of run turns the photo if you need another wall (look at it first, no writing in view). `home()`: camera at about z 3.0 so the wall fills the bottom. Cloud: `heaven(hole=(x, y, r))` in cm.
- No words, letters, numbers, logos anywhere. The fork-and-knife badge is the only sign.
- `st` mesh step: faces that fill the picture .035-.045 (pigeon, hawk) or .2 (human), normal .055 / .3, far .45 human.
- White things burn out easily: `fill=` of run (strength, side, up) is 1.0 in the restaurant and at night, 1.5 on the cloud; `expo=`, `strength=`, `sun=` can be passed to run. Candle light: warm and a little dark, but every face readable.
- `F.tube` closes its ends with a round cap that sticks out by half the radius: for flat things use `ends=False` + a flat blob, or `bx`. Two boxes must never share a face in the same plane (black flicker): leave .3 cm or let one end inside the other.
- `cast=` of put tints everything drawn in the same figure: draw things that must keep their colour as their own figure, or use `dye(F, i0, colour, i1)`.
- Tears, crumbs, sparks, steam, petals = loose, random size, speed, height, never an even string of beads. Nothing pokes through cloth or furniture. Seeds must be whole numbers. Frames must not depend on the frame before (they render on nine machines).

## Continuity
- Hero: plain in 03 to 14 (wet in 05), `bowtie` from 15 on, and in every restaurant shot. Buttered (shiny, `mat='wet'` glaze or yellow streaks) lightly in 28 to 31, clean again later. In 31 to 36 he is on or next to the plate with lettuce.
- Hawk: `lady()` in the restaurant (gown, pearls, hoops, rose); no bib in 24 to 29, bib from 30 on (`bib_=1`), knife and fork in 02, 31, 34, 49 (`fork=1`). 01 and 02 play after 49, so bib too.
- KEVIN: `kevin(F, 1)` = closed helmet (01, 21, 22, start of 41), bare head from 42 on with the helmet under his wing or on the bag. `courier()` = him on his bag far back at the door: allowed in the back of 24, 27, 38, 39.
- DENISE: `denise(F)`, home = `home()` in 03, 04, 48.
- Phones: `cell` (giant) in 09, 11, 13, 18; `fone` (to hold) in 06, 07, 17, 19, 20, 32, 40, 45, 47, 48, 49; both have the badge.
- Same night street in 05, 06, 07, 21, 22 (`place='night'`), same suitcase (`suitcase(F, M, col)` from props8, about .35 size).
- LOOP: the last frame of 49 = `shot01.look_cam(0)`, `office(0)`, `her(0)`, hero as `bird(0, 0)` with `bowtie` at `HERO` yaw -84, nothing else in the picture.

## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-09/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker, and ONE at 75 16 at full size before you call it done. Fix until you would post it. About 8 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props9.py, shot01.py, clay.py, claybody.py: report bugs.
- Keep a frame cheap: fewer than about 10 people with real heads in a picture, far ones st .5 and more.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. After that leave it alone unless the lead asks. For each shot save one joined jpg of 5 stills, 1500 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
