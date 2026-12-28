# Handoff, 2026-12-28: Pigeon 04 (part 17 -> 18)
## Goal
Make the fourth PIGEON Short, "The Statue", to the finished video. User's words, typed in the part 15 chat and passed on: "Good, Keep it looking like that, New pigeon video", "New crazy ideas pls", "I like 3 but incorporate some of the ideas from the other numbers" (3 = The Statue). In part 17 the user typed nothing.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-04`.
- Done and looked at (stills): shots 01, 13-18, 29-33. World, props, cast, `D/AGENT_BRIEF.md` done.
- Being finished by 4 build agents inside the OLD chat (part 17, session_01CmyU1qGsnDnv25T7tVmBLF): 02-07 (r1), 08-12 (r2), 19-23 (r4), 24-28 (r5). Each agent pushes its own shots to the session branch when done (commit "Pigeon 04: sheets of agent rN") with pictures in `D/pics/sheet_NN.jpg`. Expected by about 21:20 UTC. NOT yet looked at by the lead.
- Rendering now on 4 helpers, see "Still running". Not started: sound effects, assembly, captions.
## Next step
1. `git fetch origin claude/cool-davinci-0x0ryr && git merge --ff-only FETCH_HEAD`, `cd V && bash scripts/pigeon_setup.sh palermo_square konzerthaus debris_basement_corridor && pip install elevenlabs`.
2. While waiting for the agents: write `D/sfx.json` (format: `V/out/pigeon-03/sfx.json`; about 1 effect per shot, 13-20 dB under the voice).
3. For each agent delivery: look at `D/pics/sheet_NN.jpg`, fix small faults yourself, push, then hand the shots to helpers. No delivery by 21:30 UTC: send a message to the old chat; if it is dead, write the missing shots yourself from the brief.
4. Frames left to hand out (frames per shot): 02:54 03:50 04:62 05:36 06:80 07:32 08:58 09:48 10:36 11:34 12:50 19:44 20:44 21:84 22:50 23:66 24:38 25:46 26:40 27:74 28:84. Start helpers e-h with `create_session` (prompt = the template in `V/HELPERS.md` + the `pigeon_setup.sh` line of step 1 above, model sonnet, `claude/frames-e..h`, tag pigeon-04-render). If starting is refused, give more shots to helpers a-d by `send_message`. Render some here too.
5. `bash V/scripts/lead_pull.sh pigeon-04`, read the contact sheets, `python3 blender/assemble.py out/pigeon-04`, `CRF=20 STYLE=slight python3 scripts/subtitles.py out/pigeon-04`, checks below, send to the user with post text, STATUS + KNOWLEDGE lines, one merge to main, archive the helpers.
## Waiting on the user
Nothing, carry on.
## Decisions
- Shots 27-33: hero stands as a statue on a column on the plinth; heights are set so shot 33 = the picture of shot 01 (loop checked in stills, `D/pics/look.jpg`).
- Cat is grey and white with a pink nose (the orange one looked like a fox).
- Look final, no design questions, no test that blocks. Swearing stays.
## User rules said in this chat
None new.
## Files that matter
`D/STATUS.md`, `D/AGENT_BRIEF.md` (rules, continuity, table with word times), `D/blender/world.py`, `props.py`, `shot01.py`; `V/PIGEON.md`, `V/HELPERS.md`.
## Still running
- Helpers (branch = `claude/frames-x`; they answer to the old chat, so tell them the new session id): a session_01CmyU1pLZFxdXh2XyRuKpWo 01 29 30 · b session_01CmyU1pjriycF49AWpkWeEf 31 32 33 · c session_01CmyU1nX4VFQ1Fc7MmTwPyL 13 14 15 16 · d session_01CmyU1rHjuHtv9H4K6EQqnn 17 18.
- The 4 build agents above, in the old chat. No reminders.
## Traps
- Do NOT print `clay.py`, `claybody.py` whole: about 40k tokens. The brief and the docstrings are enough.
- Photo yaw: picture x (0..1) straight ahead = .25 - yaw/360.
- `rm` with a shell variable in the path is blocked by a safety check: use literal paths, or do not delete.
- Old agents may still push to the branch: always fetch + merge before you push, never force.
- 17 and 18 use `yaw=CORR` (-205) for the view out of the cell; 19 / 20 should match if they look out.
- Known small faults: thin rim under his head when he looks up (30-32), 16 tail cut at the left edge at the end.
- `words.json` = words as HEARD; `subtitles.py` spells from `script.md`; check the caption on "Two thousand, one hundred and four".
- The context watcher may not load: run `used()` from `.claude/hooks/context_watch.py` at every milestone. `lead_pull.sh` trips over test shots numbered 90+ (sheet.py, sheet2.py use 95, 96). Repo is public.
## How to check it works
1080x1920, about 68 s, about -15 LUFS, no black / frozen / silent parts (blackdetect, freezedetect, silencedetect), `lead_check` clean, a 33-picture sheet with captions looked at, last frame matches the first.
