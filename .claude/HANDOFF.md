# Handoff, 2026-12-26: DAVE XBOX short (part 5 -> 6)
## Goal
A 55 s vertical low-poly video from the user's own script about Dave who just wants to play Xbox. Last requests, word for word: "okay just make his eyes red and then we're good, make it obscure" and "not just the eyes the whole build should be obscure".
## Where it stands
- Done, checked: `voice.mp3` (Mark, 55.5 s, words match the script; checked by speech-to-text, not by ear), `words.json`, script, first look (sent, user liked it apart from the words above).
- Done, seen only as small test pictures: the weird version of `world.py`. The hook and cat pictures were sent as an update.
- Not started: shots.json by the shot plan, briefs, all 15 shots, render, sounds, captions.
- Branch `claude/dreamy-newton-9x7139`, last commit = the one with this file.
## Next step
The user gave the go: do not ask for the look again. Folder `.claude/skills/shorts-video/out/dave-xbox/`; read its `STATUS.md` first (picks, shot plan, known fault).
1. New machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`; `/opt/bpy/bin/python -m pip install pillow`; `pip install elevenlabs`.
2. Fix Gary under the door frame, test: `cd blender && /opt/bpy/bin/python looks.py -- gary 40 10` (about 13 s). Try to push the weirdness further where cheap.
3. Write `shots.json` (list of {text,start,end,cut_in,cut_out,len}, 15 shots, cuts from `words.json`, total 55.51), `CONTRACT.md`, `AGENT_BRIEF.md` (rig use, room coordinates, weird rules, continuity, no words on screen except numbers). Commit + push.
4. 6 `shorts-render` agents at once in worktrees (shots 1-3, 4-6, 7-9, 10-11, 12-13, 14-15), then 8 cloud helpers + this machine: `RENDER.md`, `HELPERS.md`. PCT=75 SPP=16.
5. Sounds (doorbell, fish song made up by us, phone, router dying, explosion, low strange hum), `assemble.py`, `subtitles.py STYLE=word`, check every sheet, send both versions, one merge to `main`.
## Waiting on the user
Nothing, carry on.
## Decisions
- "Obscure" = strange, surreal. Low-poly kit yes, but nothing from the Mervin videos (cast, colours, props).
- The script wording, swears included, stays exactly as written. No Xbox logo or real game: plain black console with a green ring.
- User was told an estimate of 2 to 3 hours after the go (a guess).
## User rules said in this chat
none new
## Files that matter
- `out/dave-xbox/blender/world.py` (room, rig, cast, props; docstrings explain use), `looks.py` (4 worked examples), `STATUS.md`, `script.md`, `words.json`
## Still running
Nothing. No helpers, scheduled tasks or PRs.
## Traps
- `eleven.py align` splits this script wrongly (line breaks): build shots.json from `words.json` by hand.
- `Guy.pose` signs differ from `LPChar.pose`: lean > 0 = forward, nod > 0 = chin down. Order: pose, then sit / place, then reach, then key.
- Do not commit `__pycache__` (git add -f takes it along).
- The session's repo is public: no private details.
## How to check it works
`looks.py -- hook 40 10` gives red-eyed Dave with a too-wide grin on the couch, eye wallpaper, three-eyed cat. Final video: 55.5 s, 1080x1920, each word matches its picture, seen on contact sheets and as frame differences.
