# Sky Fishing: status
- 2026-12-23 script APPROVED: "Keep the emotion simple, not too much, then your good to build". Build to the end without asking; send the hook picture as news.
- DONE: voice.mp3 (Brian, 60.5 s, matches the script; align's only DIFF is "a hundred" -> "100", harmless), shots.json (15 shots), words.json, words_by_shot.txt, prompts.md. Blender is installed on the old chat's machine; a new one needs `scripts/setup_blender.sh`.
- Session branch: claude/nifty-archimedes-8i8tny (already on top of main 579d854).
- DONE 2026-12-23: `blender/world.py` (all sets, giant, bucket, boats, cast; the docstring lists everything) + `blender/looktest.py`. All 6 look tests run (build 1-4 s): see `renders/look/sheet1.jpg` (field, cast, lake / face, bucket, far). Only seen at 25%, 6 spp; `lakeset` (sunset lake), `W.jet`, boat `new=True`, `W.sun` keys not looked at yet.
- FIX FIRST in world.py: (1) bill: the 100s are far too small for a phone (size .165 -> about .30) and the hook covers it: move it clear of the shank. (2) bucket floor too dark: more `BucketL` power or a second warm light low down; crowd looks tiny, put people nearer. (3) giant's hat brim hides his eyes from above: lift the brim or tilt the hat back. (4) rod stands straight up: more `tilt` so it leans out over the water. (5) `W.crowd` / `folk` make purple hoodies like mine: skip those. (6) sunset land (far) all orange: greener fields, a bit less haze, more low clouds; houses look like loose coloured boxes. (7) red rocks/blue bits on the path (coral rock mesh): use plain stones.
- NOT STARTED: CONTRACT.md, AGENT_BRIEF.md, shot01, all other shots (shot 3's street + party window = q1 builds in kit_q1), sfx.
- NEXT (`ROBLOX.md` "Build", files shaped like out/shadow-walked-out/): 1 the fixes above, looktests at 50%, CONTRACT + AGENT_BRIEF + shot 01, send hook picture. 2 four `shorts-render` agents in worktrees (q1 02-04, q2 05-08, q3 09-12, q4 13-15). 3 helpers + lead render, sfx, assemble, captions STYLE=word, checks, send, one merge to main.
## Look
- Places: golden wheat field + red barn (1, 2, 4); small night street (3); turquoise OPEN-WATER lake on peach clouds (5, 6, 14, 15), not stolen-sun's frozen cloud land; giant bucket (7-11); sunset land from above (12, 13).
- Me: new look, own colours, a HOODIE (the hood is what the hook catches) + one unique item; not the mint hoodie + red scarf boy, not the yellow raincoat.
- Giant: old, white beard, warm skin, straw hat with fishing flies, patched dungarees; calm and kind, not scary. Not purple like stolen-sun's giants.
- Mailman (bag, cap, no letters), couch lady, about 25 others, all different.
## Code to reuse
- ocean-drained world.py: `hull`, `rowboat`, `join`, `put`, `two` | every-volcano: `NT`, `mk`, `light`, `tufts`, `flowers`, `fence`, `terrain` | stolen-sun: `state`, `st`, `cloud_tower`, `puff`, `giant` (rig idea), kit_q4 `Baby` two-bone arms and hands | shadow-walked-out: `_sky` PAL/LOOKS, `state`, `finish`, `face_light`.
