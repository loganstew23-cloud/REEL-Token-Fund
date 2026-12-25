# MOOSE RAVE: contract for the shot files q1.py .. q6.py
Video: 30 s, 9:16, 24 fps, 720 frames, NO sound, NO text. User's words: "a bunch of fish just flopping to the beat, with a select couple fish dancing with their arms crossed and have chains and glasses on. with a moose chilling on the throne and then he gets up and starts dancing to the beat aswell, I want insanely good dance moves" / "just make the dancing to the beat ... add some camera effect/shake on each beat to make the dances show that they are on beat and pop out more" / "Like the dance should be synced to the beat".
## Beat
Time is the beat number b (float); 1 beat = .7066 s = 17 frames, frame 0 = beat 0. Everything is a pure function of b (no state between frames, no unseeded random: 9 machines render slices).
Every hit must LAND on a whole beat (feet and small moves may also hit half beats): fastest just before, extreme pose AT the beat, then settle or hold. Never late, never floating in even speed. 85 bpm is slow: footwork runs at double speed (`m_run(2*b)`, `f_kick(2*b)`), big hits, head nods and dips on each beat.
## Shot file
`from show import *`, then functions `fn(S, b, u)` (b = beat of the show, u = beats since the shot began) that place everybody and return `(camera xyz, look-at xyz, lens[, roll])`, and `SHOTS = [(b0, b1, fn), ...]`. Cuts only on whole beats, inside your own range. Read `show.py` (class Show: moose, fish, floppers, spot, S.W.key / S.W.low lights), `moves.py`, `cast.py` (Biped.solve = meaning of the pose numbers), example in `q1.py`.
The camera punch (zoom, roll kick, shake), flash and colour split come from `show.py` by themselves: your camera only needs a smooth base move. `S.punch = 1.3` makes a special moment bigger.
You may write new moves in your own qN.py (better dance than the kit is welcome: footwork, levels, isolations, freezes). Edit no shared file; report a kit bug to the lead with the fix.
## Stage
Floor z 0. Camera side -Y (moose and fish face -Y). Throne seat place `TH` = (0, 3.62, .9): `m_sit`, `m_perk`. Dais steps, tops z .9 / .6 / .3, front edges about y 3.1 / 2.65 / 2.2; the moose dances at about (0, .2, 0). Speakers x +-3.35 y 5.2, crates x +-3.3 y 2.6 and x +-4.65 y 0, fire jets x +-2.15 / 2.65 y 2.7 / 2.2, side walls x +-7. Moose 3 m tall with antlers (head z 2.4), cool fish 1.7 m. Fish: 0 Sal orange, 1 Blu blue, 2 Gre green.
## Who has what
| file | beats | shots |
|---|---|---|
| q1 | 0-7 | 0-4 HOOK wide: crowd flops, 3 cool fish rock, king chills on the throne (strong from frame 0) · 4-7 floppers low and close, slaps on the beat |
| q2 | 7-14 | 7-11 cool fish in front: `f_rock`, `f_low`, tough and cool, arms crossed · 11-14 king on the throne close: nods, foot and fingers tap, something wakes up in him on 13 |
| q3 | 14-22 | 14-18 `m_perk` -> stands up -> walks down the 3 steps on the beat with swagger (feet really ON the steps, planted, not sliding) to (0, .2, 0) · 18-22 `m_bounce` into running man, 3/4 camera |
| q4 | 22-29 | 22-25 cool fish squat kicks `f_kick(2*b)` and shuffle · 25-29 moose arm wave `m_wave`, then hits `m_hits` |
| q5 | 29-37 | 29-32 floss · 32-37 heel spin -> drop -> headspin on the antlers (about 1 turn a beat), the wildest moment |
| q6 | 37-42.5 | everybody together in sync, moose in front, biggest energy, final `m_freeze` pose hit exactly on beat 42 and held (still alive: small nod, lights) |
Shots from beat 18 on show the moose OFF the throne; the throne is empty then. Fish keep their arms crossed always. Glasses and chains stay on.
## Must be true
- Faces of whoever the shot is about are in frame, unhidden, readable, all the time, also at the punch (it zooms 7 %): leave a margin. No laser, beam, flopper or antler in front of the face.
- Floppers never under or inside dancing feet / bodies: use `keep`. Nobody inside a crate, step or speaker.
- Planted feet stay planted, no foot under the floor, no jumps between frames at blends, no limb through the body, elbows bend the right way, no loose or stretched parts.
- Each shot looks different from the next one (size, height, angle).
## Check (one Blender at a time, RTHREADS=2)
`cd out/moose-rave/blender && RTHREADS=2 /opt/bpy/bin/python show.py -- check 7 14` (numbers) and `... show.py -- sheet 7 9 <abs scratch>/a.jpg 2 25 4` (contact sheet, about 3 s a frame; step 1 for fast parts). READ the sheets: judge the MOTION from frame to frame, fix, look again; then 3-4 stills at 50 % 10 spp (`sheet 8 8.05 x.jpg 1 50 10`) for flaws. Never run `anim`.
