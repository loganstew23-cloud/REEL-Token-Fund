---
title: Self-prompts for shorts (detailed, high-attention)
tags: [shorts-video, prompts, quality]
updated: 2026-12-08
---

# Self-prompts: write the prompt before the work

> [!important] Rule
> Before each stage, write the stage's prompt below **in full** into `out/<slug>/prompts.md`, with every blank filled in.
> The answers *are* the plan. Vague blanks ("make it good") are not allowed. Every answer must be a number, a name, a time or a file.
> Start from the current top level: **L13**, `out/toon-story-template/` (see `levels.md`). Read `notes.md` and the user's memory notes first.

## 1. Brief → concept
```
Topic: ___ . Target viewer: ___ . The ONE emotion of the hook (curiosity / pain / desire / shock): ___
Hook in ≤1.5 s, shown not told (what is on screen at frame 1?): ___
Why this hook differs from the last video's hook: ___
The character's single WANT: ___ . The obstacle: ___ . The payoff (visual, not verbal): ___
Escalation ladder (each step bigger than the last): 1 ___ 2 ___ 3 ___ (+ twist / loop ending: ___)
Mute test: could a viewer follow it with the sound off? If no, which beat fails and how is it fixed? ___
```

## 2. Script + voice
```
Duration ___ s (≤60). Lines: one per beat; each line ≤12 words; key word lands on the visual hit at t=___.
Voice script: spoken words only, each line prefixed with [emotion].
Every verb in the script → the animation that acts it out (ACT.* / moveAlong / clip name): ___
No line describes what the picture already shows; lines add a joke, a stake or a number.
```

## 3. Beat sheet (table, one row per ≤3 s)
| t (s) | action (who does what) | camera move (from → to, lens) | emotion (face + music) | impact / SFX | payoff? |
|---|---|---|---|---|---|
Checks: first event ≤1.5 s; no gap >3 s; a mini-payoff before 50 %; the camera never stops moving (if it's slow, the character moves).

## 4. Build prompt (per scene block)
```
Set: kit + layout (positions in metres, ground height source): ___ . Nothing floats: every prop's y comes from L.h / gy.
Cast: hero = black + red scarf (HD rig); extras = white, each with a looks.js detail + height; animals = real animated model
  with the RIGHT clip (check clip names first: python3 glb animation list), placed on the ground, at real scale.
Contact points (hand↔prop, foot↔ground, beam↔target): computed from the rig (evaluate pose once), never eyeballed.
Impact moments (t list): ___ → hitStop + flash + shake(≤12 Hz) + ring. Anticipation before, recovery after.
Portrait framing: subjects stacked in depth; who must be visible in each shot and at what screen side: ___
Toon props: toonMat + OutlineEffect; noOutline on world, sky, HD rigs, skinned animals.
```

## 5. Self-review prompt (run after every snap; read EVERY frame at full size)
```
For each frame t=___: describe aloud what a viewer sees in 1 sentence. Then check:
[ ] hook frame is clean (no stray heads/limbs at the edges)      [ ] faces readable, emotion matches the beat
[ ] nothing floats / clips / intersects (feet, props, hands)     [ ] characters don't overlap each other
[ ] captions don't cover the action or a face                   [ ] the animal is in frame and using a sensible clip
[ ] the contact actually touches (hand on face, apple in hand)  [ ] lighting/outline/bloom correct, no blank or white frames
[ ] snap printed no [pace] or [page] errors                     [ ] the small detail you would fix if it were your own film
List every flaw found → fix → re-snap only those t. Repeat until the list is empty.
```
Snap the beats **plus** every contact frame (grab, land, hit, apex) and the first and last 0.3 s.

## 6. Render + delivery
```
Render: scripts/render_par.sh <proj> <audio> 4 → phone encode (notes.md). Spot-check 3 frames of the MP4 itself.
Audio: voice on beat, SFX smooth and never loud, music at half the voice level.
Save: commit to the working branch; copy new/changed files onto main (worktree, no duplicates).
```

## 7. Level up
```
What got better this video, as reusable code (kit + function name): ___ → engine/kit, levels.md L<n+1>, notes.md.
What the user corrected → feedback note in memory.
```

## Known traps (add to this list every video)
- `pigeon_anim` has only a flying clip: it looks dead on the ground. Check clip names before casting an animal.
- three r187 `OutlineEffect`: set `fx.autoClear = true` (`makeOutline` does this) or frames render blank.
- A camera inside a head renders black. Route camera paths around characters and trunks (check the spline's midpoints).
- Shake above ~12 Hz and squash under subframes make ghosting. Keep shakes low-frequency.
- `ACT.facepalm` with a cocked head lands on the chin. Prefer poses whose contact you can verify, or compute the target.
- Portrait 9:16 has a narrow horizontal FOV: two characters side by side need the camera on the line through them.
- Tall grass hides small animals and feet: clear a patch along their path.
