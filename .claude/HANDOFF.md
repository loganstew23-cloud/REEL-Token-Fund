# Handoff: The Phone, realistic stickman motivation Short, 2026-12-24

## 1. Goal
A finished vertical Short (9:16, 1080x1920, 24 fps), slug `the-phone`. One building cut open: TOP flat = a pale stickman who builds a robot every night in a navy blueprint room; BOTTOM flat = the same man, who scrolls on his phone in the dark. Last request, word for word: **"Ok so don't ask me for approval for anything, i expect to see a finished video in the morning, make your own twist on it, Show a deep advancement in their life"**. Just before it: "I give you permission to make the whole video, have a slight header at the top that says something and also have a little more separation between the two lifestyles, just a little more".

## 2. Where it stands
`S` = `.claude/skills/shorts-video/`, `V` = `S/out/the-phone/`. Branch `claude/nifty-archimedes-8i8tny`.
- Done and checked by eye: the look, `V/renders/look/look.jpg` (day 100; READ IT FIRST). Built by `V/blender/world.py` + `V/blender/look.py`.
- Not started: header, wider gap, story, animation, frames, assembly.
- The cow-king video before this one is delivered (dub reggae music, last sent version): nothing open there.

## 3. Next step
1. Setup on the new machine (about 1 min): `python3 -m venv /opt/bpy && /opt/bpy/bin/pip install -q bpy==5.3.0`. Then in `S`: `python3 scripts/ph_raw.py --res 2k model:sofa_02` and `python3 scripts/ph_raw.py $(for m in television_02 modern_coffee_table_01 hanging_industrial_lamp modern_ceiling_lamp_01 wooden_stool_01 metal_toolbox trashbag cardboard_box_01 can_rusted modified_thermos classic_laptop potted_plant_04 alarm_clock_01 throw_pillows_01; do echo model:$m; done) $(for t in beige_wall_002 grey_plaster_03 concrete_wall_006 dark_wood laminate_floor_02 american_walnut_veneer angli_veneer; do echo tex:$t; done)`. Files land in `~/.cache/ph`.
   Test: `cd V && /opt/bpy/bin/python blender/look.py -- $PWD/renders/look/t.jpg 50 20` (about 30 s on this machine). The full 100% / 28 samples picture took 98 s.
2. Fix the small flaws seen in the look: robot head and one arm are blueprint lines (right), but the chest `plate` is brighter than planned; the bottom room is a little too black (sofa and calendar hard to see, lift the `cold` lamp slightly); top of the frame is a plain navy band (that is where the header goes).
3. Wider gap: raise `SLAB` in `world.py` (now .28; try about .5 to .6), then re-fit the camera (`lens`, `shift_y`, `cam.location` in `scene()`) so both rooms, and a clear band for the header, stay in frame.
4. Header: small, calm, white-blue, in the top band, there for the whole video. Suggested: "Same 2 hours. Every night." Burn it in after the render (ffmpeg or skia), inside the phone-safe area (about 130 px or more from the top).
5. Write the beats (below), a short `CONTRACT.md` + `AGENT_BRIEF.md`, then build and render as `CLAUDE.md` says: 6 `shorts-render` agents write the beats, 8 cloud helpers + the new session render (`S/HELPERS.md`, `S/RENDER.md`; helper prompts need the setup of step 1). Copy the render/resume code from `S/blender/toolkit.py` `render_anim` + `render_queue.sh`; check that they work with this `world.py`, which does not use `toolkit.py`.
6. Assemble, header, checks (section 10), send the mp4 with title + description, commit, push, ONE merge to main, archive helpers.

### Story proposal (Claude's own; the user asked for "your own twist", so improve it freely)
About 36 s, 9 beats of 4 s, hard cuts, the camera nearly still. The calendar card on the wall shows the day; both rooms always show the same day. "Deep advancement" = their whole lives move on, over years.
| Day | TOP: the builder | BOTTOM: the scroller |
|---|---|---|
| 1 | Same bare flat as below. He gets home, puts the phone face down in the toolbox, draws the first white line on the wall. | Identical flat. He drops on the sofa: "just 5 minutes". Screen glow on. |
| 30 | Wall plan done, first foot is real metal. A leg falls apart; he picks it up again. | Same pose, first cans. |
| 100 | Robot half metal (the look picture). | Same pose, more mess, ceiling lamp dead. |
| 365 | The robot's eyes light up, it lifts its hand, he touches it. | He sees the glow through the ceiling crack / a video of the robot on his phone, scrolls on. |
| 1000 | Three robots, a second stickman works beside him: a small company. | A partner stands at the door with a bag, waits, he does not look up, the door closes. |
| 2000 | A bright workshop, a partner and a child; the robot plays with the child. | Hair-thin light, he sits lower, older posture, the plant is dead. |
| 3650 | He sits on the floor and hands the child a pencil: the child draws a first white line on the blueprint wall. | The phone dies. Black screen. In it he sees himself, and a room that never changed. |
| twist | The first robot walks down and holds out the pencil at the bottom door. | He looks at the pencil, stands up, draws one white line on his own black wall: his room starts to turn navy. Calendar: 1. |
The end says "you can start tonight" without words, and loops into the start (day 1).

## 4. Waiting on the user
Nothing, carry on. The user is asleep and said not to ask anything: decide yourself and mention the choices in the final message.

## 5. Decisions
- Two floors one above the other, not left/right: each room gets the full width.
- Palette black, navy, white-blue only: every scanned model goes through `mono()`. No warm light.
- Figures stay plain: no face, no clothes (MOTIVATION rule). Realism comes from light, materials and real scanned furniture.
- Rejected by the user: the boat.
- No voice. Earlier MOTIVATION rule: "no music anywhere", so the main file is silent. Optional second file with soft room sounds is Claude's idea, not asked for.

## 6. User rules said in this chat
For this video: ask nothing, deliver the finished video by morning.

## 7. Files that matter
`V/STATUS.md` (user's words), `V/blender/world.py` (kit, docstring at the top), `V/blender/look.py` (how a scene is put together), `V/renders/look/look.jpg`, `S/scripts/ph_raw.py` (model fetcher), `S/SKILL.md`, `S/RENDER.md`, `S/HELPERS.md`, `CLAUDE.md`, `.claude/KNOWLEDGE.md`.

## 8. Still running
None.

## 9. Traps
- `cdn.polyhaven.com` (previews) is blocked; `api.polyhaven.com` and `dl.polyhaven.org` work.
- `potted_plant_04` etc. arrive in true size; `steel_frame_shelves_01` is far too big, pass `size=`.
- `Stick.key(f, ...)`: limb length is a shape key; pass a frame number to keyframe, `None` for a still. Poses are points in room coordinates (floor z = 0), `side` = towards his left shoulder, `face` = where the feet point.
- `robot(built=n)`: n = number of finished parts (list `PARTS`); it returns the real and ghost objects per part. For a part that turns real on screen you need both versions: today it builds only one of them, so extend it.
- Python name clash: `a` holds the arguments in `look.py`, do not reuse it.
- One scene was fine for memory here with 1 process; measure before running several side by side.
- The new session starts in `/home/user`, so the context watcher is not loaded: check context yourself, hand off at 230k.

## 10. How to check it works
Look at stills of each beat at full size (floating limbs, hands off the tool, feet in the floor, parts through each other, unreadable action at phone size), then the finished file: 1080x1920, 24 fps, length = the beats, no black/frozen/flashing parts except held poses, header readable and not cut off, a contact sheet of 30 pictures that tells the story with no sound.
