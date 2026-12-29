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
- blocky.py heads have their origin at the neck.
- Camera clip_end defaults ~1 km: raise it (20000) for huge ocean shots or far sharks vanish.
- Scaling a world up (`W.embiggen` in the boat short): people, waves, clouds, gulls keep their size; use anchors for close-up sets; lights energy x S^2.
- Camera dipping under the sea shows white (haze on the sea's underside): use `W.underwater()` (murk volume + caustic underside + bubbles) or keep the camera above the troughs. Probe camera heights before rendering.
- Things that ride with the camera (gulls) follow it under water: clamp their z.
- Hair pokes through hats unless built `under_hat`.
- Smooth-shaded subdivided puffs (clouds, smoke) look far better than flat icospheres.

## Characters (blocky.py + blocky_look.py)
- Look 2 since 2026-12-23: human faces, outfits, planted walk/run, blinks + breathing (automatic in `B.finish()`). The docstring of `blocky_look.py` lists it all. Old look for an old video: `BLOCKY_LOOK=1`. See any change with `blender/charsheet.py`.
- Trim pieces must not have `.lleg`, `.uarm`, `.shoe` in their name: old scripts repaint or reshape parts by name.
- `body` lean tilts the legs too: add the lean back onto `ll`/`rl` and plant the feet (`A.plant`). `B.finish()` sets every key to Bezier, so `A.linear()` before it does nothing: key past both ends of the shot.
- `BT.hold` offset is in U; the fist ends at z = -1.07, so a held prop goes at about -1.3. Lantern: hang it at -0.88 U. `Q.ik/act` (every-volcano kit_q2/q3) puts a hand exactly on a point.
- Anything stuck on an eyeball must sit below the closed lid. Look at one frame with eyes SHUT, one FROM BEHIND (a goggles strap looked like a mouth), and face close-ups, before rendering.
- `cap` brim cuts wide eyes: raise it (basement-city `kit_q1.man63`). Shoulders are ~0.78*h wide: shuffle sideways through a door.
- A figure reused from another set brings its lights along (statue(): StL + StF): delete them.

## Sets, light, materials
- Speed: `m.cycles.emission_sampling = 'NONE'` on every non-glow material before finish (haze emission makes each mesh a lamp): about a third faster, same picture.
- `bpy.ops.object.join` / `closest_point_on_mesh` refresh the whole scene per call (100 s): use a bmesh join (ocean-drained world.py `join`).
- bpy 5.3: GN modifiers take no ID props (`md['Socket_1']` fails): put Value nodes in the group and key those. New shape keys default to ON: set `sk.value = 0`. Object-coordinate materials swim on a bent mesh: use rest coordinates (`kit_q3.fix_rest`).
- Thin glass: Transparent + Glossy, fresnel x0.22, camera-only; inside a sphere use Object coords, not Normal. Lava on small blobs needs its own hot emissive mat. Cirrus makes rings when looking straight up: `W.no_cirrus()`.
- Key a camera inside a moving set in that set's own space. A "jump" in lead_check on a one-take shot = the camera is too fast: spread it, `g = .3*t + .7*smoothstep`.
- Dust from chunky puffs looks like popcorn near the lens: use small crumbs. Hanging things need a second light from below; `W.roof()` leaves a strip of sky (`kit_q2.cave_wall`). A giant shadow needs its own light that hits only the wall.
- A raised prop needs a plain light area behind it, or the punchline is lost on a phone. An all-black area at a shot's end: put two eyes in it.
- stolen-sun `W.finish()` in city mode frosts every prop unless named in `noFrost=`; `W.sun` halo goes 1.35-1.7 R behind a hand; `W.cloudland(hole=)` shows no town: kit_q1 `cut_hole` + `city_below`.
- Booleans must cut the grass plane too, or it covers sunken pools. A lying rider is oriented on the body middle, offset 0.72U (slide-tester `W.ride`).
- Open bugs, fix before reuse. ocean-drained: `D.rain` returns after 1 of 6 groups; `D.surface` blocks the sun; `D.town` TownPad overlaps; `rock_mat` shimmers far away; `W.cliff` floor reads as water; `W.gz` dips; `W.mask` lenses opaque. snow-globe: `carpet()` tufts up to 13 m, rope stakes parented to the house, bowl upside down. `B.ring` never fully vanishes: hide it by key.

## Reusable kits (reuse the code, never a recognisable place: user rule)
- slide-tester `sweep()` slides · snow-globe `snow`/`snow_set`, glass sky · ocean-drained deep sea, crowds · every-volcano lava, calendar, planets (`space.py`), `Q.nightfall` · basement-city cave city with windows lit by one key (`light_down`), whale + rowboat, mushrooms, market, spiral stair, crystal cave · stolen-sun tower city (`W.city`), day/night/frost (`W.state`), northern lights, giant hand, footprints, treasure hall.
- `scripts/oldfilm.py` = sepia flashback · `scripts/merge_shots.py` = one shot per Voice-script line. Keep unspoken notes OUT of `## Narration` (align reads them).

## Agents, helpers, render time
- Worktree agents start from the DEFAULT branch, not the session branch: step 1 in every prompt = `git merge --ff-only claude/<session-branch>`. Each uses its own scratch subfolder and finishes polish BEFORE handing over.
- Usage limit kills agents or helpers: their work is on disk; SendMessage / send_message resumes them after the reset; set a send_later for the reset time at once.
- Helper branches are fixed and reused: `claude/frames-a` .. `-i` (user 2026-12-23: no more leftover frame branches). Max 8 cloud helpers: about 10 sessions run at once and a handoff chat needs one place (with 9 helpers its start was refused). ~1400 frames at 75%/16 spp = about 2 h. Split any shot over ~60 frames from the start; when one frees up, split the slowest running shot (tell the first its new range). Late fix: 14-frame slices over 8 helpers = 13 min.
- Shared file changed after helpers started: tell every running helper at once.
- Partial redo: only AFTER the helper's full shot is in; move old frames to `renders/tmp/old/shotNN/` first, or lead_pull fills in the old ones and the redo skips them. A stopped render leaves 0-byte or half frames: count `find -size +0`, take clean copies back with git show.
- Final quality is PCT=75 SPP=16, motion blur OFF, also for previews (user: a low-res draft was "grainy and shitty").

## Sound and finish
- About 1 effect per shot, only for things on screen, 13-20 dB under the voice (`blender/mix_sfx.py`). High-pass bassy clips at 140 Hz; "deep/low" prompts are silent on phones; wind = `scripts/soft_wind.py`.
- Short clicks: "db" in sfx.json is an average, so the peak can beat the voice. Check peaks in sfx_only.wav (2026-12-23).
- `CRF=20 STYLE=word python3 scripts/subtitles.py out/<slug>` = ~75 MB, still sharp. mp4s are gitignored: the file sent to the user is the copy that lasts.
- Voice: `eleven.py voice ... --voice ID --pitch semitones`.
- New voice sounds "puffy" / muffled? The cloned voice was recorded dull (Uncle Rio: +4 dB at 250-600 Hz, nothing above 8 kHz). Run `python3 scripts/voice_clear.py voice_raw.mp3 voice.mp3 --lufs -15.5` right after making it; timing stays the same (2026-12-24).
- Background music: ElevenLabs `client().music.compose(prompt, music_length_ms, force_instrumental=True)`, ask for 10 s more than the video (its own ending fades early) and trim, save as `out/<slug>/bed.mp3`; `mix_sfx.py` lays it steady at -28 LUFS (`BED=-31` = softer). Then swap only the sound in the mp4s (`-c:v copy`), no re-assemble (2026-12-24).

## 2D (stick2d = MOTIVATION style)
- Renders ~40 fps here: no helpers needed. Minimal: `S.PLAIN=True`, dark rooms, body language, warm against cold light, no music, one CAM for all beats, snap turns, life meters on top (`motiv.py`, `motiv_run.py`; `house.py` = cutaway house).
- A Track eases from its first key: key every animated property at t=0 and just before it moves, or it drifts.

## Saving and session setup
- Work on the session branch, one merge to `main` at delivery, no question asked (user rule).
- `.gitignore` hides `.claude/*`: a new file there is silently NOT committed unless allowed. After a commit check `git ls-files .claude`. A hook whose file is missing exits 2 and blocks prompts.
- Compaction is OFF; `.claude/hooks/context_watch.py` warns at 200k and calls the `handoff` skill at 230k.
- Repo settings (default branch, visibility) can't be changed from a cloud session (403): the user does it on github.com.
- 2026-12-23 deleted with the user's yes: the Free Claude Code app, the old three.js engine (+ its notes, styles, .mjs scripts). App and engine can be read back from commit `e3521102` (`git show e3521102:<path>`). The 69 old `claude/*-frames-*` branches may go too (user's yes), but deleting a branch from a cloud session is refused (403): only the user can, on github.com/<repo>/branches.
- 2026-12-23 New cloud sessions can start on a checkout that is days old: fetch + check the commit first (step 1 of the helper prompt). They also start in `/home/user`, so the repo's `.claude/settings.json` (context watcher, compact off) is NOT loaded: run `used()` by hand at every milestone.
- 2026-12-23 shadow-walked-out kit: `W.shade()` = black figure with a thin glowing rim (inside-out shell, only backfaces glow), `W.lay` = flat floor/wall shadow that can peel off; `Q.joints` (kit_q4) closes its gaps when flat, `Q.dance` (kit_q2), `W.hall` disco floor, `W.neon` signs, `W.rain`, mirror as a hole with a mirrored second room. Low sun: glossy hair, roofs and wet road glitter white, make them rough (shot13, `Q.dry_road`).
- 2026-12-23 `B.walk` takes no `over=`: use `A.walk`. Lead can review stills straight from an agent's branch: `git show <branch>:<path>`; hand finished shots to helpers while the agents still build the rest. After a merge compare with `git diff <given commit> <new>` before trusting frames already rendering.
- Moving hard-edged light pool (`spot_blend` .06) that crosses a person in one frame looks like a light switch (lead_check prints "jump"): key `spot_blend` to about .6 while it moves (sky-fishing shot 11).
- 2026-12-24 cow-king kit (`out/cow-king/blender`): colossal cow with rig (`W.cow`, `kit_q6.bender` to lean, `kit_q3.glints`), goat + chicken on a Blocky rig (`_strip` + `_animal_face`), clouds that turn to grass (`W.meadow`, `W.grass`), Caribbean houses (`W.casa`), opening house door (`kit_q1` / `kit_q2.open_house`), plane + cabin (`kit_q4.cabin`, closed rooms need a little emission), milk rain, `W.bow`.
- 2026-12-24 `lead_pull.sh` fetches helper branches side by side through small clones in `~/.cache/frames-clone` (about 1 min for 4 branches). Never `git fetch --depth` in the main clone: later merges can break. Helpers push only when all their shots are full: a slow one is asked for its count with send_message. Short sounds: check peaks in sfx_only.wav, cut a double click with `dur`.
- 2026-12-24 Realistic 3D (the-phone): `scripts/ph_raw.py` fetches full-quality Poly Haven models/textures in seconds; `out/the-phone/blender/world.py` = room kit with AgX light, `mono()` (removes model colours), `blueprint()` grid walls, `robot()`, IK `Stick`. Real scanned furniture + one dim lamp + a phone glow look real at 20-30 samples.
- 2026-12-24 the-phone kit `blender/life.py`: motion as a function of time (no keyframes): walking with planted feet, IK hands, robot, phone, doors, walls that turn to blueprint; good for any two-room story. 100% / 20 samples = 1 min per frame and machine: 1086 frames on 6 machines = 3 h. render.sh stops at the 2 h task limit, run it again. A chat 8 handoffs deep cannot start new sessions: start all helpers BEFORE that, or reuse running ones with send_message.
- 2026-12-24 PIGEON series: `.claude/skills/shorts-video/PIGEON.md`. 2D drawn parts -> thick relief figures in a Poly Haven photo world (`pigeon2d/relief.py`): real light and shadows, a full-size frame in 1-2 min on this machine. thumbnails host cdn.polyhaven.com is blocked, dl.polyhaven.org works (use 1k hdr files as previews).
- 2026-12-24 PIGEON movement: `folk.step/foot` = planted feet, prints with `_cloth`; decals may come and go now (relief.Fig counts solid parts only). 102 frames at 50%/12 spp = 10 min with 3 processes on this machine. `flip=True` turns a person round.
- 2026-12-24 PIGEON 01 kit (`out/pigeon-01/blender`): `world.py` (time-function shots, `still` mode renders several times in one process), dog that poses + arm IK `reach` + leash (kit_q3), kissing couple, nest + chick (kit_q4), fat coat (kit_q5), open coat + pigeon tower, bird foot (kit_q6), pigeon with a head that turns (`kit_q1.hero`, `kit_q2.bird3`), hand holding a phone (`kit_q2.grip`). New machine: `scripts/pigeon_setup.sh`. Cuts by hand: `scripts/shots_from_cuts.py`. Subtitles `STYLE=slight`.
- 2026-12-24 PIGEON render: about 15-20 s a frame per machine at 75%/16 spp; 1398 frames on 8 helpers + this one = about 1 h. Slices: frame n shows time (n-2)/24, so a cut at 1.92 s is after frame 48: redo one frame more, not less. Pull the branch BEFORE reading HANDOFF.md, the checkout can be old. `assemble.py` re-encodes everything (4 min): for a late shot encode only its clip and join `clips.txt` again. No extras behind the hands or face of the person a shot is about.
- 2026-12-25 moose-rave kit (`out/moose-rave/blender`): dance animation as a function of the beat number (`moves.py`), smooth skinned tube limbs with IK (`rk.Tube`, `cast.Biped`: any animal on two legs), flopping fish, rave room with beams / lasers / EQ wall, `scripts/beat_find.py` = beat grid of a song.
- 2026-12-25 moose-rave render: 720 frames at 75%/16 spp on 8 helpers = 2 h 15 (about 1 min a frame per machine). Helpers differ in speed: when some finish, hand the slowest one's frames out in 8-frame bits (about 10 min). Beat check: mean picture difference between neighbour frames must peak only on whole beats. Silent mp4: `ffmpeg -framerate 24 -start_number 0 -i f_%04d.jpg -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart -an`.
- 2026-12-26 dave-xbox kit (`out/dave-xbox/blender/world.py`): new low-poly rig `Guy` with IK hands and feet, eyelids, brows, swap mouths; full living room; test frame 13 s. Alignment of a script with line breaks: use `words.json`, not `eleven.py align` shots.
- 2026-12-25 Photo edit with a 3D object (`out/grater-hat`): Blender render with transparent film + shadow catcher, premultiplied blend, a mask so the front object covers the base; add wall above by repeating the top pixel row with a slant. Never commit the user's photo (public repo).
- `Guy.key()` keys the eye glints visible every frame: if you hide a person, hide `<name>_glL/_glR` after `key()` too, or white balls float in the shot.
- A limb can flip for ONE half frame (odd `f_` numbers at 24 fps) while all key frames look right: always look at a montage of the odd frames of shots with fast legs/arms.
- Half-frame flip, cause and cure: `.to_euler()` without the key before. Cameras with roll: `.to_euler('XYZ', prev)`; IK legs that kick high: key them as quaternions (`dave-xbox/blender/shot02.py`, `shot04.py`). `lead_check` "glitch" finds camera flips, not leg flips.
- 2026-12-26 Dave Xbox delivered. Late frames: build the video early with what is there, then re-encode only the changed `clipNN.mp4` and join `clips.txt` again (seconds, not minutes).
- 2026-12-27 lost-things kit (`out/lost-things/blender/world.py`): row-house lane, 29 lost things, rolling flood, junk mountain, `Dog` class (stand, sit, run, wag, blink). A test frame takes 7 s.
- 2026-12-27 lost-things `W.flood`: a wave reads as a wave when it follows a side-view curve with a curling lip and things sit on the surface normal; put most things on the part the camera sees (first 24 m), size x1.9, fill mesh in flat dark patches.
- 2026-12-27 lost-things kits: bedroom + sock flood, bathroom + teeth, kid's bike (`kit_q1`), people chain (`kit_q2`), seasons on any set, tree (`kit_q3`), Atlantis, plane, ship, lighthouse, quilt, ceiling crumbs (`kit_q4`), houses going dark one by one, dog gallop with grounded paws (`kit_q5`), colossal girl, toy box, lifted street (`kit_q6`). Six build agents for 14 shots took about 75 min and most of a 5-hour usage window.
- 2026-12-27 A helper's JPG can be scrambled inside yet open fine (blue block picture): `lead_check` shows it as "jump [3]"; look at that frame, redo only it. Whole-shot motion check: copy the slug to a scratch folder (symlink the other `out/*`), run `anim 25 6`: every half frame of 5 shots in 15 min.
- 2026-12-27 Lost Things delivered. `git log -- <path>` hides commits behind `-s ours` merges: use `--full-history` (fixed in `pull_history.sh`, now finds every frame). Captions: a number heard as "400" for "four hundred" hid a word; `subtitles.py` now shares the span, still look at "untimed" words in `renders/tmp/subs.ass`.
- 2026-12-28 PIGEON 02 kit (`out/pigeon-02/blender/world.py`): barbershop in `comfy_cafe` (yaw 200, exit sign painted out in the world shader), barber chair, counter + mirrors, turning pole, brick gutter with a hair nest, night street `cobblestone_street_night` (yaw 290), capes / apron / clippers / curls, Denise, `hand()` = arm IK to a world point. It runs pigeon-01's `world.py` first and adds to it.
- 2026-12-28 PIGEON 02 delivered in about 2 h (03:03 to 04:50): 6 build agents 40 min, 1572 frames on 8 helpers about 25 s a frame per worker. Hand shots out as soon as each agent is accepted, not at the end. `lead_check` "jump" on a cut inside a shot or a camera that follows a walk is no fault. Never `cd` into an agent's worktree: the shell gets stuck there; use absolute paths. Hair as relief spirals: few turns and a thin line (w .38, 1.15 turns), else it looks like washers.
- 2026-12-28 CLAY kit `pigeon2d/clay.py`: sculpted heads from distance fields + marching cubes (skimage), rebuilt per frame, with lids, lips, teeth, tongue, hair strands; first try looked real. Under 3 s a head at close-up mesh, cached per mouth state. `scripts/mouth_curve.py out/<slug>` = mouth opening per frame. The ElevenLabs key has no forced_alignment right: `speech_to_text` with `timestamps_granularity='character'` gives letter times.
- 2026-12-28 PIGEON 03 kit: `pigeon2d/claybody.py` (7 dog breeds with run / walk / sit / sniff / squat poses, people with arm IK, pigeon with wings, bench, stroller, fence, couch, bowl), `out/pigeon-03/blender/world.py` (park `noon_grass`, home `anniversary_lounge` yaw 90, `talk(t)` = beak from mouth.json), kits r1-r6 (chase, butterfly, ball game, staff, shoe, collar slip). Built in 45 min by 6 agents, 1572 frames on 8 helpers in 75 min (about 35 s a frame per helper).
- 2026-12-28 Once the user picked idea and look: build to the finished video, never stop overnight for a yes on a test clip. Agents in one session share the scratchpad: give each its own subfolder. When the session starts in `/home/user`, make worktrees by hand (`git worktree add -b agent-rN /home/user/wt/rN HEAD`). Hand out late slices as helpers get free (`render_slice.sh`).
- 2026-12-28 PIGEON 04 kit (`out/pigeon-04/blender/world.py`, `props.py`): `stone()` paints any figure as a statue with living eyes and wiped patches, `splat()` hugs a head, hats (police, church, top hat, beanie), jail bars / bunk / tray, plinth + column, notebook, candles, podium, cat, 8 new people. Brief table is made by `make_brief.py`. Lead's world + look test took 200k tokens of context: start the agents, then hand off.
- 2026-12-28 PIGEON 04 delivered in about 2 h 20 (19:49 to 22:08), 1642 frames on 8 helpers + the lead. Near the end give idle helpers small slices (12-18 frames, `render_slice.sh`) of the last shots: last 7 shots in 8 min. Run `assemble.py` early while the last frames render, then re-encode only the late clips and join `clips.txt` again.
- 2026-12-29 PIGEON 05 delivered (render 07:20 to 08:50), 1664 frames on 8 helpers + the lead. Kit (`out/pigeon-05/blender/`): church places, coffin `box()`, `unc()`, `sitter` / `stander`, robber, `spook()` ghost (kit_r3), `shave()` clean fold under a bearded nose (kit_r5), nine pans, door wall. Name the branch in every fetch: a bare `git pull` drags all old frame branches (minutes instead of 1 s). Fountain tears: few drops with random size, speed and height, never an even arc (reads as beads or horns). `white_chapel` place: strength .6, sun 1.6, fill 1.1. After the build, set the sound times again from the shot code (POKES, K, DN), builders move the hits.
