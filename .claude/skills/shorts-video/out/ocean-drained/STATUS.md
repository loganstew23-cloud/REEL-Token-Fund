# Ocean Drained: STATUS
- 2026-12-21 Script written. WAITING: user reads the script first, then deeper voice (no pitch up), then world + first frame look.
- User rules: hook = beach with people, zoom out to an empty sea; camera not too fast, readable; color, sharpness and detail in every frame.
- 2026-12-21 Script approved. Voice done: ElevenLabs Brian (nPczCjzI2devNBz1zQrb), no pitch change, 57.55 s; words.json, shots.json (15 shots). world.py + shot01.py (hook) built. User: the drop must look UNREALISTICALLY DEEP (W.cliff, 1300 m, W.spires).
- deep.py built + tested: town, walls, trench, footprints, giant, Everest, wrecks, cliff road, ridge, rain, falling ocean, flood, under water. prompts.md, CONTRACT.md, AGENT_BRIEF.md written.
- Only gate left: user approves the hook look. Then world sets for shots 4-15 -> 4 build agents in worktrees -> render helpers -> assemble -> word captions -> merge to main once.
- Hook done, full 90-frame motion test OK (renders/look/hook_preview.mp4). WAITING: user look approval. Render plan: PCT=75 SPP=16 (~100 s a frame, 2 at a time).
- User: draft preview looked 'grainy', stills clear. Causes: 28% / 5 spp draft + motion blur. Fix: motion blur OFF everywhere, PCT=75 SPP=16 minimum. NEVER send a low-res draft video again; previews at final quality. Hook re-rendering at final quality -> then look approval.
- Hook at FINAL quality done (renders/look/hook_v2.mp4, 90 frames, usable as final shot 1). WAITING: user look approval, then launch 4 build agents.
- 2026-12-21 USER APPROVED the hook look ("Yes it looks better now"). Building shots 2-15 now: q1 2-4, q2 5-8, q3 9-12, q4 13-15, in worktrees.
