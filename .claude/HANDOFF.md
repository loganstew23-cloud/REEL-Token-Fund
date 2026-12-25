# Handoff, 2026-12-25: after MOOSE RAVE and the grater hat photo (part 4)
## Goal
Both jobs of this chat are delivered; the new chat waits for the user's next wish.
1. MOOSE RAVE, 30 s silent rave video on the beat (`.claude/skills/shorts-video/out/moose-rave/STATUS.md`).
2. Photo edit. Last request, word for word: "Put a bears cheese grader had on top of her head grading the packers cheese".
## Where it stands
- MOOSE RAVE: done and sent (30.0 s, 1080x1920, 24 fps, 720 frames, no audio), merged to `main` at 89efd55. Checked as still pictures and with a frame-difference check (all peaks on whole beats). Not tested with the user's full song.
- Photo: a Bears cheese grater was set on the cheese hat, sent as a PNG (1086x1718; 270 px of wall added on top to make room). Looked at in full and close up. No answer from the user yet.
- Branch `claude/dreamy-newton-9x7139`; the commit with this file is the last one.
## Next step
Nothing to do until the user writes. Then:
- Change to the photo: ask the user to attach the photo again (it is private, never put it in this public repo). Then in a scratch folder with the three scripts of `.claude/skills/shorts-video/out/grater-hat/`: `python logo.py`; `python g.py -- $PWD` (about 1-2 min, prints ANCHOR 300 396); `python comp.py 300 396 <photo>` -> `out.png`, all with `/opt/bpy/bin/python`.
- Change to the video: fix `qN.py`, redo those frames, encode again (STATUS.md, KNOWLEDGE.md).
## Waiting on the user
Nothing open. Greet in 3 short lines and stop.
## Decisions
- Video: no audio, narration, subtitles or text (user adds the song). First frame = a beat, 84.9 bpm.
- Photo: only the hat was added; face, body and clothes untouched. Bears logo is drawn by `logo.py`, not an official file.
## User rules said in this chat
none new
## Files that matter
- `.claude/skills/shorts-video/out/grater-hat/g.py` (3D grater + cheese shreds), `logo.py`, `comp.py` (adds wall on top, sets grater and shreds on the photo)
- `.claude/skills/shorts-video/out/moose-rave/STATUS.md`
## Still running
Nothing. No scheduled tasks, no PRs. The 8 moose-rave render helpers are finished or told to stop.
## Traps
- New machine: `/opt/bpy/bin/python` missing -> `bash .claude/skills/shorts-video/scripts/setup_blender.sh`, then `/opt/bpy/bin/python -m pip install pillow`.
- The mp4 and the PNG are not in the repo: the copies sent in the old chat are the ones that last. Video frames are on `claude/frames-a..h`.
- `comp.py` numbers (hat edge, tilt 28.2 deg, wall columns) fit only that one photo.
## How to check it works
Look at the picture in full and at a crop of the hat: both team logos readable, grater base hidden behind the cheese edge, no seam in the wall.
