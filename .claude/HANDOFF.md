# Handoff, 2026-12-24: PIGEON video 2 (part 1)
## Goal
A second PIGEON Short, different from the first. Last request, word for word: "This good, make a different video about the pigeon now" ("This good" = video 1, sent and approved). Then the idea, word for word: "Make it about it being cold asf and specifically have it in the script at one point as "man this bitch cold as fuck" So make it about him having to migrate cuz of how cold it is and then him moving to a new spot (temporarily) and observing a new and weird hippie lifestyle while the hippies are smoking weed and looking high". This REPLACES the wedding idea of the first version of this file.
## Where it stands
- Video 1 (`out/pigeon-01`): finished, approved, merged to main. It is the quality bar and the code base.
- Video 2 (`out/pigeon-02`): only `script.md` draft 1 (cold, migration, hippies) and `STATUS.md`. Not started: voice, place, shots, sound. Branch `claude/trusting-babbage-rgtu8k`.
## Next step
All in `.claude/skills/shorts-video/`. The user said "make": go to the end without asking, show pictures on the way.
1. `git pull` the branch first (a new checkout can be old). `bash scripts/pigeon_setup.sh` (about 1 min).
2. Read the script once with fresh eyes, sharpen jokes. Add `## Narration` = the same lines without the [tags].
3. Voice: `python3 scripts/eleven.py voice out/pigeon-02/script.md out/pigeon-02/voice.mp3 --voice gEbPipggTRT0KI7IMYvs --target 58` ("Jamal - Deep & Goofy"). Then word times with `E.client().speech_to_text.convert(model_id='scribe_v1', ..., timestamps_granularity='word')`, compare the transcript with the script, pick cuts by hand on the words: `python3 scripts/shots_from_cuts.py out/pigeon-02 0 2.8 ... <end>`. About 20 to 22 shots.
4. Two places from Poly Haven photo worlds (`https://api.polyhaven.com/assets?type=hdris`, tags snow, winter, street / meadow, forest, park): a snowy grey city street, and a warm sunny meadow or forest clearing. Preview the 1k .hdr from dl.polyhaven.org before the 8k. No shop words in view. Snow falling = small drawn flakes; his breath = small puffs. The flight with the geese: sky of a third photo world or low camera up at the sky.
5. `mkdir out/pigeon-02/blender`, copy `out/pigeon-01/blender/world.py`, change `PLACE`, add the new cast to `WHO` (4 or 5 hippies: tie-dye, headbands, round glasses, long hair, beards, bare feet, all clearly adults; red half-shut eyes, slow smiles; a joint with a glowing tip and soft smoke clouds; a tree to hug; geese; Kevin with a headband). Copy the kits you reuse. Test stills. Write `AGENT_BRIEF.md` like the one of video 1 (rules + shot table with words and times), commit, push.
6. 6 build agents (Agent tool, general-purpose, `isolation: worktree`), one sixth of the shots each. Look at 6 stills of every shot yourself, fix, merge.
7. 8 render helpers + this machine (prompt text: `HELPERS.md`; add the line `bash scripts/pigeon_setup.sh <hdri names>`). Collect with `bash scripts/lead_pull.sh pigeon-02`, read every sheet, and rows of 10 frames in a row for flicker.
8. Sounds with `eleven.py sfx` + `sfx.json` + `blender/mix_sfx.py` (levels like video 1), `blender/assemble.py`, `STYLE=slight CRF=20 python3 scripts/subtitles.py out/pigeon-02`, watch it, send it with SendUserFile.
9. After the user's OK: merge to main, archive the helpers.
## Waiting on the user
Nothing, carry on. Offered, not answered: a quiet music beat; video 1 has no music, so keep none.
## Decisions
- Kevin (brown-pink, purple bucket hat) returns in every video as the twist.
- Swearing in the voice is the user's own wish: keep the exact line. If ElevenLabs softens it, check the transcript and make it again.
- Weed is a cartoon joke: adults only, no how-to, no brand. Tell the user once at delivery that YouTube may limit or age-restrict a Short with swearing in the first seconds and weed; it is their call.
- New place and new people every video (PIGEON.md); the pigeon looks the same.
- Turned down before: quiet outfits, people standing in a row, blocky people, slab faces, a slow first line.
## User rules said in this chat
None new; all in `PIGEON.md`. The user likes short replies, asks for an ETA (say it early: about 2.5 hours from start to video).
## Files that matter
`PIGEON.md` rules · `out/pigeon-01/AGENT_BRIEF.md` model brief · `out/pigeon-01/blender/world.py` + `kit_q1..q6.py` · `out/pigeon-01/sfx.json` · `out/pigeon-02/script.md` · `.claude/KNOWLEDGE.md` last lines (PIGEON lessons)
## Still running
none (video 1 helpers A-H archived)
## Traps
- Extras behind the hands or face of the main person: move them away in the FIRST build, it cost a redo.
- Frame n shows time (n-2)/24: when half a shot is redone, take one frame more at the cut.
- Turned heads: use `kit_q1.hero(turn=)` or `kit_q2.bird3(turn=)`. A figure turned more than 10 degrees shows its flat back parts.
- New drawn parts in a figure mid-shot need a new `key`. Face pieces need `decal=True`.
- Shots with prints on people take 2-3 s a frame to draw: split them over two helpers from the start.
- `assemble.py` re-encodes all (4 min): for one late shot encode only its clip and join `renders/tmp/clips.txt`.
- The lead cannot hear: check the voice by transcript and levels, say so to the user.
## How to check it works
`cd out/pigeon-02/blender && RTHREADS=2 /opt/bpy/bin/python shotNN.py -- still 40 8 0.1,0.8,1.6` writes `renders/tmp/still/shotNN_*.png` in about 30 s. Good = looks like video 1: big clear subject, no overlap, something funny happening.
