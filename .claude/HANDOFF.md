# Handoff: Cow King short (part 1 -> part 2), 2026-12-24

## 1. Goal
A Roblox-style Short (9:16, 61.8 s, 15 shots, Jamaican voice): "If a Cow Was Elected King of the Sky, Would You Bow?". Slug `cow-king`.
User, word for word: "10. Have it in a jamaican voice" (picked idea 10 from a list), "Just do uncle rio", then after script + voice: **"Yes build"**.

## 2. Where it stands
`S` = `.claude/skills/shorts-video/`, `D` = `S/out/cow-king/`. Branch `claude/nifty-archimedes-8i8tny` (session branch, pushed; last video already merged to main).
- Done and approved: `D/script.md`, `D/voice.mp3` (Uncle Rio, matches the script). Done: `D/shots.json` (merged, 15 shots), `D/words.json`, `D/words_by_shot.txt`.
- Not started: `prompts.md`, `blender/world.py`, `CONTRACT.md`, `AGENT_BRIEF.md`, shot 01, sounds, everything after. No code written yet.
- Previous video `sky-fishing` is finished and sent; no feedback from the user yet. If they ask for a change, `out/sky-fishing/STATUS.md`.

## 3. Next step
1. Read `S/ROBLOX.md`, `S/HELPERS.md`, `D/script.md`, `D/words_by_shot.txt`; templates: `S/out/sky-fishing/{CONTRACT,AGENT_BRIEF,prompts}.md` and its `blender/world.py` docstring + `shot01.py` (structure). `/opt/bpy/bin/python` missing on a new machine: `bash S/scripts/setup_blender.sh`.
2. Write `D/blender/world.py`. Load sky-fishing's `world.py` as a module (same importlib trick it uses for the older kits) and reuse its CODE (`sweep`, `cloud`, `_swayers`, `sunflower`, `fkey`, `inst`, `face_light`, `crowd`, `_grid`, sky PAL/LOOKS), never its places. Planned contents (my design, free to improve):
   - `town(F)`: pastel seaside town, street along Y, palms, green hills, turquoise sea, no letters on anything. `meadow(loc, s)`: hanging grass island where a cloud was (white puffy underside, grass and flowers on top), and a key for cloud -> grass.
   - `cow(h)`: colossal brown cow, sitting, gold crown, calm: root, neck, jaw (moo), eyelids, ears, one front hoof that can lower a plane. The eye alone must look good filling a window (10).
   - `goat()` (tie, clipboard, ice cream), `chicken()` (tie, clipboard, chocolate cake); both walk or hop, hold, look, wave.
   - `plane()` outside; `cabin()` inside: seats, aisle, windows, passengers (used by 8, 9, 10, 11).
   - `granny_yard()`: porch, table with chicken dinner, one empty chair, fence for the goat (used by 6, 12, 13, 14). `shopfront()` for 3. `milk rain` for 5.
   - Cast: ME (new look, own colours, one unique item, untied laces / shoes to step out of in 2; not the purple hoodie boy), GRANNY, NEIGHBOUR (robe, cereal bowl), PILOT, OLD LADY with handbag, BABY. People of a Jamaican town: warm, dignified, varied; no costume cliches.
3. Look sheet of all sets; then `prompts.md`, `CONTRACT.md`, `AGENT_BRIEF.md`, shot 01 (hook) with stills. Send the hook picture as news (do not wait for an answer).
4. Launch 6 `shorts-render` build agents in worktrees. Split idea: q1 = 2, 3, 15 | q2 = 4, 5 | q3 = 6, 7 | q4 = 8, 9 | q5 = 10, 11 | q6 = 12, 13, 14. Lead does 1.
5. Review stills at full size, merge, 8 helpers render (`HELPERS.md`; tell each helper YOUR session id), sounds, assemble, captions, checks, send, one merge to main, archive helpers.

## 4. Waiting on the user
Nothing, carry on. The user approved the build ("Yes build").

## 5. Decisions
- Voice: ElevenLabs shared voice `RwxnXycZivqX0ua10Yoh` (Uncle Rio), no target, no pitch. Denzel was dropped by the user.
- Plain, light Jamaican English in the words; the voice carries the accent.
- Twist: the goat's paper (3) was the vote; one vote decided it (13); the chicken with cake (15) starts it again. Shot 15 is framed like shot 1.
- Emotion simple and small was asked for sky-fishing only; ROBLOX.md bar applies here (faces change with the beat, funny).

## 6. User rules said in this chat
None new. (6 build agents + 8 helpers and "reply like a caveman" are already saved.)

## 7. Files that matter
`D/script.md` shots + narration + why. `D/words_by_shot.txt` word@frame (12 fps units). `D/STATUS.md` state. `S/ROBLOX.md` quality bar. `S/HELPERS.md` agents + helpers. `S/out/sky-fishing/blender/world.py` code to reuse. `.claude/KNOWLEDGE.md` traps.

## 8. Still running
Nothing. No helpers, no scheduled tasks, no PRs. The old helpers are archived; make new ones (`claude/frames-a..h`, fixed branches with old frames on them: see HELPERS.md step 4).

## 9. Traps
- Context: this chat went over the cap because the watcher hook is not loaded when a session starts in `/home/user`. Call `get_session` without an id now and then and read `context_usage.used_tokens`: hand off at 230k. Every helper message costs a turn; keep outputs short.
- `merge_shots.py` prints fine but `words.py`/greps over whole kits are huge: always `| cut` and `| head`.
- This machine renders about 1 frame a minute with 2 workers; helpers about 1.5-2.5. Split shots over 60 frames from the start (`render_slice.sh`).
- A hard-edged moving light that crosses a person in one frame = a light switch: key `spot_blend` up while it moves.
- At a cut that must match (10 -> 11 style), check that frame 1 is not overwritten by the cast's own first key.

## 10. How to check it works
- `python3 S/scripts/merge_shots.py S/out/cow-king` says "already merged". Frames (12 fps units, x2 for 24 fps): 42 42 63 78 50 49 46 50 45 30 67 25 50 29 76 = 742, so 1484 rendered frames.
- `lead_pull.sh cow-king` prints `shotNN <count> ... glitch [] jump []` for a good shot (a planned cut inside a shot shows as a jump).
- Final file: 1080x1920, 24 fps, about 61.8 s, about -16 LUFS, captions on, narration heard right by speech-to-text through the sounds.
