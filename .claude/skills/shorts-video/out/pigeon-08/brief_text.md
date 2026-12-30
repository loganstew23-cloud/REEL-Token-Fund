# Pigeon 08 "God Quit": build brief (all agents)
Read first: `script.md`, `SHOTPLAN.md` (story facts), `blender/shot01.py` (example = THE LOOK), `blender/world.py` (all: time helpers, heaven, desk_, chair_, tvs, world_, hero8, flyer_, stander, stroll, rooms), `blender/props8.py` (cast, halo, wings, cloud, red button, armchair, tv, phone, receiver, earth, moon, cow, stop sign, bus stop, suitcase), docstrings of `../../pigeon2d/claybody.py` (person, pigeon, dog) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. Older props are imported too: `../pigeon-07/blender/props7.py` (mug, winwall, wall, plant, carton), `../pigeon-06/blender/props6.py` (loaf, crumbs, glasses, desk), `../pigeon-05/blender/props5.py` (tears, bird_tears, doorwall, table). `../../PIGEON.md` = style + user rules. Never print clay.py, claybody.py or pigeon-04/blender/props.py whole. `blender/sheet.py` shows how each thing is placed.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam, place='cloud'|'street'|'room'|'night')`. `T0` = start of the shot in the VIDEO. The times in brackets in the picture column are VIDEO times: inside the shot = that minus T0. Beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- 9:16. This one is CRAZY: big, loud, surreal, every picture must make you stop. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 45-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, weight shifts. The key action must be SEEN: not hidden behind a head, not tiny, not cut off.
- Crowds: each in another state, never in step, never a row staring the same way.
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5 to .56. He never understands and never jokes on purpose.
- HUMAN MOUTHS stay shut unless they speak: 06 and 41 God, 13 dude, 27 scientist, 30 and 34 Gary. There the human mouth gets `open=talk(T0 + t)['open']` on the quoted words and the hero's beak stays shut on them. Screaming, laughing or begging crowds may open theirs (12, 15, 36, 42).
- Hands touch what they hold; feet on the ground (or clearly in the air); nobody inside a prop; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid, nobody hurt (the kick in 32 is a cartoon puff).
- God is a tired sweet grandpa on holiday. No crosses, no praying symbols, no real religion.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Cloud: `heaven()` covers the ground to the horizon; `hole=(x, y, r)` keeps the puffs away from a spot (cm). Street photo ground is only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m; the road runs along +y. In rooms the camera must not see the photo's floor or a gap between walls. +y is ahead.
- No words, letters, signs with text, logos anywhere. The stop sign is a red eight-corner plate without letters.
- `st` mesh step: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- White things burn out easily: `fill=` of run (strength, side, up) is 1.5 on the cloud; lower it if white has no shape left.
- `F.tube` closes its ends with a round cap that sticks out by half the radius: for flat things use `ends=False` + a flat blob, or `bx`.
- `cast=` of put tints everything drawn in the same figure: draw things that must keep their colour as their own figure.
- Tears, crumbs, sparks = loose, random size, speed, height, never an even string of beads. Nothing pokes through cloth or furniture; elbows round. Seeds must be whole numbers. Frames must not depend on the frame before (they render on nine machines).

## Continuity
- Hero: no halo in 01, from 02 on God's halo (`hero8`: far too big, crooked) in every shot; straight (`roll=0, pitch=0`) only in 35, and in 43 he gives it back: God has it (`godhalo`) at the end.
- God = `person(F, 'god', ...)` + `extra(F, 'god', o, 1)` (1 = white bathrobe) in 01, 04, 06; `k=.0115`. In 37 to 41 no robe: flower shirt (`extra(F, 'god', o)`), `hat=strawhat`, `sunglasses`, a red sunburnt nose; in 43 he pulls the robe on again (cut or half on at the start, fully on by 67.9).
- GARY: `dress('gary')` gives the brown hat, `extra` the suit, `briefcase`. Moustache, sad. He frowns in 01, 12, 16, 29, 30; stays on the ground until 36.
- `girl` is a child: put her with k=.0068. `flyer` = the dude in pink underpants (13), add `cape`. `hauler` 24, `brain` 27, `signlady` 21 and 23 (curlers), same living room in 21 and 23, same street in 15, 16, 30, 36.
- The world stays crazy: two moons (`moon`) in the sky from 08, flying people (`flyer_`) from 15, orange sea (`soup=1`) from 19, floating cows from 26. Show at least one of them small in the back of every cloud shot after that.
- 06, 07, 09: the same red button on the desk (`redbutton`, `on=1`), as in 01.
- 43 = picture of 01: `shot01.look_cam`, `office`, `god_`, `bird`, `HERO`. LOOP: the last frame of 43 = `look_cam(0)`, `office(0)`, `god_(0)`, hero as `bird(0, 0)` at `HERO` yaw -86 without the halo, nothing else in the picture.

## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-08/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props8.py, shot01.py, clay.py, claybody.py: report bugs.
- Keep a frame cheap: fewer than about 12 people with real heads in a picture, far ones st .5 and more.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. After that leave it alone unless the lead asks. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
