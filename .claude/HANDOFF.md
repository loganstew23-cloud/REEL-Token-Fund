# Handoff, 2026-12-28: Pigeon 04 (part 18 -> 19)
## Goal
Make the fourth PIGEON Short, "The Statue", to the finished video. User's words, typed in the part 15 chat and passed on: "Good, Keep it looking like that, New pigeon video", "New crazy ideas pls", "I like 3 but incorporate some of the ideas from the other numbers" (3 = The Statue). In parts 17 and 18 the user typed nothing.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-04`.
- Done and checked: all 33 shots built and accepted from stills. Sound: `D/make_sfx.py` writes `D/sfx.json`; clips in `D/sfx/`; mix made and measured, not heard.
- Frames rendered, pushed, contact sheet looked at, clean: 01 13 15 16 17 18 24 33. The loop 33 -> 01 matches.
- Rendering on helpers (below): all other shots. Every shot has a machine, nothing left to hand out.
- Not started: assembly, captions, final checks.
## Next step
1. `git fetch origin claude/cool-davinci-0x0ryr && git merge --ff-only FETCH_HEAD`, `cd V`. Frames of this chat's machine are gone but all are on the frames branches. `python3 blender/mix_sfx.py out/pigeon-04` makes `mix.wav` (gitignored) again.
2. `bash scripts/lead_pull.sh pigeon-04` now and after each helper report (each run fetches all new branches). Read every new `D/renders/tmp/chk/chk_shotNN.jpg` (join 3-4 with ffmpeg vstack, 1800 px wide). Skip the ones listed clean above.
3. When all 33 are full: `python3 blender/assemble.py out/pigeon-04`, `CRF=20 STYLE=slight python3 scripts/subtitles.py out/pigeon-04`, the checks below.
4. Send the video to the user with post text, add STATUS + KNOWLEDGE lines, one merge to main (user rule: at delivery, no question), archive the helpers (`archive_session`).
## Waiting on the user
Nothing, carry on.
## Decisions
- Mayor's sash (`D/blender/props.py`, `sash`) is now a flat diagonal ribbon; the old one looked like a hoop. Shots 23-33 must be rendered with it (props.py contains "flat ribbon").
- Shot 14: the bird-foot sign on the mugshot board looked like a rune used by extremists, changed to tally marks. Shot 28: smaller snowflakes.
- Pigeon's head partly cut off at the top in 02, 05, 06: accepted, the man is the star there.
- Look final, no design questions, no test that blocks. Swearing stays.
## User rules said in this chat
None new.
## Files that matter
`D/STATUS.md`, `D/AGENT_BRIEF.md` (table with word times), `D/make_sfx.py`, `V/PIGEON.md`, `V/HELPERS.md`.
## Still running
Helpers (sonnet, branch `claude/frames-<letter>`), jobs in order; each pushes and reports after each job. They were told this chat's id, so the new chat must be told to them (done by part 18 at the handoff).
- a session_01CmyU1pLZFxdXh2XyRuKpWo: 27 07 25 12
- b session_01CmyU1pjriycF49AWpkWeEf: 31 32, 21 (44-85), 02
- c session_01CmyU1nX4VFQ1Fc7MmTwPyL: 19 23, then 14 AGAIN
- d session_01CmyU1rHjuHtv9H4K6EQqnn: 28 (44-85), 06
- e session_01CmyU1pWihmaZP9aeV6qE1N: 29 30 04 26 11
- f session_01CmyU1qo5yqd92u1CbgUZj6: 28 (2-43), 03 05
- g session_01CmyU1rBFUyKP2jUtdLXZjh: 20 22 10
- h session_01CmyU1nm7aLRfGqKZo7RbBQ: 21 (2-43), 08 09
- `claude/frames-i` holds shot 24, from this chat's machine; nobody works on it. No reminders, no jobs here.
Speed: about 60 frames per 10-20 minutes per helper. When one is free, move work from the slowest to it.
## Traps
- SHOT 14: `claude/frames-c` holds the OLD frames until helper c reports "14 NEW done". lead_pull will copy the old ones and then keep them. After c's report: move `D/renders/tmp/shot14/f_*.jpg` to `D/renders/tmp/old/shot14/`, delete `chk/chk_shot14.jpg`, pull again, and see tally marks on the board in the sheet.
- lead_check "jump" is no fault in 15 (cell door slides) and 14 (camera flash, turn to profile).
- This chat could still start sessions, but it was at depth 7 of 8: a new chat may not be able to. Reuse the 8 helpers.
- Do not run or import `.claude/hooks/context_watch.py` without input: it hangs. The watcher did load in this chat.
- Do NOT print `clay.py`, `claybody.py` whole. `rm` with a shell variable is blocked. Never force push.
- `words.json` = words as HEARD; `subtitles.py` spells from `script.md`; look at the caption on "Two thousand, one hundred and four".
- Repo is public.
## How to check it works
1080x1920, about 68 s, about -15 to -16.5 LUFS, no black / frozen / silent parts (blackdetect, freezedetect, silencedetect), `lead_check` clean, a 33-picture sheet with captions looked at, last frame matches the first.
