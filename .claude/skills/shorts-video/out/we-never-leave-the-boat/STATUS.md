# We Never Leave the Boat: status (2026-12-14)

Roblox-style narrated short (60.5 s, 18 shots). Kit: `blender/blocky.py`; world: `blender/world.py`.

## Done
- Look: Roblox faces on (`B.NO_FACE = False`), big smooth sharks (SS = S x 1.8) with eye glints, nostrils, extra fins, scars; huge ship (`W.embiggen(2.6)`) with dense detailed city, houses, crowds, railings, lifeboats, anchors, mast flags.
- Sky: sun glow + cirrus streaks (`B.sunny`), soft cumulus (`B.cloud`), smooth smoke. Shot 02's camera dip uses `W.underwater()` + bubbles.
- Music: user's screen recording of "Numbers" (TEMPOREX), first minute, doubled, **normal speed** (user said 2x was too fast), vocals removed, one steady level (-27 LUFS): `music.wav`, mixed with `DUCK=0` into `mix.wav` (not in git).

## Done (2026-12-14 ~20:00 UTC)
- All 1456 frames rendered (helpers A/B/C on branches claude/boat-frames-a|b|c). `short_phone.mp4` + `short_phone_subs.mp4` (60.5 s, music mixed) built and sent to the user (subtitle version only).

## Next
- Wait for user feedback.
