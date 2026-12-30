# PIGEON style (user, 2026-12-24)
A pigeon watches humans do weird things and explains them the way a bird would. Every video has this shape.
Picture: a REAL-looking 3D world (photo square, scanned props, real sun) with half-flat (2.5D) low-poly characters in it. No shawarma, no food kiosk: the user only named that game to describe a feeling.

## Always
- Hero = the same pigeon (`cast.pigeon`), approved by the user: half-shut orange eye, messy head feathers, green and violet neck. He tells the story as "I".
- Humans and animals = `folk.py`, drawn like the pigeon (soft outlines, fine facets, natural colours). Style `real` is the approved one. Faces: detailed but flat on the skin (`decal=True`), never thick blocks (user: "creepy"). Never `cast.human` (blocky, bug eyes: turned down), no stick men, no blocky.py, no sets from older videos. New place every video.
- People wear loud 2026 streetwear that pops ("like a spider hoodie"): big prints (`print=` flame, web, moto), own designs, no real brand or logo.
- Extras live their own lives: walk, look away, do their own odd thing. Never a row of people standing and facing the same way (user: "just standing there doing nothing watchin him"). Only the person the line is about gets the focus.
- Hands really touch what they hold, no stiff straight arms, nobody inside a prop or over another person (user's main worry: check stills over the whole shot).
- Subtitles always: "slight but noticable" = small, clean, clear, lower part, not over faces.
- Voice (user, 2026-12-24): Black American narrator, talks that way, hood references (the block, unc, the plug, the cookout), funny. The joke is always his bird brain getting humans wrong, told with full confidence; warm neighbourhood comedy, never a joke AT Black people, no slurs.
- Voice sound (user, 2026-12-30): exactly like pigeon-03 (dog park): plain take + `scripts/voice_like.py`, NEVER `voice_clear.py` ("It sounds all muffled").
- Swear words and current slang, on purpose (user, 2026-12-28: "I need swear words, relevant language"). Still no slurs.
- Dogs are called dogs, never "wolf" (user, 2026-12-28: "call them dogs please like they are not wolves, even if the pigeon would think so").
- He never understands. Each human thing gets a wrong but sensible BIRD reason (food, flock, nest, who is in charge). He never jokes on purpose.
- Shape: hook (odd human) -> who he is -> 3-4 weird humans, each odder -> one who is really wrong -> he follows -> twist -> last line loops into the hook. Plant the twist in shot 1.
- Bird acting: head moves in snaps (about .12 s), body still, head bobs on each step.

## Build (`pigeon2d/`)
- `lp2d.py` triangle shapes · `cast.py` pigeon · `folk.py` people + dog · `relief.py` turns the drawing into thick figures in Blender, plus `world()` (Poly Haven photo world, its own pavement as ground with shadows), `model()` scans, `aim()` camera. Model scene: `out/pigeon-01/look.py`.
- Setup: `/opt/bpy/bin/python -m pip install shapely scipy`; 8k photo world: file `piazza_bologni` -> `~/.cache/ph/hdri/piazza_bologni_8k.hdr` (Poly Haven API, `hdri.8k.hdr`); props with `scripts/ph_raw.py`.
- Keep the camera within about 1 m of the origin, 1.6 m high: the photo ground is only true from there. Turn the photo (YAW) so no shop words show.
- `clip.py` + `lp2d.Canvas` = pure 2D version; not the current look.
- LOOK from pigeon-03 on (user, 2026-12-28): "make the look a little worse looking, i fear that the past ones looked TOO good to where it didn't look great", then "i want to keep everything else, but only change the design of the characters and animals": photo world, light and camera stay, people + animals get a cruder, dumber design. The user makes the final call on it.
- DESIGN chosen (user, 2026-12-28): "I like 1 [clay, `out/pigeon-03/pics/design_choice.jpg`], just change the faces, make the faces more realistic and in sync with the voice, show the movement on the mouth. Make sure you have multiple dogs n shit so it looks like an active dog park". So: simple lumpy clay bodies, realistic detailed faces, and the pigeon's beak MOVES with the narration whenever his face is in view (replaces "beak shut"). Places are busy: many dogs of different kinds, each doing its own thing.
- Working (user, 2026-12-28, after a stop to ask about a test clip while they slept: "i thought you were making ot while i was asleep"): once an idea and look are picked, keep building to the full video; send tests along the way, do not wait for an answer.
- LOOK IS FINAL (user, 2026-12-28, on the finished pigeon-03): "Good, Keep it looking like that". Clay bodies + sculpted realistic faces + beak that talks + photo world + busy places, exactly as `out/pigeon-03` (`pigeon2d/clay.py`, `pigeon2d/claybody.py`, `out/pigeon-03/blender/world.py`). Do not offer design choices again. No design tests to the user before the finished video.
- Faster next time (pigeon-03): shots from `AGENT_BRIEF.md` table -> 6 build agents (45 min) -> 8 render helpers (75 min) -> `assemble.py` + `subtitles.py`. Copy `out/pigeon-03/AGENT_BRIEF.md`, `world.py`, and useful kits (`kit_r1..r6.py`).
