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

## L3b — What If: Fall Through Earth v1 (REJECTED)
Flat 2D ink-on-paper canvas planes, capsule/plane stick limbs, orthographic-feel camera. User: "this is horrible… make both the stick man and all props and terrain 3D with the highest output of graphics and animation". Never use flat canvas-drawn sets or 2D stick figures again; Stick Man style must sit on L3 (3D terrain kit, PBR, shadows).

## L4 — Stick Man toon preset (APPROVED look test v2, current)
- Style: 80% cartoon / 20% 3D (user rule). MeshToonMaterial with 3-step NearestFilter ramp, inverted-hull outlines (BackSide black, normal-pushed in vertex shader), NoToneMapping, gradient sky + Fog(28,120), warm key sun with PCFSoft shadow + cool back rim + hemi.
- World (`toonworld.buildMeadow`): 240² vertex-coloured hills with patches, winding dirt path, 9k instanced 4-blade tufts + 900 flowers with shader sway, blob trees with apples, pines, berry bushes, mossy rock clusters, fence, 9 snowy mountains, outlined sphere-cluster clouds, butterflies; hole cut in ground via fragment discard + shaft, lip torus, clods, dirt pile, shovel, painted sign.
- Character (`stickman.makeStickMan`): outlined cylinder bones + sphere joints, black head with white eyes/pupils/glints/brows/mouth sets, shoe soles, striped cloth scarf (UV'd ribbon, flutter sim), helmet/tank, glasses, hat.
- User feedback: v1 (plain toon) "a little bland" → added the density above; v2 "great, make it the default".

## L5 — What If: Fall Through Earth (toon preset, full video, current)
- Multi-set scene: sets built once at x offsets (A meadow 0, B Earth cutaway -200, C tunnel 200, D beach 400, E core 600); each shot names its `set`, only that Group is visible; scene.background + fog swapped per set. Swoosh/whip transitions must start inside the destination set (else blank frames).
- Set kit (`engine/kit/toonsets.js`): Earth cutaway (toon layered wedge crust/mantle/outer+inner core, cloud texture scrolled by offset not rotation, space bg with stars, sliding labels), tunnel (scrolling rock rings, heat-tinted walls, ember/puff particles, speed lines), beach exit (hole on sand, animated toon sea), core chamber (glowing rocks, lava blobs).
- Stick man rig: POSE presets (stand/peek/crouch/jump/pencil/float/hang/sit) + `mixPose`; helmet glass with glint, tank, sweat drops, scarf flutter driven by fall speed.
- HUD (DOM over canvas): SVG speed gauge with needle + count-up, 38 MIN timer, trip counter, 0 G badge, sliding CRUST/MANTLE/3,000°C tags at y≥58% with opacity window; hidden on close push-ins.
- Captions: break groups at punctuation, `brk` flags, pauses >0.3 s, lines >15 letters (`engine/captions.js`). Montserrat 900 ships in `engine/fonts/`, loaded by the engine.
- Audio: `scripts/pace_voice.py` (silence-based alignment + beat gaps, Whisper fallback), `scripts/music_bed.py` (lo-fi bed -29 dB under -14 LUFS voice, drop gap, swells). Pad mix to video length (apad/atrim) or loudnorm shortens it.
- Review: `scripts/snap.mjs` frames + contact sheet every pass; fixes learned: puffs small (scale ~0.09), swirl textures low contrast, outline shader uses `normal` (not `objectNormal`), scarf ribbon width perpendicular to travel so it never goes edge-on, keep trees out from behind the hero's head.

## L6 — What If: Swallowed by a Whale (toon preset, APPROVED, current)
- Sea kit (`engine/kit/sea.js`): `makeWhale(T, spec)` parametric body (superellipse cross-sections from a [u, ry, rz, n, cy] table, painted canvas skin mapped u→x / angle→y, CPU tail-wave each frame, fluke follows tail slope, cartoon eyes with lid/brow/look, pectoral fins, dorsal, hump/knuckles); presets `SPERM` (box head, rod jaw + teeth, scars, wrinkles), `BLUE` (30 m, mottled, U head, pleats), `HUMPBACK` (black/white, knobbly long fins, scoop jaw with pink inside + tongue gag). `makeSquid` (lathe mantle, wiggling arms). `addMask` snorkel mask, `makeLobster`.
- Worlds: `buildUnderwater` (gradient water via `waterGradient(depth)` shallow→abyss, caustic emissive floor, instanced rocks/branch coral/brain coral/tube sponges/kelp/sea grass/starfish with instanced outlines, god rays, surface from below with caustic alphaMap, camera-wrapped marine snow, bubbles, fish school), `buildStomach` (fleshy BackSide chambers with folds + squeeze deform, wall glints, slime strands, throat tunnel, acid pool with glow light, bubbles, steam, junk), `buildSurface` (toon waves, foam, lobster boat, buoys, clouds, splash bursts + ring).
- Lighting tricks: "pitch black" = all lights off so only MeshBasic eyes/mask show; flashlight SpotLight in the hand; turn off lights of other rooms in the same set (they leak through walls).
- Fixes learned: parametric mesh winding must be (a, a+1, b) or the outline hull covers the body (black whales); view long animals 3/4 from the side, never head-on (reads as a box); keep splash rings thin and short-lived; steam/drops small; frame acid/ledge shots on the character, not the prop.
- Weak spots left: humpback breach reads a bit seal-like; spat diver starts on the whale's head for a beat.

## L7 — What If: Black Hole (toon preset, approved)
- Space kit (`engine/kit/space.js`): `makeHole` (black sphere, toon accretion-disk shader with doppler side, filaments, dust lanes; camera-facing lensed ring + photon rings; jets; orbiting outlined rocks; infalling sparks) and `spaceWorld` (coloured stars, glint stars, milky-way band, nebulas, spiral galaxies, ringed planet). User: black hole must be mostly black with orange as a glow, not the main colour.
- Stick man stretch: wrap group + non-uniform scale (s, s^-0.3); emissive red tint + time-freeze for redshift. Relaxed zero-g drift pose (bent knees, slow small motion), blended waves/shrugs.
- `music_bed.py --mood ominous` (Dm-Bb-Gm-A pads, drone, heartbeat kick, clock tick, bell).

## L8 — What If: Teaspoon of Neutron Star (current, best so far)
- Post pipeline (`engine/kit/post.js`, scene `export function render`, main.js calls it): HalfFloat MSAA targets → composite (iris-wipe transition with zoom blur on every set change, gravitational lens + Einstein ring, shockwave ripple) → Unreal bloom → grade (vignette, saturation, chromatic aberration) → OutputPass. Clamp to 1.0, bloom threshold ~0.9, strength 0.15–0.3 (user: "bright but not that bright"). Call camera.updateMatrixWorld() before any projection in update/render.
- Blueprint diagrams (`engine/kit/diagram.js`): glass panels with corner brackets, count-up values, leader lines with pulsing anchor rings, dimension lines with ticks, arrows, progress bars, dot grids; x-clamped to screen.
- Shaders: neutron star plasma (3-step noise, polar hot caps, fresnel rim) + dipole field-line tubes with sparks; Earth lava crust (3D Worley cracks spreading from impact). Backyard set (house, picnic table, BBQ, birdbath, gnome), balance scale with stick crowd, blast with puffs/debris/dust ring.
- Render ~23 min for 54 s in the cloud (swiftshader).
