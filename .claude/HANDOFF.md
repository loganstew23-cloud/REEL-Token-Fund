# Handoff, 2026-12-28: Pigeon 03 "The Dog Park" (part 14 -> 15)
## Goal
Build and send the third PIGEON Short. User's messages in order, word for word:
- "New pigeon video"
- "4. But call them dogs please like they are not wolves, even if the pigeon would think so. Also make the hook about a big fluffy dog trying to attack the pigeo, "So today i'm chillin at the dog park, and some big fat fluffy fucker comes chasin my shit" Then add off that"
- (script shown, asked "Build it like this?") "Also make the starting phrase a slight yell, or like an exclaimed statement"
- "But make the look a little worse looking, i fear that the past ones looked TOO good to where it didn't look great you know?" / "yes i'll make the final call"
- "okay so i want to keep everything else, but only change the design of the characters and animals ya know?" / "Also voice 1 is good"
- (three designs shown) "I like 1, just change the faces, make the faces more realistic and in sync with the voice, show the movement on the mouth. Make sure you have multiple dogs n shit so it looks like an active dog park"
No user message came in part 14.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-03`.
- Done: script (`D/script.md`, the "yes" to it is taken from the user's "Also ..." answer), voice (`D/voice.mp3`, 65.5 s, user chose it), word times `D/words.json`, letter times `D/chars.json`, beak curve `D/mouth.json` = {fps 24, open[1572], round[1572]} (shut in pauses and on m/b/p; not yet watched against the sound).
- Done, first version, looked at once in stills only: heads in `V/pigeon2d/clay.py` (picture `D/pics/faces_v1.jpg`; NOT shown to the user yet). They look good: keep them, fix the list below.
- Places chosen: park `noon_grass_8k` (yaw 0 = dark trees left, a bit of blue sky right, lawn), home `anniversary_lounge_8k` (green couches). Never rendered: the home.
- Not started: clay bodies, props, `D/blender/world.py`, busy park picture, talking clip, plan, shots, sound, video.
## Next step
1. New machine: `cd V && bash scripts/pigeon_setup.sh noon_grass anniversary_lounge && pip install elevenlabs`. Then look at `D/pics/faces_v1.jpg` and `D/pics/design_choice.jpg` (body look = number 1), read `V/PIGEON.md`, `V/pigeon2d/clay.py`, `V/pigeon2d/relief.py` (`world`, `aim`).
2. Fix the faces in `clay.py`; check with `cd D/blender && /opt/bpy/bin/python facetest.py h` (also `d`, `p`; 25 s each, run them side by side with RTHREADS=1), then at close range:
   - people: hair is thin and spiky, the scalp shows. Paint the scalp in the hair colour under the roots, more + shorter + flatter strands; lady's long hair flies out behind (lower `bk`, more bend, lie on the head) ; staff needs her bun visible; ears stick out as flat discs, make them smaller, closer, with inner folds; teeth look like small spikes, make them wider and flatter.
   - old man wears the red cap of design 1 (`hat=True` only thins his hair, no cap is built yet). Beard good.
   - dogs: tongues a bit long and plain (add a middle groove, lower `tongue`); fluffy one wants denser, softer fur (more and thinner strands).
   - pigeon: very good. Bare patch at the front of the head: feathers up to the beak; softer colour step grey -> green.
3. Clay bodies in `clay.py` or `D/blender/world.py` with `F.blob / F.tube / F.fluff` (fluff = `blob(..., spike=.18)`; fixed topology, flat facets), same shapes and colours as `designs.py` DES=blob: `pigeon_body` (grey-blue body, darker wing and tail, green neck, violet ring, pink legs), `dog_body` per breed with a run / walk / sit / sniff / squat pose as functions of time, wagging tail, `person_body` (chunky, orange top, blue trousers, white shoes on the old man) with arm IK so that hands touch what they hold. Head size about 1.75 x real, as in design 1. The heads' neck area is open below: the neck tube must cover it.
4. `D/blender/world.py`: own place table (park, home) and `run()` like pigeon-02's; props: bench, stroller, low fence, leash, bread, balls; `talk(t0)` = `mouth.json` at video time.
5. ONE full-size picture (1080x1920) of the busy park: pigeon in front, fluffy dog charging behind him, old man on the bench behind with bread and an EMPTY leash, ugly dog in a sweater in the stroller pushed by `staff`, sausage dog + poodle sniffing, bulldog, spotty with ball + lady, poopman; each busy, nobody in a row. Plus a 3-4 s clip of the pigeon talking the first line with sound (frames 0-125 at PCT 50 are enough to test, 75 to send). Look at both closely, send them, ask if the faces are right (the user makes the final call on the design). That question blocks the shots; plan, sound effects and cuts can be done meanwhile.
6. After the yes: plan + `AGENT_BRIEF.md` (model: `V/out/pigeon-02/AGENT_BRIEF.md`), about 24 shots, 6 build agents in worktrees, 8 cloud helpers on claude/frames-a..h at PCT=75 SPP=16 (`V/HELPERS.md`), sfx, assemble, `CRF=20 STYLE=slight python3 scripts/subtitles.py`, checks, send, STATUS + KNOWLEDGE, one merge to main, archive helpers.
## Waiting on the user
Nothing yet, carry on; the next question is the one in step 5.
## Decisions
- Design 1 (clay) chosen; designs 2 and 3 and three "worse render" looks (pixels, old game, flat) turned down. Photo world, light, camera quality stay as in pigeon-02. Never grain or blur.
- Bodies and heads are real 3D now (not the flat relief of pigeon-01/02): heads can turn, any camera angle works, no flicker from fixed topology. Bodies must still LOOK like design 1.
- Swearing stays as the user wrote it; told: two F-words, the first in the opening seconds, more risk for ads / age limit.
- Clue in shot 1: old man on the bench behind with bread and an EMPTY leash. Loop: last words "back to the dog park" -> first line. The "string" = a leash on the pigeon.
- Old man: full grey beard, warm brown skin; a white shape round the mouth looked like a racist caricature, never again. Keep every person kind and dignified.
- Human mouths move only when they talk ("Good boy": 19.82-20.4 s and 50.84-51.4 s); the pigeon's beak follows `mouth.json` whenever his face is in view.
## User rules said in this chat
none new; earlier ones are in `V/PIGEON.md`.
## Files that matter
`V/pigeon2d/clay.py` (cast kit; `WHO` people, `DOG` breeds), `D/blender/facetest.py`, `D/blender/designs.py` (body shapes, colours), `V/scripts/mouth_curve.py`, `V/pigeon2d/relief.py` (`world`, `aim`, `rod`), `V/out/pigeon-02/blender/world.py` (`box`, `cyl`, `lamp`, `hand` IK, `run`), `V/scripts/lead_pull.sh`, `V/blender/render_queue.sh`, `V/blender/mix_sfx.py`.
## Still running
Nothing. No helpers, no reminders.
## Traps
- ElevenLabs key has no forced_alignment right (401); letter times come from `speech_to_text` with `timestamps_granularity='character'`.
- `clay.py` head axes: +x ahead, +y its left, z up, 0 between the eyes, cm (pigeon: unit = head radius). yaw 0 looks right on screen, -90 at the camera. Scales used in the sheet: people .0125, dogs .0135, pigeon .115.
- Heads cost 1-3 s each at st .2: use st .45 for far ones; heads are cached per mouth state (12 steps).
- noon_grass sun: the default lamp `sun=(3.5, 38, -50)` was used; front light looks right, shadows on the grass not checked yet. The ground photo is only true with the camera within about 1 m of the origin at 1.6 m height.
- Never `cd` into an agent's worktree. The first commands of a chat cost a lot: do not print whole world.py files of pigeon-01/02 again, read parts.
- Hand shots to helpers as soon as each agent is accepted. Repo is public.
## How to check it works
Face sheet: eyes sit in the lids, lips closed at open 0, teeth inside the mouth. Picture + clip: beak shut in pauses, open on vowels, offset under 2 frames. Final: 1080x1920, about 65.5 s, about -16 LUFS, no black / frozen / silent parts, `lead_check` clean, 30-picture sheet with captions, faces in close crops.
