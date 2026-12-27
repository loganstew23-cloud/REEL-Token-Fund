# Handoff, 2026-12-27: Roblox short "Lost Things" (part 11 -> 12)
## Goal
Finish and send a ROBLOX-style Short: "If Everything You Ever Lost Came Back in One Night, Where Would You Put It?" User's messages in order, word for word: "Make a roblox video now of the if something happened, what else would happen format", "1" (picked idea 1), "Yes bro" (script approved, build it). No new user message in parts 10 and 11.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed. Folder `.claude/skills/shorts-video/out/lost-things/` (= D). See `D/STATUS.md`.
- ALL 15 shots approved (every half frame looked at in a low-res test for 05, 06, 07, 14, 15: no flips, no flicker).
- Full-quality frames checked with contact sheets, clean: 01, 02, 03, 04, 05, 08, 09, 10, 12, 13, 11 (only its frame 2 was scrambled on claude/frames-h; helper g renders it again).
- Still rendering: 06 second half, 07 second half, 14, 15 (see "Still running"). 14 frames 84-124 are in (97b4e3a5).
- Frames live on the helper branches only (gitignored here): a new machine pulls them all again.
- Sound: `D/sfx.json` times now match the shots (umbrella, knocks, car lock moved; click removed; shoe drop softer); `mix.wav` is gitignored, make it again.
## Next step
1. New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh` (background; only needed for a redo), `python3 -c "import PIL, numpy"` must work.
2. `bash .claude/skills/shorts-video/scripts/pull_history.sh lost-things` (in the background; first run 2-5 min). It takes every missing frame from the helper branches' history, newest commit first, and prints the shots that are not full. Run it again after each helper report. Full count = 1450 frames.
3. LOOK at `D/renders/tmp/shot11/f_0002.jpg`: if it is a dark blue scrambled picture, helper g's new one was not in yet: delete it, pull again after g's report.
4. For 06, 07, 14, 15 when full: `python3 scripts/lead_check.py out/lost-things/renders/tmp/shotNN` (in `.claude/skills/shorts-video`; make `D/renders/tmp/chk` first), read each sheet `chk/chk_shotNN.jpg`. Run lead_check on the others too, without reading: want "glitch [] jump []".
5. `python3 blender/mix_sfx.py out/lost-things`, `python3 blender/assemble.py out/lost-things` (4 min, background), `CRF=20 STYLE=word python3 scripts/subtitles.py out/lost-things`.
6. Checks (below), send `D/short_phone_subs.mp4` with SendUserFile + upload text (end of `D/script.md`), update STATUS + KNOWLEDGE, one merge to main, archive the 8 helpers (`archive_session`).
## Waiting on the user
Nothing, carry on.
## Decisions
- Story and twist as in `D/CONTRACT.md`; the user was told and agreed. No music (not asked).
- 14: the me-shaped slot shows glasses, shoe and sock on purpose, so it can be read. 14 opens with the girl's face cut off, the camera rises to it.
## User rules said in this chat
none new
## Files that matter
- `.claude/skills/shorts-video/ROBLOX.md` (step 7 = checks), `D/STATUS.md`, `D/script.md`, `D/sfx.json`, `scripts/pull_history.sh`
## Still running
No scheduled tasks, no PRs. Eight helpers; each was told to report to the part 11 chat and is told the new id by send_message. Each pushes to its own claude/frames-<letter>:
- a session_01CmyU1qcpLCm4P8j4tJBirt: 05 50-99 (in), 07 40-77
- b session_01CmyU1pZrihiV6nrtVeCQKu: 14 2-42
- c session_01CmyU1pBWJSaAPf6gbqokzX: 14 43-83
- d session_01CmyU1nL5wHrsJLsT4hmkoK: 15 66-103
- e session_01CmyU1rGUWGZUL58yZBX5sL: 15 2-38
- f session_01CmyU1qadNcbTwF32BqiZzf: 06 48-93
- g session_01CmyU1prQdQgwNsm7f2yWep: 15 39-65, 11 frame 2
- h session_01CmyU1rKs9H7hSwuReTVcFR: 14 125-165
All should be in by about 18:50 UTC. A helper that is silent after that: ask it for its count.
## Traps
- `lead_pull.sh` reads branch TIPS only, helpers merge with `-s ours`: use `pull_history.sh`.
- `git fetch` of the helper branches can take over 2 min: background.
- A JPG can open fine and still be scrambled: lead_check "jump [3]".
- Repo is public. No `__pycache__` in commits. Stop jobs by task id, not `pkill -f`. Reading big pictures eats context.
## How to check it works
ROBLOX.md "Build" step 7: 1080x1920, length = voice (60.34 s, 1450 frames), about -16 LUFS, no black / frozen / silent parts, 30-picture sheet with captions, no one-frame flicker.
