# Handoff: big upgrade + clean-up

**State 2026-12-23: all four parts done** (clean-up, 250k cap, characters, script standard). On `main`, which is now the default branch.

## Next step
The user reads `out/shadow-walked-out/script.md` (first script on the new standard; no voice made). On "Build it": voice, hook picture, then the full build (`ROBLOX.md`). If they want another idea: 3 question-style ideas, they pick.

## Waiting on the user (delete NOTHING here without a clear yes to that item)
- (a) the "Free Claude Code" Python app in the repo root (`src tests smoke e2e scripts assets pyproject.toml uv.lock README.md LICENSE CONTRIBUTING.md MAINTAINERS.md .github`), not used by videos; (b) the old three.js engine (`engine example styles LEGACY-THREEJS.md PROMPTS.md levels.md notes.md` + .mjs scripts); (c) about 70 old `claude/*-frames-*` branches. They cost disk only.
- Account plugins only the user can switch off (claude.ai/customize/plugins): Obsidian, GIA Chief of Staff, Caveman, cartoon-audio-short. Suggested: make the repo private.

## Checked
- 196 old shot scripts build with the new characters (Giant's Hand shot 12 needs ~60 s to build, old look too). Render time about the same (54 s old, 58 s new, one shot-01 frame).
- Walking feet slide 0.1-0.3 cm per frame (before: 5-7); running 0.7 at 3.2 m/s, 2.9 at 5 m/s.
- Old videos were NOT re-rendered. Re-rendering one gives the new faces unless `BLOCKY_LOOK=1`.

## User said no to
Compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sound effects.
