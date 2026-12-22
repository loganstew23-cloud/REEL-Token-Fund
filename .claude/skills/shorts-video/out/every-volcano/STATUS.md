# STATUS: every-volcano ("If Every Volcano Erupted at the Same Time, Where Would We Live?")
USER (2026-12-22 bedtime): "I approve everything so ... just fully build through the video." NO approval gates. If usage runs out: resume at 6:40 am Central and finish.
- [x] script.md, voice.mp3 (56.98 s), shots.json (15 shots), words.json
- [x] blender/world.py + space.py + look tests
- [x] shot01.py hook, CONTRACT.md, prompts.md, AGENT_BRIEF.md (build agents launched ~08:40 UTC: q1 = 2-4, q2 = 5-8, q3 = 9-11, q4 = 12-15)
- [ ] 4 build agents (worktrees) shots 2-15 -> review -> merge
- render helpers (branch claude/every-volcano-frames-<x>): A 01 session_01CmyU1qNLx3BnpEsVdcZy6c | B 09 session_01CmyU1rSBAP34yN55KPHdJn | C 10 session_01CmyU1qT1EJauWs753ASBrW | D 11 session_01CmyU1oRmGUHmMPjKDi4o9w | E 02 session_01CmyU1rM8nwN5A18npFkK2d | F 03 session_01CmyU1qSKZCM74pnV6KyHor | G 04 session_01CmyU1mqTVcsnAtBPBN3Cqk | H 07 session_01CmyU1qosrN6deeVxyiWDEH | I 12+13 session_01CmyU1nKq3rJsuuZ9kDRWDA | A also 05, D also 06 | lead renders 14 here
- all 15 shots built, accepted, merged; build worktrees removed. Goggles strap fixed 09:29 UTC: 05 (A), 07 (H), 09 (B) told to restart from zero. F also 08. 15 goes to the next free helper. Frames in and checked: 01, 03, 11. Collect frames: scratchpad lead_pull.sh or scripts/fetch_frames.sh
- [ ] render helpers + lead, PCT=75 SPP=16, motion blur OFF -> fetch frames -> contact sheets
- [~] sfx.json + 13 clips made (mix.wav works; recheck times against the picture)
- [ ] assemble, captions (CRF=20 STYLE=word), few soft SFX (16 dB under voice), verify, SendUserFile + PushNotification + title/desc/tags/pinned comment (in script.md)
- [ ] one merge to main; KNOWLEDGE.md; delete 6:40 reminder trig_015L91gyPz6QHRNzvwpL3UMK if done before

- 09:58 UTC: shot06 camera swing slowed (frames from D before commit de2cd86 are OLD: replace them with D's redo). C also 15 (48-93), D also 14 (68-93) then 06 again.
- shot06 redo split: G 2-55, F 56-109 (not D). 04, 08 in and checked. NEVER fetch shot06 from D's branch.
- 10:18 UTC: shot12 pull-back smoothed; old frames from I (c721ec5) are OLD. Redo: I 2-38, D 39-75. In and checked: 01 03 04 08 10 11 13 14.
- 15 in and checked.
- 10:41 UTC: all frames in and checked except 02 (helper E still rendering). Next: assemble.py, subtitles.py (CRF=20 STYLE=word), verify, send, merge main.
- 10:57 UTC: shot02 frames 2-111 had the OLD goggles strap: redo split A 2-15, B 16-29, C 30-43, D 44-57, E 58-71, F 72-85, G 86-99, H 100-111 (E's commit da24d0d is OLD). Then assemble + deliver.
- DELIVERED 2026-12-22 11:20 UTC: short_phone_subs.mp4 (56.95 s, 1365 frames, -15.8 LUFS, 75 MB). No black/frozen/silent parts. Nothing left to do.
