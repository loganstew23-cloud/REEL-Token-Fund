# Handoff, 2026-12-24: PIGEON series
## Goal
New series: a pigeon watches people do weird things and explains them like a bird. Real-looking 3D world, half-flat (2.5D) low-poly characters. Last requests, word for word: "Just make the faces a little more detailed, please, and I think that's good. And then we'll look at some animation, some movements, in the future, or actually just after this." then "Faces look a little creepy. I don't like the random, like, blocks. Like, look at the side of the cheek, for example, or the eye. Like, it's very thick. I don't know why it's like that. Please fix that."
LATEST request, after seeing faces v3 (word for word): "Okay, nice. Just make him look more relevant to 2026. Make him look cool and shit. The characters. I don't know why I keep saying him. Them. It's them." So: faces v3 are fine; the PEOPLE need modern, cool 2026 looks. The pigeon stays as it is.
## Where it stands
- Done, checked in close-up: faces v3 (`pics/faces_v3.jpg`, `pics/look_v3.jpg` in `.claude/skills/shorts-video/out/pigeon-01/`), sent to the user.
- Written, NOT checked: movement (`look.py` anim mode), depth freezing between frames (`DEPTH` in `relief.py`).
- Not started: voice, shots.json, other shots, sound. Branch `claude/trusting-babbage-rgtu8k`.
## Next step
0. FIRST: restyle the people in `pigeon2d/folk.py` (`WHO`, `HAIR`, new part shapes in `folk()`), own designs, no brand logos. Ideas (check current street style with a quick WebSearch): shouter = silver fox, zip hoodie under open puffer vest, wide cargo trousers, chunky trainers, wireless earbud, slim modern phone; lady = oversized leather or varsity jacket, wide-leg jeans, sleek hair with claw clip or bangs, slim tinted glasses, crossbody bag, thick-soled trainers; hugger = textured crop / fade haircut, boxy hoodie, baggy jeans, big over-ear headphones, chain; tall = long oversized technical coat, bucket hat or hood, dark visor glasses with the orange eyes showing, pink bird feet kept; dog = small puffer vest. Baggy shapes need new trouser, shoe and torso outlines, not only colours. Look at each close up with FACE=, then a whole picture; send it, then go on with the movement test below without waiting.
1. New machine setup: `/opt/bpy/bin/python -m pip install shapely scipy`; `cd .claude/skills/shorts-video && python3 scripts/ph_raw.py --res 1k model:street_lamp_01 model:utility_box_01`; photo world: get `https://api.polyhaven.com/files/piazza_bologni`, download its `hdri.8k.hdr.url` to `~/.cache/ph/hdri/piazza_bologni_8k.hdr` (103 MB).
2. 4 s movement test: in `out/pigeon-01`: 2 or 3 processes side by side, in the background, e.g. `/opt/bpy/bin/python look.py -- /tmp/mv 50 12 0 anim 0 96 2` and `... anim 1 96 2` (out dir, pct, samples, t, anim, first, last, step). Look at 4 frames first: slabs flickering, leash off the hand, feet. Then ffmpeg 24 fps -> mp4, watch a contact sheet, send with SendUserFile.
3. Show script draft 2 (`script.md`) with it and ask for a yes on movement + script. After that build to the end without asking.
## Waiting on the user
Nothing: do step 0, send the picture, carry on.
## Decisions
- Pigeon approved: "I like the look of the pigeon". People: `folk.py` style `real` ("I like that look of the extra characters a lot better"). `giant` and `blank` styles exist, not chosen.
- No to: shawarma ("I don't want a shawarma in the video. This is just a style"), pure 2D ("I still want this as a 3D video"), blocky people ("make him look different"), slab faces ("creepy", "very thick").
- Square `piazza_bologni`, YAW 68: no shop words in view.
## User rules said in this chat
All in `.claude/skills/shorts-video/PIGEON.md`.
## Files that matter
`.claude/skills/shorts-video/PIGEON.md` style rules · `pigeon2d/{lp2d,cast,folk,relief}.py` kit · `out/pigeon-01/{look.py,script.md,STATUS.md}`
## Still running
none
## Traps
- cdn.polyhaven.com is blocked, not needed: dl.polyhaven.org (urls from the API) works.
- Face pieces must be drawn with `decal=True` (painted on the skin); without it each one becomes a thick block. Only nose and ear stand out.
- Keep the number of drawn parts the same in every frame (mouth above .15, lid never crossing .8), or the frozen depths go to the wrong part.
- `~/.cache/ph` and /tmp die with the machine. `pics/` holds jpgs only, added with `git add -f`.
## How to check it works
`FACE=.17,6.0,1.45 /opt/bpy/bin/python look.py -- /tmp/f.png 38 14 0.5` = close-up of the lady in 15 s; `look.py -- /tmp/a.png 75 20 0.5` = whole picture in about 40 s. Good = like `pics/look_v3.jpg`.
