# Knowledge base (read this instead of old chats)

A short index of what past sessions learned. Each line says where the full detail lives. Keep it short: add one line per new lesson, and fix lines that go stale. Rules the user gave live in `CLAUDE.md`, `SKILL.md` and Claude Code memory; this file holds the **how**, not the rules.

## Where things are
- Shorts process: `.claude/skills/shorts-video/SKILL.md` (the user's doc, word for word) · render split: `RENDER.md` · Blender toolkit: `blender/BLENDER.md`, `blender/toolkit.py`
- Style kits: stick men = `blender/toolkit.py` · Mervin/SAME = `blender/lowpoly.py` · Roblox/blocky = `blender/blocky.py`
- Each video: `out/<slug>/` = `script.md`, `prompts.md`, `shots.json` (voice timing), `blender/world.py` + `shotNN.py`, `renders/` · **`out/<slug>/STATUS.md` = where that video stands and what is next** (read it first when resuming)
- Audio: `scripts/eleven.py` (voice, align, sfx) · `scripts/song_bed.py` (user's song -> instrumental bed) · `scripts/mix_final.sh` (voice + music) · `scripts/subtitles.py` (word captions, only when asked)

## Pipeline commands
- Test one frame: `cd out/<slug>/blender && /opt/bpy/bin/python shotNN.py -- <frame|a|b|c> 30 8` (frame in 12 fps key units)
- Render all: `WORKERS=2 PCT=50 SPP=10 bash blender/render_queue.sh out/<slug> [shots]` (resumable; skips finished frames; delete a shot's `renders/tmp/shotNN/f_*.jpg` to redo it)
- Assemble: `python3 blender/assemble.py out/<slug>` -> `short_phone.mp4` (uses `mix.wav` if present, else `voice.mp3`)
- Subtitles: `STYLE=word python3 scripts/subtitles.py out/<slug>` -> `short_phone_subs.mp4`
- Song bed: `python3 scripts/song_bed.py <song> out/<slug> <video secs> [--first 60] [--start 1.1] [--speed 2]` then `ffmpeg -i voice.mp3 voice.wav` and `DUCK=0 bash scripts/mix_final.sh out/<slug> <secs>` (DUCK=0 = one steady music level)

## Machine limits (cloud container)
- 4 CPU cores, 15 GB RAM. Ocean exteriors ~5 GB per Blender process, interiors ~1 GB: run 2 exterior + 2 interior workers max. ~4-5 frames/min total at 50% / 10 spp.
- Ocean modifier render grid is about res^2+1 per tile side (viewport lies): rep 37 / res 10 used 14 GB and got OOM-killed. Keep res <= 7 after scaling.
- Background waits: max 2 h per `run_in_background` command; re-arm a waiter when it times out. Never `until grep Error` on logs (Cycles prints a harmless CUEW "Error opening the library" warning).
- demucs (vocal removal) lives in `/opt/demucs` (install torch from PyPI; download.pytorch.org is blocked; model host dl.fbaipublicfiles.com is allowed).
- Spotify/streaming links can't be downloaded: ask the user to upload the audio file or a screen recording with sound.

- Faster renders = more machines, not more agents here: `create_session` helper cloud sessions (model sonnet) on the session branch, each renders its shots (or a slice: `FRANGE=lo-hi` env on `shotNN.py -- anim`) and pushes frames with `git add -f` to its own `claude/<x>-frames-*` branch; the lead copies them in (`git checkout FETCH_HEAD -- <paths>` then `git reset`). Helper machines rendered ~3x faster than this one (boat short, 2026-12-14).

## Blender lessons (bpy 5.3, Cycles CPU)
- Parts float off a head when its origin isn't where parts are placed: blocky.py heads have their origin at the neck.
- Camera clip_end defaults ~1 km: raise it (20000) for huge ocean shots or far sharks vanish.
- Scaling a world up (`W.embiggen` in the boat short): people, waves, clouds, gulls keep their size; use anchors for close-up sets; lights energy x S^2.
- Camera dipping under the sea shows white (haze on the sea's underside): use `W.underwater()` (murk volume + caustic underside + bubbles) or keep the camera above the troughs. Probe camera heights before rendering.
- Things that ride with the camera (gulls) follow it under water: clamp their z.
- Face soot dots read as extra eyes; hair pokes through hats unless built `under_hat`.
- Smooth-shaded subdivided puffs (clouds, smoke) look far better than flat icospheres.

## Saving
- Work on the session branch, then merge to `main` (user rule: every addition and note goes to main, no duplicate files). Song audio, mixes and previews stay out of git (`out/<slug>/.gitignore`).
- (Giant's Hand 2026-12-14) Lava/emissive Voronoi mats read as dark rock on small blobs: give splashes their own hot emissive mat. Key cameras every few frames in a moving set's own space (sparse world keys clip through tilted ground). Big stone heads need a neck + dark pupils to read; sparse glowing cracks (mask by noise) beat a dense net. Cirrus swirls into rings when the camera looks straight up: W.no_cirrus(). Rate limit can kill all 4 build agents at once: resume each with SendMessage, their work is on disk.
- 2026-12-15 stick2d (2D skia engine, `skills/shorts-video/stick2d/`): music-only split-screen comparison Shorts. Renders ~40 fps locally, so cloud render helpers are not needed (say so). User wants MINIMAL: `S.PLAIN=True` (solid heads, no faces/clothes), dark grey rooms, feeling from body language + warm vs cold light. The user asked for a short opening message (0.5-6 s), an exception to the no-words rule for this video only.
- 2026-12-15 MOTIVATION = the user's name for the Grateful vs Rude Boss style (rule in shorts-video SKILL.md). The user asked for the first one without music: `ffmpeg -i short_phone.mp4 -an -c:v copy short_phone_nomusic.mp4`. Next upgrades: no head squash on turns, steadier zoom between beats, less empty space at the top.
- 2026-12-15 stick2d trap: a Track holds its first value from -inf and EASES to the next key, so key every animated property at t=0 (and just before it moves) or it drifts the whole beat. MOTIVATION #2: no music anywhere (user); one CAM for all beats; life meters HUD fill the empty top.
- 2026-12-16 MOTIVATION #2 (Balanced vs One Track) approved by the user ("good build"). Keep: one CAM for all beats, snap turns, meters HUD, calm acting, silent, motiv.py/motiv_run.py. Next: less head crowding in groups, warm-tinted laptop glow on the good side.
- 2026-12-16 house.py: cutaway dollhouse per panel (4 rooms, Stage per floor in standard stick2d coords scaled 0.6, room light/shade, knockable door). For stories that move around a home.
- 2026-12-16 Slide Tester (Roblox water park): `world.py` sweep() builds slides as U-troughs along points with floor-normal hints (parallel frames, loops OK); `W.ride` keys a lying rider per frame, oriented on the body middle (tangent at the feet pokes the head through tight curves), offset 0.72U (head radius > torso depth). Booleans must cut the grass plane too, or it covers sunken pools. eleven.py voice now takes `--voice ID --pitch semitones` (rubberband, formants kept).
- 2026-12-16 Helpers can hit the 5-hour usage cap mid-render (session shows FAILED, renders may still finish). After the reset, send_message to resume, re-split the leftover shots, and have this session render the last shot of the slowest helper as a hedge; fetch_frames.sh copies only missing frames, so double work is harmless. Local speed: about 8 s/frame at 50%, 10 spp, 4 workers.
- 2026-12-17 Render cost: `toolkit.add_haze` mixes Emission into every material, so Cycles samples every mesh as a light. Setting `material.cycles.emission_sampling='NONE'` on non-glow materials cut interior frames ~25% (out/taller-every-month/blender/kit_q2.py `haze_not_lights`). Time frames on a quiet core: build agents pinned to the same core read 2-3x slow.
- 2026-12-17 blocky.py: `body` lean/side tilts the legs too; kneel/sit poses must add the lean back onto `ll`/`rl` and plant the feet (kit_q1/q3 `plant`). A rig wider than a door (shoulders ~0.78*h) can't duck straight through; shuffle sideways.
- 2026-12-19 Flashback look: `python3 scripts/oldfilm.py out/<slug> NN` turns rendered frames sepia + vignette + grain + flicker before assemble (keeps originals in shotNN_orig).
- 2026-12-20 render_queue workers make 0-byte placeholder frames first: to stop a queue when a shot is "done", count `find -size +0` frames, never `ls | grep -c` (killed 4 in-progress frames once; re-run the queue for that shot to fill them).
- 2026-12-21 Snow Globe: bpy 5.3 GN modifiers no longer take ID props (`md['Socket_1']` fails): put Value/Vector nodes inside the group and keyframe THEIR values (world.py `snow`/`snow_set`). `scripts/merge_shots.py out/<slug>` merges align's per-sentence shots.json into one shot per Voice-script line (+ frames). Keep any non-spoken note OUT of `## Narration` (align reads it). Thin glass sky: Transparent+Glossy mix with fresnel x0.22 (full fresnel mirrors the bright ground over everything), cam-only visibility; inside-sphere glare bands must use Object coords, not Normal (normals flip for backfaces). Check framing numerically (world_to_camera_view) before each look render.
- 2026-12-21 Snow Globe open bugs (fix in shared files): blocky.py B.ring only thins height, never vanishes (hide by key); world.py carpet() random-value wired to wrong output -> tufts up to 13 m where carpets overlap; rope stakes parented to house; kitchen bowl upside down. Giant eyes: matte black + small white glint on surface, no bounce light on town.
- 2026-12-21 Build agents now run in git worktrees (isolation: worktree), commit on own branch; lead merges accepted ones (HELPERS.md). Start with next video. No per-merge approval: lead merges silently, one merge to main at delivery.
- 2026-12-21 Snow Globe delivered (58.5 s). Render time: 6 cloud helpers + lead, ~50-75 min for 1404 frames; check black/flash frames at shot ends and near-camera puffs before assembling.
- 2026-12-21 Quality rule: user saw a 28%/5spp draft video as 'grainy and shitty'. Never send low-res draft video; previews = final quality (PCT=75 SPP=16) and motion blur OFF (blur smeared half the frame even at 100%). `scripts/render_slice.sh` renders part of a shot.
- 2026-12-21 Slow scene build: `bpy.ops.object.join` / `closest_point_on_mesh` force a full depsgraph refresh per call (100 s). Use bmesh join (ocean-drained world.py `join`).
- 2026-12-22 Speed: set `m.cycles.emission_sampling = 'NONE'` on every material before B.finish() (haze emission makes each mesh a lamp): about a third faster, same picture (ocean-drained kit_q2.py `K.lean`). Put it in every new video.
- 2026-12-22 Build agents share one scratchpad and overwrite each other's files: tell each to use its own subfolder. If the usage limit stops them, SendMessage resumes them after the reset; schedule a send_later for the reset time straight away.
- 2026-12-22 Ocean Drained delivered (57.5 s, 1380 frames at 75%/16 spp): 9 helpers + lead, ~95 min of rendering. `CRF=20 STYLE=word python3 scripts/subtitles.py ...` gives a phone-friendly 75 MB (CRF 17 = 112 MB), still sharp. mp4s are gitignored: the sent file is the copy that lasts.
- 2026-12-22 Open bugs in ocean-drained shared files (fix before reuse): deep.py `D.rain` returns after 1 of 6 groups (`return gs` inside the loop); `D.surface` blocks the sun; `D.town` TownPad overlaps a footprint; `rock_mat` bands shimmer far away; world.py `W.cliff` floor reads as water at the horizon; `W.gz` dips before the edge; `W.mask` lenses opaque. render_block stills ignore RTHREADS.
- 2026-12-22 Sound effects (user: "don't have an overwhelming amount of effects and don't make them too loud"): about 1 sound per shot, only for things on screen, quiet gaps kept, ~16 dB under the voice. `blender/mix_sfx.py` quiet mode ("db", "dur", "fi", "fo", "ss" in sfx.json; example out/ocean-drained/sfx.json), then mux mix.wav into the finished mp4 with `-c:v copy`. Check AI clips by spectrum first: "deep/low" prompts come back bass-only (silent on phones), wind clips hide a whistle or hum -> use `scripts/soft_wind.py`. scribe_v1 audio tags are useless for checking clips.
