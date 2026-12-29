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
|01|0.00|3.00|This(0.08) motherfucker(0.34) in(0.90) a(1.00) black(1.18) dress(1.50) hit(1.82) the(2.00) table(2.12) with(2.40) a(2.54) hammer,(2.62)|DONE by the lead: `shot01.py`, THE LOOK. Hero on the window sill, judge behind.|
|02|3.00|2.00|and(0.04) everybody(0.26) shut(0.78) the(1.02) fuck(1.30) up.(1.62)|The whole room freezes in the middle of its nonsense on 'shut' (3.78): lawyer with a fist in the other's tie, juror with a sandwich in his mouth.|
|03|5.00|1.50|I(0.10) want(0.38) that(0.66) hammer.(0.84)|Hero huge, pupils shaped by want, the small gold-ringed hammer mirrored in his eye; pushes his face at us on 'want' (5.38).|
|04|6.50|1.17|So(0.10) this(0.30) is(0.48) court.(0.66)|Low wide picture of the room, hero lands on the rail in front.|
|05|7.67|2.17|Whoever(0.13) sit(0.47) the(0.65) highest(0.77) run(1.21) this(1.41) bitch.(1.65)|Tilt up the bench, higher and higher, judge on top on 'highest' (8.44); hero looks up, stretches his neck to be taller.|
|06|9.83|2.92|Two(0.07) dudes(0.35) in(0.63) suits(0.81) been(1.09) fighting(1.29) all(1.73) damn(2.03) morning.(2.35)|Two lawyers chest to chest, slap each other with papers like two cocks.|
|07|12.75|2.42|One(0.13) of(0.25) them(0.33) lose,(0.51) he(0.91) holler,(1.03) "Objection."(1.49)|Orange loses his wig / toupee, jumps on the table: his MOUTH yells OBJECTION (14.24).|
|08|15.17|2.42|That(0.15) don't(0.29) mean(0.43) shit.(0.77) That's(1.29) just(1.49) his(1.65) call.(1.83)|Hero on the table next to him, deadpan to us; behind him the lawyer puffs his chest and struts, 'call' (17.0).|
|09|17.58|2.75|12(0.14) people(0.60) stuck(0.98) in(1.20) a(1.30) box(1.44) since(1.76) breakfast.(2.04)|Jury box, 12 squeezed in, slow slide, each its own state.|
|10|20.33|1.67|Not(0.11) one(0.45) damn(0.75) egg.(1.17)|Hero lifts a juror's jacket with his beak and looks under him for an egg, nothing, disgusted look on 'egg' (21.5).|
|11|22.00|1.67|Lady(0.14) in(0.38) the(0.46) corner(0.58) just(0.90) pecking.(1.10)|Typist, long nails hammer the keys, head bobs in the same beat.|
|12|23.67|1.67|No(0.07) food,(0.29) just(0.87) pecking.(1.07)|Extreme close: nails peck, paper runs out, hero's head comes in from the side and studies it.|
|13|25.33|1.33|Girl,(0.13) same.(0.73)|Both heads peck side by side in one rhythm; both stop and look at each other on 'same' (26.06).|
|14|26.67|1.83|Then(0.11) they(0.25) call(0.43) my(0.79) ass(1.07) up.(1.39)|A spotlight of sun, everybody turns and looks at the hero; crust falls out of his feathers on 'ass' (27.74).|
|15|28.50|2.42|Dude(0.10) said,(0.38) "Do(0.82) you(0.98) swear(1.20) to(1.50) tell(1.64) the(1.80) truth?"(1.94)|Bailiff holds out a thick book, his MOUTH: 'do you swear to tell the truth' (29.32-30.9); hero puts one wing on it.|
|16|30.92|2.50|I(0.16) said,(0.32) "Bitch,(0.62) I(0.90) swear(1.04) all(1.38) the(1.54) damn(1.68) time."(1.98)|Hero close in the witness stand, proud, wing on his chest, 'swear' (31.96), wild on 'damn' (32.6).|
|17|33.42|2.58|He(0.10) said,(0.26) "Somebody(0.70) stole(1.18) 40(1.56) loaves(1.86) of(2.12) bread,(2.26)|Blue Suit slams an empty bread tray on the table, his MOUTH talks (34.12-36).|
|18|36.00|1.92|and(0.10) Big(0.26) Tony(0.46) looking(0.76) at(0.98) nine(1.16) years."(1.48)|Turn to Big Tony, huge, tiny handcuff ribbon-like, his whole table shakes; the lawyer's voice goes on (37.5).|
|19|37.92|1.42|Tony(0.16) crying(0.48) and(0.84) shit.(1.00)|Tony cries fat tears into his baker's hat and wrings it out on 'crying' (38.4).|
|20|39.33|2.42|He(0.11) said,(0.29) "Do(0.77) you(0.91) see(1.07) the(1.23) thief(1.37) in(1.65) this(1.77) room?"(1.97)|Lawyer's face huge right at the witness stand, his MOUTH: 'do you see the thief in this room' (40.1-41.7).|
|21|41.75|1.92|I(0.15) looked(0.23) left,(0.51) I(1.11) looked(1.19) right.(1.47)|Hero looks left (42.26), right (43.22); on every turn crumbs fly off him; behind him everyone looks too.|
|22|43.67|2.67|I(0.17) said,(0.29) "Nah,(0.73) ain't(1.35) no(1.47) mirror(1.63) in(1.87) this(1.97) bitch."(2.17)|Hero leans to the microphone, dead sure of himself, 'mirror' (45.3), 'bitch' (45.84).|
|23|46.33|1.33|Whole(0.07) room(0.37) gasped.(0.69)|GASP (47.02): jury, all 12 mouths open, one faints, the snack falls.|
|24|47.67|2.08|Oh,(0.21) shit.(0.61) Was(1.07) that(1.21) out(1.35) loud?(1.53)|Push in on the hero, eyes go wide, a whole loaf slides out from under his wing on 'loud' (49.2).|
|25|49.75|1.50|Judge(0.11) hollered,(0.37) "Guilty."(0.89)|Judge stands up, MOUTH: GUILTY (50.64), hammer smash, glasses jump.|
|26|51.25|2.08|I(0.13) said,(0.25) "Motherfucker,(0.45) I'm(1.03) a(1.19) bird."(1.35)|Hero on the rail, wings wide open, 'bird' (52.6), one feather sinks.|
|27|53.33|1.75|So(0.05) he(0.17) checked(0.31) his(0.53) big-ass(0.77) book,(1.29)|Judge heaves a huge book on the bench, dust cloud on 'book' (54.62).|
|28|55.08|1.42|900(0.08) pages.(0.86)|Pages fly like a storm, hero helps turn with his beak; beard of the sleeping juror grows.|
|29|56.50|2.17|Not(0.16) one(0.52) damn(0.78) law(1.08) about(1.30) birds.(1.60)|Judge looks slowly up at us, hollow; slams the book shut on 'birds' (58.1).|
|30|58.67|1.08|Tony(0.11) went(0.39) home.(0.57)|Tony runs out through the door, arms up, jumps, hugs a lawyer off his feet.|
|31|59.75|1.83|Judge(0.11) threw(0.37) his(0.51) dress(0.67) at(0.95) me(1.09) and(1.19) quit.(1.35)|Robe flies through the air (60.12) and lands over the hero; judge in loud boxer shorts and socks walks off with a wave.|
|32|61.58|2.17|So(0.10) guess(0.38) who(0.60) got(0.78) the(0.98) fucking(1.24) hammer?(1.62)|Hero rises behind the bench in the much too big robe, hammer in the beak / wing on 'hammer' (63.2), gold light.|
|33|63.75|1.67|First(0.11) law,(0.41) free(0.91) bread.(1.17)|Law one: bread rains on the cheering jury, 'bread' (64.92).|
|34|65.42|1.75|Second(0.16) law,(0.46) fuck(0.98) cats.(1.24)|Law two: a tiny kitten in the pew with a sweet face; hero points the hammer, kitten blinks, on 'cats' (66.66) is carried out politely by the bailiff.|
|35|67.17|2.17|And(0.13) up(0.27) in(0.39) the(0.49) window,(0.61) Kevin(1.17) just(1.49) showed(1.65) up,(1.97)|The sill: Kevin + wife land on 'showed up' (68.82), hero small below in the robe.|
|36|69.33|2.17|looked(0.11) at(0.35) me,(0.49) and(0.71) told(0.83) his(1.03) wife...(1.19)|Kevin turns to his wife, opens his beak on 'told' (70.16); below the hammer goes UP; last frame = camera of 01.|

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-06/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props6.py, shot01.py, clay.py, claybody.py: report bugs.
- Commit each shot the moment it is finished (only your own files, on your own branch, no push), so it can render at once. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
