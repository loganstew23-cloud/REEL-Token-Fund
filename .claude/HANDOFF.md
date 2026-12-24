# Handoff: Cow King short, voice fix (part 3 -> part 4), 2026-12-24

## 1. Goal
Roblox-style Short "If a Cow Was Elected King of the Sky, Would You Bow?" (slug `cow-king`, 9:16, 61.8 s, Jamaican voice). The finished video was sent to the user. Their answer, word for word: **"The voice sounds kinda puffy"**. They want that voice fixed.

## 2. Where it stands
`S` = `.claude/skills/shorts-video/`, `D` = `S/out/cow-king/`. Branch `claude/nifty-archimedes-8i8tny`, same as `main`.
- Done and checked: 15 shots (1484 frames), sound effects, captions, no black/frozen/silent parts, -16.1 LUFS, speech-to-text hears every word.
- Not started: the voice fix. The cause is NOT known; nobody has measured or listened for it yet.
- The mp4s, `mix.wav` and the frames are gitignored: they must be made again on a new machine (step 4 below). The frames are safe on `claude/frames-a..i`.

## 3. Next step
1. Measure `D/voice.mp3` before changing anything: level per band (60-120, 120-250, 250-500, 2k-5k, 5k-10k Hz), sudden low-frequency bursts on p/b/w (breath pops), flat-topped peaks (clipping). Compare with a voice from another delivered video (`git ls-files | grep voice.mp3`). "Puffy" may mean: boomy or muffled (too much 100-400 Hz, too little 2-8 kHz), breath pops, or airy breathing. One clue only: my check of a 16 kHz copy with a 150 Hz high-pass peaked at +1.6 dB, so clipping is possible, not proven.
2. Fix by filtering the SAME take, so its timing (`shots.json`, captions) stays right: e.g. high-pass about 90 Hz, cut 200-350 Hz, lift 3-5 kHz, tame the pops, small de-ess, peaks under -1 dB. Keep the untouched file as `D/voice_raw.mp3`, write the result to `D/voice.mp3`. Length must not change.
3. If the fault is in the take itself (filtering does not cure it): make the voice again with the same voice id and script (`S/scripts/eleven.py voice`, read its usage), other settings. Then the timing changes: run `align`, compare the new `shots.json` lengths with the old ones, and avoid re-rendering (fit small differences with tempo per line).
4. Rebuild, in `S` (run the long ones in the background): `bash scripts/lead_pull.sh cow-king` (1-3 min), `python3 blender/mix_sfx.py out/cow-king`, `python3 blender/assemble.py out/cow-king` (about 4 min), `CRF=20 STYLE=word python3 scripts/subtitles.py out/cow-king` (about 2 min).
5. Checks in section 10, send `D/short_phone_subs.mp4` with one line on what was changed. Commit, push, one merge to main.

## 4. Waiting on the user
Nothing, carry on.

## 5. Decisions
- Voice: ElevenLabs shared voice `RwxnXycZivqX0ua10Yoh` (Uncle Rio), no pitch change. User: "Have it in a jamaican voice", then "Just do uncle rio". Keep this voice.
- Loud clicks and small moos were turned down in `D/make_sfx.py`. If the voice level changes, check that effects stay 9-20 dB under it.
- Pictures are accepted: do not re-render.

## 6. User rules said in this chat
None new.

## 7. Files that matter
`D/voice.mp3`, `D/script.md` (voice script), `D/shots.json` (timing), `D/make_sfx.py`, `D/upload.md` (title, description, tags, already sent), `S/scripts/eleven.py`.

## 8. Still running
None. All render helpers are archived, no reminders, no PRs.

## 9. Traps
- Never `git fetch --depth` in the main clone (later merges can break). `lead_pull.sh` uses its own small clones in `~/.cache/frames-clone`.
- Claude cannot listen: judge by measurements, and tell the user that it was not checked by ear.
- `/opt/bpy` is not needed for this fix.

## 10. How to check it works
- New voice: same length as the old one (61.8 s), bands close to a good earlier voice, no peak over -1 dB, no flat tops, low bursts gone.
- Final file: 1080x1920, 24 fps, about 61.8 s, about -16 LUFS, no black/frozen/silent parts, speech-to-text of `mix.wav` hears the whole narration.
