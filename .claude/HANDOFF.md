# Handoff: big upgrade + clean-up

**State 2026-12-23: all four parts done** (clean-up, 250k cap, characters, script standard). On `main`, which is now the default branch.

## Next step
The user approved `out/shadow-walked-out/script.md` ("it looks good, and you can build the video", 2026-12-23). Build to the end without asking: see its `STATUS.md`.

## Waiting on the user
Nothing. Optional, theirs only: switch off unused account plugins, make the repo private.

## Checked
- 196 old shot scripts build with the new characters (Giant's Hand shot 12 needs ~60 s to build, old look too). Render time about the same (54 s old, 58 s new, one shot-01 frame).
- Walking feet slide 0.1-0.3 cm per frame (before: 5-7); running 0.7 at 3.2 m/s, 2.9 at 5 m/s.
- Old videos were NOT re-rendered. Re-rendering one gives the new faces unless `BLOCKY_LOOK=1`.

## User said no to
Compaction, grainy previews, motion blur, reused places, too much voice emotion, loud or many sound effects.
