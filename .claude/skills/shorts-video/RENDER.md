# Render standard: 4 build agents + 1 render queue (updated 2026-12-11)

Applies to every Short once the narration (Step 3), the shot prompts (Step 6) and the voice timing (`scripts/eleven.py align` → `shots.json`) are set. The format, look and toolkit are in `blender/BLENDER.md`; the worked example is `out/the-mirror-that-gave-a-village-sunlight/`.

## The split (always 4 agents)
Split the shots into 4 contiguous quarters, as evenly as possible; earlier quarters take the extra shot when it does not divide evenly.
- 12 shots: 1-3, 4-6, 7-9, 10-12
- 11 shots: 1-3, 4-6, 7-9, 10-11
- 8 shots: 1-2, 3-4, 5-6, 7-8
- 15 shots: 1-4, 5-8, 9-12, 13-15

Launch the `shorts-render` agent (`.claude/agents/`) 4 times in parallel, once per quarter q1..q4, each with `isolation: "worktree"` (own branch; the lead merges accepted ones: `HELPERS.md`). Give every agent: its shot range, the narration sentence per shot, the style sheet and character sentences word for word, the shot timings and frame counts (round(len × 12)), `CONTRACT.md` and `AGENT_BRIEF.md`.

## Before the split
Write `out/<slug>/CONTRACT.md` (world height field and layout, sun, cast with one detail + one colour each, recurring sets and props, continuity) and `AGENT_BRIEF.md`. Put the video's shared world in `out/<slug>/blender/world.py` (built from `blender/toolkit.py`) and render shot 1's first frame yourself: that look is the one user gate.

## Each agent's job
1. Write its `shotNN.py` scripts from `blender/shot_template.py` with the toolkit; story-only builders go in `out/<slug>/blender/kit_qN.py`.
2. Motion is keyframed in Blender (keys in 12 fps units, rendered at 24 real fps; snappy timing per BLENDER.md "Timing"): every verb in the sentence visibly acted out, camera moves eased, each shot exactly its voice span.
3. Check low-res single frames (`-- <frame> 30 8`), at most 1 render at a time, never `anim` (memory: ~2.7 GB per Blender process).
4. Render `a|b|c` key frames, hunt and fix flaws (floating parts, clipping, hidden props, continuity), hand back a found-and-fixed list.

## The lead
- Renders with 3 cloud render helper sessions + this session (always): `HELPERS.md`.
- Runs ONE resumable queue for all anim frames: `bash blender/render_queue.sh out/<slug>` (60% res, 12 spp, 4 single-thread workers). Re-run it after any restart or kill: finished frames are skipped.
- Reviews a contact sheet per finished shot and fixes flaws unasked; re-renders only shots that changed.
- Assembles: `python3 blender/assemble.py out/<slug>` → `short_phone.mp4` (length = voice length). Music and SFX only if the user asks.
- No captions, subtitles, logos or words anywhere; only numbers on props.
