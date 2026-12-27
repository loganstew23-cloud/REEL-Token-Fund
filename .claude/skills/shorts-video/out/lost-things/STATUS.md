# lost-things: status
- 2026-12-27 user picked idea 1 ("1"), read the script and approved: "Yes bro" (answer to "Is the script good to build?"). Build to the end without asking; the hook picture is sent as news.
- DONE: script.md (final), voice.mp3 (Brian, 60.34 s, fits the 60 s target), shots.json, words.json, words_by_shot.txt (each word @ key frame).
- 2026-12-27 hook shot 01 DONE (curling wave), all of world.py looked at and fixed (`looktest.py`), CONTRACT, AGENT_BRIEF, prompts written. Next: 6 build agents (q1 02-04, q2 05-07, q3 08-09, q4 10-11, q5 12-13, q6 14-15), then helpers render (1450 frames).
- Sound: sfx.json + sfx/ + mix.wav (made again with `blender/mix_sfx.py`) done, peaks checked; re-check times against the finished shots.
- Shot 01: 104 frames rendered (on claude/frames-a), checked. Shots 12, 13 merged and approved; rendering: 12 = helper b (frames 2-51) + c (52-101), 13 = d (2-49) + e (50-97). Frame numbers start at 2.
- Build agents still out: q1 (02-04), q2 (05-07), q3 (08-09), q4 (10-11), q6 (14-15), each in `.claude/worktrees/agent-*` on branch `worktree-agent-*`.
- Shots 10, 11 merged, approved; rendering: 10 = a (2-44), f (45-87), g (88-129); 11 = h (2-47). Shot 12 second half done on claude/frames-c (pull it).
- Shots 08, 09 merged, approved; rendering: 08 = c (2-55), b (56-109); 09 = d (2-33), e (34-65), each after its 12/13 job.
- 2026-12-27 14:20 UTC: all 15 scripts merged. 05-07, 14, 15 still need the lead's check; 02-04 approved, not handed out. Details: .claude/HANDOFF.md.
