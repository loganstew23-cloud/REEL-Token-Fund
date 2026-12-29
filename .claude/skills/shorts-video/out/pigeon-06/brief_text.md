# Pigeon 06 "The Courtroom": build brief (all agents)
Read first: `script.md`, `blender/shot01.py` (example = THE LOOK), `blender/world.py` (all: time helpers, judge, court, jury, sitter, stander, stroll, sill_), `blender/props6.py` (cast, hammer, furniture, typing machine, big book, bread, robe), docstrings of `../../pigeon2d/claybody.py` (person, pigeon) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. `../pigeon-05/blender/props5.py` has more (hanky, tears, doorwall, vapour in kit_r2). `../../PIGEON.md` = style + user rules. Never print clay.py, claybody.py or pigeon-04/blender/props.py whole. `blender/sheet.py` shows how each thing is placed.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam, place='bench'|'jury'|'room'|'hall')`. `T0` = start of the shot in the video; beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- 9:16. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 45-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, sobbing, weight shifts.
- The courtroom is BUSY in every wide picture: people behind, soft, each in another state, never in step, never a row staring the same way (except 02, 14, 21, 23, where everybody turns at once on purpose).
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5 to .56. He never understands and never jokes on purpose.
- HUMAN MOUTHS stay shut unless they speak: 07 Orange, 15 bailiff, 17 18 20 Blue, 23 everybody gasps, 25 judge. There the human mouth gets `open=talk(T0 + t)['open']` on the quoted words and the hero's beak stays shut on them (he says 'he said' himself).
- Hands touch what they hold; feet on the ground; nobody inside a prop or through the bench; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid. Nobody is hurt.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Photo ground is only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m. +y is ahead. Where someone must sit, put a 3D `row()` pew or a `desk`. No words, letters, signs, logos, no flag, no seal; keep the white wall portrait out of the picture where you can.
- `st` mesh step: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- Moving feet: `stroll`, or `walk` with ph = distance / stride, so feet do not slide.
- A soft light rides with the camera (`fill=` of run: strength, side, up). White things burn out easily: lower it to about 1.6 if they do.


- Tears = a few loose drops with random size, speed and height (`shot36.py` of pigeon-05), never an even string of beads.
- Nothing pokes through cloth or furniture; elbows round, no sharp cones. A person behind a desk: check that both hands lie ON it.

## Continuity
- THE HERO IS THE BREAD THIEF. `crumbs(F, o['body'])` on his chest in every shot up to 24 (after that he is clean, 32 to 36 he wears `bird_robe`). `breadbag` stands beside him in 01 and 03 only.
- BENCH side = place 'bench': `court()` (bench, chair, witness stand at x 1.62, typist's desk at x -1.62), `judge(t, ...)` behind it, desk top z 1.58 m, hammer in his right hand (`shot01.ham`, `shot01.hands`), `block` on the desk. JURY = place 'jury', `jury(t, kw={i: ...})`, 0-5 front, 6-11 back. LAWYERS, TONY, public = place 'room' (windows; put `desk` + `row`). DOOR = place 'hall' with `doorwall(F, a)` yaw 90 at y 4 (30).
- Judge: white curls, gold glasses, black robe with lime lining, tired of everything. Blue = blue suit, yellow tie, ginger hair. Orange = orange suit, toupee (`toupee`; without it he is bald: `hat=False`-like own hat function that draws nothing). Bailiff = green shirt, star, moustache. Typist = pink bun, long nails (`nails`), gold earrings. Tony = huge baker, white hat + apron, sweet, crying until 29, happy in 30. Dress them with `dress(who)` / `extra(F, who, o)` (stander, sitter, stroll do it).
- From 31 the judge has no robe: person 'judge' with curls + glasses, vest and loud boxer shorts (r5 builds it in `kit_r5.py`). From 32 the hero is judge: `bird_robe`, hammer in his wing or beak, on the desk of the bench; Tony and the jury cheer for him.
- 35 and 36 = picture of 01: `shot01.look_cam`, `sill_`, `court(y=shot01.JY)`, `shot01.people`. Kevin (`chain=True, puff=1.12`, cast=KEVIN) stands exactly where the hero stood (`shot01.HERO`), his wife (cast (1.45, 1.4, 1.38), `bow`) where the bread bag was. Behind them the hero in the robe on the desk with the hammer. LOOP: the last frame of 36 = camera `look_cam(0)`, hammer UP as in `shot01.swing(0)`, people as `shot01.people(0)`; Kevin's body and head as the hero's at t = 0 of 01.



## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-06/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props6.py, shot01.py, clay.py, claybody.py: report bugs.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
