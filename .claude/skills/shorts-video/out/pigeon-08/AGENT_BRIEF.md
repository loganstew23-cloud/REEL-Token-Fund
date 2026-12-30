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
|01|0.00|1.25|God(0.14) went(0.42) on(0.58) break(0.82)|DONE by the lead: `shot01.py`, THE LOOK.|
|02|1.25|1.58|and(0.07) left(0.21) me(0.51) in(0.73) charge.(0.89)|Hero's face close, eyes pop; God's halo drops on his head on 'charge' (2.14), far too big, spins, hangs crooked over one eye.|
|03|2.83|2.17|Motherfucker,(0.03) I(0.67) can't(0.77) even(0.95) use(1.17) a(1.35) door.(1.51)|Giant golden glass door on the cloud: he flies at it full speed, bonk flat against the glass on 'use' (4.0), slides down squeaking on 'door' (4.34); the door has a handle, he never sees it.|
|04|5.00|1.17|He(0.08) gave(0.22) me(0.38) the(0.48) keys,(0.62)|God's big hand holds out a ring with thirty golden keys, drops it on him on 'keys' (5.62): he is gone, only the feet stick out.|
|05|6.17|0.92|the(0.07) chair,(0.23) and(0.69)|Tiny hero on God's giant armchair, feet dangling, halo; on 'chair' (6.40) the foot rest shoots out and tips him back.|
|06|7.08|2.58|one(0.04) rule:(0.28) don't(1.00) sit(1.28) on(1.46) the(1.58) red(1.68) button.(1.96)|God's face huge and kind, one finger up, his MOUTH: "Don't sit on the red button" (8.08-9.04); the red button glows in front.|
|07|9.67|1.42|That(0.07) shit(0.23) was(0.45) warm.(0.71)|Hero sits on the red button like on an egg, fluffed up, eyes shut, bliss on 'warm' (10.38); red light all over him.|
|08|11.08|1.58|So(0.08) now(0.22) we(0.42) got(0.52) two(0.74) moons.(0.96)|Night hill: a fluffy dog howls at the moon; on 'two' (11.82) a second moon pops up beside it, bumps the first one; the dog looks from one to the other, then at us.|
|09|12.67|0.92|My(0.13) bad.(0.29)|Hero still on the button, deadpan to us, one slow blink on 'bad' (12.96); behind him two moons go by.|
|10|13.58|1.58|Then(0.06) the(0.22) phones(0.38) start(0.76) ringing.(1.04)|Forty old telephones in all colours on the desk jump and ring on 'ringing' (14.62), hero stands in the middle, feathers up, head snaps from one to the next.|
|11|15.17|1.17|That's(0.07) prayers.(0.35)|He lifts one receiver with his foot: two tiny folded hands come out of it and beg (15.52), he looks at them from 1 cm.|
|12|16.33|1.75|Everybody(0.03) wants(0.71) some(0.91) shit.(1.09)|Wall of TVs: a head in each, all beg and shout at once, one wants a pony, one kisses the glass, KEVIN with his mug, Gary frowns; hero small in front, looks at us on 'shit' (17.42).|
|13|18.08|2.25|Dude(0.04) said,(0.30) "Please,(0.72) I(1.32) wanna(1.40) fly."(1.66)|Dude in his underpants and a cape on his roof / bed, arms spread, his MOUTH: "Please, I wanna fly" (18.8-20.2), flaps.|
|14|20.33|1.42|I(0.11) said,(0.23) "Hell(0.47) yeah,(0.89)|Hero slams both feet on a big golden switch on 'hell' (20.80), sparks, eyes wild, wings out.|
|15|21.75|1.33|everybody(0.11) fly."(0.65)|Busy street: everybody pops little wings and shoots up into the air on 'fly' (22.40): granny with her bag, cop, jogger, a dog; they scream with joy. Gary small at the back stays down.|
|16|23.08|1.50|Everybody(0.10) but(0.58) Gary.(0.78)|Same street empty, Gary alone with his briefcase looks up on 'Gary' (23.86), flaps his arms once, nothing; feathers rain on him.|
|17|24.58|1.00|Fuck(0.06) Gary.(0.32)|Hero's face huge over the edge of the cloud, one evil eye, stares DOWN at us on 'fuck Gary' (24.64), halo tilts.|
|18|25.58|1.58|Little(0.08) girl(0.32) prayed(0.60) for(0.84) soup,(1.04)|Little girl kneels at her bed, spoon in the folded hands, empty bowl on her head, looks up with huge eyes on 'soup' (26.62).|
|19|27.17|2.00|so(0.05) I(0.19) made(0.31) the(0.49) whole(0.69) ocean(1.09) soup.(1.53)|Hero on the round Earth pours a huge pot over it: the blue sea turns orange, noodles and carrots splash on 'soup' (28.70).|
|20|29.17|1.67|The(0.11) sharks(0.33) was(0.73) pissed.(0.99)|Two sharks in the soup, up to the chest, noodles on their heads, arms... fins crossed, angry brows on 'pissed' (30.16); a pea the size of a ball bobs by.|
|21|30.83|1.50|Lady(0.09) asked(0.37) me(0.55) for(0.69) a(0.83) sign,(0.97)|Lady kneels in her living room, candle, curlers, looks up at the ceiling, hands folded, waits on 'sign' (31.80).|
|22|32.33|1.25|so(0.11) I(0.25) dropped(0.35) a(0.59) stop(0.75) sign(1.07)|Hero at the edge of the cloud drags a full size red stop sign (red eight-corner plate, NO letters), aims with one eye, lets go on 'stop sign' (33.08).|
|23|33.58|1.33|through(0.06) her(0.18) damn(0.36) roof.(0.70)|Same living room: the sign crashes through the ceiling and stands in the floor beside her on 'roof' (34.28), dust, sunbeam; she jumps, then is delighted, both thumbs up.|
|24|34.92|1.58|Dude(0.08) said,(0.36) "Life(0.58) too(0.88) heavy,"(1.10)|Dude climbs stairs / walks bent under a mountain: fridge, couch, washing, a cat on top, on 'heavy' (36.02) his knees shake.|
|25|36.50|1.42|so(0.10) I(0.22) cut(0.34) gravity(0.54) off.(1.00)|Hero hangs on a giant old light switch on the sky, all his weight, it clicks down on 'off' (37.50), he starts to float upside down.|
|26|37.92|1.67|Now(0.14) it's(0.36) cows(0.60) up(0.96) here.(1.12)|Cows drift past the desk on 'cows' (38.52), slowly turning, chewing, one eats the cloud; hero ducks, one looks at him.|
|27|39.58|2.08|Scientist(0.06) hollered,(0.50) "That's(0.84) impossible."(1.12)|Lab: scientist with wild white hair floats upside down among glasses, his MOUTH: "That's impossible" (40.42-41.3), drops his notes, they float.|
|28|41.67|1.67|Bitch,(0.11) you(0.35) talking(0.47) to(0.79) a(0.91) pigeon.(1.07)|Hero on the phone, receiver bigger than he is, deadpan to us on 'pigeon' (42.74), a cow glides by behind him.|
|29|43.33|1.83|Then(0.11) Gary(0.35) called.(0.73) He(1.21) said,(1.37)|One black phone alone rings in a beam of light, all others still; hero walks up slowly on 'Gary' (43.68), the TV behind shows Gary with a receiver.|
|30|45.17|1.83|"Why(0.07) everybody(0.27) fly(0.81) but(1.07) me?"(1.27)|Gary alone on the empty street with his phone, tiny shadow, all the others fly in circles above; his MOUTH: "Why everybody fly but me?" (45.24-46.7), looks up.|
|31|47.00|1.58|I(0.08) said,(0.22) "You(0.42) kicked(0.68) me,(0.96) Gary,(1.14)|Hero screams into the phone, all feathers up, twice as big, halo spins on 'kicked' (47.68).|
|32|48.58|1.92|at(0.12) the(0.26) bus(0.42) stop(0.66) in(1.16) March."(1.36)|Flashback, bus stop, grey March day, leaves: Gary runs for the bus, his shoe meets the hero on 'bus' (49.00), who flies off like a football in a high slow arc with the same dull face.|
|33|50.50|1.42|He(0.08) got(0.22) real(0.50) quiet.(0.80)|Gary's face close, very quiet, phone at his ear, looks down, takes his hat off on 'quiet' (51.30); one feather lands on his head.|
|34|51.92|2.42|He(0.10) said,(0.24) "Damn,(0.50) I'm(1.24) sorry,(1.42) little(1.68) man.(1.88)|Gary, one tear, his MOUTH: "Damn, I'm sorry, little man" (52.42-54.0).|
|35|54.33|1.83|Nobody(0.11) ever(0.53) said(0.81) that(1.05) to(1.23) me."(1.37)|Hero's face huge, beak shakes, eyes wet, halo straight for the first time on 'me' (55.70).|
|36|56.17|2.42|So(0.09) I(0.27) gave(0.39) Gary(0.65) the(0.95) big(1.23) ass(1.49) wings.(1.79)|Gary on the street: GIANT white wings, five times his size, burst out of his jacket on 'big ass' (57.4-57.96); he lifts off and laughs, briefcase falls.|
|37|58.58|1.75|Monday,(0.16) God(0.74) came(1.02) back.(1.28)|Doors of light open on the cloud on 'came back' (59.60): God in sunglasses, sunburnt, flower shirt, straw hat, coconut with a straw, suitcase.|
|38|60.33|1.08|He(0.09) looked(0.19) at(0.37) the(0.47) soup,(0.63)|God leans over the round Earth, finger in the orange sea, tastes it on 'soup' (60.96), brows up.|
|39|61.42|1.25|he(0.10) looked(0.20) at(0.38) the(0.46) cows.(0.60)|God nose to nose with a floating cow on 'cows' (62.02); the cow licks his sunglasses off.|
|40|62.67|1.75|I(0.13) said,(0.27) "Am(0.71) I(0.91) fired?"(1.07)|Hero tiny on the giant desk with a cardboard box with his things (bread, one key), looks up on 'fired' (63.74), gulps.|
|41|64.42|1.25|He(0.04) said,(0.20) "Hell(0.48) no.(0.90)|God's face huge, shakes his head, his MOUTH: "Hell no" (64.9-65.5), big warm grin.|
|42|65.67|1.67|They(0.05) ain't(0.21) never(0.43) been(0.69) this(0.87) happy."(1.05)|The whole crazy party on 'happy' (66.72): over the orange sea two moons, flying people, Gary carries the little girl on his giant wings, sharks eat soup with spoons, cows; all laugh.|
|43|67.33|2.58|Then(0.05) he(0.21) picked(0.33) his(0.53) bag(0.73) back(1.01) up(1.31) and...(1.67)|God puts his robe on, picks the suitcase up on 'bag' (68.06), pats the hero, turns to go: slides into the picture of 01.|

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-08/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props8.py, shot01.py, clay.py, claybody.py: report bugs.
- Keep a frame cheap: fewer than about 12 people with real heads in a picture, far ones st .5 and more.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. After that leave it alone unless the lead asks. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
