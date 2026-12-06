# Stick Man (default preset = approved look test v2)
- **Look:** 80% cartoon / 20% 3D. Toon (cel) shading, 3-step ramp, black inverted-hull outlines, bright saturated colours, soft shadows, gradient sky + light fog. Dense detail: grass tufts, flowers, bushes, trees, rocks, fences, mountains, puffy clouds, small life (butterflies, birds).
- **Kit (start here, never from scratch):** `engine/kit/toon.js` (toon, outline, skyGradient, sway), `engine/kit/stickman.js` (makeStickMan, POSE, mixPose), `engine/kit/toonworld.js` (buildMeadow: detailed meadow, optional dug hole with rim/shovel/sign). Reference frame: `out/what-if-fall-through-earth/look_test_toon_v2.jpg`.
- **Render:** perspective camera, renderer.toneMapping = NoToneMapping, PCFSoft shadows, no PBR/clearcoat.
- **Characters:** 3D stick figure: 1 torso, 2 arms, 2 legs (outlined tubes + round joints), black sphere head with big white cartoon eyes, brows and mouth; identity via one prop (red striped scarf = hero).
- **Motion:** fast fluid action, cloth scarf flutter, speed lines, exaggerated physics, squash on impacts.
- **Palette:** charcoal body `#2a2a31`, hero accent red `#ff2e3f`, bright greens/blues/sands for worlds.
