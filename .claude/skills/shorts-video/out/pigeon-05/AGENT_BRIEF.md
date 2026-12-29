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
|01|0.00|3.08|They(0.06) put(0.26) Unc(0.62) in(0.84) the(0.94) softest(1.18) nest(1.66) I(1.92) ever(2.06) seen,(2.40)|DONE by the lead: `shot01.py`, THE LOOK. Hero on the box beside unc, mourners behind.|
|02|3.08|2.00|and(0.02) this(0.12) motherfucker(0.30) ain't(0.82) even(0.96) using(1.26) it.(1.60)|Close on unc's calm face, fork in the pocket; hero leans in and pokes his cheek; at the end ONE eye of unc peeks open for .2 s and shuts.|
|03|5.08|1.58|So(0.04) I(0.20) got(0.32) my(0.52) ass(0.74) in.(1.02)|Hero hops off the edge and flops into the pillow next to unc, satin bounces.|
|04|6.67|1.42|He(0.11) ain't(0.25) say(0.47) shit.(0.79)|Two heads side by side on the pillow, from above; hero looks at unc, waits for an answer, nothing.|
|05|8.08|1.75|Best(0.10) roommate(0.38) I(0.78) ever(0.88) had.(1.10)|Hero pulls the white blanket up over both with his beak, pats unc's chest.|
|06|9.83|2.42|Now(0.13) everybody(0.53) dressed(1.05) up,(1.47) crying,(1.71)|The pews: loud church clothes, everybody sobbing in big hankies, each in another rhythm; hero's head pops up over the coffin edge in front.|
|07|12.25|2.67|and(0.07) in(0.19) the(0.27) back,(0.39) nine(1.09) pans(1.43) of(1.67) mac(1.77) and(1.95) cheese(2.09) and(2.51)|FOOD ROOM: slide along nine steaming pans of mac and cheese on 'nine pans' (13.34).|
|08|14.92|2.92|nobody(0.10) touching(0.54) it.(0.88) Shit,(1.42) I'd(1.82) cry(2.00) too.(2.28)|Hero's eyes over the table edge behind the pans; on 'cry' (16.92) one fat tear.|
|09|17.83|2.33|Lady(0.11) hollered,(0.37) "He(0.91) in(1.07) a(1.19) better(1.27) place."(1.53)|SISTER stands up in the pew, arms up, tears flying, her MOUTH yells 'HE IN A BETTER PLACE' (18.74-19.8).|
|10|20.17|1.67|Ma'am,(0.13) he(0.73) right(0.91) here.(1.15)|Hero pops up out of the coffin right in front of her, deadpan, points his wing down at unc on 'here' (21.32).|
|11|21.83|2.50|This(0.17) other(0.45) lady(0.65) got(0.89) a(1.07) whole(1.23) bird(1.61) on(1.91) her(2.01) hat,(2.17)|MOTHER in her red hat with the fake pink bird on it; push in to the hat bird on 'bird' (23.44).|
|12|24.33|2.75|ain't(0.15) blink(0.37) at(0.59) me(0.71) once.(0.97) She(1.75) want(2.07) me.(2.33)|Stare contest, two bird faces in profile, nose to nose distance; on 'She want me' (26.08) hero fluffs up and winks.|
|13|27.08|2.17|Then(0.14) the(0.30) preacher(0.42) asked(0.80) for(1.00) a(1.14) moment(1.24) of(1.48) silence,(1.60)|ALTAR: preacher lifts one hand, everyone goes quiet, he bows his head on 'silence' (28.68).|
|14|29.25|1.67|so(0.13) I(0.31) took(0.41) a(0.59) quiet(0.73) shit.(1.11)|Hero squats under the blanket / on the coffin edge, strains in total silence, tiny plop on 'shit' (30.36); preacher behind opens one eye.|
|15|30.92|1.08|Then(0.10) boom,(0.46)|BOOM (31.38): door wall, both leaves fly open, light and dust, heads turn.|
|16|32.00|2.33|dude(0.10) in(0.30) a(0.40) mask(0.52) kicked(0.82) the(0.98) damn(1.14) door(1.48) in,(1.76) hollering,(1.92)|The masked dude (pink mask, sack) kicks through the door and stomps up the aisle.|
|17|34.33|1.08|"Where(0.07) the(0.23) bread(0.37) at?"(0.67)|Close on the mask, his MOUTH yells 'WHERE THE BREAD AT' (34.40-35.2), he shakes the empty sack.|
|18|35.42|2.42|I(0.10) stood(0.28) my(0.54) ass(0.74) up,(1.02) blanket(1.26) and(1.58) all,(1.76) and(1.92) said,(2.10)|Coffin: the blanket rises like a ghost, higher and higher, on 'up' (36.44).|
|19|37.83|1.75|"That's(0.15) what(0.35) the(0.49) fuck(0.67) I'm(0.91) saying."(1.15)|Close on the ghost: beak tip talks through the cloth, wing under the cloth slaps the air on 'fuck' (38.50).|
|20|39.58|2.08|Whole(0.08) church(0.38) screamed,(0.70) "Ghost."(1.24)|Three screaming faces, mouths wide on 'GHOST' (40.82), hats jump off.|
|21|41.67|1.17|I(0.07) said,(0.21) "Where?"(0.53)|Ghost spins on the spot looking for the ghost, 'WHERE' (42.20).|
|22|42.83|1.58|Shit,(0.15) now(0.51) I'm(0.83) running.(1.05)|Everybody runs down the aisle, ghost runs with them, overtakes them.|
|23|44.42|2.17|Ten(0.12) seconds,(0.38) whole(1.00) place(1.26) empty.(1.58)|Same view, empty: one hat rolls, one hanky sinks, door swings.|
|24|46.58|1.83|Robber(0.08) dropped(0.36) his(0.62) bag,(0.82) his(1.26) shoe,(1.48)|Floor: the sack falls (47.40), a shoe falls (48.06), each on its word.|
|25|48.42|1.25|and(0.12) his(0.30) attitude.(0.44)|The robber, mask askew, hides under a pew behind a hymn book and hugs his knee, lip shaking ('attitude' 48.86).|
|26|49.67|1.33|Then(0.07) something(0.25) behind(0.55) me(0.87) went,(1.03)|Hero in the empty church, blanket slides off his head; behind him, out of focus, a hand rises from the coffin.|
|27|51.00|1.42|"Psst,(0.08) they(0.70) gone?"(0.84)|Unc close, one eye open, whispers 'psst, they gone?' (51.08-52.3), HIS mouth.|
|28|52.42|1.25|It(0.10) was(0.22) UNC.(0.44)|Unc sits straight up in the coffin, big grin; hero falls backwards.|
|29|53.67|1.50|"Motherfucker,(0.09) you(0.69) alive?"(0.81)|Hero's face huge, both eyes wide, wings out, feathers fly on 'alive' (54.48).|
|30|55.17|1.58|He(0.13) said,(0.33) "Hell(0.65) yeah.(1.05)|Unc pulls the fork out of his breast pocket and wipes it, HIS mouth says 'hell yeah' (55.82-56.6).|
|31|56.75|2.00|You(0.09) know(0.15) how(0.29) good(0.47) people(0.69) cook(0.97) when(1.15) you(1.29) dead?"(1.43)|Unc points the fork at the food, HIS mouth talks (56.84-58.6); hero looks fork, food, unc.|
|32|58.75|1.42|Goddamn(0.13) genius.(0.85)|Hero nods slowly, very moved, takes off an invisible hat: 'genius' (59.60).|
|33|60.17|1.67|We(0.11) ate(0.23) all(0.53) nine(0.79) pans.(1.09)|FOOD ROOM: both flat on their backs behind nine empty pans, round bellies, noodle on the beak.|
|34|61.83|2.00|Now(0.15) we(0.35) do(0.47) this(0.61) shit(0.77) every(1.07) Saturday.(1.35)|CHURCH2: unc in his suit pushes the coffin on wheels up the aisle, hero rides on the front like a captain.|
|35|63.83|1.58|New(0.11) church,(0.31) same(0.85) box.(1.11)|CHURCH3: another church, same box, on 'box' (64.94) unc parks it and pats the lid.|
|36|65.42|1.92|He(0.08) lay(0.22) down,(0.42) I(1.00) do(1.12) the(1.24) crying,(1.36)|He flops into the box on 'down' (65.84), arms crossed, eyes shut; hero turns to the pews and bursts into fountain tears on 'crying' (66.78).|
|37|67.33|2.00|and(0.09) I(0.23) always(0.45) open(0.81) with...(1.09)|Picture of shot 01: new mourners sit down, hero clears his throat, winks at us, spreads the wing; last frame = first frame of 01 (loop).|

## Working
- Test: `cd <your worktree>/.claude/skills/shorts-video/out/pigeon-05/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each, absolute paths. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it. Be quick: about 7 minutes per shot.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, props5.py, clay.py, claybody.py: report bugs.
- One commit per finished shot, only your own files, on your own branch, no push. For each shot save one joined jpg of 4 stills, 1200 px wide, as `../renders/tmp/still/sheet_NN.jpg`. Final report under 10 lines, once, at the end: shots done, what is not perfect.
