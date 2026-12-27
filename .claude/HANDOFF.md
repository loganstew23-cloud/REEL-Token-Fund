# Handoff, 2026-12-27: Roblox short "Lost Things" (part 9 -> 10)
## Goal
Finish and send a ROBLOX-style Short: "If Everything You Ever Lost Came Back in One Night, Where Would You Put It?" User's messages in order, word for word: "Make a roblox video now of the if something happened, what else would happen format", "1" (picked idea 1), "Yes bro" (script approved, build it).
## Where it stands
Branch `claude/dreamy-newton-9x7139`, all pushed. Folder `.claude/skills/shorts-video/out/lost-things/` (= D). See `D/STATUS.md`.
- Done: script, voice 60.34 s, shot timing (15 shots), world kit, hook shot script.
- Seen: only shot 01 frame c at 36% / 8 spp. Everything else in `world.py` runs at import but was never looked at.
- Not started: CONTRACT, AGENT_BRIEF, prompts, shots 02-15, sound effects, final renders.
## Next step
1. Fix the hook (`D/blender/shot01.py`, `W.flood`): behind the front edge the hill of things is a bare dotted dome (things too sparse: more of them on the first 25 m, bigger, cover the fill mesh; fill dots look like confetti: darker, larger patches); it should rise above the roofs like a wave (h about 9, steeper front, crest that curls), and the flood should look taller than me by far. My red shoe is hard to see. Then look at a, b, c and at frame 15, 30: `cd D/blender && RTHREADS=4 /opt/bpy/bin/python shot01.py -- a 36 8` (7 s a frame; writes `D/renders/shot01-a.jpg`).
2. Look at each untested piece once (write a small `looktest.py`): dog front/side/run/sit, kid, Mrs. Cole, me from behind, living room, pile by day, lane by day and sunrise. Fix `world.py`.
3. Write `D/CONTRACT.md`, `D/AGENT_BRIEF.md` (templates: `out/stolen-sun/`), `D/prompts.md` (from script.md "Shots" + words_by_shot.txt). Render hook c at 100 32, send it to the user as news, do not wait. Commit + push.
4. 6 `shorts-render` agents in worktrees: q1 02-04 (builds bedroom, bathroom), q2 05-07, q3 08-09, q4 10-11 (builds Atlantis), q5 12-13, q6 14-15 (builds giant girl + toy box). Then review stills, merge.
5. Render on the 8 helpers + this machine, `lead_pull.sh`, sound (`scripts/eleven.py sfx`, `blender/mix_sfx.py`), assemble, captions `CRF=20 STYLE=word`, checks, send `short_phone_subs.mp4` + upload text, one merge to main, archive helpers (ROBLOX.md "Build").
## Waiting on the user
Nothing, carry on.
## Decisions
- The giant is a girl kneeling behind the hills at sunrise with a clear-front toy box in her lap (older videos had many giants): no hand from the sky, no nursery. The user was told and agreed. We are her lost toys; the box has a dog-shaped and a me-shaped spot.
- Me = purple dressing gown, orange round glasses, ONE red sneaker (right), green striped sock (left). I have worn one shoe for 20 years because Biscuit ran off with the other; in 09 he drops a tiny red kid's shoe. Kid me sits on the same porch (bench `W.porch_chair`), shot 13 looks back at that bench.
- Clue: the girl's giant green hair clip lies on the pile in shot 6; she wears its twin in 14.
- Shot 11 is only 23 frames: one picture, three knocks, lamp swings.
- Do not use the shadow-walked-out street; `world.py` borrows only its code.
## User rules said in this chat
none new
## Files that matter
- `.claude/skills/shorts-video/ROBLOX.md`, `HELPERS.md`, `RENDER.md`; `D/script.md`, `D/words_by_shot.txt`, `D/blender/world.py` (its docstring lists everything), `D/blender/shot01.py`
## Still running
No renders, no scheduled tasks, no PRs. Eight idle helper sessions (reuse with `send_message`, name the slug `lost-things`, tell them to update to the newest session branch; each pushes to its own `claude/frames-<x>`):
a session_01CmyU1qcpLCm4P8j4tJBirt · b session_01CmyU1pZrihiV6nrtVeCQKu · c session_01CmyU1pBWJSaAPf6gbqokzX · d session_01CmyU1nL5wHrsJLsT4hmkoK · e session_01CmyU1rGUWGZUL58yZBX5sL · f session_01CmyU1qadNcbTwF32BqiZzf · g session_01CmyU1prQdQgwNsm7f2yWep · h session_01CmyU1rKs9H7hSwuReTVcFR
Not checked in this chat whether they still answer.
## Traps
- New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`, `/opt/bpy/bin/python -m pip install pillow`, `pip install elevenlabs`.
- Reading old `world.py` files, `blocky.py` or tool lists whole eats the context (this chat lost 100k that way): read docstrings and grep.
- `eleven.py align ... | head` breaks before it writes shots.json: send it to a file.
- Two mistakes from older videos: camera roll / fast legs can flip on half frames (use `.to_euler('XYZ', prev)`), look at a montage of the ODD frames. Stop jobs by task id, not `pkill -f`.
- Repo is public: no private details. No `__pycache__` in commits.
## How to check it works
ROBLOX.md "Build" step 7: 1080x1920, length = voice, about -16 LUFS, no black / frozen / silent parts, 30-picture sheet with captions, no one-frame flicker.
