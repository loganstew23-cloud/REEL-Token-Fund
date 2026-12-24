# Handoff, 2026-12-24: PIGEON video 1 (part 3)
## Goal
A funny Short, about 58 s, 9:16: a pigeon on a town square explains odd humans with bird logic. Real photo world, 2.5D low-poly cast, Black narrator with hood talk. Last requests, word for word: "See like why are all the characters just standing there doing nothing watchin him", then "Perfect, figure it out, make it something worth watching", then "Also subtitles, slight but noticable".
## Where it stands
- Done and checked: look of pigeon, faces, outfits; pole hug; script draft 4 (`script.md`); voice take 58.3 s, `out/pigeon-01/pics/voice_test_jamal.mp3` (transcript matches the script; plain listening check for tone not possible).
- Done, NOT checked: new staging in `out/pigeon-01/look.py` `cast_at()` (no still has been seen; the renders died with the old machine).
- Not started: other shots, shots.json, sound effects, subtitles. Branch `claude/trusting-babbage-rgtu8k`.
## Next step
All in `.claude/skills/shorts-video/` unless said.
1. Machine setup: `/opt/bpy/bin/python -m pip install shapely scipy`; `python3 scripts/ph_raw.py --res 1k model:street_lamp_01 model:utility_box_01`; photo world: `https://api.polyhaven.com/files/piazza_bologni` -> `hdri.8k.hdr.url` -> `~/.cache/ph/hdri/piazza_bologni_8k.hdr` (103 MB).
2. Stills of the new staging, in `out/pigeon-01`, 3 at a time: `/opt/bpy/bin/python look.py -- /tmp/k/1.png 40 8 1.8` (last number = seconds; look at .1 .55 1.8 2.7 4.1). Look for: nobody lined up or facing the pole except the hugger; no overlap; leash in her hand and on the collar with the flipped dog; tall man's peck not folding strangely; walker behind the hugger, feet on the ground (y 9.4). Fix. This becomes shot 1.
3. Add `## Narration` (same words as the voice script, no tags) to `script.md`, then `cp pics/voice_test_jamal.mp3 voice.mp3` and `python3 scripts/eleven.py align out/pigeon-01/voice.mp3 out/pigeon-01/script.md` -> `shots.json`.
4. Plan and build one shot per line. Not one fixed wide picture: close-ups, low angles, the pigeon's own view, him reacting. Ideas: 1 hug wide, 2 close on cheek and pole, 3 pigeon portrait on his box, 4 flame man close, screaming at the phone, 5-6 dog drags lady, pigeon bows to the dog, 7 couple stuck at the mouth (new pair; keep it a mild cartoon kiss) + chick memory, 8 tall man stuffing loaves in his coat, 9 alley, one button, coat falls open, 10 Kevin + ten pigeons in the coat, 11 pigeon left out, 12 back at the pole, he checks the hugger's feet = loop into shot 1. Hands, overlap and faces checked in stills of every shot BEFORE the full render.
5. CLAUDE.md asks for 6 `shorts-render` agents for the shots and cloud helpers for the frames (`RENDER.md`, `HELPERS.md`); final PCT=75 SPP=16, motion blur off.
6. Sound (about 1 effect per shot, quiet), subtitles with `scripts/subtitles.py`: small, clean, clear; look at a frame on phone size. Watch the whole thing, send it.
## Waiting on the user
Nothing, carry on: they gave the go for the full build. Show progress pictures on the way.
## Decisions
- Hook: "Bro been hugging that pole for eleven minutes. Pole ain't hugged him back ONE time." ("Aight, so boom" was cut: slow start.)
- Voice "Jamal - Deep & Goofy" `gEbPipggTRT0KI7IMYvs` at `--target 55`; user has not objected and said go.
- Outfits liked: "That's smooth, bro. I love that." Tall man's green to purple coat = pigeon-neck colours, the twist clue.
- Turned down: quiet outfits, people in a row, the older list in `STATUS.md`.
## User rules said in this chat
Saved in `PIGEON.md`.
## Files that matter
`PIGEON.md` rules, `pigeon2d/{folk,cast,relief,lp2d}.py` kit, `out/pigeon-01/{look.py,script.md,STATUS.md}`, `pics/`.
## Still running
none
## Traps
- cdn.polyhaven.com is blocked; dl.polyhaven.org works.
- Part names in `M(i + name)` must be unique per person: two parts called `tee` gave a flying white chip.
- Face and print pieces: `decal=True`, else thick blocks. Blush above .3 mix looks like clown paint.
- Hugger: x = LX - .285, elbow -112 and wrist +38 make the hand wrap the pole; closer = face inside the pole.
- ffmpeg afade wants `d=0.2`, not `.2`.
## How to check it works
102 frames at 50% / 12 spp: `for o in 0 1 2; do /opt/bpy/bin/python look.py -- /tmp/mv 50 12 0 anim $o 102 3 & done` = 10 min; contact sheet with ffmpeg `tile`; good = no overlap, no flicker, everyone busy with their own thing.
