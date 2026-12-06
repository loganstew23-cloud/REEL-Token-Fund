# Pixar-Like 3D (stylized feature-film look, original designs)
- **Look:** soft rounded shapes, big expressive eyes, cinematic lighting.
- **Render:** MeshPhysicalMaterial (sheen for cloth, transmission for eyes), RoomEnvironment PMREM, key+rim light, ACESFilmic tone mapping, bloom 0.3, DOF.
- **Characters:** large head/eyes ratio, squashy cheeks, appealing silhouettes. Load GLB rigs if available.
- **Motion:** anticipation → action → overshoot → settle; arcs, eased everything.
- **Palette:** warm key `#ffd7a8`, cool fill `#8fb8ff`, saturated but soft.
- **Reference:** `engine/kit/` (Gangster Eagle build) — ACES tone mapping, RoomEnvironment PMREM, warm key + cool rim + hemi, PCF soft shadows, 3/4 camera angles for faces. Avoid bare spheres: layer real geometry (feathers/fur cards, sculpted beaks/noses).
