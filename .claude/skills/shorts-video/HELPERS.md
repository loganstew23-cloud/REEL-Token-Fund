# Helpers: build agents + cloud render helpers (standard since 2026-12-14)

Use both on every Short, without being asked (user: "always there to help you and I produce these videos faster").

## 1. Build agents (write the shots): 6 in parallel (user 2026-12-23; was 4), in this session
`.claude/agents/shorts-render.md`, launched 6 times at once with the Agent tool (q1..q6), one contiguous sixth of the shots each
(see RENDER.md for the split). Give each: its shot range, `out/<slug>/AGENT_BRIEF.md`, `prompts.md`, `script.md`, `shots.json`,
the approved look frames. They write `out/<slug>/blender/shotNN.py`, test key frames (one Blender at a time each), fix flaws, hand back.
They share this machine's 4 CPUs, so they build and test; they do NOT render the full animation.

**Worktrees (standard since 2026-12-21, user's ask):** launch every build agent with `isolation: "worktree"`, so each works in its own
checkout on its own branch and a bad agent can't break shared files for the others. The lead merges accepted branches itself, without
asking; one merge to main at delivery (user: "I just want the final results to all be merged at the end"). Steps:
1. Before launching, commit the session branch with everything the agents need (`world.py`, script, `shots.json`, briefs, `voice.mp3`);
   worktrees start from the committed state, so uncommitted or gitignored files (e.g. `renders/look/`) are missing there: give those as
   absolute paths in the main checkout.
2. Agents edit only their own `shotNN.py` + `kit_qN.py`, commit on their branch, never push; they report worktree path, branch, commit.
3. The lead reviews key frames (in the worktree's `out/<slug>/renders/`), then merges accepted branches into the session branch:
   `git merge --no-edit <agent branch>`. Rejected: send it back with SendMessage (its worktree stays).
4. A shared-file fix (`world.py` etc.) is made by the lead on the session branch; agents that need it run `git merge --no-edit <session branch>`.
5. After the merge, push the session branch (render helpers clone it), then `git worktree remove <path>` and `git branch -d <agent branch>`.
   Each worktree is a full checkout of the tracked files (repo ~1.6 GB with history): remove them promptly to save disk.

## 2. Cloud render helpers (render the frames): 8 extra machines (user 2026-12-23; was 3)
Each helper is a separate cloud session with its own CPUs (~3x faster than this container). Commit + push the shot scripts first,
then call `mcp__claude-code-remote__create_session` once per helper with:
- `source_url` = this repo, `source_revision` = the session branch, `outcome_branch` = `claude/frames-<a..i>` (9 fixed branches, reused by every video: a cloud session cannot delete branches, so never make new names)
- `model` = `sonnet` (it only runs commands), `tags` = `["<slug>-render"]`
- `prompt` = the template below with SHOTS / COUNTS / BRANCH filled in.
Start rendering each shot as soon as the lead has approved it, do not wait for the rest. Split the shots so every machine (8 helpers + this session) gets about the same number of frames (frames = round(len*12)*2).
A heavy shot can be split across machines with `FRANGE=lo-hi` (see the template's slice variant).

Collect: when a helper reports (or `git ls-remote origin 'refs/heads/claude/frames-*'` shows its branch),
`bash scripts/fetch_frames.sh out/<slug> claude/frames-a` (copies only missing frames, leaves them untracked).
`bash scripts/lead_pull.sh <slug>` does this for every helper branch with a new commit, checks each full shot (count, size, flashes, camera jumps) and makes a contact sheet per shot in `renders/tmp/chk/`: read every sheet. Its header says how to redo a shot.
Then `python3 blender/assemble.py out/<slug>` once every shot dir is full.

### Helper prompt template
```
You are a render helper for the "<TITLE>" short. Only render frames and push them; do not change any code or files.
1. Your checkout may be OLD. In the repo: `git fetch origin <SESSION_BRANCH>` (can take 3 minutes: run it in the background, only once), then `git checkout -B work FETCH_HEAD`; check that <NEWEST SHOT FILE> exists. If /opt/bpy/bin/python is missing, run `bash .claude/skills/shorts-video/scripts/setup_blender.sh`.
2. `cd .claude/skills/shorts-video` and run, in the background with a 2-hour timeout:
   `RTHREADS=2 WORKERS=2 PCT=75 SPP=16 bash blender/render_queue.sh out/<slug> <SHOTS>`. Wait for it to finish (resumable; rerun if it
   stops early or a wait times out). Do not poll with short sleeps.
3. Check each out/<slug>/renders/tmp/shotNN/ holds its full count of non-empty f_*.jpg (<COUNTS>). If fewer, rerun step 2.
4. `git add -f` ONLY those frame files, commit "<slug>: shots <SHOTS> frames". If the branch already exists on origin (an older video): `git fetch origin <BRANCH> && git merge -s ours --allow-unrelated-histories --no-edit FETCH_HEAD` (never force). Then push: `git push -u origin HEAD:<BRANCH>` (retry on network errors).
5. Reply with the frame counts and the commit hash. No pull request.
```
Slice variant (one part of a heavy shot): step 2 runs `bash scripts/render_slice.sh out/<slug> <NN> <lo> <hi>` instead.
**Quality (user 2026-12-21, angry about a grainy preview):** never show a draft-quality VIDEO; motion blur OFF; PCT=75 SPP=16 is the floor.
**Reusing a finished helper:** it can only push to its own first `outcome_branch`, so tell it to push the extra frames there (not to a new branch). `create_session` refuses to start past about 9 running at once: reuse warm helpers instead of making more.
