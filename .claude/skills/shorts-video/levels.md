# Quality levels (newest last). Start every video at the latest level.

## L1 — Gangster Eagle v1 (REJECTED)
Toon primitives (spheres/cones), flat colours, outline hull. User: "eagles look like blobs". Never use bare primitives for characters.

## L2 — Gangster Eagle v2
- Characters: lathe body + 3D feather coat (`featherCoat`, ~900 instanced cupped feathers, colour jitter, white bib edge), fine head feathers, lofted hooked beak (side view reads; use 3/4 angles), iris+pupil+glint eyes under brow ridges, primaries with rachis, tail fan, feathered legs, talons.
- Props: aviator shades (bent extruded lenses, iridescent, gold tube frames, temple arms), Cuban chain raycast-draped on chest + extruded "BB" pendant with diamonds. Hide character-specific props on others.
- Render: ACES, PMREM env, warm key + cool rim + hemi, PCF soft shadows 2048.
- Audio: voice paced at silence gaps, quiet synthesized lo-fi bed (~14 dB under voice), beat-drop gap.
- User feedback: wanted more realism in scenery, flight, storm; subtitles lower.

## L3 — Gangster Eagle v3 (current)
- Environment (`engine/kit/terrain.js`): three.js `Sky` with env maps baked per preset (sunrise/day), ACES exposure ~0.95; 300×300 ridged-noise terrain coloured by slope + height (grass, forest patches, dirt, rock, snow) with tiled detail map + bump; rocky perch with strata, moss and bump; 14k swaying grass blades (shader wind); 3D near pines (14 open, drooping, jagged tiers, needle texture, DoubleSide); 2.2k crossed-billboard far forest kept >30 units from camera; rippling lake (animated noise normal map); fbm cumulus cloud sprites drifting.
- Storm: dark gradient sky + env, 70 low dark clouds racing, 3k camera-relative wind-slanted rain lines, branching lightning tubes with glow + ambient flash, strong wind sway, fog pulled in.
- Flight: wrist joint (`hands`), fast downstroke / slow upstroke with folded hand, flap–glide bouts, banking with level head, world scrolls beneath + lifted 22 units for altitude shots; gusts = fbm turbulence + roll.
- Look fixes learned: avoid dark exposure; keep forest away from camera; flight cameras near-horizontal to show sky and valley; character body colour mid-brown (#46291a), not near-black.
- Subtitles at y≈76%.

## Speed (render pipeline)
- Capture with `window.grabFrame(t)` (WebGL canvas + captions drawn on 2D canvas → toDataURL): ~30ms vs ~600–900ms for page.screenshot.
- Swiftshader is vertex-bound, not fill-bound (half res only −15%). Cut triangles first: tiny props low-poly (flower petal spheres 6×3), no castShadow on small instanced props, terrain ≤320² segs.
- DoF: never stock BokehPass (it re-renders the whole scene for depth). Render once into MSAA target with DepthTexture, set `DEPTH_PACKING=0`, override `bokeh.render` to read `rb.depthTexture` (see out/gangster-eagle scenes.js setup).
- Self-review: snapshot 6 frames in one browser via grabFrame, hstack; don't re-launch per check.
