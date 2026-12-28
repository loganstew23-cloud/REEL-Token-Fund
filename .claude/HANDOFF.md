# Handoff, 2026-12-28: Pigeon 04 (part 16 -> 17)
## Goal
Make the fourth PIGEON Short, "The Statue", to the finished video. User's words, all typed in the part 15 chat and passed on by it: "Good, Keep it looking like that, New pigeon video", then "New crazy ideas pls", then "I like 3 but incorporate some of the ideas from the other numbers" (3 = The Statue). In part 16 the user typed nothing.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-04`.
- Done: script draft 1 (`D/script.md`, shown to the user in part 16, no answer after 15 min = go, standing rule in `V/PIGEON.md`). Voice Jamal `D/voice.mp3`, 68.4 s: every word matches the script, tone measured, NOT listened to. `words.json`, `chars.json`, `mouth.json`, `shots.json` (33 shots, 1642 frames).
- Done: `D/SHOTPLAN.md` = places, new cast, props, picture for every shot.
- Not started: `D/blender/` (no world.py, no shots), `AGENT_BRIEF.md`, sound effects, renders.
## Next step
1. New machine: `cd V && bash scripts/pigeon_setup.sh palermo_square konzerthaus debris_basement_corridor && pip install elevenlabs`.
2. Write `D/blender/world.py`. Start from `V/out/pigeon-03/blender/world.py` (57 lines), change PLACE, add `cast=` to `put()`, then `stone()`, the new WHO / WEAR entries, cat, hats, plinth, splat, notebook, bars, bunk, podium, all listed in `D/SHOTPLAN.md`. Look at one sheet of the new heads and bodies, and one still per place, and fix yaw / sun.
3. Shot 01 by the lead: `cd D/blender && /opt/bpy/bin/python shot01.py -- still 35 8 0.1,1.3,2.4` (pictures in `D/renders/tmp/still/`).
4. `D/AGENT_BRIEF.md`: rules from `V/out/pigeon-03/AGENT_BRIEF.md` + the table of `SHOTPLAN.md` with word times inside each shot. Commit, push.
5. 6 build agents in worktrees (`git worktree add -b agent-rN /home/user/wt/rN HEAD`; type `shorts-render`; one commit per shot; own scratch subfolder each). Review stills, merge.
6. 8 render helpers on `claude/frames-a..h` (`V/HELPERS.md`, model sonnet), `sfx.json`, `blender/assemble.py`, `CRF=20 STYLE=slight scripts/subtitles.py`, checks, send with post text, STATUS + KNOWLEDGE, one merge to main, archive helpers.
## Waiting on the user
Nothing, carry on. If the user sends script changes, make them first: voice again, then words, mouth and cuts.
## Decisions
- Idea blend: statue is a street performer -> counted every shit -> "raised from the dead" -> ticket, jail -> mayor -> he stands as his own statue -> Kevin. Last line loops: the first line is then Kevin's.
- Voice sped up x1.07 (73 s was too long), then `voice_clear.py`.
- Places: `palermo_square` (only the pale-house side, the school has big letters), `konzerthaus`, `debris_basement_corridor` (blank wall).
- Look final, no design choices, no test that blocks. Swearing stays.
## User rules said in this chat
None new.
## Files that matter
`D/SHOTPLAN.md`, `D/STATUS.md`, `D/script.md`; `V/PIGEON.md` (style + rules); `V/pigeon2d/clay.py` (heads, WHO, DOG, Fig), `V/pigeon2d/claybody.py` (bodies, WEAR, BR, props); `V/out/pigeon-03/blender/` (`world.py`, `kit_r1..r6.py`: crowd helpers in r4, lamp glow in r5); `V/HELPERS.md`, `V/scripts/lead_pull.sh`, `V/scripts/render_slice.sh`.
## Still running
Nothing. No helpers, no reminders, no worktrees.
## Traps
- Reading: print `clay.py` and `claybody.py` ONCE, not in pieces twice; big prints filled part 16 before any building. World and body code together is about 40k tokens.
- `words.json` holds the words as HEARD ("I've", "2,104"); `subtitles.py` takes the spelling from `script.md`. Check the caption on "Two thousand, one hundred and four" (one number heard for six words).
- `mouth_curve.py ... | head` ends in a harmless BrokenPipe error; the file is written before.
- The context watcher may not load: run `used()` from `.claude/hooks/context_watch.py` on the transcript at every milestone.
- `lens` counts on the picture WIDTH (36 mm). Photo ground is only true with the camera within 1 m of the origin, .4 to 1.8 m high. A stone man on a 45 cm plinth is about 2.4 m high.
- Ask helpers to report once at the end, give each its full list at the start. `lead_pull.sh` trips over test shots numbered 90+. Repo is public. Never `cd` into an agent's worktree.
## How to check it works
Final: 1080x1920, about 68 s, about -15 LUFS, no black / frozen / silent parts (blackdetect, freezedetect, silencedetect), `lead_check` clean, a 33-picture sheet with captions looked at, last frame matches the first.
