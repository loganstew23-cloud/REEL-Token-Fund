# Handoff, 2026-12-26: NEW ROBLOX short, "If X happened, what else would happen?" (part 8 -> 9)
## Goal
A new Roblox-style (blocky) Short. The user's last request, word for word: "Make a roblox video now of the if something happened, what else would happen format". The format = a title in the shape "If <one crazy thing> happened, <what would happen next / what would we do>?", with the chain of consequences as the story.
## Where it stands
- New video: NOT STARTED. No idea, script or folder yet.
- Dave Xbox (video before this): DONE, both versions sent to the user, merged to `main`. Its sound was measured, not heard; the user was asked to listen. If they report a bad sound: `out/dave-xbox/sfx.json` + `blender/mix_sfx.py`, but the mp4s and frames died with the old machine (frames can be pulled again with `scripts/lead_pull.sh dave-xbox` only until the helpers' branches are reused).
- Branch `claude/dreamy-newton-9x7139`, all work pushed.
## Next step
1. Read `.claude/skills/shorts-video/ROBLOX.md`, then `SKILL.md`; look at `out/stolen-sun/` (quality bar) and the closest scripts in this format: `out/every-volcano/script.md`, `out/ocean-drained/script.md`, `out/stolen-sun/script.md`.
2. Offer the user a short numbered list of ideas (about 8), each a title in this format + one line on the chain of consequences. Crazy, little heard of, new place, no fact needed. Say which one you would take. Then wait for the pick (ROBLOX.md, Story 1: the user picks).
3. After the pick: script (about 60 s, 15 shots, 170-185 words, ROBLOX.md "Script" rules), user reads it and says "Build it"; hook picture; then build to the end without asking.
## Waiting on the user
Nothing yet: make the idea list first (step 2), then the pick is theirs.
## Decisions
- "What else would happen" = consequences that follow from each other (so / but), not a list of facts.
- Used already, do not offer again: every volcano erupts, ocean drained, sun stolen, basement city, cow king of the sky, shadow left, fishing hook from the sky, sneezes make things bigger, glass sky / snow globe, taller every month, slide tester, never leave the boat; also in other styles: all `out/what-if-*` folders (black hole, cloud fell, earth stopped spinning, moon disappeared, giant ant, animals attack, loudest sound, fall through earth, neutron star, rain without air, whale, venus flytrap, mantis shrimp, everyone hunting you, everyone lost sense of self).
## User rules said in this chat
none new
## Files that matter
- `.claude/skills/shorts-video/ROBLOX.md` (recipe), `SKILL.md`, `HELPERS.md` + `RENDER.md` (6 build agents, 8 render helpers), `.claude/KNOWLEDGE.md`
- `out/stolen-sun/CONTRACT.md` + `AGENT_BRIEF.md` = templates
## Still running
No renders, no scheduled tasks for this work, no PRs. Eight IDLE helper sessions, kept on purpose: a chat many handoffs deep may be refused new sessions, so reuse them with `send_message` (tell them the new slug and to update to the newest session branch). Each pushes to its own `claude/frames-<x>`:
a session_01CmyU1qcpLCm4P8j4tJBirt · b session_01CmyU1pZrihiV6nrtVeCQKu · c session_01CmyU1pBWJSaAPf6gbqokzX · d session_01CmyU1nL5wHrsJLsT4hmkoK · e session_01CmyU1rGUWGZUL58yZBX5sL · f session_01CmyU1qadNcbTwF32BqiZzf · g session_01CmyU1prQdQgwNsm7f2yWep · h session_01CmyU1rKs9H7hSwuReTVcFR
Archive them after this video is delivered.
## Traps
- New machine needs `bash .claude/skills/shorts-video/scripts/setup_blender.sh` and `/opt/bpy/bin/python -m pip install pillow`.
- One-frame flips on half frames: camera roll with `.to_euler()` needs the key before (`.to_euler('XYZ', prev)`); legs that kick high need quaternion keys. After each shot look at a montage of the ODD frames.
- `pkill -f` / `pgrep -f` with a script name also hits the wrapper shell of a background command: stop jobs by task id.
- Commit no `__pycache__`. The repo is public: no private details.
## How to check it works
ROBLOX.md "Build" step 7: 1080x1920, length = voice, about -16 LUFS, no black / frozen / silent parts, 30-picture sheet with captions, no one-frame flicker.
