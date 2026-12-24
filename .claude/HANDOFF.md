# Handoff: Cow King short (part 2 -> part 3), 2026-12-24

## 1. Goal
A Roblox-style Short (9:16, 61.8 s, 15 shots, Jamaican voice): "If a Cow Was Elected King of the Sky, Would You Bow?". Slug `cow-king`.
User, word for word: "10. Have it in a jamaican voice" (idea 10 of a list), "Just do uncle rio", then after script + voice: **"Yes build"**. No new message from the user since. Hook picture was sent as news; no reply needed.

## 2. Where it stands
`S` = `.claude/skills/shorts-video/`, `D` = `S/out/cow-king/`. Branch `claude/nifty-archimedes-8i8tny`, pushed.
- Done and checked on stills: ALL 15 shot scripts (`D/blender/shot01..15.py`, `kit_q1..q6.py`, `world.py`), stills `D/renders/shotNN-?.jpg` (10 and 11 stills are older than their last fix: new cabin look, shot 11 camera).
- Done, not listened to: `D/sfx/*.mp3`, `D/sfx.json` (19 effects, made by `D/make_sfx.py`; edit its list `E` = sound, shot, frame, dB, length, then run it: it keeps clips that exist).
- Running: final frames on 9 helpers (section 8). At 04:20 UTC no branch had new frames yet.
- Not started: frame check, mix, assemble, captions, final checks, send, merge to main.

## 3. Next step
1. `cd S && bash scripts/lead_pull.sh cow-king`. It copies what the helpers pushed and checks every full shot. If shots are missing: set ONE `send_later` (about 25 min) to yourself, end the turn, run it again when woken. Never sleep or poll. If a helper has pushed nothing about 2 hours after its start, look at it (`list_events`, kinds assistant).
2. Read EVERY contact sheet `D/renders/tmp/chk/chk_shotNN.jpg`, crop faces. Watch first: 04 @58-66 (king lands), 05 @24-28 and @38-41, 07 @40-45, 08 (retimed moo, only single frames were checked), 09 @31 and @38, 11 whole, 13 (500 not covered by my hand after frame 9), 15 @34-40.
3. A flaw: fix the script, move old frames to `renders/tmp/old/shotNN/`, delete `renders/tmp/chk/chk_shotNN.jpg`, commit + push, tell the helper that made it to fetch and redo it.
4. `python3 blender/mix_sfx.py out/cow-king`, `python3 blender/assemble.py out/cow-king`, `CRF=20 STYLE=word python3 scripts/subtitles.py out/cow-king`. Section 10 for the checks.
5. Send `short_phone_subs.mp4` + upload text (title, description, tags). ONE merge to main. Archive the 9 helpers. Update `D/STATUS.md` and one line in `.claude/KNOWLEDGE.md`.

## 4. Waiting on the user
Nothing, carry on. The user approved the build ("Yes build").

## 5. Decisions
- Voice: ElevenLabs shared voice `RwxnXycZivqX0ua10Yoh` (Uncle Rio). Denzel was dropped by the user.
- Twist: the goat's paper (3) was the vote; one vote decided it (13: 501 / 500); the chicken with cake (15) starts it again. Last frame of 15 has the view direction and lens of shot 01 frame 1 (loop); the camera stands at my door, that is accepted. Sun in 15 is turned (azim +30) so the door side is lit: accepted.
- 10 and 11 use `kit_q4.dress(F)` so all plane shots have the blue ceiling and warm walls.
- 13 and 14: my chair is at the right end of the table, goat fence nearer: accepted.

## 6. User rules said in this chat
None new.

## 7. Files that matter
`D/prompts.md` shot plan (word@frame), `D/CONTRACT.md`, `D/words_by_shot.txt`, `D/STATUS.md`, `S/ROBLOX.md` build steps 4-7, `S/HELPERS.md`.

## 8. Still running
Nine render helpers (sonnet, tag `cow-king-render`). They look "idle" while the render runs in the background: that is normal. They push to their branch and message nobody.
| branch | shots (frames) | session |
|---|---|---|
| claude/frames-a | 01 (84), then 10 (60) | session_01CmyU1oMNMdqXwS7KQamWt3 |
| claude/frames-b | 11 (134) | session_01CmyU1pJZwydY92brvrLfmB |
| claude/frames-c | 06 (98), 07 (92) | session_01CmyU1quTCyr7T5zhdMeQmm |
| claude/frames-d | 04 (156) | session_01CmyU1rN766Lz3qYoj4LKhU |
| claude/frames-e | 05 (100) | session_01CmyU1ni61Z2cpuwYBx9H8s |
| claude/frames-f | 08 (100), 09 (90) | session_01CmyU1pRMVBAmgddG6ug7TF |
| claude/frames-g | 12 (50), 13 (100), 14 (58) | session_01CmyU1n9Ar82PyUe5Gy5DBp |
| claude/frames-h | 15 (152) | session_01CmyU1pEg3TNkf2yXxBApw2 |
| claude/frames-i | 02 (84), 03 (126) | session_01CmyU1oQKxCnXvpVmJaUB1w |

No build agents, no scheduled tasks, no PRs.

## 9. Traps
- Frames of 10 or 11 with a WHITE ceiling are the old version (stopped half-way): they must be rendered again. Good ones have a blue ceiling and an orange edge on the lockers.
- `create_session` refuses more than about 9 running at once: reuse the helpers above.
- Context: call `get_session` without an id now and then, read `context_usage.used_tokens`, hand off at 230k.
- Commands over 2 minutes: run in the background. Test one frame: `cd D/blender && /opt/bpy/bin/python shotNN.py -- <frame> 32 8` (about 20 s) -> `D/renders/tmp/shotNN-fNN.jpg`.

## 10. How to check it works
- Frames in all: 1484 (42 42 63 78 50 49 46 50 45 30 67 25 50 29 76 key frames, x2). `lead_pull.sh cow-king` prints `shotNN <count> ... glitch [] jump []` for a good shot.
- Final file: 1080x1920, 24 fps, about 61.8 s, about -16 LUFS, captions on, no black, frozen or silent parts; speech-to-text hears the narration through the sounds; effects 13-20 dB under the voice.
