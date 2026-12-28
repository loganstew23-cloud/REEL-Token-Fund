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
|01|0.00|2.58|Six(0.18) years(0.66) I've(1.04) been(1.14) shitting(1.34) on(1.62) this(1.74) statue,(1.90)|DONE by the lead: `shot01.py`, THE LOOK. Hero on the stone man, splat, Kevin on the lamp post behind.|
|02|2.58|2.25|and(0.08) today(0.22) this(0.66) motherfucker(0.84) wiped(1.40) his(1.68) face,(1.88)|Close on the stone face: eyes pop open, on "wiped" (3.98) the stone hand wipes, brown skin shows.|
|03|4.83|2.08|looked(0.07) at(0.29) me,(0.45) and(0.61) said,(0.79) "Bro,(1.33)|He tilts his head up at the bird; the man's mouth says BRO (6.16-6.7).|
|04|6.92|2.58|bro,(0.06) you(0.88) been(1.00) in(1.14) there(1.26) the(1.38) whole(1.50) time?"(1.80)|Hero's face, huge, eye wide, looks down between his own feet.|
|05|9.50|1.50|Then(0.08) he(0.22) pulled(0.34) out(0.56) a(0.72) notebook.(0.84)|Man pulls a fat notebook out of his stone jacket.|
|06|11.00|3.33|He(0.10) been(0.22) counting,(0.50) 2,104.(1.36)|COUNTING: pages of tallies flip by, he licks a pencil, points at the last page on "2,104" (12.36-14).|
|07|14.33|1.33|I(0.13) thought(0.23) it(0.43) was(0.53) more.(0.71)|Hero, a bit hurt, small shrug: "I thought it was more".|
|08|15.67|2.42|Now,(0.07) everybody's(0.35) seen(0.87) a(1.03) rock(1.15) get(1.37) up(1.53) and(1.65) walk.(1.83)|Man steps off the plinth and walks (17.0-17.7), extras freeze, an ice cream drops.|
|09|18.08|2.00|Lady(0.08) hollered,(0.34) "He's(0.90) alive!"(1.16)|Auntie, arms up, her mouth yells HE'S ALIVE (18.98-19.8).|
|10|20.08|1.50|And(0.08) they(0.18) all(0.38) looked(0.58) at(0.78) me(1.06)|Whole crowd snaps its heads to the camera on "me" (21.14).|
|11|21.58|1.42|like(0.10) I(0.34) did(0.48) that(0.64) shit.(0.88)|Hero looks behind himself, then back at us.|
|12|23.00|2.08|Then(0.08) a(0.22) cop(0.36) handed(0.62) me(0.88) a(1.00) piece(1.08) of(1.28) paper,(1.42)|Cop bends down, holds out the ticket.|
|13|25.08|1.00|so(0.06) I(0.24) ate(0.40) it.(0.58)|Hero swallows it in two gulps, cop stares.|
|14|26.08|1.83|Turns(0.06) out(0.42) that's(0.84) a(1.06) crime.(1.18)|Mugshot against a lined wall: front, then a snap to profile on "crime" (27.26).|
|15|27.92|1.58|They(0.08) gave(0.24) me(0.40) my(0.54) own(0.76) room,(1.04)|JAIL: barred door slides shut in front of him, he nods like a hotel guest.|
|16|29.50|1.50|free(0.06) bed,(0.32) three(0.76) meals,(1.08)|Bunk, then tray with three meals; camera slides.|
|17|31.00|2.08|and(0.02) bars(0.22) so(0.64) can't(0.78) no(1.04) cat(1.24) get(1.48) in.(1.66)|Cat outside the bars, arm through, cannot reach; hero one step too far away.|
|18|33.08|2.67|That(0.10) ain't(0.24) jail,(0.52) that's(1.06) a(1.26) nest(1.40) with(1.62) security.(1.76)|Hero settled on the pillow like a hen, guard walks past behind.|
|19|35.75|1.83|Biggest(0.03) dude(0.37) in(0.59) there(0.73) took(0.95) one(1.23) look(1.41) at(1.59) me(1.75)|Low camera: the tank fills the picture, looks down.|
|20|37.58|1.83|and(0.08) climbed(0.26) his(0.56) ass(0.74) up(0.96) the(1.08) wall.(1.24)|Tank clings to the top of the bars, hero strolls below.|
|21|39.42|3.50|Meanwhile,(0.08) the(0.68) whole(0.88) block(1.16) outside(1.44) with(1.84) candles(2.02) singing(2.48) my(2.74) name.(2.92)|DUSK: crowd with candles sways and sings, framed picture of him.|
|22|42.92|2.08|I(0.04) said,(0.14) "Keep(0.36) it(0.58) down,(0.74) lunch(1.18) at(1.38) noon."(1.56)|Hero at the bars, annoyed, "lunch at noon".|
|23|45.00|2.75|They(0.10) carried(0.30) me(0.58) out(0.72) anyway(0.94) and(1.30) made(1.42) me(1.60) the(1.72) damn(1.90) mayor.(2.24)|HALL: crowd carries him on a cushion over their heads; top hat drops on him on "mayor" (47.24).|
|24|47.75|1.58|First(0.21) law,(0.49) bread.(1.01)|Podium: slaps the desk with a wing; bread starts to rain on "bread" (48.76).|
|25|49.33|1.92|Second(0.13) law,(0.43) see(0.93) first(1.15) law.(1.43)|Bread buries him up to the neck.|
|26|51.25|1.67|Then(0.09) they(0.23) wanted(0.39) a(0.63) statue(0.77) of(1.15) me.(1.29)|Sculptor shows a proud, terrible little stone pigeon.|
|27|52.92|3.08|I(0.06) said,(0.20) "Save(0.50) your(0.78) money,(0.96) I'll(1.40) stand(1.58) there(1.84) my(1.98) damn(2.16) self."(2.48)|SQUARE: hero walks up the empty plinth, waves it off, turns to us.|
|28|56.00|3.50|So(0.06) I(0.22) stood(0.36) there,(0.62) real(1.30) still,(1.64) for(2.36) six(2.60) years.(2.90)|He stands, stone painted; time lapse: people race by, leaves, snow, a cobweb. Only the eye moves.|
|29|59.50|2.08|Then(0.08) something(0.32) warm(0.70) hit(1.00) me(1.14) on(1.28) the(1.40) head.(1.52)|Close, still; on "hit" (60.5) a splat lands on his hat / head. Eye slides up.|
|30|61.58|2.17|I(0.12) wiped(0.24) my(0.46) face.(0.66) I(1.32) looked(1.42) up.(1.74)|Wing wipes his face (61.8), blue feathers show; looks up (63.0-63.6).|
|31|63.75|1.58|I(0.09) said,(0.23) "Bro."(0.87)|Same framing as shot 03 but with him: beak says BRO (64.62).|
|32|65.33|1.17|It(0.05) was(0.17) Kevin.(0.43)|Low angle: KEVIN on top of him.|
|33|66.50|1.92|And(0.10) you(0.22) know(0.30) what(0.44) Kevin(0.58) told(0.86) me?(1.12)|Framing of shot 01, Kevin now where hero was, beak opens on the last word -> loops.|

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-04/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props.py, clay.py, claybody.py: report bugs.
- One commit per finished shot, only your own files, on your own branch, no push. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
