# dave-xbox - 2026-12-26
User ask: "make me a video about a guy named dave who just wants to play some fucking xbox, here's the script" (script.md = user's own words: do not change).
## User picks
- Look: "i kinda fuck with the mervin style, but have completely different characters and a whole different look on this one" -> low-poly, new cast, new colours, nothing from Mervin.
- 2026-12-26 on the first look pictures: "okay just make his eyes red and then we're good, make it obscure", then "not just the eyes the whole build should be obscure" -> go given; WHOLE video weird, like a fever dream: red eyes, wrong body shapes, too many teeth, staring wallpaper, tilted dark room.
- Voice Mark. Captions: two versions (word captions `STYLE=word` + clean).
## Stands
- `voice.mp3` made (55.5 s, words match; [emotion] tags in script.md "## Voice script"). `shots.json` is raw and split WRONG across lines: remake it with the shot list below.
- `blender/world.py` = room, rig (Guy: pose, sit, reach, step, expr, key), Dave, Gary, Mom, Kid, Cat, pizza, pad, fish, router, clock, remote, battery, phone, update screen. `blender/looks.py -- hook|gary|cat|cast [pct] [spp]` = examples of use. Renders fast: 13 s at 40% with 4 at once.
- Weird look built in world.py (long-neck red-eyed Dave, 2.6 m Gary, big-headed Mom and Kid, three-eyed long-neck cat, `expr('teeth')` = too-wide grin, eye wallpaper, checker floor, face moon, `camera(..., roll=)`). hook + cat pictures sent to the user as an update, not as a question.
- `words.json` = every word with start/end seconds.
- 2026-12-26 part 6: Gary door fixed (neck comes in under the frame); world.py got wall-eye `gaze`, `stretch` neck, planted `walk`, `cuts`, `cam_path`, `run` (contact sheet mode); shots.json remade by mkshots.py; CONTRACT + BRIEF written; shot01 done = pattern.
## Shot plan (voice seconds; check against words.json)
1 0.0 Dave holds the pad like a holy thing, grin too wide, red eyes, three-eyed cat not impressed - 2 4.5 tie and badge crawl into the bin, pizza steams, he sinks deep into the couch (3 quick cuts) - 3 7.3 long finger to the power button, green ring opens like an eye - 4 9.2 TV: 97 + tiny bar, grin slides off his face - 5 14.7 he waits, moon with a face rises, shadows run round the room - 6 15.7 doorbell, giant Gary folds himself in under the door frame, lump of turf - 7 21.0 back: pad dead - 8 23.6 rips open remote, clock (hands bleed gears), fish that still sings with human teeth (3 cuts) - 9 30.3 sits, phone, Mom's giant head fills it: "are you busy" - 10 34 Dave, teeth together, red eyes twitch - 11 36.5 cat stare with three eyes, slow sit on the router, lights go red - 12 41.9 clock 3:00, empty door, silent phone, cat asleep; all the wallpaper eyes shut - 13 45.4 match loads, Dave glows with joy - 14 47.7 in the game: 4 s, kid's character blows him off the map, he flies past the moon; kid as a tiny god in a neon room - 15 51.5 pad down, "to bed", wallpaper eyes follow him out.
## Next
- 2026-12-26: 6 build agents run in worktrees (q1 02-03, q2 04-06, q3 07-09, q4 10-11, q5 12-13, q6 14-15); shot 01 done. If the chat changed: look at `git worktree list`, finished shots are committed on those branches.
- Sounds made: `sfx/`, `sfx.json`, mixed with `mix_sfx.py` (levels measured, not heard). Times fit the plan, re-check against the real shots.
- Then: review sheets, merge, push, 8 helpers `claude/frames-a..h` + this machine (PCT=75 SPP=16, 1332 frames, about 30 s a frame here), assemble, subtitles STYLE=word, both versions to the user, merge to main.
