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
3. **Motion**: animate each shot from its key frames with a free, watermark-free open-weight image-to-video model: Wan (2.x I2V, first/last-frame) or LTX-Video. $0 spend: no paid APIs, no watermarked tools.
   - The motion acts out that shot's sentence literally (who moves, which way, towards or away from camera).
   - Each clip matches its voice timing exactly (trim or retime to the shot's start/end from the timings table).
   - Keep the flat 2D character look and outlines; reject clips that morph faces, add text or drift off-model.
4. **Hand back** per shot: key frames (`shotNN-a.jpg`, `-b`, `-c`), clip (`shotNN.mp4`, 1080x1920, exact duration), and a one-line note on anything off-spec.

## User gates (do not skip)
1. **First-frame review**: before the full build, send the user the first key frame of shot 1 (or of each quarter's first shot) and wait for approval of the look.
2. **No other gate** (user, 2026-12-11): once the first frame is approved, do not ask again: no motion-preview approval, no per-shot approval. Self-review every render at full size, fix your own mistakes, and keep going; the user messages if they see something missed or want a change.
3. All 4 agents finish their quarters. Post progress updates during long renders; the user wants them.

## Assembly
Concatenate the 12 (or N) clips in order on the voice track, check total length equals the voice length, export 1080x1920 MP4. Music and SFX only if the user asks.
