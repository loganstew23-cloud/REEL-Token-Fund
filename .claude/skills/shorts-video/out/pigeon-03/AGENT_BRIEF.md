# Pigeon 03 "The Dog Park": build brief (all agents)
Read first: `../../PIGEON.md` (style, user rules), `script.md`, `blender/world.py` (time helpers, park crowd, run), `../../pigeon2d/claybody.py` (bodies, poses, props: docstrings are the manual), the `human_head / dog_head / pigeon_head` docstrings in `../../pigeon2d/clay.py`, `blender/shot90.py` (example; picture `pics/park_v1.jpg` = THE LOOK).
A shot = `draw(t)` + `cam(t)`, plain functions of seconds, then `W.run(NN, draw, cam, place='park'|'home')`. `T0` = the shot's start in the video; the beak = `**talk(T0 + t)` whenever his face is in view. No keyframes, no old kits (folk.py, blocky.py, toolkit.py).

## Rules for every shot
- 9:16. The one thing the line is about is BIG: a face or body fills a good half of the picture (lens 50-110). Different angle or size from the shot before. Slow camera drift, no shake.
- Something funny HAPPENS in every shot from the first .3 s, key action on the word given (seconds inside the shot). Nobody frozen: breathing, blinks, wagging, weight shifts.
- Park shots stay BUSY: 2 to 5 other dogs / people behind, soft, each doing its own thing (`sniffers`, `boss_stroller`, `man_bench`, lady + spotty, poopman, bulldog, shiba, jogger). Never a row, never all looking the same way, never behind the hands or face the shot is about.
- Pigeon: head moves in .12 s snaps, body still, lid .36 = his normal face, `s=.5`. He never understands and never jokes on purpose.
- Human mouths shut unless they say "Good boy" (video 19.82-20.4 and 50.84-51.4). Hands touch what they hold; feet on the ground; nobody inside a prop; an arm never covers its owner's face. Everybody kind and dignified, nobody drawn stupid.
- Lower 22% of the picture = subtitles: no face, no key action there.
- Photo ground is only true with the camera within 1 m of the origin sideways and in depth, height .4 to 1.8 m. No words, signs, logos.
- Mesh step `st`: faces that fill the picture .2 (pigeon .045), normal .3, far .45.
- Moving feet: `walk` / `dogpose(... ph)` with ph = distance / stride, so paws do not slide.
- Same looks everywhere: oldman = red cap, orange top, grey beard, blue EMPTY leash. Fluffy = his dog; nobody points that out before shot 25.
- Dogs are called dogs. Nothing gross: the poop is a small neat swirl, no close-up of a rear.

- HOME = `place='home'`: call `home_couch()` in every home shot whose camera sees the couch; feet on the couch at z `SEAT`; example `shot91.py`. Look at the floor edge of the couch: the photo's own dark couch must not stick out under it.
- User said yes to faces, beak and park (2026-12-28).

## Shots (words with their time inside the shot)
| # | T0 | words | picture |
|---|---|---|---|
|01|0|DONE by the lead. So today (.1-.7), I'm chilling (.7-1.2) at the dog park (1.5-2.1)|The busy park of `shot90.py`: pigeon big in front talking to us, old man with bread and EMPTY leash on the bench, far behind the fluffy dog lifts his head and locks on to him.|
|02|2.25|some big (.2-.7) fat (.85) fluffy (1.2) fucker (1.7-1.95) comes chasing (2.0-2.6) my shit (2.7-3.25)|Low camera at pigeon height, fluffy gallops straight at us, bigger each stride, ears flying; on "chasing" the pigeon runs into the front of the picture, wings half out, looking back.|
|03|5.75|Full speed (.1-.85)! Tongue out (1.2-1.85)!|Close-up fluffy from the side, running, camera beside him; on "tongue" the tongue flaps across his cheek, eyes huge with joy.|
|04|7.83|Bro (.1), I don't even (.4) KNOW you (1.0-1.5)!|Pigeon's face close, running, head snaps back over his shoulder and to us, beak wide on KNOW; the white fur mountain fills the background.|
|05|9.67|So I flew (.3-.6) up two feet (.7-1.5)|Side view: he flaps up exactly two feet (60 cm) and hangs there, bored; the dog runs through under him and brakes.|
|06|11.42|and he forgot (.2-.6) I exist (.7-1.3)|Fluffy looks left, right, at nothing, blank and happy; a butterfly passes, he trots off after it; the pigeon still flaps right above his head.|
|07|12.92|I sat on the fence (.1-.9) to see who (1.0-1.4) really running this place (1.5-2.6)|Pigeon lands on the fence rail, folds, surveys like a detective: head snaps left, right; the whole park moves behind.|
|08|15.75|It ain't (.1-.4) the humans (.4-.9)|Quick: jogger is dragged across by the leash by a tiny sausage dog.|
|09|17.08|Dog took a shit (.1-.9) on the grass (.9-1.6). Man said (2.0-2.5) GOOD BOY (2.74-3.4)|Shiba squats, strains, stares at us with dignity; the swirl is there on "grass"; poopman bends into the picture with open arms, proud, says Good boy (his mouth moves).|
|10|20.75|Then he picked it up (.1-.9), and he KEPT it (1.25-2.0)|Poopman lifts the tied green bag, looks at it with love, on KEPT hangs it on his belt / hugs it. Shiba watches him work.|
|11|23.0|This lady (.1-.6) keep losing her ball (.7-1.8). Dog bring it back (2.2-3.1), she lose it (3.3-3.7) again (3.8-4.2)|Lady throws the ball in a big arc on "losing"; spotty bolts and is back with it on "back", drops it at her shoe; she throws it again on "again". Spotty's face: tired of her.|
|12|27.42|Girl (.2), hold on to (.5-1.0) your shit (1.0-1.5)|Pigeon on the fence, close, disappointed parent; the ball flies past behind him.|
|13|29.25|Two dogs met (.1-.9) and went straight to sniffing ass (1.0-2.5). Ain't even say good morning (2.7-3.8)|Sausage and poodle walk up, stop nose to nose for a beat, then wheel into nose-to-tail and turn round and round; tails going. The pigeon in front turns to us, shocked.|
|14|33.25|And one ugly little dog (.2-1.6) in a sweater (1.6-2.2) got pushed around (2.3-3.0) in a stroller (3.1-3.75)|Stroller rolls in like a limousine, camera low, glides along; ugly dog sits up, one eye each way, striped sweater, chin high.|
|15|37.25|That's the boss (.2-.9). Don't look at him (1.1-1.75)|Close on the ugly dog: his head turns slowly to us, stare. On "don't look" the pigeon's head at the edge snaps away and down.|
|16|39.25|So dogs (.1-.6) got staff (.7-1.4)|Pigeon in front thinking, eye wide; behind him three people serve three dogs at once (bag, ball, stroller).|
|17|40.92|free food (.1-.7), free rides (.9-1.5), somebody to carry they shit (1.7-3.0)|One moving camera past three little scenes, each hit on its words: bulldog is handed a biscuit; boss in the stroller; poopman with the bag held out like a butler.|
|18|44.25|I want one (.1-.6)|Pigeon's face, huge, eye wide, dead serious.|
|19|45.17|So I found me a human (.1-1.35). Old dude (1.7-2.1) on a bench (2.1-2.8) had bread (2.9-3.5)|Over the pigeon's back: the old man on the bench, warm light, bread shines on "bread"; the pigeon struts in, head bobbing.|
|20|48.92|I sat on his shoe (.1-.95). He said (1.25), good boy (1.92-2.5)|Low: pigeon hops onto the white shoe and settles like a hen; the old man bends down, smile, says Good boy, a finger strokes the head.|
|21|51.67|Got his ass (.15-.9)|Pigeon on the shoe, close, half-shut eye, tiny nod: deal closed.|
|22|52.83|He took me home (.05-.8), gave me a bowl (1.1-1.8)|HOME: a red bowl is set down by the old man's hand in front of the pigeon, who looks into it, then at us, honoured.|
|23|54.83|put a little string on me (.15-1.1) so he don't get lost (1.2-2.1)|Home / door: collar + blue leash on the pigeon, he walks proudly AHEAD, the old man follows on the other end.|
|24|57.08|Then I looked (.15-.55) at the couch (.6-1.25)|Pigeon close, content; on "couch" the head snaps round, eye grows. Behind him, soft: a white hill on the green couch.|
|25|58.5|It's the big (.1-.65) fat (.8) fluffy (1.1-1.4) fucker (1.55-1.9)!|Fluffy on the couch, tongue out, tail beating the cushions, thrilled; fast push in; on the last word both faces: joy and horror.|
|26|60.75|So we brothers now (.1-1.0)|Both side by side on the couch, same lean, the dog's head comes down on the pigeon like a hat.|
|27|61.92|And every morning (.1-.85) our human (1.0-1.5) walk us back (1.5-2.1) to the dog park (2.1-2.95)|PARK: old man walks towards us with TWO blue leashes, fluffy on one, pigeon on the other, walking in step; at the end pigeon stands and turns to us in the camera place of shot 01.|

## Working
- Step 1: `git merge --ff-only claude/cool-davinci-0x0ryr`. Test: `cd out/pigeon-03/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6` (pictures in `../renders/tmp/still/`). One Blender at a time each. Never `anim`.
- LOOK at the stills (join with ffmpeg hstack, under 1600 px wide): at least 6 times across the shot and 3 frames in a row for flicker. Fix until you would post it.
- Own helpers in `blender/kit_rN.py` (N = your number). Do not edit world.py, clay.py, claybody.py: report bugs.
- Commit only your shot files and kit on your own branch, do not push. Report under 12 lines: branch, commit, worktree path, still times worth looking at, what is not perfect.
