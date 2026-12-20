# Taller Every Month (Part 1): status (2026-12-17)

Roblox-style narrated comedy (58.54 s, 17 shots). Kit: `blender/blocky.py` (+ new: chill eyes, dusk sky, poses pockets/cool/duck/selfie/
nod/phone/armrest); world: `blender/world.py` (new suburb + bedroom/barber/hallway interiors, built from scratch).
Voice: ElevenLabs Will + 1.5 semitones, target 58 s. Ends "Follow for part two." (user asked).

## Done
- Script, voice, shots.json (17 shots, merged from the 21 sentences), words.json; world.py; look tests (renders/look: street = approved look,
  lineup, set_*). Cartoon height scale: 5'10" = 1.75 m, 3.5 cm per inch (real inches read too small next to blocky people).

## Next
- 4 build agents (q1 01-04, q2 05-08, q3 09-12, q4 13-17) -> review a/b/c frames -> 3 cloud helpers + this session render ->
  assemble -> STYLE=word captions -> send.

## 2026-12-17 DONE
- Built by 4 build agents; rendered by helpers A (05-08), B (01-04, 13), C (09-12) + lead (14-17, 08 hedge). ~75 min render.
- Final: `short_phone_subs.mp4` (58.5 s, STYLE=word captions). Sent to user.
- Part 2 hook: doctor says "five inches a month was the slow part". Reuse world.py, kits, cast for Part 2.
