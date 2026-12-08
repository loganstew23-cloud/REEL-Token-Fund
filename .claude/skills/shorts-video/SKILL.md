---
name: shorts-video
description: Make vertical YouTube Shorts (9:16, ≤60s) as three.js animations with a hook-first opening, word-glow captions, camera swooshes, SEO keywords and a written script. Use when the user asks for a short, reel, TikTok or animated video, or picks a style (Low-Poly PS1, Rubber Hose, Lego, Retro 90s Cartoon, Stick Man, Pixar-like).
argument-hint: "<topic> [style] [length] | ops"
---

# Shorts Video

Load only what the job needs: the ONE chosen file in `styles/`, plus `notes.md` (user preferences, always) and `levels.md` (quality bar reached so far). **Always** also load `PROMPTS.md` and write each stage's self-prompt in full (filled-in blanks) into `out/<slug>/prompts.md` before doing that stage; run its self-review prompt after every snap. Do not read other style files.

## Workflow
1. **Brief.** Topic, style (ask once if missing: list `styles/` filenames), length (default 30–45s), voiceover file or none. Check `notes.md` first and apply it.
2. **Script** → write `out/<slug>/script.md` using the format below. Show it to the user and wait for an OK before building (cheap to change now, costly later).
3. **Build** → make `out/<slug>/scenes.js` modelled on `example/scenes.js` (exports `duration`, `vo`, `shots`, `setup`, `update`). Only this file per video; the engine is shared. Style rules come from the style file. Reuse `engine/kit/` (import from `/engine/kit/…`): **Stick man = L11 standard: start from `out/l11-showcase/scenes.js` — `hero.js makeStickManHD` (HD rig, hands, shoes, shader eyes), `emote.js` (emotions, lip-sync), `anim.js` (springs, poseTrack, ACT actions, moveAlong), `sky.js`, `land.js` (terrain, grass, trees, lake, fences), `build.js` (houses, apartments, streets), `fps`/`subframes` exports (see levels.md L11). Realistic animals + crowds still come from L10 `out/what-if-all-animals-attacked-humans/` (scenes.js + cast.js + worlds.js), on top of L9 (`out/what-if-all-ants-one-giant-ant/`)**; `motion.js` (realistic foot-locked walk/run/panic gaits + idle/startle/recoil/cower/cheer/flex/sit acting, per-person seeds — every person uses it), `crowd.js` (`stampCrowdSlots`: crowds in motion slots, never lockstep), `models.js loadAnimated` (realistic textured rigged Sketchfab animals: `tint: '#ffffff'` keeps the texture, ink outline on every model; animals bigger than a person in life are bigger than the hero), `balance.js` (ornate brass scale), `critters.js` (procedural rat), `util.js boxUV/smokeTex`; vet every model first with `node scripts/clipsheet.mjs <model> <outDir> --size <m>` (every clip, side-on, next to a 1.95 m stick man: find loop windows, flipped exports (`--rotx/--rotz`), props to strip) and bake fixes with `/opt/bpy/bin/python scripts/fixmodel.py -- in.glb out.glb --rotx 90 --dropobj Name` then `blender_squeeze.py`; clips whose hip bone is keyed in another frame (animal on its side/tail in one clip) → `node scripts/fixtrack.mjs <model> <bone> <clipRegex> --rotx 90 [--rotonly]`; every animal in every scene (hook included) is realistic + textured; `nature.js` (realistic sky dome + sun/clouds, ridged mountains, grass clumps, realistic trees/forest), `ant.js` (detailed creature + instanced swarm), `post.js` (iris transitions, bloom, grade), `diagram.js` (stat panels), `terrain.js` (`buildWorld` + per-frame `updateWorld(mode)`: physical Sky with baked env, slope-coloured terrain, rocky perch, swaying grass, 3D near pines + billboard forest, rippling lake, storm rain/lightning/low clouds), `toon.js` / `stickman.js` / `toonworld.js` / `toonsets.js` (toon preset: cel materials + outlines, stick man rig, detailed meadow, Earth cutaway, tunnel, beach, core chamber), `sea.js` (whales, squid, underwater world, stomach, ocean surface), `eagle.js` (pattern for detailed creatures: `featherCoat` 3D feathers, lofted `hookedBeak`, aviator shades, Cuban chain + pendant). Preview a close-up snapshot before the full render. Models go in `out/<slug>/` as compressed GLB.
3a. **Viral polish (L13)** → every hit/landing/grab uses `engine/kit/impact.js` (anticipation → blink strike → hit-stop + flash + low-freq shake + ground ring); fix every `[pace]` line snap prints (hook ≤1.5 s, no gap >3 s). Toon look: `engine/kit/toonfx.js` + `out/toon-story-template/`.
3b. **Real 3D props (on by default)** → pull detailed CC0 models instead of hand-building props: `python3 scripts/polyhaven.py --search ship barrel palm` then `python3 scripts/polyhaven.py <id> …` → `assets/models/<id>.glb` (+ `thumbs/`, check them). In scenes: `import { loadModel } from '/engine/kit/models.js'; const crate = await loadModel(THREE, 'wooden_crate_01', { size: 1.2 });` (toon-restyled + outlined to match the cast; `toonify: false` keeps PBR). More models from Sketchfab (needs the user's API token as an environment Network secret for api.sketchfab.com): `python3 scripts/sketchfab.py --search "pirate ship"` then `sketchfab.py <uid> <name>` (check the licence; credit CC-BY authors). Any other .glb (Spline, Meshy, Tripo, user files) goes in the project folder: `loadModel(THREE, '/project/x.glb')`. Blender headless (`blender -b --python …`) is available for modelling, baking and conversion: `scripts/blender_glb.py` converts gltf/fbx/obj → glb. Setup once per session: `bash scripts/setup_blender.sh` (apt Blender 4.0 for `blender -b`, Blender 5.3 as Python module in /opt/bpy, Draco bridge built from `scripts/draco_bridge.cpp`). Downloads are auto-squeezed (`scripts/blender_squeeze.py`: Draco geometry, colour-only textures, triangle budget; ~15× smaller) so `assets/models/*.glb` stay committed (16 models, 21 MB). The cloud environment must allow api.polyhaven.com + dl.polyhaven.org.
4. **Self-review** → `node scripts/snap.mjs out/<slug> <dir> t1 t2 …` (frames + contact sheet) — snapshot ~8 frames across the video and critique each like the user would (blobby shapes, dark/hazy/washed lighting, dull colour, primitive props, stiff motion, cropped framing, overlapping objects). Fix everything found before showing or rendering.
5. **Render** → in this skill folder: `npm i` once (local machines also need `npm i playwright && npx playwright install chromium`; cloud sessions already have Playwright), then `node scripts/render.mjs out/<slug> [voice.mp3]` → `out/<slug>/short.mp4` (1080×1920, 30fps, whoosh SFX auto-added on swoosh/whip). Live preview: add `--preview`, open http://localhost:5173. Voiceover word stamps: save as `out/<slug>/words.json` `[{word,start,end}]`. No Whisper (cloud blocks model downloads)? `python3 scripts/pace_voice.py voice.mp3 lines.txt out/<slug>` aligns by pauses, adds beat gaps, writes `voice.wav` + `words.json`. Music: `python3 scripts/music_bed.py out/<slug> <dur> --drop a b --swell s e --voice out/<slug>/voice.wav` → `mix.wav` (render with it).
6. **Fixes** → edit only the scene or caption that changed; re-render.
7. **Level up** (after the user approves) → move reusable code into `engine/kit/`, append a level to `levels.md` (what was achieved, how, what the user rejected). Read `levels.md` at step 3 and start at the latest level, never below.

## Ops check (`/shorts-video ops`, "catch me up", "what should I post")
Run in parallel, keep it to one screen:
- Web search: what's trending now (memes, games, music, shows, animal/news stories) that fits the user's past videos in `out/` and `notes.md`.
- If Gmail/Drive are connected (or `gia-chief-of-staff:ops-check` is installed, run it): sponsor, collab and brand emails; draft replies only, never send.
Output: **Priority** (1–3 things to do today) · **5 video ideas** (title, hook shot, style, 3 keywords each) · **Inbox** (if connected) · **Follow-ups**. User picks an idea → normal workflow.

## Hard rules
- **Scene 1 (0–2s) = the subject, alone.** The thing/person/animal the video is about, big, centered, slow push-in. No narrator or side character yet. Story starts at scene 2.
- **One idea per scene, 2–4s each.** Cut on the beat of the words.
- **Captions** (CapCut/Hormozi style): 1–3 words on screen, heavy rounded font (Montserrat/Poppins 900), white, 8px black stroke, low on screen (top at y≈76%, above the Shorts UI). The word being spoken scales to 1.15 and glows (`#FFE600`, text-shadow 0 0 24px). Timing from voiceover word stamps (`whisper --word_timestamps True`) if given, else ~2.6 words/s.
- **Drone camera, never still.** Quick, action-packed moves that fly from spot to spot (sweeps, fly-throughs, reveals, pull-backs) but super smooth, like a drone pilot directing the shot: spline paths, constant speed, gentle banking, no jerks. The camera never stops moving, not even at the start or end of a shot. If the camera is still or slow, the character must be moving or doing an action. Default `move: 'drone'` with 1–3 `via` waypoints; use the table moves for accents.
- Characters: real people and existing characters appear as stylized parody/fan-art in the chosen style. Never show them saying or endorsing things as if real; no fake news. Tell the user monetized videos with copyrighted characters may get claimed.

| Move | Use when | `shots[].move` |
|---|---|---|
| Drone flight | default for every shot | `drone` (`via`: [{pos,look},…], `bank`: max roll, default 0.1) |
| Swoosh swing | scene/location change | `swoosh`, 0.4–0.7s: arcs around target + blur + whoosh |
| Push-in | emphasis, reveal, hook | `push` |
| Whip pan | "meanwhile", contrast | `whip`, 0.25s |
| Dolly zoom | shock/realisation | `dolly` |
| Orbit | show off an object | `orbit` (`amount`: degrees) |
| Shake | impact, joke punch | `shake` (`amount`) |
| Low angle / top-down | power / overview | `static` + angled `from` |

## script.md format
```
# <Title, ≤60 chars, keyword first>
Hook (0–2s): <subject shot> | VO: "<hook line, curiosity gap>"
## Scenes
1. [0-2s] <shot> | cam: <move/static> | VO: "..."
2. ...
Ending: loop line that flows back into scene 1, or a question for comments.
## Upload
Title: ... | Description (2 lines, keywords natural) | Tags: 10–15 | Hashtags: #shorts + 3 topic tags
Keywords: <5 search terms people type now>
```

## notes.md
User's standing ideas, fixes, characters and new styles. When the user gives a lasting preference, append one line there. To add a style: new file in `styles/` using the same 5 headings.

Three.js rules: three r187 ES modules, addons from `three/addons/…js`, `Timer` not `Clock`, `colorSpace = SRGBColorSpace` on colour textures, dispose on removal. Unsure of an API → threejsresources MCP if connected.
