# Handoff, 2026-12-28: Pigeon 02 "Who Next In The Chair" (part 12 -> 13)
## Goal
Build and send the second PIGEON Short (barbershop). User's messages in order, word for word: "New pigeon video", "the barbershop one", "Make that shit  good too. I need swear words, Relevant language, etc", "yes bro, build the barbershop one".
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed. V = `.claude/skills/shorts-video`, D = `V/out/pigeon-02`.
- Done and checked: `D/script.md` (approved), `D/voice.mp3` (65.47 s).
- Done, not checked by eye or shown: `D/PLAN.md` (cast, sets, picture per line).
- Not started: final cuts, sets, shots, sound, video.
- The Lost Things short (part 11-12) is delivered and on main; no feedback on it yet.
## Next step
1. Read `V/PIGEON.md`, `D/PLAN.md`, `V/out/pigeon-01/AGENT_BRIEF.md`, `V/out/pigeon-01/blender/world.py`, `V/pigeon2d/folk.py` (WHO, poses), `V/HELPERS.md`; look at `V/out/pigeon-01/pics/look_v4.jpg` for the approved look.
2. `cd V && bash scripts/pigeon_setup.sh <hdri names>` (about 1 min; `pip install elevenlabs` too). It fetches 8k hdr files; use 1k files to choose: `https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/<name>_1k.hdr`. Choose shop, alley, roof.
3. Word times (`python3 scripts/eleven.py align` only gives sentences; `scripts/subtitles.py` shows how to get words) -> `D/words.json`; cuts with `scripts/shots_from_cuts.py out/pigeon-02 0 ... 65.47`.
4. Start the 8 render helpers early (see Still running).
5. `D/blender/world.py` (import or symlink pigeon-01's, add places, WHO, barber chair, pole, nest, Denise), make shot 01 yourself, look at it at full size, fix. Send the hook picture as news, do not wait.
6. `D/AGENT_BRIEF.md` + table of shots, commit, 6 `shorts-render` agents in worktrees (first step in the prompt: `git merge --ff-only claude/cool-davinci-0x0ryr`). Look at all stills, send faults back, merge, helpers render at 75%/16 spp.
7. `sfx.json` + `blender/mix_sfx.py`, `blender/assemble.py`, `CRF=20 STYLE=slight python3 scripts/subtitles.py out/pigeon-02`, checks, send `short_phone_subs.mp4` + title, description, hashtags, pinned comment; STATUS + KNOWLEDGE; one merge to main; archive helpers.
## Waiting on the user
Nothing, carry on.
## Decisions
- Swearing: one F-word, late; user was told YouTube may cut ad money or age-limit it, and said yes.
- Clue: Denise with a black curl in shot 1 and a dark curly nest; the narration never points at it. Loop: last line -> shot 1.
- No slurs, never a joke at Black people; "young boy" and "lil man" are drawn in full clothes, funny and kind.
- No music (not asked).
## User rules said in this chat
Swear words and current slang in PIGEON scripts: saved in `V/PIGEON.md`.
## Files that matter
`D/PLAN.md`, `D/script.md`, `D/STATUS.md`, `V/PIGEON.md`, `V/out/pigeon-01/` (kits `blender/kit_q1..6.py`: head-turning pigeon, arm reach IK, fat coat, nest + chick, hand with a phone, pigeon tower), `V/pigeon2d/`.
## Still running
Nothing. The 8 old helpers are archived. If `create_session` is refused (chain of chats too deep), wake them: `unarchive_session`, then `send_message` with the helper prompt from HELPERS.md (each pushes only to its own branch): a session_01CmyU1qcpLCm4P8j4tJBirt, b session_01CmyU1pZrihiV6nrtVeCQKu, c session_01CmyU1pBWJSaAPf6gbqokzX, d session_01CmyU1nL5wHrsJLsT4hmkoK, e session_01CmyU1rGUWGZUL58yZBX5sL, f session_01CmyU1qadNcbTwF32BqiZzf, g session_01CmyU1prQdQgwNsm7f2yWep, h session_01CmyU1rKs9H7hSwuReTVcFR = branches claude/frames-a..h.
## Traps
- The camera must stay within about 1 m of the photo world's middle; walls and furniture of an interior photo are not real 3D: put own props in front, close-ups with long lenses.
- Interior worlds have no sun: `W.PLACE` needs its own light setup (soft sun low, an area lamp over the chair).
- `voice.mp3` is at the tempo limit (x1.10); do not make it again.
- Collect frames with `scripts/pull_history.sh pigeon-02` (reads full history). Words heard differently ("lil", "gonna", "ohhh", "I been") are "untimed" in subtitles: look at `renders/tmp/subs.ass`.
- Repo is public. No `__pycache__` in commits. Big command outputs and pictures eat context: this chat grew 100k in the pigeon part only from reading files; use `head`, `cut`.
## How to check it works
1080x1920, about 65.4 s, about -16 LUFS, no black / frozen / silent parts, `scripts/lead_check.py` "glitch [] jump []" per shot, a 30-picture sheet with captions, faces and hands looked at in close crops.
