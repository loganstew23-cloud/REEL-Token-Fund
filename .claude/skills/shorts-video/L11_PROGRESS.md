# L11 upgrade — work in progress (branch claude/serene-hypatia-36od93)
User ask (2026-12-08): more detailed stick man models (like the realistic animals), emotion + face animation, 10x smoother movement, 10x better landscapes/backgrounds/buildings. Save as reusable kit structure (not story).

## Plan / status
- [x] Synced .claude from main (L10 kits) onto the branch.
- [x] `engine/kit/emote.js` — emotion presets (24), faceParams blend, emoTrack (spring crossfade), speak() lip-sync from words.json, chatter().
- [x] `stickman.js` — `clothScarf` now exported for reuse.
- [x] `engine/kit/anim.js` — springStep (analytic, parallel-render safe), track(), poseTrack() spring crossfade of poses, secondary() overlap/drag, actions (wave, point, jump w/ anticipation+squash, shrug, facepalm, think, laugh, cry, nod, shake, punch, fall, getUp, celebrate, sneak, skip, tiredWalk, lookAround, talkGesture), moveAlong() path locomotion (phase locked to distance, accel/decel, smooth yaw).
- [x] `engine/kit/hero.js` — makeStickManHD: same pose API as makeStickMan (+ hand shapes, palm roll, emo, talk, squash). Lathe-tapered limbs w/ calf/biceps bulge, shaped torso, hands with 5 two-segment fingers (relax/open/fist/point/thumb/grip/peace/claw), sneakers (planted = flat), soft-toon ramp + rim light, shader eyes (iris fibres, limbal ring, dilating pupil, catchlights, heart pupils), upper+lower lids, dynamic surface-hugging brows, dynamic mouth (lip line, interior, upper/lower teeth, tongue), nose, blush, tears, sweat, anger vein, neck-wrapped scarf. Keeps rig.head (skull r 0.23) + bones.torso anchor so looks.js / outfits.js still work. Hero = black + red scarf; extras white with ink features.
- [x] `engine/main.js` — `export const fps` (30/60) + `export const subframes` motion blur (accumulate); render_par.sh reads fps.
- [x] `engine/kit/sky.js` — shader sky dome (gradient, sun disc + mie glow, 2 lit cloud layers, stars), presets day/golden/dusk/night, hemi + sun with soft shadows, PMREM env, fog = horizon colour.
- [x] `engine/kit/land.js` — splat terrain (grass/dry/dirt path/rock/snow by slope+height+noise, bump), distant ridge layers, instanced blade grass w/ gust wind + bends away from feet, flowers, rocks, branching trees w/ leaf cards + spherical normals (oak/pine/birch/bush), lake shader (fresnel sky reflection, ripples, glint, shore foam), fences.
- [x] `engine/kit/build.js` — canvas textures w/ bump (brick, siding, plaster, stone, roof tiles, shingles, planks, asphalt, paving), windows (frame, sill, mullions, glass, fake interior, curtains, night glow), doors, makeHouse (gable/hip roof w/ overhang, fascia, gutters, chimney, porch, fence, garden), makeApartment (cornices, balconies, AC units, storefronts w/ awnings + signs, rooftop tank/vents), makeStreet (lanes, crosswalk, curbs, tiles, lamps, benches, hydrants), buildTown/buildVillage presets.
- [x] `out/l11-showcase/` — ~14 s demo: face emotion montage → village walk + wave → town street jump/celebrate → golden-hour drone pull-back. Snap review, render.
- [x] Docs: levels.md L11, SKILL.md step 3 pointer, styles/stick-man.md, notes.md; memory note stick-man-standard → L11.

## Detail rules (user, 2026-12-08): hunt the little things in every topic
- Nothing floats: every character, prop, tree, rock, building and fence sits on the ground it stands on (sample the terrain height at the base; sink bases a few cm; buildings get a foundation that reaches below the lowest corner on slopes; shoe soles touch the ground when planted).
- Keep a "details found + fixed" list below while building; check each snap for floating, clipping, z-fighting, seams, mismatched materials, popping, sliding feet.

### Details found + fixed
- Old rig: spherical feet sank ~2 cm or hovered depending on pose → HD shoes put the sole bottom exactly at ankle − 0.06 (motion.js ANK) and lie flat when planted.
- moveAlong: speed now ramps in/out (no instant start/stop slide); gait phase locked to distance (no foot skate).
- HD eyelids: scaled caps rotated as ellipsoids let the eye white poke out above the lid → lids now rotate inside a pivot scaled like the eye (always enclose it).
- Open mouth: flat strip chords dipped under the curved face → black hole z-fighting in the mouth → strips are 5-row grids projected onto the skull.
- Hero lids stood out as a full "goggle" ring → eye sunk deeper, lids 1.07/1.05 instead of 1.1.
- Wave: forearm swung past vertical so the hand went behind the head → elbow range 0.65–1.25 rad, hand stays forward-up; `side: 'L'|'R'` picks the camera-side arm.
- Terrain shader "Missing main()": injected splat code replaced the whole shader → now prepended to the original.
- Distant mountains shimmered (moiré) → detail noise + strata fade with distance.
- Dirt path read grey-blue (env reflection) → warmer dirt colour, terrain envMapIntensity 0.35.
- Grass blades too wide (looked like straps) → 0.034 m blades.
- Rocks rendered almost white → vertex colours linearised.
- Shop windows had bedroom curtains → `shop` flag: store interior, no curtains; curtain palette varied instead of all red.
- Night street too dark / lamps glowed but lit nothing → real point lights move to the lamps nearest the focus; brighter lamp heads.
- Showcase: town showed behind the hook face, hero cropped in the walk, camera inside buildings, long blur shots → reworked facings/cameras, 0.24 s swoosh windows only at cuts.
- Bloom made the white face lines glow → bloom threshold 1.0 (only lamps/sun glints).
- HD rig facing: face looks along local +z (not +x) → close-up hero showed the back of his head; documented `rotation.y = 0` for a +z camera.
- Black blob on the cheek during emotion changes → spring overshoot made blush opacity negative; 0..1 face params now clamped.
- Sweat never showed → tears and sweat shared one material and tears faded it to 0 → separate tear material.
- Sweat drop was upside down (point at the bottom) → flipped: round belly down, point up.
- Kept sweat/tears/blush clean in the close-up framing (head no longer cropped at the top in the final face beat).

