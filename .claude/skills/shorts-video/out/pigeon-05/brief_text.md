# Pigeon 05 "The Funeral": build brief (all agents)
Read first: `script.md`, `blender/shot01.py` (example = THE LOOK), `blender/world.py` (all: time helpers, box, unc, sitter, mourners), `blender/props5.py` (cast, ghost, blanket, pans, door wall), docstrings of `../../pigeon2d/claybody.py` (person, pigeon) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. `../../PIGEON.md` = style + user rules. Never print clay.py, claybody.py or pigeon-04/blender/props.py whole. `blender/sheet.py` shows how each thing is placed.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam, place='church'|'altar'|'food'|'church2'|'church3')`. `T0` = start of the shot in the video; beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- 9:16. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 45-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, sobbing, weight shifts.
- The church is BUSY until 22: mourners behind, soft, each in another state (`mourners`, `sitter`, `stander`), never in step. From 23 to 33 it is EMPTY (only hero, unc, robber in 25).
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5 to .56. He never understands and never jokes on purpose.
- HUMAN MOUTHS stay shut unless they speak: 09 sister, 17 robber, 20 everybody screams, 27 unc, 30 unc, 31 unc. There the human mouth gets `open=talk(T0 + t)['open']` and the hero's beak stays shut.
- Hands touch what they hold; feet on the ground; nobody inside a prop or through the coffin; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid. Nothing gross: 14 is a tiny white plop, seen small.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Photo ground is only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m. +y is ahead. Where someone must sit, put a 3D `row()` pew. No words, letters, signs, logos, no big cross filling the picture.
- `st` mesh step: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- Moving feet: `stroll`, or `walk` with ph = distance / stride, so feet do not slide.
- A soft light rides with the camera (`fill=` of run: strength, side, up). White things burn out easily: lower it to about 1.6 if they do.

## Continuity
- Box = `box(t)` at `BOX` = (0, 2.2): long side to the camera, unc's head at the right (+x), foot half shut with flowers. `bp(x, y, z)` = place on it; hero stands on the shut half at z 101.
- Unc = `unc(t, ...)`: mustard suit, pink tie, FORK in the breast pocket until he pulls it in 30 (`fork=0` + `fork_` in his hand from then on). Eyes SHUT (default) until 27; only ONE eye peeks in 02 (`peek=0..1` with lid 1, his left = camera side). `up=1` = sits straight. White `blanket` over him from 04 (05 pulled up) to 17; hero is the bump under it or stands on it as the plan says; from 18 hero wears it = `ghost(...)`, so unc has NO blanket from 18 on. It slides off hero in 26.
- People: sister (white hat, pink dress), mother (red hat with the pink fake bird), deacon (purple suit), cousin (dark suit, orange tie), niece (green), preacher (robe). `sitter` and `stander` dress them; with your own `person(F, who, **dress(who))` call `extra(F, who, o)` yourself.
- Robber = `robber(F, ...)` pink mask, black clothes, lime stripes, `sack` in the hand; drops sack and one shoe in 24; in 25 no sack and one foot in a sock.
- Church door = `doorwall(F, a)` yaw 90, about y = 4 (`sheet.py` picture 5), the same in 15, 16 and 23.
- FOOD ROOM = place 'food': `table` + `nine` at (0, 2.3, 0, 90). Full in 07, 08; empty in 33.
- 34 = 'church2', 35 and 36 = 'church3', coffin `wheels=1` there, new mourners. 37 = place 'church', picture of shot 01: `shot01.look_cam`, box, unc, hero at `shot01.HERO`; it ENDS on the camera and the poses of shot 01 at t = 0 (`shot01.bird(0, m)`, `shot01.crowd(0)` seats), so the video loops.

## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-05/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props5.py, clay.py, claybody.py: report bugs.
- One commit per finished shot, only your own files, on your own branch, no push. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
