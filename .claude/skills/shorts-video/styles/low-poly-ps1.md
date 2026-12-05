# Low-Poly PS1
- **Look:** 200–600 tris per model, flat faces, render at 320×568 then upscale with NearestFilter. Fog to hide draw distance.
- **Render:** MeshLambertMaterial flatShading, 64px textures NearestFilter, vertex snap shader (round clip pos to 1/160), no AA, 15-bit colour dither.
- **Characters:** blocky heads, texture-painted faces, no fingers.
- **Motion:** stepped anims at 12fps, slight vertex wobble, camera can jitter.
- **Palette:** murky teal, brown, dusk purple; `#2b3a42 #6b4f3a #8a6fa8 #d9c48b`.
