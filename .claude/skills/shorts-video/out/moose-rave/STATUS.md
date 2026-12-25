# moose-rave (30 s, 9:16, no voice, no captions) - 2026-12-25
User ask (word for word): "make a 30s video about a rave and have a bunch of fish just flopping to the beat, with a select couple fish dancing with their arms crossed and have chains and glasses on. with a moose chilling on the throne and then he gets up and starts dancing to the beat aswell, I want insanely good dance moves, and have them on the beat of the song German Flow-biz"
## Stands
- Done: `blender/` kit (rk.py tubes + IK, cast.py moose / cool fish / floppers, moves.py dances as functions of the beat, world.py fish market rave, render.py stills). Every move seen in stills at 3-4 phases; motion not watched as video yet.
- Done: `scripts/beat_find.py` (tested on 4 made-up beats: tempo within .01 bpm, phase within 15 ms).
- Look approved 2026-12-25 ("yes but make the rave room cooler please"): added shark tank, neon hexagon tunnel (light runs down it once a beat), fire jets every 2nd beat (`World.wild`); new pictures sent, build on without another look gate.
- WAITING ON THE USER: only the song file (not findable or downloadable).
## Next
1. `python3 scripts/beat_find.py <song> out/moose-rave/beats.json <start> 31`; pick the 30 s so the drop lands at about 9 s. Check beats by ear-free test: clicks over the song, onset peaks.
2. Write `show.py`: b(t) = (t - first) * bpm / 60 (half time over ~150 bpm), cuts ON beats. Plan: wide crowd + king chilling | floppers close | cool fish f_rock, f_low | king m_sit nods | drop: m_perk -> m_stand -> walks down | m_bounce, m_run (3/4 camera) | fish f_kick, f_shuf | m_wave | m_floss | m_hits | m_spin -> m_headspin | all together, m_freeze on the last beat.
3. Keep floppers out from under dancing feet (`floor_spots(keep=)`), look at every shot, render 75% / 16+ spp on the helpers (about 1 min a frame on this machine), song as the sound.
## Stills
`python render.py -- <dir> 30 8 hook@0.45,party@4.0,m_run@0.33,f_kick@0` (name@beat; QUICK=1 = few floppers)
