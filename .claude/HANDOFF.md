# Handoff, 2026-12-28: Pigeon 03 "The Dog Park" (part 13 -> 14)
## Goal
Build and send the third PIGEON Short. User's messages in order, word for word:
- "New pigeon video"
- "4. But call them dogs please like they are not wolves, even if the pigeon would think so. Also make the hook about a big fluffy dog trying to attack the pigeo, "So today i'm chillin at the dog park, and some big fat fluffy fucker comes chasin my shit" Then add off that"
- (script shown, asked "Build it like this?") "Also make the starting phrase a slight yell, or like an exclaimed statement"
- "But make the look a little worse looking, i fear that the past ones looked TOO good to where it didn't look great you know?" / "yes i'll make the final call"
- "okay so i want to keep everything else, but only change the design of the characters and animals ya know?" / "Also voice 1 is good"
- (three designs shown) "I like 1, just change the faces, make the faces more realistic and in sync with the voice, show the movement on the mouth. Make sure you have multiple dogs n shit so it looks like an active dog park"
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-03`.
- Done: script (`D/script.md`, the "yes" to it is taken from the user's "Also ..." answer), voice (`D/voice.mp3`, 65.5 s, user chose take 1; every word checked by transcription).
- Done as a rough test only: clay figures of pigeon, fluffy dog, old man = `D/blender/designs.py`, `DES=blob` (picture 1 in `D/pics/design_choice.jpg`).
- Not started: realistic faces, mouth sync, more dogs, park world, plan, shots, sound, video.
- Pigeon 02 and Lost Things are delivered and on main; no feedback on them yet.
## Next step
1. Read `V/PIGEON.md`, `D/STATUS.md`, `D/script.md`, `V/HELPERS.md`, `V/out/pigeon-02/AGENT_BRIEF.md` (model for the brief), `V/out/pigeon-02/blender/world.py`, `D/blender/designs.py`; look at `D/pics/design_choice.jpg`.
2. Setup if the machine is new: `cd V && bash scripts/pigeon_setup.sh urban_street_01` + `pip install elevenlabs`.
3. Choose a grass park photo world (1k previews from `https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/<name>_1k.hdr`, list `https://api.polyhaven.com/assets?t=hdris`; no cars, no signs, open lawn, trees, a path) and a living room for the end. New places only.
4. `D/words.json` = word times (call `speech_to_text.convert(model_id='scribe_v1', timestamps_granularity='word')` through `scripts/eleven.py` `client()`), and `D/mouth.json` = one beak opening 0..1 per 24 fps frame: loudness of voice.mp3 (high-passed, smoothed over about 60 ms), forced shut in the gaps between words and on m / b / p. The narrator is the pigeon: his beak follows it whenever his face is in view. Humans move their mouth only when they talk ("Good boy": lines at about 19.8 and 50.8 s).
5. Build the cast in `D/blender/` (own `world.py` that runs pigeon-02's as pigeon-02's runs pigeon-01's): lumpy simple clay bodies as in design 1, but REAL faces: proper eyes with lids, iris, wet highlight, brows, nose, lips, teeth, tongue; pigeon with his half-shut orange eye, real beak with cere and a lower beak that opens; dogs with real muzzles. At least 6 dogs of different kinds (big white fluffy one = the star, ugly little one in a sweater in a stroller, sausage dog, bulldog, poodle, spotted one), each busy. Owners too.
6. Make ONE full-size picture of the busy park with the new faces + a 3-4 s clip of the pigeon talking the first line with sound, look at both closely, send them, and ask if the faces are right (the user makes the final call on the design). This question blocks the build of the shots; plan, sound effects and cuts can be done meanwhile.
7. After the yes: plan + `AGENT_BRIEF.md`, about 24 shots, 6 build agents in worktrees, 8 cloud helpers on claude/frames-a..h at PCT=75 SPP=16, sfx, assemble, `CRF=20 STYLE=slight python3 scripts/subtitles.py`, checks, send, STATUS + KNOWLEDGE, one merge to main, archive helpers.
## Waiting on the user
Nothing yet; the next question is the one in step 6.
## Decisions
- Design 1 (clay) chosen; designs 2 and 3 and three "worse render" looks (pixels, old game, flat) turned down. Photo world, light, camera quality stay as in pigeon-02. Never grain or blur.
- Swearing stays as the user wrote it; told: two F-words, the first in the opening seconds, more risk for ads / age limit.
- Clue in shot 1: old man on the bench behind with bread and an EMPTY leash. Loop: last words "back to the dog park" -> first line. The "string" = a leash on the pigeon.
- Old man: full grey beard, warm brown skin; a white shape round the mouth looked like a racist caricature, never again. Keep every person kind and dignified.
## User rules said in this chat
Dogs are called dogs, design, talking beak, busy places: saved in `V/PIGEON.md`.
## Files that matter
`V/out/pigeon-02/blender/world.py` (`_lit`, `lamp`, `box`, `hand` arm IK, `person`, `hero`), kits `kit_p1..p6.py` there, `V/pigeon2d/relief.py` (`Fig`), `V/scripts/lead_pull.sh`, `V/blender/render_queue.sh`, `V/blender/mix_sfx.py`.
## Still running
Nothing. All helpers of pigeon-02 are archived. `create_session` for helpers worked in this chat; prompt in HELPERS.md (add `bash scripts/pigeon_setup.sh <hdris>` as step 2).
## Traps
- `designs.py` imports pigeon-02's world, so its pictures land in `V/out/pigeon-02/renders/tmp/still/`. An own world.py in `D/blender` fixes that.
- design 1 has very long thin facets (rings=5 on long limbs): use rings 2-3 there. `mesh()` without `key` finds depth new every frame: use keys as in pigeon-02 or parts flicker; mouth shapes that change need `decal=True` or a fixed part count.
- The nose polygon of the test man cuts into his eye: build the face new, do not patch it.
- Never `cd` into an agent's worktree. The context watcher does not run in cloud sessions started in /home/user: measure at every milestone (this chat reached 470k unseen).
- Hand shots to helpers as soon as each agent is accepted. Repo is public.
## How to check it works
Picture + clip: beak shut in pauses, open on vowels, offset under 2 frames. Final: 1080x1920, about 65.5 s, about -16 LUFS, no black / frozen / silent parts, `lead_check` clean, 30-picture sheet with captions, faces in close crops.
