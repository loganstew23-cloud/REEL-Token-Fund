# Handoff, 2026-12-25: MOOSE RAVE (part 2)
## Goal
30 s, 9:16 rave video: a crowd of fish flopping on the beat, a few cool fish dancing with arms crossed (chains, glasses), a moose chilling on a throne who then gets up and dances with "insanely good dance moves", all on the beat of "German Flow" by biz.
Last requests, word for word: "Make it to that beat, I don't need any audio in this video , no narration, and no subtitles , just make the dancing to the beat, And i'll add the audio on my own. and add some camera effect/shake on each beat  to make the dances show that they are on beat and pop out more" and then "Like the dance should be synced to the beat".
First request in full: `out/moose-rave/STATUS.md` (all `out/` paths are in `.claude/skills/shorts-video/`).
## Where it stands
- Done, checked in stills: the kit `out/moose-rave/blender/`: `rk.py`, `cast.py`, `moves.py` (dances as functions of the beat number b), `world.py` (`World.beat(b)` drives floor, EQ, beams, hexagon tunnel, sharks, fire), `render.py` (stills only). Look approved, room made "cooler" on request (shark tank, neon tunnel, fire); the user did not object to the new pictures `renders/look_*.jpg`.
- Beat measured: 84.9 bpm, beat = 0.7066 s, half beat = 0.353 s (170 bpm). Evidence in STATUS.md.
- NOT seen yet: any move in motion. NOT started: `show.py` (time line, cuts, cameras, camera punch), the 720 frames, the mp4. `render.py` has no `anim` mode although its docstring says so.
- Branch `claude/dreamy-newton-9x7139`.
## Next step
1. New machine: if `/opt/bpy/bin/python` is missing run `bash .claude/skills/shorts-video/scripts/setup_blender.sh`; `/opt/bpy/bin/python -m pip install pillow`.
2. Write `out/moose-rave/blender/show.py`: b(t) = t / 0.7066, so frame 0 IS beat 0 (the user lays the sound over it: first frame on a beat). 24 fps, 720 frames = 30 s = 42.5 beats. Beat hits fall between frames: evaluate poses at the exact b(t), and let the move ARRIVE on the beat, never after it (check: speed peaks just before the beat, pose extreme at the frame nearest to it).
   Tempo: 85 bpm is slow for footwork. Big hits (bounce, head nod, camera, lights, floppers' slap) on every beat; feet and floss on half beats (`m_run(2*b)`, `f_kick(2*b)`), headspin about 1 turn per beat.
   Cuts only ON beats. Plan (beats): 0-4 wide, crowd flops, king chills | 4-7 floppers close and low | 7-11 cool fish `f_rock`, `f_low` | 11-14 king close `m_sit`, nods | 14-18 `m_perk` -> `m_stand` -> walks down the 3 steps (needs a real step-down walk, feet on the steps, z .9/.6/.3/0) | 18-22 `m_bounce` into `m_run`, 3/4 camera | 22-25 fish `f_kick`, `f_shuf` | 25-29 `m_wave` + `m_hits` | 29-32 `m_floss` | 32-37 `m_spin` -> drop -> `m_headspin` | 37-42.5 everybody together, `m_freeze` on beat 42.
3. Camera effect on every beat (the user asked for it): zoom punch (lens or dolly in 5-8 %) + small roll kick alternating left/right + short decaying shake (about .2 s), strongest on beats 1 of 4 and at move changes; light flash and a slight colour split in post are fine. Fully settled before the next beat; faces must stay in frame and readable.
4. Floppers kept out from under dancing feet (`floor_spots(keep=)` in render.py). Hook must be strong in the first second.
5. Watch the motion before the full render: low-res clip per shot (20-30 %, 6 spp, `QUICK=1` = few floppers), read contact sheets of consecutive frames, check foot sliding, clipping, jumps at blends. For own checking only: never send a draft-quality video to the user.
6. CLAUDE.md asks for 6 `shorts-render` agents for shots and 8 cloud helpers for frames (`RENDER.md`, `HELPERS.md`). One frame at 75 % / 18 spp took about 1 min on this machine, so 720 frames want the helpers (branches `claude/frames-a..`). Final: PCT=75 SPP>=16, motion blur off, output 1080x1920.
7. Encode a SILENT mp4 (no audio track, no subtitles, no text), check length and beat positions, send it, merge once to main.
## Waiting on the user
Nothing, carry on to the finished video.
## Decisions
- No audio, narration or subtitles in the video: the user adds the sound.
- The user confirmed the look ("yes but make the rave room cooler please"); no more look gate.
- Neon fish-bone sign scaled to nothing: it hid the sharks.
- The recording may not start at the true start of the sound, so tell the user at delivery: line up the first frame with a beat.
## User rules said in this chat
none new
## Files that matter
`out/moose-rave/STATUS.md`, `out/moose-rave/blender/*.py`, `out/moose-rave/beats_raw.json` (measured hits), `scripts/beat_find.py`. The song recording itself is not in the repo (public repo, copyrighted): not needed any more.
## Still running
none
## Traps
- `matrix_world` is set directly by `frame()`; objects with it must not have a moving parent.
- One-line code: a `#` comment in the middle eats the rest of the line.
- Fire is clear only on the beat (`f4 < .5`); beams must not cross the king's face.
- Nostrils looked like eyes: keep them small. Torso bottom must stay pants colour or it looks like a leotard.
## How to check it works
`cd out/moose-rave/blender && /opt/bpy/bin/python render.py -- /tmp/x 40 10 hook@0.15,party@6.2,m_run@0.33,f_kick@0` gives 4 jpgs like `renders/look_*.jpg` in about a minute.
