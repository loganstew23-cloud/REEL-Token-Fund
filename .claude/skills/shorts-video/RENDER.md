# Render standard: 4 parallel render agents (2026-12-11)

Applies to every Short once the narration (Step 3), the shot prompts (Step 6) and the voice timing (`scripts/eleven.py align` or the user's voice file) are set. Mirrors the Paperclip Short setup.

## The split (always 4 agents)
Split the shots into 4 contiguous quarters, as evenly as possible; earlier quarters take the extra shot when it does not divide evenly.
- 12 shots: 1-3, 4-6, 7-9, 10-12
- 11 shots: 1-3, 4-6, 7-9, 10-11
- 8 shots: 1-2, 3-4, 5-6, 7-8
- 15 shots: 1-4, 5-8, 9-12, 13-15

Launch the 4 agents in parallel, one per quarter: `shorts-render-q1` … `shorts-render-q4` (`.claude/agents/`). Where those agent types are not available (for example a project coordinator that runs threads), start 4 threads or subagents with the same quarter split and give each the brief below. Give every agent: its shot range, the narration sentence for each of its shots, the Step 5 style sheet and character sentences word for word, the shot timings, and the shared contract file.

## Before the split: shared contract
Write one `CONTRACT.md` for the Short (see the Paperclip one): Blender axes and units, camera conventions, the fixed character sentences, recurring sets and props, the look rules below. Every agent builds to it so the quarters match. Put shared builders (characters, props, sets) in one place so all 4 reuse them, e.g. `blender/chars.py`, `blender/env.py`.

## Each agent's job
1. **Build** its sets and characters in Blender (`/opt/bpy/bin/python script.py`, bpy 5.3, Cycles + OpenImageDenoise; install with `bash scripts/setup_blender.sh`). Sets from Poly Haven CC0 models, textures and HDRIs (`python3 scripts/polyhaven.py <id>`; api.polyhaven.com and dl.polyhaven.org work).
2. **Key frames**: render 2 to 3 high-detail key frames per shot at 1080x1920.
   - Characters read FLAT 2D cel-shaded: big round white heads, dot eyes, simple mouths, thin limbs, flat-colour clothes, thick black outlines (mostly emission + ~22% diffuse, inverted-hull outlines).
   - Sets read RICH 3D: PBR materials, bevels, clutter, real shadows, warm soft daylight.
   - Depth of field: render foreground (background as holdout) and a background plate, blur the plate and composite (`comp.py`).
   - Colour: view transform Standard, look Medium Contrast, exposure -1.0 (AgX/Filmic turn reds pink).
   - No captions, subtitles, logos or words anywhere; only a number on a prop.
3. **Motion** (user-approved method, Paperclip shot 1, 2026-12-11): animate **in Blender itself**: free, no watermark, on-model every frame. Open-weight image-to-video (Wan / LTX-Video) is only an option where a GPU or a reachable free Space exists; the cloud sandbox has no GPU and blocks *.hf.space, Replicate and fal.ai.
   - **Static plate, once:** desk/props layer sharp (room held out, characters hidden from camera and shadows) over the blurred room plate.
   - **Character layer per drawing:** rebuild the character with an interpolated pose (grip/hand world targets, head tilt/pitch/yaw, lean, expression), everything else as holdout so props in front still cut it out, `film_transparent`, Cycles 5 samples + denoise (flat emission characters stay clean). About 25 s per 1080x1920 drawing on 4 CPUs.
   - **On twos:** 12 drawings per second shown at 24 fps. Slow 2D push-in on the composite (1.00 to 1.06, never stalls).
   - **Acting = the sentence, literally:** beats written against the shot's time range; anticipation before big moves, eased arcs, a blink, an expression change on the key word; props switch from grip to resting spot on the release drawing.
   - **Assemble:** `python blender/assemble.py <animdir> <bg_plate.png> <t0> <t1> voice.wav shotNN.mp4`: composite, push-in, exact voice slice.
   - Reference implementation: `blender/anim1.py` (timeline functions `grip_at`, `pose_at`, `place_clip`; jobs `plate`, `frames`) with the shared builders in `blender/` (`chars.py` cast + pose API, `env.py` living room, `sets_int.py`, `sets_ext.py`, `shot1.py` look pass, `comp.py` DOF). Poly Haven assets are not committed: re-download with `scripts/polyhaven.py` into `blender/assets/` (see `blender/CONTRACT.md`).
4. **Hand back** per shot: key frames (`shotNN-a.jpg`, `-b`, `-c`), clip (`shotNN.mp4`, 1080x1920, exact duration), and a one-line note on anything off-spec.

## User gates (do not skip)
1. **First-frame review**: before the full build, send the user the first key frame of shot 1 (or of each quarter's first shot) and wait for approval of the look.
2. **No other gate** (user, 2026-12-11): once the first frame is approved, do not ask again: no motion-preview approval, no per-shot approval. Self-review every render at full size, fix your own mistakes, and keep going; the user messages if they see something missed or want a change.
3. All 4 agents finish their quarters. Post progress updates during long renders; the user wants them.

## Assembly
Concatenate the 12 (or N) clips in order on the voice track, check total length equals the voice length, export 1080x1920 MP4. Music and SFX only if the user asks.
