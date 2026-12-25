# moose-rave (30 s, 9:16, no voice, no captions) - 2026-12-25
User ask (word for word): "make a 30s video about a rave and have a bunch of fish just flopping to the beat, with a select couple fish dancing with their arms crossed and have chains and glasses on. with a moose chilling on the throne and then he gets up and starts dancing to the beat aswell, I want insanely good dance moves, and have them on the beat of the song German Flow-biz"
## Stands
- Done: `blender/` kit (rk.py tubes + IK, cast.py moose / cool fish / floppers, moves.py dances as functions of the beat, world.py fish market rave, render.py stills). Every move seen in stills at 3-4 phases; motion not watched as video yet.
- Done: `scripts/beat_find.py` (tested on 4 made-up beats: tempo within .01 bpm, phase within 15 ms).
- Look approved 2026-12-25 ("yes but make the rave room cooler please"): added shark tank, neon hexagon tunnel (light runs down it once a beat), fire jets every 2nd beat (`World.wild`); new pictures sent, build on without another look gate.
- Song came 2026-12-25 as a 10.75 s phone recording. Beat: 84.9 bpm, one beat = 0.7066 s, half beat = 0.353 s (170 bpm). Grid 0.08 + 0.7066 k fits the measured hits (`beats_raw.json`: .784 1.492 2.2 3.611 4.319 5.021 6.432 7.14 7.843) within .02 s. `beats.json` "drop" means nothing here (level is even).
- 2026-12-25 part 3: `blender/show.py` (time line, camera punch, `check`, `sheet`, `anim`), rules in `CONTRACT.md`. Shots by 6 agents: q1 (0-7), q2 (7-14), q4 (22-29), q6 (37-42.5) looked at, approved, merged. q3 (14-22) and q5 (29-37) still with their agents.
- Frames: `render_range.sh lo hi` (frames f_0000..f_0719 in `renders/tmp/shot01`). 8 cloud helpers "moose-rave render a..h" (branches `claude/frames-a..h`) started 07:07 UTC: a 0-40, b 41-81, c 82-122, d 123-163, e 164-204, f 205-236 + 627-636, g 637-678, h 679-719. This machine has 154.
## Next
1. Not given out yet: q4 = 373-491 (ready, commit e793cb0 or newer), q3 = 237-372, q5 = 492-626 (after their review). Give about 15-20 frames to each helper that reports, with send_message ("range lo hi").
2. Collect: `bash scripts/fetch_frames.sh out/moose-rave claude/frames-a` (.. h), count 720, contact sheets, then a silent mp4 1080x1920 24 fps with ffmpeg, send it, tell the user: line up the first frame with a beat. One merge to main.
## Stills
`python render.py -- <dir> 30 8 hook@0.45,party@4.0,m_run@0.33,f_kick@0` (name@beat; QUICK=1 = few floppers)
