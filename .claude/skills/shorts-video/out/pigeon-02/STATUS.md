# Pigeon 02 status
- 2026-12-28 user picked "the barbershop one"; draft 2 with swearing approved: "yes bro, build the barbershop one". Build to the end without asking.
- DONE: `script.md`, `voice.mp3` (Jamal, 65.47 s), `words.json` (time of every word), `shots.json` (27 final cuts), `blender/world.py` (shop, roof, night street, cast), `blender/shot01.py` (example), `AGENT_BRIEF.md` (table of shots).
- 2026-12-28 04:00 all 27 shots built, checked, merged. Rendering 75%/16 spp: helpers a (02 03, 24) b (04, 26 27) c (05 23, 25 16) d (19 20, 17) e (21 22, 18) f (11 14, 15) g (12 13) h (06 07 08) on claude/frames-a..h; this machine 09 10. `sfx.json` + `mix.wav` done.
- NEXT: `scripts/lead_pull.sh pigeon-02`, look at motion sheets, `python3 blender/mix_sfx.py`, `blender/assemble.py`, `CRF=20 STYLE=slight python3 scripts/subtitles.py out/pigeon-02`, check, send, merge to main, archive helpers.
