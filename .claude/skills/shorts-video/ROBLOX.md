# ROBLOX style: the quality bar and the recipe

The bar for every new Roblox-style (blocky) Short = `out/stolen-sun/` (2026-12-23). Start from this level, never below it. Only the story, the place and the characters are new; the structure below stays.
Before building, look at stolen-sun's `renders/shot*-?.jpg` stills. Copy its `CONTRACT.md` + `AGENT_BRIEF.md` as templates.

## Story
1. Ideas as questions, crazy and little heard of; no true fact needed. The user picks, reads the script, says "Build it"; then a hook picture. After that build to the end without asking, unless told otherwise.
2. About 60 s, 15 shots, 170-185 words. Dry, calm, one small joke every few lines, light emotion, deep male voice (Brian). A warm or eerie twist, clues planted early, last shot loops into the first.
3. NEW PLACE every video. Check older `out/*/script.md`: no set a viewer could recognise.

## Picture (every frame)
- Near + middle + far detail, 4 or more strong colours, sharp, never grey, muddy or black (night = northern lights, lit windows, glowing ice).
- One big "wow" size contrast per shot: tiny me against something huge.
- ONE clear steady camera move per shot: easy to notice, never fast.
- Every action in the script is really acted on its word. Hands touch what they hold, feet on the ground.
- Faces readable on a phone. Fear/surprise = 'open' or wide eyes ("worried" brows read as angry on me). Look at one frame with eyes SHUT.
- No words in the picture, numbers only. Motion blur OFF, no depth of field, PCT=75 SPP=16 at least, 24 fps. Never send a draft-quality video.

## Build
1. Lead: `script.md`, voice, `shots.json`, `world.py` (all sets + states), `CONTRACT.md`, `prompts.md`, hook shot. Commit + push.
2. 4 build agents in worktrees (`HELPERS.md`): `shotNN.py` + `kit_qN.py`, 3 stills per shot. The lead looks at every still at full size, sends faults back, merges.
3. Up to 9 cloud helpers + this session render. Split any shot over ~60 frames from the start. Hook first, slowest shots early. When a helper frees up, split the slowest running shot.
4. `scripts/lead_pull.sh <slug>` after every report; read EVERY contact sheet, crop faces. Found a flaw: fix it and redo only those frames (old ones go to `renders/tmp/old/shotNN/`, only after the helper's full shot is in).
5. Sound: about 1 soft effect per shot, 13-20 dB under the voice (`blender/mix_sfx.py`), whole mix about -16 LUFS.
6. `blender/assemble.py`, then `CRF=20 STYLE=word python3 scripts/subtitles.py out/<slug>`.
7. Check: 1080x1920, length = voice, no black/frozen/silent parts, loudness, 30-picture sheet with captions. Send `short_phone_subs.mp4` + upload text, ONE merge to main, archive helpers.

## Reusable parts
- `blender/blocky.py` (people), `blender/toolkit.py`; per video `out/<slug>/blender/world.py` + `kit_q1..4.py`: sock knit, footprints, storm castle, giants, keyhole, treasure hall, crib + baby face, tears (stolen-sun). Reuse the CODE, not the recognisable set.
- Known traps: `.claude/KNOWLEDGE.md`.
