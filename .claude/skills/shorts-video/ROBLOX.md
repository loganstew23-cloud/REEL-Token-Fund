# ROBLOX style: the quality bar and the recipe

The bar for every new Roblox-style (blocky) Short = `out/stolen-sun/` (2026-12-23). Start from this level, never below it. Only the story, the place and the characters are new; the structure below stays.
Before building, look at stolen-sun's `renders/shot*-?.jpg` stills. Copy its `CONTRACT.md` + `AGENT_BRIEF.md` as templates.

## Story
1. Ideas as questions, crazy and little heard of; no true fact needed. The user picks, reads the script, says "Build it"; then a hook picture. After that build to the end without asking, unless told otherwise.
2. About 60 s, 15 shots, 170-185 words. Dry, calm, one small joke every few lines, light emotion, deep male voice (Brian). Wording: see "Script" below. A warm or eerie twist, clues planted early, last shot loops into the first.
3. NEW PLACE every video. Check older `out/*/script.md`: no set a viewer could recognise.

## Script: write it like a person talks
The test: could you say it to a friend at a table, without them thinking you are reading? Old scripts failed it with lists of places ("Floor ten... Floor thirty..."), rows of same-length short sentences, and a narrator who wants nothing.
1. **Someone wants something.** By line 3 we know what I want, by the middle why it is hard for ME (a fear, a habit, a thing I keep putting off). I make one real choice, and it costs me a little.
2. **So / but, never "and then".** Every line happens because of the line before it, or gets in its way. If two lines can swap places, one of them is dead.
3. **Everyday words.** Say "got up and left", not "departed". Contractions always (it's, didn't, I'd). Cut: suddenly, realized, mysterious, ancient, little did I know, "not X, but Y", "something was...", three-item lists that only sound nice.
4. **Mixed lengths.** One long, slightly rambling sentence next to a three-word one. Never three short ones in a row, never two lines that open the same way.
5. **Small true details beat big adjectives.** "On a Tuesday, while I was brushing my teeth" is better than "one strange day".
6. **Jokes come from who I am** (lazy, scared of heights, too polite), not from a comment on the side.
7. **A feeling nobody names.** Show it with an action ("it moved over and patted the spot next to it"), never "I felt less alone".
8. **The last line** pays back an early detail, surprises, and leads into line 1.
Then: read it aloud once per line. Stumble, or would nobody say it? Rewrite it. Read only the first words of all lines: they must differ. Take out any line: if the story still works, leave it out.
Model script: `out/shadow-walked-out/script.md`.

## Characters (since 2026-12-23)
- People come from `blender/blocky.py`; faces, clothes and motion from `blender/blocky_look.py` (read its docstring). Test any change: `/opt/bpy/bin/python blender/charsheet.py -- <outdir> front,q34,f:shock,shut,people,w20 50 16`.
- Townspeople: `B.person(i)`: 7 outfits, all different. Main character: own colours + `outfit=` + one thing nobody else wears (scarf, lamp, hat).
- Walk and run only with `A.walk` / `B.walk` / `B.run` (feet planted, stride follows the speed). Never slide a standing figure.
- Key acting with `c.act(f, 'point', 'open')` (small wind-up, lands on f, settles). Eyes move before the head: `c.gaze(f, x, z)`. Blinks and breathing come by themselves from `B.finish()`.
- Something in the hand or a hand on a target: use `c.at` / `A.plant` / `A.reach` instead of `act`, so nothing overshoots.

## Picture (every frame)
- Near + middle + far detail, 4 or more strong colours, sharp, never grey, muddy or black (night = northern lights, lit windows, glowing ice).
- One big "wow" size contrast per shot: tiny me against something huge.
- ONE clear steady camera move per shot: easy to notice, never fast.
- Every action in the script is really acted on its word. Hands touch what they hold, feet on the ground.
- Faces readable on a phone. Fear/surprise = 'open' or wide eyes ("worried" brows can hide under the narrator's fringe). Look at one frame with eyes SHUT.
- No words in the picture, numbers only. Motion blur OFF, no depth of field, PCT=75 SPP=16 at least, 24 fps. Never send a draft-quality video.

## Build
1. Lead: `script.md`, voice, `shots.json`, `world.py` (all sets + states), `CONTRACT.md`, `prompts.md`, hook shot. Commit + push.
2. 6 build agents in worktrees (`HELPERS.md`): `shotNN.py` + `kit_qN.py`, 3 stills per shot. The lead looks at every still at full size, sends faults back, merges.
3. Up to 9 cloud helpers + this session render. Split any shot over ~60 frames from the start. Hook first, slowest shots early. When a helper frees up, split the slowest running shot.
4. `scripts/lead_pull.sh <slug>` after every report; read EVERY contact sheet, crop faces. Found a flaw: fix it and redo only those frames (old ones go to `renders/tmp/old/shotNN/`, only after the helper's full shot is in).
5. Sound: about 1 soft effect per shot, 13-20 dB under the voice (`blender/mix_sfx.py`), whole mix about -16 LUFS.
6. `blender/assemble.py`, then `CRF=20 STYLE=word python3 scripts/subtitles.py out/<slug>`.
7. Check: 1080x1920, length = voice, no black/frozen/silent parts, loudness, 30-picture sheet with captions. Send `short_phone_subs.mp4` + upload text, ONE merge to main, archive helpers.

## Reusable parts
- `blender/blocky.py` (people), `blender/toolkit.py`; per video `out/<slug>/blender/world.py` + `kit_q1..4.py`: sock knit, footprints, storm castle, giants, keyhole, treasure hall, crib + baby face, tears (stolen-sun). Reuse the CODE, not the recognisable set.
- Known traps: `.claude/KNOWLEDGE.md`.
