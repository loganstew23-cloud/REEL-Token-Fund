# Pigeon 03 status
- 2026-12-28 idea 4 (dog park) picked, script draft 2 taken as go (`script.md`). First line = a slight yell.
- Voice DONE: user "voice 1 is good" -> `voice.mp3` (65.5 s; first line +2 dB).
- Look: photo world, light, camera stay as in pigeon-02; only people + animals get a cruder design ("i'll make the final call"). Three designs in `pics/design_choice.jpg`, code `blender/designs.py` (DES=blob 1, wonky 2, kid 3 = lead's pick; run writes to pigeon-02/renders/tmp/still).
- Old man: full grey beard, never a white shape round the mouth.
- 2026-12-28 user chose design 1 (clay) with changes: "I like 1, just change the faces, make the faces more realistic and in sync with the voice, show the movement on the mouth. Make sure you have multiple dogs n shit so it looks like an active dog park".
- 2026-12-28 Park = `noon_grass`, home = `anniversary_lounge` (green couches). `words.json`, `chars.json`, `mouth.json` DONE (`scripts/mouth_curve.py`).
- 2026-12-28 Heads v1 built in `pigeon2d/clay.py`: 5 people, 7 dogs, pigeon, all with a mouth that opens; seen in `pics/faces_v1.jpg` (sheet: `blender/facetest.py h|d|p`). NOT yet shown to the user. No bodies, no world.py yet.
- NEXT: hair and ear fixes, clay bodies, park scene, one picture + talking clip to the user (list in `.claude/HANDOFF.md`).
