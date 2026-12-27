# Handoff, 2026-12-27: Roblox short "Lost Things" (part 10 -> 11)
## Goal
Finish and send a ROBLOX-style Short: "If Everything You Ever Lost Came Back in One Night, Where Would You Put It?" User's messages in order, word for word: "Make a roblox video now of the if something happened, what else would happen format", "1" (picked idea 1), "Yes bro" (script approved, build it). No new user message in part 10; the hook picture was sent as news.
## Where it stands
Branch `claude/dreamy-newton-9x7139`, all pushed. Folder `.claude/skills/shorts-video/out/lost-things/` (= D). See `D/STATUS.md`, `D/CONTRACT.md`, `D/prompts.md`.
- ALL 15 shot scripts + kits q1-q6 are merged, with a/b/c stills in `D/renders/shotNN-?.jpg`.
- Approved by the lead: 01, 02, 03, 04, 08, 09, 10, 11, 12, 13.
- NOT approved: 05, 06, 07 (q2 agent) and 14, 15 (q6 agent). Both agents were cut off by the usage limit before their final check; the code was only grepped for network/shell calls (none found). Stills seen small: they look very good.
- Frames rendered: 01 all (104, checked, clean: commit 7d4c712a on claude/frames-a), 12 second half (5f1e4673 on claude/frames-c), 08 first half (4e51c33c on claude/frames-c). Asked for, no report seen yet: see "Still running".
- Sound: `D/sfx.json`, `D/sfx/`, `D/mix.wav` is gitignored: make it again. Levels checked by numbers only, times not yet checked against the finished shots.
## Next step
1. New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`, `/opt/bpy/bin/python -m pip install pillow`. Pull frames: `bash scripts/lead_pull.sh lost-things` (in `.claude/skills/shorts-video`). It reads branch TIPS only; helpers merge with `-s ours`, so older frames can be missing from a tip: get those by commit: `git fetch origin claude/frames-a claude/frames-c`, then `git checkout <commit> -- <D>/renders/tmp/shotNN` and `git reset -q`.
2. Send helpers 02 (frames 2-81), 03 (2-97), 04 (2-97): approved, not yet handed out. Message template: "Still running". First frame number is 2; frames = F x 2.
3. Check 05, 06, 07, 14, 15: look at every still at full size, test an 8-frame strip and odd half frames (`cd D/blender && RTHREADS=2 /opt/bpy/bin/python shotNN.py -- <f> 36 8`), fix by yourself. Points to look at: 05 exactly nine umbrellas, ninth pops open @32, husband's hat wave @42; 06 the chain really passes things, clip readable; 07 Biscuit licks the cheek but the still hides both faces a bit; 14 girl's face is cut off at the top in the a still (the camera then rises, fine if so), light should open like the end of 13 (pink-gold, starry navy); 14 paws on the ground (`kit_q5.paws`); 15 last frames have things falling to loop into 01.
4. Hand out 05 (98 frames), 06 (92), 07 (76), 14 (164), 15 (102) in slices of about 45 to free helpers and this machine.
5. Pull, read EVERY contact sheet, look at a montage of the ODD frames of fast legs. Check sound times, `python3 blender/mix_sfx.py out/lost-things`, `python3 blender/assemble.py out/lost-things`, `CRF=20 STYLE=word python3 scripts/subtitles.py out/lost-things`. Checks (below), send `short_phone_subs.mp4` + upload text (end of `D/script.md`), one merge to main, archive helpers (`archive_session`).
## Waiting on the user
Nothing, carry on.
## Decisions
- Story and twist as in `D/CONTRACT.md` (girl kneels behind the hills, clear-front toy box; no hand from the sky, no nursery). The user was told and agreed.
- 09: Biscuit gives the shoe into my open palm, not onto the ground (arms cannot reach): accepted. 10: I end in the road, the car sits in the cave under the city: accepted. 02: keys fall in view, on the rug: accepted.
- No music (not asked).
## User rules said in this chat
none new
## Files that matter
- `.claude/skills/shorts-video/ROBLOX.md`, `HELPERS.md`; `D/AGENT_BRIEF.md`, `D/words_by_shot.txt`, `D/blender/world.py` (docstring), `kit_q1..6.py`
## Still running
No scheduled tasks, no PRs. The local build agents and their worktrees die with the old machine (all their work is merged). Eight helper sessions; each reported or will report to the OLD chat, so tell each the new session id with `send_message`. Jobs given:
- a session_01CmyU1qcpLCm4P8j4tJBirt: 10 frames 2-44 · b session_01CmyU1pZrihiV6nrtVeCQKu: 12 2-51, then 08 56-109 · c session_01CmyU1pBWJSaAPf6gbqokzX: FREE · d session_01CmyU1nL5wHrsJLsT4hmkoK: 13 2-49, then 09 2-33 · e session_01CmyU1rGUWGZUL58yZBX5sL: 13 50-97, then 09 34-65 · f session_01CmyU1qadNcbTwF32BqiZzf: 10 45-87 · g session_01CmyU1prQdQgwNsm7f2yWep: 10 88-129 · h session_01CmyU1rKs9H7hSwuReTVcFR: 11 2-47
- A usage limit hit about 06:00-07:40 UTC: some helpers may have stopped in the middle; ask each for its count. Rendered frames stay on their disk; the job is resumable.
- Job text that works: "1. git fetch origin claude/dreamy-newton-9x7139, git checkout -B work FETCH_HEAD; HEAD must be <id> or newer. 2. cd .claude/skills/shorts-video, in the background, 2-hour timeout: PCT=75 SPP=16 bash scripts/render_slice.sh out/lost-things <NN> <lo> <hi>. 3. Check the files. 4. git add -f only those (and older lost-things frames still on disk), commit, git fetch origin claude/frames-X && git merge -s ours --allow-unrelated-histories --no-edit FETCH_HEAD, git push -u origin HEAD:claude/frames-X. 5. Report count + commit."
## Traps
- `A.render_block` takes no half frames like 10.5; `kit_q1.block`, `kit_q3.render`, `kit_q4.render` do.
- `W.Dog.run/walk` float: use `kit_q5.gallop`, `paws`. `W.living` window bars make a black square in the middle of the window (fix in kit_q1's report: move one 'wb' object -.004 in y; shot 11 shows a tiny one, accepted).
- An agent worktree cannot `--ff-only` onto the session branch (main has an extra merge commit): use `git merge --no-edit`.
- Reading big files, tool dumps and wide pictures eats context. Keep still montages to 4-6 pictures.
- Stop jobs by task id, not `pkill -f`. Repo is public. No `__pycache__` in commits.
## How to check it works
ROBLOX.md "Build" step 7: 1080x1920, length = voice (60.34 s, 1450 frames), about -16 LUFS, no black / frozen / silent parts, 30-picture sheet with captions, no one-frame flicker.
