# Handoff, 2026-12-25: MOOSE RAVE (part 3)
## Goal
30 s, 9:16, silent rave video: fish flop on the beat, cool fish dance with arms crossed (chains, glasses), a moose king gets off his throne and dances. Last request, word for word: "Make it to that beat, I don't need any audio in this video , no narration, and no subtitles , just make the dancing to the beat, And i'll add the audio on my own. and add some camera effect/shake on each beat  to make the dances show that they are on beat and pop out more" and "Like the dance should be synced to the beat". First request: `out/moose-rave/STATUS.md` (all `out/` and `scripts/` paths are in `.claude/skills/shorts-video/`).
## Where it stands
- All shots built (6 agents), contact sheets looked at by the lead, approved, merged: `out/moose-rave/blender/q1.py`..`q6.py`, time line + camera punch `show.py`. Branch `claude/dreamy-newton-9x7139`, shot code complete at a2363d8.
- All 720 frames given to 8 cloud helpers, rendering since 07:07 UTC. None collected yet. Only one final-quality frame seen (154: very good).
- Not started: collecting, final look at the motion at full quality, mp4.
## Next step
1. New machine: `/opt/bpy/bin/python` missing -> `bash .claude/skills/shorts-video/scripts/setup_blender.sh`, then `/opt/bpy/bin/python -m pip install pillow` (only needed to redo frames).
2. Tell each helper the new session id with send_message ("report to <your session id> from now on"): their "@parent" is the old chat, so without this no report reaches you. Their branches show progress anyway: `git ls-remote origin 'refs/heads/claude/frames-*'`. While waiting, use one `send_later` of about 30 min, no polling.
3. Collect in `.claude/skills/shorts-video`: `for x in a b c d e f g h; do bash scripts/fetch_frames.sh out/moose-rave claude/frames-$x; done`. Frames land in `out/moose-rave/renders/tmp/shot01/f_0000.jpg` .. `f_0719.jpg`, 810x1440. The branches may hold other old videos: the script takes only this one.
4. Need all 720. Look at contact sheets of every 3rd frame (small tiles, PIL) and at every frame round the cuts (beats 4 6 7 9 11 14 18 22 25 27 29 32 35 37 39 40 41; frame = beat x 16.958). Look for: flashes, broken frames, jumps, hidden faces. Fix in qN.py, delete those frames, redo with `render_range.sh lo hi` (here or a helper).
5. Silent mp4: `ffmpeg -framerate 24 -start_number 0 -i f_%04d.jpg -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart -an moose-rave.mp4`. ffprobe: 30.0 s, 24 fps, 1080x1920, no audio stream.
6. Send it with SendUserFile. Tell the user: the first frame is a beat, so lay the song with a beat on the first frame; made for 84.9 bpm. Then one merge to `main` (standing rule, no question), and update STATUS.md + one line in KNOWLEDGE.md.
## Waiting on the user
Nothing, carry on to the finished video.
## Decisions
- No audio, narration, subtitles or text. Look approved ("yes but make the rave room cooler please", done). No more gates.
- Camera punch per beat: zoom 7.5 %, roll kick 2.2 deg left/right, short shake, flash and light colour split; beats 0, 4, 8 .. full, others .72; bigger at beats 13, 27-29, 34, 42.
- Tempo 84.9 bpm, beat .7066 s, frame 0 = beat 0; footwork on half beats.
## User rules said in this chat
none new
## Files that matter
`out/moose-rave/STATUS.md`, `CONTRACT.md` (rules, stage), `blender/show.py` (modes check / sheet / anim), `render_range.sh`.
## Still running
Helpers, sonnet, branch `claude/frames-<letter>`; each renders its three ranges in order and pushes after each:
- a session_01CmyU1pPAXBALGh7Tz7ZPxD: 0-40, 373-404, 237-253
- b session_01CmyU1qxbxnq1q1TjtLE6bg: 41-81, 405-436, 254-270
- c session_01CmyU1nQ2KcnQvydPMFdGTd: 82-122, 437-468, 271-287
- d session_01CmyU1pMQ7LHb1LZgNFcmxX: 123-163, 469-500, 288-304
- e session_01CmyU1nzisVpkRY9Wm3BaJE: 164-204, 501-532, 305-321
- f session_01CmyU1n4mgnvpSJiJw4KitR: 205-236 + 627-636, 533-564, 322-338
- g session_01CmyU1qBJv54sRCoPZNR1iQ: 637-678, 565-596, 339-355
- h session_01CmyU1rFPGjrYuDREfE9c8o: 679-719, 597-626, 356-372
No scheduled tasks, no PRs, no agents.
## Traps
- A helper must merge the session branch before ranges 2 and 3 (else q3/q4/q5 are missing and another shot's picture is rendered): check frames 237-626 show the right shot.
- `check` prints foot slides at 19.5-22, 23.6-25 and one at 36.9, and HEAD OUT for the moose at 9-11: on purpose or background.
- At beat 14 the king's feet sit .28 further back than at the end of q2: small, the camera angle changes there; the cut frames were not looked at.
- Never send the user a low-quality draft video.
- This chat is the parent of the helpers: reports that land in the old chat are not worked on.
## How to check it works
`cd out/moose-rave/blender && /opt/bpy/bin/python show.py -- sheet 13.7 14.3 <abs>/x.jpg 1 22 4` = contact sheet round a cut in under a minute.
