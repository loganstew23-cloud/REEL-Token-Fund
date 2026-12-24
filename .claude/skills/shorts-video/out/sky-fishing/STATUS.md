# Sky Fishing: status
- **DONE 2026-12-24: `short_phone_subs.mp4` sent to the user (60.5 s, 1452 frames, -15.8 LUFS, all 15 shots checked, voice clear through the sounds). Waiting for feedback. Frames live on claude/frames-a..e (the first shot 11 on no branch); the mp4 is gitignored.**
- 2026-12-23 script APPROVED: "Keep the emotion simple, not too much, then your good to build". Build to the end without asking; send the hook picture as news.
- DONE: voice.mp3 (Brian, 60.5 s, matches the script; align's only DIFF is "a hundred" -> "100", harmless), shots.json (15 shots), words.json, words_by_shot.txt, prompts.md. Blender is installed on the old chat's machine; a new one needs `scripts/setup_blender.sh`.
- Session branch: claude/nifty-archimedes-8i8tny (already on top of main 579d854).
- DONE: world.py (7 faults fixed, `renders/look/sheet1.jpg`), CONTRACT.md, AGENT_BRIEF.md, shot 01 (`renders/shot01-?.jpg`).
- DONE and merged: shots 02-04 (q1), 13-15 (q4); lead looked at key frames, good. sfx.json + sfx/ made (`mix_sfx.py` run, about -16 LUFS).
- User 2026-12-23: 6 build agents + 8 helpers from the NEXT video on (written into the skill); this video stays as it is.
- Shot 01 frames in and checked (98, good).
- DONE and merged: 05-08 (q2), key frames looked at by the lead, good.
- DONE and reviewed: 09-12 (11 fixed: heads at the cut from 10, note lies in the hand). Helper c also got 12, 10; the lead renders 11, 09 on its own machine (new lead session_01CmyU1rJYWtuDNyjHB4gctY). Frames in and checked: 01-05, 13-15. 11 re-renders on helper a (rim shadow made soft; old frames in tmp/old). 09: lead does 2-44, helper e 45-66, helper a 67-87.
- RENDERING, 5 cloud helpers (branch claude/frames-<x>): a = 04, then 05 (session_01CmyU1nJatU6CTF2Ah7bFys) | b = 15, then 06 (session_01CmyU1nt5HQAtsDaVDHP4KZ) | c = 13, 14, then free (session_01CmyU1nzcgX1xLWewqxuoPr) | d = 02, then 07 (session_01CmyU1rDh4pcjQosZ7rt1BR) | e = 03, then 08 (session_01CmyU1og7ibcXDpvBJARUTa).
- NEXT: review + merge, helpers + lead render (`HELPERS.md`), sfx, assemble, captions `CRF=20 STYLE=word`, checks, send, one merge to main.
## Look
- Places: golden wheat field + red barn (1, 2, 4); small night street (3); turquoise OPEN-WATER lake on peach clouds (5, 6, 14, 15), not stolen-sun's frozen cloud land; giant bucket (7-11); sunset land from above (12, 13).
- Me: new look, own colours, a HOODIE (the hood is what the hook catches) + one unique item; not the mint hoodie + red scarf boy, not the yellow raincoat.
- Giant: old, white beard, warm skin, straw hat with fishing flies, patched dungarees; calm and kind, not scary. Not purple like stolen-sun's giants.
- Mailman (bag, cap, no letters), couch lady, about 25 others, all different.
## Code to reuse
- ocean-drained world.py: `hull`, `rowboat`, `join`, `put`, `two` | every-volcano: `NT`, `mk`, `light`, `tufts`, `flowers`, `fence`, `terrain` | stolen-sun: `state`, `st`, `cloud_tower`, `puff`, `giant` (rig idea), kit_q4 `Baby` two-bone arms and hands | shadow-walked-out: `_sky` PAL/LOOKS, `state`, `finish`, `face_light`.
