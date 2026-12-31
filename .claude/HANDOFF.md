> **2026-12-31: Pigeon 09 "The Dating App" is delivered and merged (`V/out/pigeon-09/STATUS.md`). Nothing running.**

> **2026-12-30: Pigeon 08 "God Quit" is delivered and merged (`V/out/pigeon-08/STATUS.md`). Nothing running.**

> **2026-12-30: Pigeon 07 "The Job" is delivered and merged (`V/out/pigeon-07/STATUS.md`). Nothing running.**

> **2026-12-29: Pigeon 06 "The Courtroom" is delivered and merged too (`V/out/pigeon-06/STATUS.md`). Nothing running.**

> **DONE 2026-12-29: Pigeon 05 is delivered and merged. The text below is history. Open: which profile picture 1-6 (`V/out/pigeon-pfp/v2/options.png`), and should it move.**

# Handoff, 2026-12-29: Pigeon 05 "The Funeral", building + rendering (part 21 -> 22)
## Goal
Make the fifth PIGEON Short to the finished, sent video. User's last message, word for word: "5. Have other things from the other ideas incorporated into this video tho, Make sure to include swear words and shit" (5 = The Funeral).
## Where it stands
Branch `claude/sweet-hopper-ix10u1`. V = `.claude/skills/shorts-video`, P = `V/out/pigeon-05`.
- Done and checked by eye: voice, plan, look (`P/pics/look_test2.jpg`), `shot01.py`, shots 08-13 (r2, low-res stills only).
- Done, not checked against the picture: 46 effects (`P/make_sfx.py` -> `sfx.json`, `mix.wav`, -16.2 LUFS; mix.wav is gitignored maybe: remake it with `cd P && python3 make_sfx.py && python3 ../../blender/mix_sfx.py .`). `P/POST.md` written.
- Being built by agents INSIDE THE OLD CHAT (they cannot be reached from a new one): r1 02-07, r3 14-19, r4 20-25, r5 26-31, r6 32-37. A script in the old chat merges their commits into this branch and pushes about every 2 minutes, and copies their contact sheets to `P/pics/sheets/`. The old chat sends the new chat one message when an agent is finished.
- Rendering: shots 01, 08-13 (see "Still running"). Not started: all other frames, assembly, captions.
## Next step
1. New machine: `cd V && bash scripts/pigeon_setup.sh afrikaans_church_interior church_museum chapel_day white_chapel` (under 1 minute). Then `git pull --no-edit`.
2. Start helpers e, f, g, h with `create_session` (prompt template in `V/HELPERS.md`; add the pigeon_setup line of step 1 to it; model sonnet; outcome branches `claude/frames-e..h`) as soon as an agent's shots are in and look good on `P/pics/sheets/sheet_NN.jpg`. Give out about equal frames; frames per shot = `frames * 2` in `P/shots.json` (1664 in all). When a, b, c, d are free, send them more with `send_message`.
   A shot may be half finished while its agent still works: wait for the "agent rN finished" message, or if none comes for a long time check that `shotNN.py` exists, its sheet exists, and test stills yourself (`cd P/blender && RTHREADS=1 /opt/bpy/bin/python shotNN.py -- still 35 8 0.1,0.8,1.6`). Fix what is wrong yourself.
3. This machine renders too (`RTHREADS=2 WORKERS=2 PCT=75 SPP=16 bash blender/render_queue.sh out/pigeon-05 <shots>` in V).
4. Collect: `bash scripts/lead_pull.sh pigeon-05` (look at every sheet), then `python3 blender/assemble.py out/pigeon-05`, `CRF=20 STYLE=slight python3 scripts/subtitles.py out/pigeon-05`; check that effects hit the picture; send the mp4 with SendUserFile + the text of `POST.md`; add one line to `.claude/KNOWLEDGE.md`; one merge to main.
## Waiting on the user
Nothing for the video: carry on. Open side question, do not stop for it: which profile picture 1-6 (`V/out/pigeon-pfp/v2/options.png`, sent) and should it move.
## Decisions
- User turned down the first five ideas (Wedding, Airport, Gym, Museum, Hospital) with "New ideas", then picked Funeral. Mixed in: robber (Bank), ghost (Haunted House), man faking it for free food (Hospital).
- Look is final (clay bodies, realistic faces, talking beak, photo world). No design questions, no test clips. Swearing stays, no slurs. Loop: last line -> first line, shot 37 ends on shot 01 at t = 0.
- Shot 13 uses place 'altar' with yaw=122 so the big cross banner is out of the picture; 14 should match.
- Accepted small flaws: 10 hero covers part of the sister's face for a moment; 11, 12 mother's hands dip into the subtitle zone.
## User rules said in this chat
None new.
## Files that matter
`P/AGENT_BRIEF.md` (rules, continuity, shot table with word times), `P/STATUS.md`, `P/blender/world.py` + `props5.py` + `kit_r*.py`, `V/HELPERS.md`, `V/PIGEON.md`, `V/out/pigeon-04/` (pattern), `.claude/KNOWLEDGE.md`.
## Still running
- Helpers (cloud sessions, model sonnet, told to message their parent = the old chat): a `session_01CmyU1p5siKTCzyX4m3aXS8` = 01 (74 frames), b `session_01CmyU1njR8AUK1pNQgJJK3h` = 08 10 (70, 40), c `session_01CmyU1pSVTXqD2QBtGFwZj2` = 09 13 (56, 52), d `session_01CmyU1qTR3WRsvtuMAiZy8x` = 11 12 (60, 66). Each pushes to `claude/frames-<letter>`: look there with `git ls-remote origin 'refs/heads/claude/frames-*'`. The branches still hold older videos until the new push. Old tips: a e674539, b a325f14, c a239bf5, d c850209.
- 5 build agents + the merge script in the old chat.
## Traps
- `list_events` with kind `result` on a helper prints 15k tokens: use kinds `["assistant"]` and limit 10, or git ls-remote.
- `steam()` in props5.py looks like floating eggs close up: use `vapour()` of `kit_r2.py`. Pigeon `puff` over 1.15 breaks the collar. Food room is bright: strength .75 as in 08 (07 and 33 should match).
- `rm` with a wildcard on a relative path is blocked: do not clean stills, new ones overwrite.
- Shot stills from different places with the same number overwrite each other in `renders/tmp/still/`.
- Pull before every push (the old chat's script pushes too). Never `--force`. Repo is public. `cdn.polyhaven.com` is blocked, `dl.polyhaven.org` works.
- Do not print `clay.py`, `claybody.py`, pigeon-04 `props.py` whole.
## How to check it works
1080x1920, 24 fps, about 69.4 s, -15 to -16.5 LUFS, no black / frozen / silent parts, `lead_check` clean, one picture per shot with captions looked at, last frame matches the first.
