# We Never Leave the Boat: status (2026-12-14)

Roblox-style narrated short (60.5 s, 18 shots). Kit: `blender/blocky.py`; world: `blender/world.py`.

## Done
- Look: Roblox faces on (`B.NO_FACE = False`), big smooth sharks (SS = S x 1.8) with eye glints, nostrils, extra fins, scars; huge ship (`W.embiggen(2.6)`) with dense detailed city, houses, crowds, railings, lifeboats, anchors, mast flags.
- Sky: sun glow + cirrus streaks (`B.sunny`), soft cumulus (`B.cloud`), smooth smoke. Shot 02's camera dip uses `W.underwater()` + bubbles.
- Music: user's screen recording of "Numbers" (TEMPOREX), first minute, doubled, **normal speed** (user said 2x was too fast), vocals removed, one steady level (-27 LUFS): `music.wav`, mixed with `DUCK=0` into `mix.wav` (not in git).

## In progress
- Render queues (WORKERS=2 PCT=50 SPP=10): exterior `01 02 03 04 10 09 12 16`, interior `05 06 07 08 11 13 14 15 17 18`. Frames in `renders/tmp/shotNN/` (resumable).

## Next
1. When all 1456 frames exist: `python3 blender/assemble.py out/we-never-leave-the-boat` (uses mix.wav).
2. `STYLE=word python3 scripts/subtitles.py out/we-never-leave-the-boat` -> `short_phone_subs.mp4`; check it at full size.
3. Send the user ONLY `short_phone_subs.mp4`.
