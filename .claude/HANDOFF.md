# Handoff: render + finish the shadow video (part 4)

## 1. Goal
Finish the Roblox-style Short "What Would You Do If Your Shadow Got Up and Left?" and send it. User's words: "As for the script, it looks good, and you can build the video." Build to the end without asking. User's last request, word for word:
> if you power off due to usage, make sure you immediately start back up at 4:30 am central standard time.

## 2. Where it stands
Branch `claude/great-goodall-1t7ca9` (this file's commit is the newest). `S = .claude/skills/shorts-video/`, `D = S/out/shadow-walked-out/`.
- DONE, looked at: voice (60.5 s), timings, world, all 15 shot scripts (final; every script passed a build test), 17 sounds + `sfx.json` + mix, upload text in `script.md`.
- The 4 build agents are finished, merged, worktrees removed. Do NOT start build agents again.
- Frames: 01 done + checked; 05 (53-103) in. The rest is rendering or queued (section 3).
- User already got the hook picture and is told "about 2 hours left" (said 06:30 UTC).

## 3. Next step
1. New machine: `git fetch origin claude/great-goodall-1t7ca9` ONCE (2-3 min, in the background), `git merge --ff-only FETCH_HEAD`, check this file exists. Start `bash S/scripts/setup_blender.sh` in the background (needed only for fixes; `pip install elevenlabs` only for new sounds). Set your own reminder: `send_later` at `2026-12-23T04:30:00[America/Chicago]` (user's request above) if section 8 does not show one for your chat.
2. After every helper report: `cd S && bash scripts/lead_pull.sh shadow-walked-out`, read each new contact sheet `D/renders/tmp/chk/chk_shotNN.jpg`, and give that helper the next job from the queue with `send_message`:
   > Next job: `git fetch origin claude/great-goodall-1t7ca9 && git merge --no-edit FETCH_HEAD`, then in .claude/skills/shorts-video in the background: `bash scripts/render_slice.sh out/shadow-walked-out NN LO HI`. Check HI-LO+1 non-empty frames f_LO..f_HI, `git add -f` only those, commit, `git push origin HEAD:claude/frames-X`, report to session <your id> with the hash.
3. Given out now: A 02 (2-58) · B 07 (2-75) · C 07 (76-147) · D 05 (2-52) · E 02 (59-115) · F 14 (2-83) · G 04 (2-53) · H 04 (54-105). (Helper I was stopped to free a place for this chat: about 10 sessions run at once, chat included, so 8 helpers is the maximum now.)
   QUEUE, in order: 08 (2-51), 08 (52-101), 09 (2-63), 09 (64-125), 06 (2-55), 06 (56-109), 15 (2-55), 15 (56-109), 11 (2-52), 11 (53-103), 13 (2-47), 13 (48-93), 03 (2-79), 10 (2-73), 12 (2-53). Full shot = frames 2 .. 2F+1. This machine can render one queue item too when it has nothing else to do.
4. All full: fit `D/sfx.json` times to the real acting (15 suitcase click, 07 cheer, 12 rattle), `python3 S/blender/mix_sfx.py D`, `python3 S/blender/assemble.py D`, `CRF=20 STYLE=word python3 S/scripts/subtitles.py D`.
5. Check (section 10), `SendUserFile` `D/short_phone_subs.mp4` + the upload text from `script.md`, merge the branch into `main` once and push, archive the helpers, STATUS + KNOWLEDGE lines, delete the reminder.

## 4. Waiting on the user
Nothing, carry on. Theirs only: old `claude/<video>-frames-*` branches on GitHub may be deleted by them (told; keep `claude/great-goodall-1t7ca9` and `claude/frames-*`).

## 5. Decisions
- Helper branches are 9 fixed, reused names `claude/frames-a..i` (user: no more leftover frame branches). Works, tested with A.
- In shot 09 the camera goes down the cable and ends on me hugging the post; in 10 I am drawn bigger on purpose. Both accepted.
- User said no to: compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sounds. Wants ONE picture fast instead of long clips for progress.

## 6. User rules
`CLAUDE.md` (caveman replies), `S/ROBLOX.md`, `S/HELPERS.md`. Hunt flaws unasked, no approval per merge, no PR. Restart at 4:30 am Central after a usage stop.

## 7. Files that matter
`D/STATUS.md` (log), `D/prompts.md` (what each shot must show), `D/words_by_shot.txt`, `D/CONTRACT.md`, `D/blender/`, `S/scripts/lead_pull.sh`, `S/scripts/render_slice.sh`, `.claude/KNOWLEDGE.md`.

## 8. Still running
- Helpers (tag shadow-walked-out-render): A session_01CmyU1qLjwqL4GYsRw5ypxh · B session_01CmyU1oq9hNpU32ijrwxM89 · C session_01CmyU1pHDbgbiwPFi5c69GY · D session_01CmyU1p9KptuKREeE1hNtB1 · E session_01CmyU1oYsu4d4rYcmd9Tpyb · F session_01CmyU1rAFweebXb7UxxXVvP · G session_01CmyU1mrVkK1azfy4ReXzZH · H session_01CmyU1pjHVdfwGoaPQ78qti. No more than 8 (I is archived). Part 3 tells them your session id; a report may still land in part 3, so `git ls-remote origin 'refs/heads/claude/frames-*'` shows the truth.
- Scheduled: a 4:30 am Central restart is made for your chat by part 3 (check `list_triggers`).

## 9. Traps
- Context watcher does not fire in cloud chats (start folder `/home/user`, repo settings not loaded; auto-compact may be on). At each milestone run `used()` from `.claude/hooks/context_watch.py` on the newest `/root/.claude/projects/*/*.jsonl`; hand off at 230k.
- Contact sheets are big: read one at a time.
- `W.finish()` now makes rain, cars and the mirror ball move at steady speed (fixed after F got shot 14 and B/C got 07: no redo needed, 07 is whole from one version, 14 only has the ball easing).
- Look at the motion of the knee shake in 12 (only checked in stills), and at the free seat glow in 11.
- Shot 13 lacks one rail stump that 11 has: accepted.
- Redo of a frame range: move old frames to `D/renders/tmp/old/shotNN/` first (see lead_pull header).
- `git push` says "repository moved": harmless.

## 10. How to check it works
`ROBLOX.md` "Build" step 7: 1080x1920, 24 fps, length 60.5 s = voice, no black / frozen / silent parts, about -16 LUFS, 30-picture sheet with captions looked at.
