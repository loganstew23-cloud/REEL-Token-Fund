# Pigeon 01 status
2026-12-24 (chat 2). User LOVES: the pigeon, the loud 2026 outfits ("That's smooth, bro. I love that"), Black narrator voice + hood talk idea.
- Outfits (`folk.py` WHO, `print=` flame / web / moto, `legprint=`): own designs, "something that pops out, like a spider hoodie". Tall man = green to purple puffer coat like a pigeon neck (twist clue).
- Movement kit: `folk.step(t)` walk, `folk.foot()` planted feet, pose keys smile, blush, eye, breath, wob, wrF/wrB (wrist). Scene: `look.py` `cast_at()`.
- User's check list for every shot: nobody inside or over the pole or each other, hands touch what they hold, no stiff arms.
- Voice: ElevenLabs "Jamal - Deep & Goofy" `gEbPipggTRT0KI7IMYvs`; take with the new hook in `pics/voice_test_jamal.mp3`. Script draft 4 in `script.md`.
- 4 s movement clip v1 sent. User: "why are all the characters just standing there doing nothing watchin him". New staging is in `look.py`: shouter paces away, lady dragged left by the dog, tall man pecks crumbs, a new `walker` passes behind. NOT looked at yet.
- User then: "Perfect, figure it out, make it something worth watching" = go, build the whole video; and "Also subtitles, slight but noticable".
Next: `.claude/HANDOFF.md`.
2026-12-24 (chat 3): square staging seen; alley = Poly Haven `stone_alley_02` 8k, yaw 270. Shared set `blender/world.py`, 22 shots cut by hand (`shots.json`, `scripts/shots_from_cuts.py`), plan in `AGENT_BRIEF.md`. 6 build agents write shotNN.py, then render helpers.
2026-12-24: shots 01-11, 16-18 approved from stills and rendering on helpers: A 16 · B 17 18 · C 01 02 · D 03 04 · E 09 10 11 · F 05-08 (branches claude/frames-a..f, `bash scripts/lead_pull.sh pigeon-01` collects). Waiting for build agents: 12-15, 19-22. Then `blender/mix_sfx.py`, `blender/assemble.py`, `STYLE=slight scripts/subtitles.py`.
2026-12-24: ALL 22 shots approved from stills. Rendering: lead machine 12-15, helper G 19 20, H 21 22 (rest as above). Sound mix done (`mix.wav`, git-ignored: rerun mix_sfx.py).
2026-12-24 22:20: v1 SENT to the user (short_phone_subs.mp4, 58 s). All 1398 frames in, each shot checked in motion. Waiting for their feedback. After their OK: merge to main, archive helpers A-H (they stay warm for fixes). Spoken tone and sound could not be judged by ear.
2026-12-24: user approved v1 word for word: "This good, make a different video about the pigeon now". Merged to main.
