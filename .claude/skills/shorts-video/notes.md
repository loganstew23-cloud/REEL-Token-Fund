# Standing notes (user preferences — append one line each)
- First scene always shows the main subject only, as the hook.
- User records voiceover straight, no pacing. Claude adds pauses, beat-drop gaps and loop trail-off in the edit (split/stretch audio with ffmpeg at word stamps).
- Background music: always quiet (well under the voice), slightly interesting (simple groove + chords), can swell briefly at key moments.
- Quality bar: high-detail land textures and terrain, high-detail characters with real anatomy-like shapes (no blobs), smooth natural movement, believable physics. Preview a character close-up before full render.
- All props and backgrounds are 3D, highly detailed, and placed in sensible, realistic positions.
- Subtitles sit low on screen (y≈76%), above the YouTube Shorts UI.
- After every video: save the achieved quality level (graphics, animation, design techniques + settings) to levels.md and reusable code to engine/kit/. Never start below the latest level; learn from every past video.
- Get it right the first time: before showing anything, self-review every frame like a critical viewer (realism, lighting/haze, colour, detail, framing, motion) and fix what the user would likely flag. Don't make the user request fixes.
- Every video session: keep /caveman:caveman (reply style), /gia-chief-of-staff:ops-check (trends/inbox) and /obsidian:json-canvas (storyboard.canvas per video) active and use them alongside the workflow.
- Look = 80% animated cartoon / 20% 3D: real 3D models + camera, but toon (cel) shading with 2–3 tone steps, bold black outlines, bright flat saturated colours, simple soft shadows. Never flat 2D paper, never photoreal/PBR-heavy.
- Stick man anatomy: exactly 1 torso, 2 arms, 2 legs (smooth tubes, rounded joints), no extra/stray bones; preview a close-up before any wider shot.
- Fact-explainer shorts: add HUD cards (DOM overlay: gauges, timers, counters, sliding labels) kept above the captions; never let labels cross caption area or get cropped on push-ins.
- Topics: pick uncommon "what if" ideas with a twist (user rejected "Earth stops spinning" as too common; loved "teaspoon of neutron star").
- Brightness: bright and punchy, but never blown out — clamp highlights, subtle bloom only on true glows.
- Stick man STANDARD = L9 (giant ant video): every new stick man video starts from `out/what-if-all-ants-one-giant-ant/scenes.js` + nature/ant/diagram/post kits; never below that level of detail in graphics, animation, character faces, backgrounds (realistic sky, sun, clouds, mountains, trees), props, buildings, lighting, stats and camera.
- Hook: subject on screen from frame 1 with big motion in the first seconds, and a NEW twist every video tied to the topic (growth is just one option; never reuse the last video's hook idea).
- Backgrounds: realistic (sky dome with sun + clouds, ridged mountains, realistic trees/forest, dense grass); cast stays toon. Check layering on every frame and transition before rendering.

- Audio: never dead air. pace_voice fades every cut (40 ms in / 80 ms out); music_bed sidechain-ducks the bed under speech and lets it rise to ~18 dB below the voice in pauses; the beat drop is a dip (50%), not silence; the bed fades only in the last 0.35 s. Check with silencedetect (-50 dB, 0.2 s) = 0 hits before sending.
