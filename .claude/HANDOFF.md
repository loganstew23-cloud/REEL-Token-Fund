# Handoff: Sky Fishing short (part 3 -> part 4), 2026-12-23

## 1. Goal
A Roblox-style Short (9:16, 60.5 s, 15 shots): "If You Saw a Fishing Hook Hanging From the Sky, Would You Grab It?". Slug `sky-fishing`.
User's last request for the video, word for word: "Keep the emotion simple, not too much, then your good to build". Later, in render chat a: "Okay do 6 for the build and 8 for the render in the future, they don't need to work on this current video".

## 2. Where it stands
`D` = `.claude/skills/shorts-video/out/sky-fishing/`. Branch `claude/nifty-archimedes-8i8tny`, pushed, not merged to main.
- Shot 01: built, all 98 final frames checked, good (on claude/frames-a; pull them again on a new machine).
- Shots 02-08, 13-15: built, stills looked at by the lead, merged, rendering on helpers.
- Shots 09-12: built by agent q3, copied into the branch, NOT reviewed, NOT rendering. The agent was on its last stills (shot 12) when this chat ended.
- Sounds: `D/sfx.json` + `D/sfx/*.mp3` done; checked by numbers only, nobody has listened to them or to `voice.mp3`. `mix.wav` is gitignored: make it again.
- User has seen one picture (shot 01), no reaction yet.

## 3. Next step
1. If `/opt/bpy/bin/python` is missing: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`.
2. Review 09-12: look at `D/renders/shot{09,10,11,12}-{a,b,c}.jpg`. Render missing or old ones: `cd D/blender && RTHREADS=2 /opt/bpy/bin/python shot12.py -- c 50 10`. Also test 2 in-between frames of shot 12. Check: word timing (`D/prompts.md`), `D/CONTRACT.md` layout, 10's last frame = 11's first frame, 12's riders match `shot13-a.jpg` (planks, floats, couch sling, same order and sides), simple faces. Fix faults yourself, commit, push.
3. Send 09-12 to helpers with `send_message` (fetch + merge the session branch, same steps, push to the same branch): c gets 12 (106 frames) and 10 (46); the next free ones get 09 (86) and 11 (58).
4. Every time a helper reports: `cd .claude/skills/shorts-video && bash scripts/lead_pull.sh sky-fishing`, then look at each `D/renders/tmp/chk/chk_shotNN.jpg`.
5. When all 15 are full: `python3 blender/mix_sfx.py out/sky-fishing`, `python3 blender/assemble.py out/sky-fishing`, `CRF=20 STYLE=word python3 scripts/subtitles.py out/sky-fishing`, check, send `short_phone_subs.mp4` + the upload text from `D/script.md`, one merge to main, archive the helpers.

## 4. Waiting on the user
Nothing, carry on.

## 5. Decisions
- This video keeps 5 helpers (user: extra ones "don't need to work on this current video"). From the next video: 6 build agents + 8 helpers.
- Shot 15's giant stands further back than the contract (y 104, not 64) so he matches my size in shot 01; its hook hangs mid-frame at the loop cut ("a new hook drops in"). Accepted.
- Shot 08 plays at the back wall (drawing on the wood), laundry line swapped for small flags. Shot 06 has its own bucket (`Q.pail`). Accepted.
- Note in the fist: `W.bill(1.06)` in 04-06, .62 (just a corner) in 07-08.

## 6. User rules said in this chat
6 build agents + 8 render helpers from the next video on: already saved in CLAUDE.md, SKILL.md, HELPERS.md, RENDER.md, ROBLOX.md, agents/shorts-render.md.

## 7. Files that matter
`D/STATUS.md` state + helper list. `D/CONTRACT.md` rules. `D/prompts.md` shot plan. `D/words_by_shot.txt` word@frame. `D/blender/kit_q*.py`, `shotNN.py`. `.claude/skills/shorts-video/HELPERS.md` helper prompt.

## 8. Still running
Five helper sessions, ids and jobs in `D/STATUS.md`. They may report to the old chat (session_01CmyU1qxCQn3sT112Awh7Vz): check the branches yourself with lead_pull. Agent q3 dies with the old machine; its work is copied. No scheduled tasks, no PRs.

## 9. Traps
- Do not read whole kits or a helper's `list_events` (huge output): both eat the context.
- `W.face_light` glares on water and metal: `.visible_glossy = False` on the lamp.
- mix_sfx: "db" is an average, clicky sounds peak higher; levels were already lowered (reel -35, coin -27).
- `W.pad` low on the water sinks at the rim: z .15 in the bucket.

## 10. How to check it works
- lead_pull prints `shotNN <count> ... glitch [] jump [] still 0` for a good shot. Frames wanted: 02 102, 03 104, 04 68, 05 146, 06 98, 07 140, 08 112, 09 86, 10 46, 11 58, 12 106, 13 76, 14 102, 15 110.
- Final file: 1080x1920, 24 fps, 60.5 s, about -16 LUFS, captions on.
