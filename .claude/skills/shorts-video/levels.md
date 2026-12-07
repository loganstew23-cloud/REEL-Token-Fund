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

## L8 — What If: Teaspoon of Neutron Star
- Post pipeline (`engine/kit/post.js`, scene `export function render`, main.js calls it): HalfFloat MSAA targets → composite (iris-wipe transition with zoom blur on every set change, gravitational lens + Einstein ring, shockwave ripple) → Unreal bloom → grade (vignette, saturation, chromatic aberration) → OutputPass. Clamp to 1.0, bloom threshold ~0.9, strength 0.15–0.3 (user: "bright but not that bright"). Call camera.updateMatrixWorld() before any projection in update/render.
- Blueprint diagrams (`engine/kit/diagram.js`): glass panels with corner brackets, count-up values, leader lines with pulsing anchor rings, dimension lines with ticks, arrows, progress bars, dot grids; x-clamped to screen.
- Shaders: neutron star plasma (3-step noise, polar hot caps, fresnel rim) + dipole field-line tubes with sparks; Earth lava crust (3D Worley cracks spreading from impact). Backyard set (house, picnic table, BBQ, birdbath, gnome), balance scale with stick crowd, blast with puffs/debris/dust ring.
- Render ~23 min for 54 s in the cloud (swiftshader).

## L9 — What If: Every Ant Fused Into One Giant Ant (STICK MAN STANDARD — current, best so far; start every video here)
- Worked example: `out/what-if-all-ants-one-giant-ant/scenes.js` (5 sets: macro leaf L, meadow M, city C, blueprint Q, x-ray X). Copy its structure: offset set Groups with their own lights, `kf()` keyframed rigs, `poseGiant`-style framing computed in `setup`, `render()` with post + iris on every cut.
- Hook: the ant video's twist was GROWTH (3 eased pulses, camera scales with it `c = s^0.8`, shock ripple per pulse, exponential counter panel). That is one option, not the rule: every video needs its OWN hook twist tied to its topic (e.g. POV swallowed by the subject, a reveal pull-back, a countdown, a freeze-frame + label, a scale flip, a fake-out). Keep the hook craft: big motion in the first 3 s, subject on screen at frame 1, eased beats with shock ripple or punch-in, a stat panel. Check `levels.md`/past `scenes.js` hooks and never repeat the previous video's twist.
- Nature kit (`engine/kit/nature.js`), always on outdoor sets: `makeSkyDome` (shader sky, gradient + visible soft sun disc/halo in view + drifting lit fbm clouds), `makeRidges` (ridged-noise mountain ring, grass→rock→snow, baked haze; `freq` lower = smoother; na/nr high), `grassClumps` (9-blade curved clumps, root→tip gradient, sway; thousands, clear only ~0.3 around feet), `groundDetailTex`, `treeGeo`/`forest` (realistic oak/pine/bush: branched trunk, 30 bumpy leaf clusters with spherical normals, crown AO vertex colours; instanced, 3 variants each). Replace toon blob trees/cones (`meadow.trees/bushes/mounts` are recorded in toonworld for this) and add a hazy forest band (~1,400 instances, shadow off) on back hills.
- Macro/close sets: painted out-of-focus backdrop canvas (sky, sun glow, clouds, snowy ridges, blurred treeline, meadow, flower bokeh), horizon at world y≈-1, bokeh sprites; sun sprite matches the painted sun.
- Hero creature (`engine/kit/ant.js`): segmented anatomy, chitin + facet textures, toothed mandibles, capsule antennae with club, jointed legs with spurs/tarsi/claws; `pose(t, {walk, rear, splay, sag, mand, look, antTap, tilt})`; `ground()` to plant it. Crowds: `makeSwarmGeo` low-poly instanced copy, per-instance colours. Piles: readable instance scale (~0.16), bright brown variety over a dark core.
- City: 2×2 lots per block, podium storefront + shaft + ledges + setbacks + parapets + fins + AC/antennas/tanks/helipads, 4 512px facade textures (office, glass curtain, residential balconies, storefront awnings), merged per material; roads centred on the grid, river + bridges, 1,600 instanced cars, parks with realistic trees, sky dome + far ridges + skyline ring; no empty lots in any shot (low-rise fill). Rooftops: gravel texture with seams.
- Character (`engine/kit/stickman.js`): expressive faces — scream/grin/disgust/o/worry/smile, auto-blink, pupil darts, blush, tilting/squinting eyes, mouth wobble, brow bounce. Change face on every beat of the line.
- Camera: smoothstep `orbit` or cubic `push` on every shot (no static), slow sinusoidal drift per set, iris transition (0.6 s) on EVERY cut, whoosh on every cut. Compute hard framings in setup from posed world positions (head, tower top) instead of guessing.
- Stats (`engine/kit/diagram.js`): grid-glass panels with accent stripe, gradient value text, segmented glowing bars, thick-border tags, arrowhead dimension lines; big readable unit words ("20 QUADRILLION"), never let leader lines cross a face.
- Lighting: per-set key + fill + hemisphere, 4096 shadow maps with tight frustums, sun direction roughly matching the sky sun; bloom 0.2 / threshold 0.9; keep shock/CA gentle (≤0.02 / 0.006) so buildings never smear.
- Review checklist each pass: snap key frames + every transition, check layering (nothing poking through, panels above captions, no blank/grey backgrounds, characters never behind walls), sky/sun/clouds/mountains/trees visible and realistic in every outdoor shot.


## L10 — What If: All Animals Attacked Humans At Once (L9 stick man + real animated animals)
- Cast = rigged Sketchfab GLBs via `models.js loadAnimated(... {fitClip})` (size measured on the POSED skinned box, never the bind pose) + `inkSkinned` outline hull; per-model YAW table + clip-name table in the video's `cast.js`. Deterministic: `mixer.setTime` per frame, procedural bone twists after the clip (cat hiss: arch spine, pin ears, puff tail; slit pupils as spheres at the eye bones).
- Rule: every verb in the script is a visible animation (dogs turn → Bark/Jump clips → leash snaps → Run; doors burst; bull charges + rails fly; lions run → skid (slow clip + dust) → back off; crowd cheer; scale pans drop + beam tips; ants stream + climb; rat gnaws + sparks + cable half swings down; termites climb, house sags, collapses; windows switch off in waves; hatch slams; mosquito circles + lands).
- Crowds: `engine/kit/crowd.js` (one posed template rig → InstancedMesh per part, looks attached) for 1,000+ white people; far crowd low-poly instanced to the horizon.
- City windows: `city.js` facade glow maps (`fx.facadeMats[].emissiveIntensity`) for night + staggered "go dark".
- Vertical framing lesson: horizontal half-FOV is only ~14° at fov 48 → keep the subject within ±0.25 × distance of the look line; check every shot in snaps (hero dropped out of frame twice).
- Audio: per-video `sfx.py` synths creature sounds on the Bed (purr, hiss, growl, bark, cluck, moo, lion, squeak, whine, crawl, creak) + whoosh on every cut; `music_bed.py --mood eerie`; `mix_final.sh` → 0 silence hits.
- 100x pass (fit + realism): add-ons are raycast onto the skinned surface (cat eyes), never placed from Sketchfab bone positions (bones sit off the visible mesh on several rigs); `util.js boxUV(geo, s)` world-scale UVs so a door's planks match its wall; `smokeTex()` soft dust instead of outlined cartoon puffs; trampled grass trail so charging animals read; preview every rigged model's clips from the side first — broken rigs (all 3 rats) replaced by `engine/kit/critters.js makeRat` (gnaw / run / cling / idle); night fog must survive `showSet` (per-time override).
