# Cow King: status
- User 2026-12-24 picked idea 10, "Have it in a jamaican voice", then "Just do uncle rio" (ElevenLabs shared voice RwxnXycZivqX0ua10Yoh, no target, no pitch).
- User approved 2026-12-24: "Yes build". Build to the end without asking.
- DONE: script.md, voice.mp3 (61.6 s), shots.json, blender/world.py (all sets, king, cast, props), CONTRACT.md, prompts.md, AGENT_BRIEF.md, shot 01 + stills, renders/look/sheet.jpg.
- DONE 2026-12-24: all 15 shot scripts + stills, sound effects (`make_sfx.py`, `sfx.json`).
- DONE 2026-12-24: all 15 shots rendered (1484 frames) and checked, sounds mixed (loud clicks and small moos turned down), assembled, captions. Upload text: `upload.md`.
- Remake the video: `lead_pull.sh cow-king` (frames live on `claude/frames-*`), `mix_sfx.py`, `assemble.py`, `subtitles.py`.
- 2026-12-24 user: "The voice sounds kinda puffy". `voice.mp3` cleared from `voice_raw.mp3` with `scripts/voice_clear.py ... --lufs -15.5` (same timing); video rebuilt, checked and sent. Waiting for their word on the voice.
- 2026-12-24 user: "Add some calm jamaican background music". Reggae bed made (`music_raw.mp3` -> `bed.mp3`, atempo 0.968), mixed at -28 LUFS, sent. Softer/louder: `BED=-31` or `-25` with `mix_sfx.py`, then swap the sound.
- 2026-12-24 user: "Make it more jamaican, make it remind viewers of the weed jamaican style". New bed: hazy 70s dub reggae (72 s made, first 61.9 s used, no stretch), mixed with `BED=-27 BEDBASS=-4 python3 blender/mix_sfx.py out/cow-king`, sent. Replaces the first calm bed.
