# CONTRACT — The Mirror That Gave a Village Sunlight

Every render agent builds to this file so the 4 quarters match. Shared code: `blender/lib.py` (import it; never copy it). Assets: `python3 blender/fetch_assets.py` (CC0 Poly Haven, not committed). Run Blender scripts with `/opt/bpy/bin/python <script> -- <args>` (bpy 5.3, Cycles CPU + OpenImageDenoise).

## Format
- 1080x1920, 9:16. Timings: `shots.json` (cut_in / cut_out); the video is 47.4 s, exactly the voice length.
- No captions, subtitles, logos or words. The only writing: numbers on props (40 on the mirror sign, 83 on the chalk board).
- Colour: view transform Standard, exposure -1.0 (`lib.reset(exposure=-1.0)`). Toon and glow emission are auto-scaled by `lib.gain()` so whites stay white.

## World (Z up, metres, `lib.K` = 0.36 cartoon scale)
- Valley runs along X. Floor |y| < 90. South wall rises at -Y (the mayor's side), sunny north slope at +Y (the rival's side).
- Sun: south, 34 degrees high (`lib.sky(elev=34, azim=0)` + `lib.sun(elev=34, azim=0, color=(1.0, 0.86, 0.68))`). This keeps the village in the wall's shadow and the rival's town in sun. Add `lib.village_shadow(sun)` in every shot that shows the village. Light characters and near props with `lib.key_light(target, direction)` (a warm area light that does not reach the far valley).
- Village: `lib.village()` round `VILLAGE_C` (0, -30): stone and plaster houses, grey slate roofs with snow, warm lit windows, church with a square bell tower, cobbled square with a frozen fountain.
- Rival's town: `lib.sunny_town()` round `TOWN_C` (45, 385): pastel houses, terracotta roofs, no snow on roofs, in full sun.
- Ledge: `lib.ledge()` at `LEDGE` (25, -360), top at `lib.ledge_z()`. Mirror: `lib.mirror(rot_z=pi, tilt=...)` at `MIRROR_Y`, faces north. Rest tilt 26 degrees (face down towards the village). Pivot height 5.6 m. Sign with 40 on its own post at the front of the slab.
- Terrain + forest + far mountains: `lib.terrain()`, `lib.peaks()`, `lib.forest(ter, keep_out=[(VILLAGE_C,175),(TOWN_C,120),(LEDGE,26)])`.

## Characters (fixed sentences in prompts.md; builders in lib.py)
- Mayor `lib.mayor()`: 1.55 m, navy suit, bushy grey moustache, green-white-red sash. Never changes.
- Rival `lib.rival()`: 1.95 m, orange suit, slicked black hair, gold chain with medal.
- Villagers `lib.villager(i)`: 1.45–1.8 m, muted brown/grey/olive coats, each with one detail (knit hat, glasses, scarf, beard). Townspeople are villagers in brighter coats.
- Look: big round white head, dot eyes, simple line mouth and brows, flat-colour body, thin black stick limbs, small black hands and shoes, thick black ink outline (inverted hull, 0.02 x height). Faces: `toon.expr('smile'|'grin'|'laugh'|'sad'|'worried'|'angry'|'proud'|'squint'|'neutral')`.
- Root at the feet, facing -Y. `place(loc, rot_z)`, `pose(armL=(elbow, hand), armR=..., legL=(knee, foot), legR=...)` in root space.

## Checks before handing back (every frame)
Nothing floating (feet, props, houses on slopes), no ink covering faces, nothing clipping through the mirror, village in shadow, town in sun, number props readable, no stray words. List what you found and fixed.
