# Handoff: Sky Fishing short (part 2 -> part 3), 2026-12-23

## 1. Goal
A Roblox-style Short (9:16, 60.5 s, 15 shots): "If You Saw a Fishing Hook Hanging From the Sky, Would You Grab It?". Slug `sky-fishing`.
User's last request, word for word: "Keep the emotion simple, not too much, then your good to build".

## 2. Where it stands
Folder: `.claude/skills/shorts-video/out/sky-fishing/` (= `D`). Branch `claude/nifty-archimedes-8i8tny`, last work commit "Sky fishing: world kit (field, lake, giant, bucket, land), look tests". Not merged to main.
- Done and checked: script (approved), `shots.json`, words timed per shot, `prompts.md` (plan for all 15 shots).
- Done, checked only by numbers: `voice.mp3` (nobody has listened to it).
- Done, looked at only small (25%, 6 spp): `D/blender/world.py` + `looktest.py`. Picture: `D/renders/look/sheet1.jpg`. The world works and looks good; 7 known faults are listed in `D/STATUS.md` under "FIX FIRST".
- Never rendered: sunset lake (`lakeset`), `W.jet`, `W.boat(new=True)`, keyed `W.sun`, bill flutter, wheat wind in motion.
- Not started: `CONTRACT.md`, `AGENT_BRIEF.md`, every shot, sounds, final renders. The user has not seen any picture yet.

## 3. Next step
1. If `/opt/bpy/bin/python` is missing: `bash .claude/skills/shorts-video/scripts/setup_blender.sh` (it was already there on the last machine).
2. Read `D/STATUS.md`, look at `D/renders/look/sheet1.jpg`, read the docstring of `D/blender/world.py` (first 40 lines). Fix the 7 faults. Test: `cd D/blender && /opt/bpy/bin/python looktest.py -- <field|cast|lake|lakeset|face|bucket|far> <out.jpg> 40 8` (about 10 s each; run 2 at once with `RTHREADS=2`).
3. Write `D/CONTRACT.md` + `D/AGENT_BRIEF.md` (copy the shape of `out/shadow-walked-out/CONTRACT.md` and `AGENT_BRIEF.md`; new branch name in the merge step), then `D/blender/shot01.py` (structure: `out/shadow-walked-out/blender/shot01.py`; F = 49, plan in `prompts.md`). Test: `/opt/bpy/bin/python shot01.py -- b 36 8`. Shot 15 must reuse shot 01's camera: write that first/last frame into CONTRACT.
4. Send the user the shot 01 picture as news; do not wait for an answer.
5. Four `shorts-render` agents in worktrees (q1 02-04, q2 05-08, q3 09-12, q4 13-15), then cloud helpers + lead (`HELPERS.md`), sounds, assemble, captions `CRF=20 STYLE=word`, checks, send `short_phone_subs.mp4` + upload text, one merge to main, archive helpers.

## 4. Waiting on the user
Nothing, carry on.

## 5. Decisions
- User picked idea 1 of the second batch. First batch refused: "New ideas you've shown me these already". Pitched ideas are logged in Claude Code memory (`project_pitched_ideas_log.md`): read it before pitching, add each new batch.
- The "too small, throws him back" joke was dropped for a real choice (he gives up the 100 so all can go home). User approved.
- Simple emotion: small faces and gestures too, not only the voice.
- The hook catches only the hoodie, never skin. Last shot is framed like shot 1 (loop).
- Me = purple hoodie, cream trousers, orange shoes, brown quiff, lime belt bag with a gold coin. Giant = straw hat with flies, white beard, red shirt, blue dungarees, hands with fingers. Lake things (lilies, reeds) are giant-sized, so I look tiny.
- Shot 3's night street with the party window is not in world.py: agent q1 builds it in `kit_q1.py` (look `'street'`).

## 6. User rules said in this chat
none new. Standing: simple emotion; short explanations, low usage, same quality; caveman replies.

## 7. Files that matter
- `D/STATUS.md`: state, faults, look. `D/prompts.md`: shot plan. `D/script.md`: story + upload text. `D/words_by_shot.txt`: word@frame.
- `D/blender/world.py`: all sets and cast. It loads the shadow-walked-out kit as `W.P` (sky, state, finish, crowd).
- `.claude/KNOWLEDGE.md`: known traps. `ROBLOX.md`, `HELPERS.md`: the recipe.

## 8. Still running
None: no helpers, no scheduled tasks, no PRs, no background jobs.

## 9. Traps
- Two chats in a row filled up by reading whole kit files. Read only docstrings and the functions you use (`grep -n '^def '`, then `sed -n` with `cut -c1-300`). Do not reread the older kits: world.py already wraps what is needed.
- Ground wheat, reeds and crowds are collection instances (empties): cheap, keep it so.
- `K.join` takes meshes and curves, not text: convert text first (see `bill()`).
- `merge_shots.py` and `words.py` are already run; running `align` again would undo the merge.
- `.gitignore` hides renders and wav files; use `git add -f` for stills that agents need.

## 10. How to check it works
- A looktest prints `<set>: build N s, render N s` and writes the picture; "CUEW" warnings are harmless.
- A still = colourful, sharp, near + middle + far detail, level of `out/stolen-sun/renders/shot05-b.jpg`.
- Final file: 1080x1920, 24 fps, 60.5 s, about -16 LUFS, captions on.
