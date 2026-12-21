# Contract: If the Ocean Drained Overnight (Roblox style)
- 9:16, keys in 12 fps units, rendered at 24 fps. `W.setup` / `D.setup` first, `T.anim_setup(FRAMES)`, `B.finish()`, `A.render_block(...)` last. FRAMES per shot = shots.json.
- Voice: deep, calm. NO words on screen anywhere (numbers only). No grey worlds: every frame has 4+ strong colours.
- USER RULES: camera = ONE clear steady move per shot, noticeable but calm. No spins, whip-pans, shakes, roll. Every frame sharp with near, middle AND far detail (viewers stay hooked by detail). The drop / the deep must look UNREALISTICALLY DEEP.
- Main character: `W.me()` (orange hoodie, blue shorts, yellow snorkel mask on the forehead). Wears it in every shot he is in. Folk: `W.beach_folk(i)`.
- Two worlds. COAST (`world.py`, W): shots 1-5. DEEP (`deep.py`, D): shots 6-15. Read both docstrings.
- Continuity: 1-5 bright morning. 6 late-morning sun on the canyon wall. 7-11 `D.setup('deep')`. 12-14 `D.setup('storm')`. 15 `D.setup('under')`. The town (D.town) is identical in 8-15.
- Footprints: D.PRINTS, toes point away from the trench (+Y). Giant: D.giant(), never fully clear before shot 13.
