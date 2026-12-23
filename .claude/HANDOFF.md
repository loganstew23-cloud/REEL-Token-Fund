# Handoff: Sky Fishing short (part 1 -> part 2), 2026-12-23

## 1. Goal
A Roblox-style Short (9:16, 60.5 s, 15 shots): "If You Saw a Fishing Hook Hanging From the Sky, Would You Grab It?". Slug `sky-fishing`.
User's last request, word for word: "Keep the emotion simple, not too much, then your good to build".

## 2. Where it stands
Folder: `.claude/skills/shorts-video/out/sky-fishing/`. Branch `claude/nifty-archimedes-8i8tny`, last work commit "Sky fishing: voice, timing, shot plan, status" (on top of main 579d854). Not merged to main.
- Done and checked: script (approved), emotion tags cut to calm / casual / quiet, `shots.json`, words timed per shot. Narration text = Voice script text.
- Done, checked only by numbers: `voice.mp3` (60.5 s; the transcript matches, only "a hundred" is written "100"). Nobody has listened to it.
- Written, not tested in a picture: `prompts.md` (plan for all 15 shots).
- Not started: `world.py`, `CONTRACT.md`, `AGENT_BRIEF.md`, every shot, sounds, renders. No picture exists yet.

## 3. Next step
1. If `/opt/bpy/bin/python` is missing: `bash .claude/skills/shorts-video/scripts/setup_blender.sh` (a few minutes, run in the background).
2. Read `.claude/skills/shorts-video/ROBLOX.md`, then `out/sky-fishing/STATUS.md` + `prompts.md`, then `out/shadow-walked-out/` (`CONTRACT.md`, `AGENT_BRIEF.md`, `blender/world.py`, `shot01.py`, `looktest.py`) as the pattern.
3. Write `out/sky-fishing/blender/world.py` (wheat field, cloud lake, giant + rowboat, bucket, hooks, cast), test each set with a looktest, then CONTRACT + AGENT_BRIEF + `shot01.py`. Test: `cd out/sky-fishing/blender && /opt/bpy/bin/python shot01.py -- b 36 8`.
4. Send the user the shot 01 picture as news; do not wait for an answer.
5. Four `shorts-render` agents in worktrees (q1 02-04, q2 05-08, q3 09-12, q4 13-15), then cloud helpers + lead (`HELPERS.md`), sounds, assemble, captions `CRF=20 STYLE=word`, checks, send `short_phone_subs.mp4` + upload text, one merge to main, archive helpers.

## 4. Waiting on the user
Nothing, carry on.

## 5. Decisions
- User picked idea 1 of the second batch. First batch refused: "New ideas you've shown me these already". A list of pitched ideas was sent to Claude Code memory (`project_pitched_ideas_log.md`): read it before pitching, add each new batch.
- The pitch's "too small, throws him back" joke was dropped for a real choice (he gives up the 100 so all can go home). The user saw this and approved.
- Simple emotion: small faces and gestures too, not only the voice.
- The hook catches only the hoodie, never skin. Last shot is framed like shot 1 (loop).

## 6. User rules said in this chat
Simple emotion, not too much (in `script.md`, `STATUS.md`; the voice part was already in memory). Short explanations, low usage, same quality.

## 7. Files that matter
- `out/sky-fishing/STATUS.md`: state, look, code to reuse. `prompts.md`: shot plan. `script.md`: story + upload text. `words_by_shot.txt`: word@frame.
- `.claude/KNOWLEDGE.md`: known traps. `ROBLOX.md`, `HELPERS.md`: the recipe.

## 8. Still running
None: no helpers, no scheduled tasks, no PRs, no background jobs.

## 9. Traps
- Reading whole kit files filled the old chat before any building began. Read only the docstring and the functions you use (`grep -n '^def '`, then `sed -n`), and cut long lines with `cut -c1-400`.
- `stolen-sun` already has a frozen cloud land: the lake must look clearly different (open turquoise water, warm peach clouds, lilies, reeds).
- `merge_shots.py` and `words.py` are already run; running `align` again would undo the merge.
- `.gitignore` hides renders and wav files; use `git add -f` for stills that agents need.

## 10. How to check it works
- `python3 -c "import json;s=json.load(open('.claude/skills/shorts-video/out/sky-fishing/shots.json'));print(len(s),s[-1]['cut_out'])"` -> 15 and about 60.5.
- A still = colourful, sharp, near + middle + far detail, level of `out/stolen-sun/renders/shot05-b.jpg`.
- Final file: 1080x1920, 24 fps, 60.5 s, about -16 LUFS, captions on.
