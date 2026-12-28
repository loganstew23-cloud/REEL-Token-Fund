# Pigeon 04 "The Statue": build brief (all agents)
Read first: `script.md`, `blender/shot01.py` (example = THE LOOK), `blender/world.py` (time helpers, birds, statue, folks), `blender/props.py` (hats, stone paint, splat, all props), docstrings of `../../pigeon2d/claybody.py` (person, pigeon, dogpose) and `human_head / pigeon_head` in `../../pigeon2d/clay.py`. `../../PIGEON.md` = style + user rules. Old helpers, import what you need: `p3_r3.path / fly`, `p3_r5.hen / birdwalk / glow / wpos`, `p3_r6.pwalk`, `p3_r1.ramp`.
A shot = `draw(t)` + `cam(t)`, plain functions of seconds inside the shot, then `if __name__ == '__main__': import world as W; W.run(NN, draw, cam, place='square'|'dusk'|'hall'|'jail')`. `T0` = start of the shot in the video; beak = `open=talk(T0 + t)['open']` whenever the narrator's face is in view. No keyframes.

## Rules for every shot
- 9:16. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 50-120). Another angle or size than the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on its word (times in the table). Nobody frozen: breathing, blinks, weight shifts (the painted statue may stand still, but his eyes live).
- Square, dusk and hall are BUSY: 2 to 5 people or birds behind, soft, each doing its own thing (`stroll`, `stander`, `birds`). Never a row, never all looking one way (only when the line says so), never behind the face or hands the shot is about.
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, s=.5. He never understands and never jokes on purpose.
- HUMAN MOUTHS stay shut unless they speak: 03 stone man says BRO, 09 auntie yells HE'S ALIVE, 21 crowd sings (mouths open and close softly, not in step). In 31 it is the hero's beak.
- Hands touch what they hold; feet on the ground; nobody inside a prop; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid. Nothing gross: splats are small, neat, white.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Photo ground is only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m. +y is ahead. No words, letters, signs, logos (small shop signs far right in the square: hide with a person or crop).
- `st` mesh step: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- Moving feet: `stroll`, or `walk` with ph = distance / stride, so feet do not slide.

## Continuity
- Stone man = `statue(F, t, wipe=[...])` at `*MAN` on `base(*MAN[:2], 0, MAN[3])`. Eyes SHUT (lid=1) in 01, they pop open in 02. The splat of 01 stays on his brow (same numbers) until he wipes it in 02; then a patch of his real brown skin shows for ever: `wipe=[((8, 0, 4.5), (5, 6, 3.6)), ((7, 4, -1.5), (3, 3, 2.6))]` (02 lets it grow in). Painted in every shot, eyes alive.
- Hero has no hat before 23. From "mayor" in 23 on: `mayor(F, ...)` = top hat + red sash. 28 to 33: `painted=1`, on the column: `monument()` + `put('hero', ..., *MAYOR_AT)`; in 27 he gets up there still in his real colours. 30: his wing wipes, blue shows: `wipe=[((.45, -.55, .2), (.62, .55, .55))]` (keep the same in 31-33). Splat on him from 29 until wiped in 30.
- Kevin = `kevin(F)` with `cast=KEVIN`: 01 on the lamp post; 32, 33 on the hero's hat at `*TOP_BIRD`, yaw -58. 33 uses `shot01.look_cam` + the crowd of `shot01.crowd` WITHOUT its Kevin (empty lamp; write your own copy) and ends on the camera and bird pose of shot 01 at t = 0, so the video loops. See `blender/sheet2.py`.
- Cop = `person(F, 'cop', hat=police_cap)` + a `star` on the chest; auntie = `hat=church_hat`; teen = `hat=beanie`; tank = `person(F, 'tank')` with k=.0125; sculptor, tourist, gran, and from part 3 poopman, lady, staff, jogger, oldman. Cat = `cat(F, dogpose('cat', ...))`. `blender/sheet.py` shows everybody.
- Jail: camera outside or inside, `bars` in front or behind, blank white wall at the back; hide the photo's junk at the left and right edge.

## Shots (words with their time inside the shot, spelled as heard)
| # | T0 | len | words | picture |
|---|---|---|---|---|
@@TABLE@@

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-04/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props.py, clay.py, claybody.py: report bugs.
- One commit per finished shot, only your own files, on your own branch, no push. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
