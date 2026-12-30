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
|01|0.00|2.08|I(0.12) flew(0.28) in(0.52) a(0.64) window(0.78) to(1.10) get(1.22) out(1.36) the(1.52) rain,(1.68)|DONE by the lead: `shot01.py`, THE LOOK. Wet hero on the sill of the open window, Kevin at his desk.|
|02|2.08|2.17|and(0.06) these(0.16) motherfuckers(0.38) gave(0.92) me(1.12) a(1.26) job.(1.42)|Whip round: five office people lean in with huge smiles, clap, one puts a party hat on him on 'job' (3.5).|
|03|4.25|2.00|They(0.09) put(0.23) a(0.39) string(0.55) around(0.85) my(1.07) neck(1.25) and(1.45) said,(1.61)|HR man's big hands lower a lanyard over the hero's head on 'neck' (5.5); it is far too big, badge hits his feet.|
|04|6.25|1.50|"Welcome(0.11) to(0.47) the(0.59) team."(0.73)|HR man's face huge, all teeth, his MOUTH: 'welcome to the team' (6.36-7.3).|
|05|7.75|1.67|I(0.11) ain't(0.17) on(0.31) no(0.43) fucking(0.69) team.(1.05)|Hero close, deadpan to us, badge on his head like a hat, slow blink on 'team' (8.8).|
|06|9.42|1.58|Everybody(0.10) sit(0.62) in(0.78) a(0.88) little(0.96) box(1.20) and(1.52)|From above: a grid of little cubicles, one person in each like battery hens, all heads bob; hero walks on top of the partitions on 'box' (10.62).|
|07|11.00|1.83|peck(0.10) at(0.28) a(0.42) light(0.52) all(0.78) damn(1.00) day.(1.30)|Side view of a worker nose to the screen, two fingers peck the keys, head nods in the beat; hero beside him copies with his beak.|
|08|12.83|2.33|I(0.15) checked,(0.31) ain't(0.93) no(1.07) seeds(1.29) in(1.55) that(1.65) bitch.(1.83)|Hero has his whole head inside a keyboard, keys fly out; comes up with a key on his beak, shakes his head on 'seeds' (14.12), spits it out on 'bitch' (14.66).|
|09|15.17|2.50|Then(0.11) they(0.27) had(0.41) a(0.57) meeting(0.67) about(1.35) the(1.57) next(1.69) meeting.(1.95)|Meeting table, eight people nod in time; on 'next' (16.86) the wall calendar behind has a circle inside a circle.|
|10|17.67|1.75|I(0.15) slept(0.29) through(0.51) the(0.65) whole(0.81) shit.(1.21)|Hero asleep on the table in a plate of cookies, snore bubble grows and shrinks, on 'shit' (18.88) it pops, he sleeps on.|
|11|19.42|2.17|Boss(0.14) said,(0.44) "See?(0.80) He(1.28) listens."(1.48)|Boss points at him with both hands, her MOUTH: 'See? He listens' (20.22-21.3), everybody writes it down.|
|12|21.58|2.00|So(0.08) they(0.20) gave(0.36) me(0.54) a(0.66) chair(0.78) that(1.00) spin.(1.30)|A swivel chair rolls in under a spotlight, he hops on, SPINS on 'spin' (22.88).|
|13|23.58|1.33|I(0.14) ain't(0.24) worked(0.38) since.(0.68)|Seen from the seat: hero still in front, the whole office a blur round him, feathers blown back, totally calm.|
|14|24.92|2.92|Dude(0.10) showed(0.34) us(0.56) a(0.68) line(0.78) going(1.04) up,(1.40) and(1.70) everybody(1.86) clapped.(2.34)|Dude at a white board draws a fat green line up (26.32); on 'clapped' (27.26) everyone jumps up and cheers, confetti.|
|15|27.83|2.83|Line(0.13) went(0.37) down,(0.59) and(1.13) a(1.27) grown-ass(1.39) man(1.95) cried.(2.25)|Line drops in red (28.42) off the board and down the wall; a huge bearded man sobs into the hero's wing on 'cried' (30.08).|
|16|30.67|1.50|It's(0.15) a(0.33) line,(0.49) bitch.(0.99)|Hero hops to the board, looks at the line from 1 cm, pecks it, looks at us on 'bitch' (31.66).|
|17|32.17|1.83|So(0.09) I(0.21) took(0.31) a(0.47) shit(0.61) on(0.81) the(0.91) big(1.01) report.(1.19)|Big golden report on a velvet cushion on the table; hero on top squats, tiny plop on 'shit' (32.78), seen small; faces round the table freeze.|
|18|34.00|1.67|Boss(0.10) hollered,(0.38) "Bold!"(0.90)|Boss leans in, looks at the plop, takes off her glasses, MOUTH: 'BOLD' (34.90), everyone claps.|
|19|35.67|1.42|And(0.07) doubled(0.31) my(0.59) bread.(0.77)|Two loaves land in front of him, then two more on 'doubled' (35.98); he disappears behind bread.|
|20|37.08|2.58|Lady(0.12) by(0.40) the(0.54) water(0.68) told(1.00) me(1.20) everybody's(1.48) business.(2.08)|Water cooler: lady with big earrings whispers behind her hand to the hero on top of the cooler, he leans in more and more, eyes wide on 'business' (39.16); the cooler bubbles.|
|21|39.67|1.42|That's(0.07) my(0.29) best(0.45) friend(0.69) now.(0.95)|Both side by side drinking from paper cones, same sip on 'best' (40.12), same side eye.|
|22|41.08|2.33|Two(0.12) weeks(0.30) later,(0.56) I'm(1.02) the(1.16) damn(1.32) boss.(1.66)|Elevator-like rise: hero comes up behind a giant desk on the big chair, gold tie, boss hands him her glasses on 'boss' (42.74).|
|23|43.42|1.67|Big(0.10) desk,(0.36) corner(0.84) window,(1.18)|Wide: huge corner office, windows on two sides, tiny hero on a giant desk, one pencil.|
|24|45.08|1.08|don't(0.08) do(0.34) shit.(0.62)|He stamps nothing, pushes the pencil off the desk with his foot on 'shit' (45.7), watches it fall.|
|25|46.17|3.00|Then(0.11) they(0.27) said,(0.47) "Boss,(1.03) you(1.69) gotta(1.79) fire(2.05) somebody."(2.37)|Two people in dark suits lean over the desk, their MOUTH: 'Boss, you gotta fire somebody' (47.2-49.0); hero looks from one to the other.|
|26|49.17|1.92|I(0.13) said,(0.29) "Bitch,(0.67) with(1.05) what?"(1.35)|Hero jumps up on the desk, wings out, looks round for a flamethrower: holds up a match box, a candle, on 'what' (50.52) an empty lighter.|
|27|51.08|3.25|So(0.10) the(0.24) door(0.40) opened,(0.70) and(1.16) in(1.34) walked(1.50) this(1.72) dude(1.94) in(2.18) a(2.28) little(2.38) tie.(2.64)|Door opens slowly (51.78), long shadow with a bird's shape on the carpet, little feet, up to a tiny red tie on 'tie' (53.72); face stays hidden.|
|28|54.33|1.25|It(0.09) was(0.25) Kevin.(0.51)|KEVIN (54.84): crash zoom on his face, gold chain, tie, mug.|
|29|55.58|1.67|"Kevin,(0.08) you(0.60) work(0.86) here?"(1.14)|Hero's face huge, eyes wide, tie flips up on 'work' (56.44).|
|30|57.25|1.58|He(0.09) said,(0.27) "Six(0.77) years.(1.09)|Kevin, dead tired, MOUTH (beak): 'Six years' (58.0); a cake with six candles in his other wing, nobody came.|
|31|58.83|1.58|Got(0.11) a(0.29) mug(0.43) and(0.67) everything."(0.79)|Kevin lifts his mug, there is a drawing of himself on it, sips on 'everything' (59.62), looks at us.|
|32|60.42|2.08|Damn,(0.08) I(0.78) couldn't(0.88) do(1.12) that(1.24) to(1.38) Kevin.(1.52)|Hero and Kevin, long look; hero's lip shakes, he puts his wing round him on 'Kevin' (61.94).|
|33|62.50|1.92|So(0.12) I(0.28) fired(0.42) everybody(0.82) else.(1.32)|The whole office marches out with boxes and plants on 'everybody' (63.32), boss in front with a cactus, the bearded man carries his chair; hero waves.|
|34|64.42|2.83|Now(0.08) it's(0.26) just(0.44) us(0.74) and(1.08) 900(1.30) chairs(1.84) that(2.14) spin.(2.36)|Empty office, hundreds of empty swivel chairs; hero and Kevin spin past each other in opposite directions on 'spin' (66.78), wee.|
|35|67.25|2.42|Then(0.15) this(0.29) new(0.51) bird(0.71) showed(0.99) up(1.31) soaking(1.61) wet.(2.01)|Window bangs open, a dark red pigeon falls in, soaked, slides over the desk on 'soaking' (68.86).|
|36|69.67|2.00|I(0.17) said,(0.29) "How(0.67) the(0.81) fuck(0.97) you(1.17) get(1.29) in(1.45) here?"(1.61)|Hero leans over the desk like a boss, both wings on the table, 'fuck' (70.64); Kevin behind him with the mug, same look.|
|37|71.67|2.00|He(0.13) said,(0.31) "Man."(0.83)|New bird on the sill gets up, clears his throat, beak opens on 'man' (72.5), camera slides into the picture of 01.|

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-07/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props7.py, shot01.py, clay.py, claybody.py: report bugs.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. After that leave it alone unless the lead asks. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
