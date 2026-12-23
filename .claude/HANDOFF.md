# Handoff: big upgrade + clean-up (part 2)

## 1. Goal
Upgrade the whole build setup (not a video). The user's request, word for word:
> I want to implement some changes and fixes and updates to our whole build function and everything else in the repo and main (this is not a video, but an upgrade and clean up to everything we have installed and functioning)
> - New character build/ fixes. I don't entirely need a new build, but i would like the face to be a little better and more realistic. Also would like slightly better character outfits/ designs. Please make the movement animations more realistic and smooth.
> - Script work, this one will be difficult, but we need to implement the scripts to be updated to human standards. It should run and sound smooth, but the word choices need to be relevant and fitting to humans (do this last so i can just make a video with the script)
> - Additionally, Please remove any skills or add ons that we don't need now that opus 5.6 is out. [...] remove any things we don't need anymore or that opus 5.6 can outperform. I want to do this in order to possibly reduce usage and to have opus run at its best possible efficiency and workflow
> Make the context window capped at 250k tokens, And if it's ever gets full, Handoff the information to a new chat and direct me there. [...] I don't want to compact, only handoffs now, and make sure i'm aware of where the handoff is at.

## 2. Where it stands
Branch `claude/great-goodall-1t7ca9`, also pushed to `main`.
- DONE + tested: context cap. `.claude/settings.json` (`autoCompactEnabled` false, window 250000), `.claude/hooks/context_watch.py` (warn 200k, handoff 230k), `.claude/skills/handoff/`. `/context` in a fresh run shows no autocompact buffer with it off; the hook fired for real in the old chat.
- DONE: removed `caveman/` copy (ponytail plugin), `.claude-plugin/`, frontend-design, `.mcp.json` (blender-mcp), L11_PROGRESS, skill README, `subs_ass.py`, 4 old worktrees; 4 render agents became one `shorts-render`; CLAUDE.md cut to 1 KB.
- NOT DONE: trim `KNOWLEDGE.md` (18 KB). Character upgrade. Script upgrade (last).

## 3. Next step
1. **Character** in `.claude/skills/shorts-video/blender/blocky.py` (class `Blocky`: `_face`, `_hair`, `pose`, `key`, `cycle`, `finish`, `POSES`) and `blocky_act.py` (`walk`, `plant`). First render a "before" sheet of the stolen-sun narrator (`me()` in `out/stolen-sun/blender/world.py` line 450) and 2 townspeople: front, 3/4, side, back, eyes shut, face close-up, 8 walk frames.
   - Face, a LITTLE more realistic, still Roblox: today eyes are plain black ovals, brows only on angry/worried, no nose, flat black mouths. Ideas: white + coloured iris + pupil + mirrored glint, skin-colour upper lids, soft blinks, always-on brows in the hair colour that move, small nose, ears, lips/teeth/tongue in open mouths, light cheek tint.
   - Outfits, SLIGHTLY better: collars, cuffs, hems, pockets, zips/buttons, belts, shoe soles + laces, cloth roughness/fine knit bump, a few ready outfits so crowds differ.
   - Motion, realistic + smooth: walk/run keys are only 4 per stride (stiff). Use 8 keys (contact, down, passing, up), feet planted with no sliding, hip/shoulder counter-turn, arms and head lagging behind (overlap), small wind-up and settle on poses, breathing + blinking when idle.
   - Keep the API and names (`faces` keys, `EXPR`, `parts`, `sh/el/hip/kn`, `BT.hold`): about 260 old scripts import it. Put the new look behind a default-on switch with the old look still selectable.
2. Test at PCT=75 SPP=16, look at every picture full size, fix flaws, re-render one stolen-sun shot frame to prove old scripts still run. Show the user a before/after picture and a short smooth walk clip (final quality, never a grainy draft).
3. Update `ROBLOX.md` + one KNOWLEDGE line. Trim KNOWLEDGE.md: merge repeats, drop delivery diaries, keep every trap and command.
4. **Scripts, last**: new human-writing standard in `ROBLOX.md` (Story part), then a ready script for a new video so the user "can just make a video with the script". Weak spots in the old scripts (`out/*/script.md`): strings of same-length short sentences, lists of floors/places with no feeling, no reason why the narrator does things, lines nobody would say aloud. Aim: one person telling a friend; clear want, worry and choice in every part; everyday words; mixed sentence lengths; each line answers or sets up the next (so/but); real human details; jokes from character. Read it aloud, cut anything stiff. Keep: question hook, ~60 s, 170-185 words, 15 shots, light emotion, deep Brian voice, new place, loop ending, `## Voice script` with [emotion] tags. Offer question-style ideas first (user picks), show the script before any voice.
5. Commit, push the branch, one merge to `main`.

## 4. Waiting on the user (don't stop for these; carry on with step 3.1)
- May we delete: (a) the "Free Claude Code" Python app in the repo root (`src tests smoke e2e scripts assets pyproject.toml uv.lock README.md LICENSE CONTRIBUTING.md MAINTAINERS.md .github`), not used by videos; (b) the old three.js video engine (`engine example styles LEGACY-THREEJS.md PROMPTS.md levels.md notes.md` and its .mjs scripts); (c) about 70 old `claude/*-frames-*` helper branches. None of them cost tokens; they only cost disk. Do NOT delete without a yes.
- Only the user can switch off account plugins (claude.ai/customize/plugins): Obsidian, GIA Chief of Staff, Caveman, cartoon-audio-short.
- The repo is public, and GitHub's default branch is `ali/best-effort-request-translation`, not `main`. Suggested: set default to `main`, make the repo private.

## 5. Decisions
- Caveman reply style stays as one line in CLAUDE.md instead of a skill. The always-on ops-check is gone (generic inbox prompt).
- Kept styles: DEFAULT, SAME (Mervin, `lowpoly.py`), MOTIVATION (`stick2d/`), ROBLOX.
- User said no to: compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sound effects.

## 6. User rules from the chat
In CLAUDE.md, `ROBLOX.md`, `HELPERS.md` and memory. Short answers, hunt flaws unasked, don't ask for approval of each merge, no PR unless asked.

## 7. Files that matter
`.claude/skills/shorts-video/ROBLOX.md` (quality bar), `blender/blocky.py`, `blender/blocky_act.py`, `out/stolen-sun/blender/world.py` + `renders/shot*-?.jpg`, `.claude/KNOWLEDGE.md`.

## 8. Still running
Nothing. No helpers, no scheduled tasks. The Stolen Sun mp4 lives only in the user's chat download; its frames die with the old machine.

## 9. Traps
- Blender on a new machine: `bash .claude/skills/shorts-video/scripts/setup_blender.sh`, then `/opt/bpy/bin/python shotNN.py -- <frame|a|b|c> 75 16`; frames are in 12 fps key units, video is 24 fps.
- `B.finish()` resets every key to Bezier. Heads have their origin at the neck. `body` lean also tilts the legs (`plant` fixes the feet). Glints must sit under the closed lid (1.04 vs 1.09). "worried" brows on the ginger fringe look angry.
- 4 CPU cores: at most 2 Blender runs at once.

## 10. How to check
`claude -p "/context"` shows no "Autocompact buffer". Old-script test: any `out/stolen-sun/blender/shot01.py -- a 75 16` renders without error and looks right.
