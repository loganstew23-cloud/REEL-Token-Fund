# Handoff, 2026-12-28: Pigeon 04 (part 15 -> 16)
## Goal
Make the fourth PIGEON Short. The user's last message, word for word: "Good, Keep it looking like that, New pigeon video". So pigeon 03 is accepted, the look stays, and a new video starts.
Other user messages in part 15: "Bro yes fuck i thought you were making ot while i was asleep" (= yes to faces and beak; annoyed that the build stopped to ask).
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, all pushed, merged to main. V = `.claude/skills/shorts-video`.
- Pigeon 03 "The Dog Park": DELIVERED and liked. Nothing open.
- Pigeon 04: only the ideas below exist. No idea picked, no script, no files.
## Next step
1. Send the user the idea list below at once (short, numbered), with the pick as recommendation, and ask which one. That is the one question that is really the user's (last time the answer was just "4." plus a wish for the hook).
2. After the pick: write the script (rules in `V/PIGEON.md`: hook = something happens to HIM or an odd human, 3-4 weird humans, one who is really wrong, twist planted in shot 1, last line loops into the first), about 60-66 s, swearing and slang as in `V/out/pigeon-03/script.md`. The user normally sees the script once; if they are away, take silence as go and keep building.
3. New machine: `cd V && bash scripts/pigeon_setup.sh <hdri names> && pip install elevenlabs`. Voice Jamal `gEbPipggTRT0KI7IMYvs` with `scripts/eleven.py voice`, then `scripts/voice_clear.py` if dull, `scripts/mouth_curve.py out/pigeon-04` (beak), `words.json`, `scripts/shots_from_cuts.py`.
4. Copy `V/out/pigeon-03/{AGENT_BRIEF.md,blender/world.py}` as the start; new place = Poly Haven hdri (dl.polyhaven.org works; look at 1k versions first), new cast colours in `claybody.WEAR`, new heads in `clay.WHO`.
5. Lead makes shot 01, then 6 build agents in worktrees (`git worktree add -b agent-rN /home/user/wt/rN HEAD`, one commit per shot, own scratch subfolder each), review stills, merge, 8 render helpers on claude/frames-a..h (`V/HELPERS.md`; model sonnet), sfx, `assemble.py`, `CRF=20 STYLE=slight scripts/subtitles.py`, checks, send with post text, STATUS + KNOWLEDGE, one merge to main, archive helpers.
### Ideas to offer (new place each, none used before)
1. **The Gym** (recommended): "Bro picked up the heaviest thing in the building... and put it BACK." Woman runs full speed on a road that ain't going nowhere. Man yells at the man in the mirror, and the mirror man yells back. Big dude drinks his lunch out a bottle like a baby. Twist: the biggest man there is scared to death of the pigeon, so now it's the pigeon's gym.
2. **The Airport**: humans line up to get eaten by a giant bird, take their shoes off for it, hand it their bags first. Twist: he gets on, seat 14A, flying, with wings, and he's scared.
3. **The Beach**: humans cook themselves on both sides, bury a man alive, run from water then right back at it. Seagulls run the block like a gang. Twist: they jump him for one fry, and the leader is Kevin.
4. **The Wedding**: they threw FOOD at two people and nobody ate it. Everybody cries, then dances. Twist: the "white doves" they let out the box are his cousins painted white, on the clock.
5. **The Supermarket**: the door opens by itself for him, so he figures he's the king. Humans push cages of food around and then PAY to leave. Twist: he gets locked in overnight with the bread.
## Waiting on the user
Which idea (1-5, or their own). Ask it in the first reply. Everything after the pick runs without questions.
## Decisions
- Look final, see `V/PIGEON.md` (last lines). No design choices, no test clip that blocks.
- Swearing stays; told the user twice about ads / age limit, no need to repeat at length.
- Old jokes to call back if they fit: Kevin (01), Denise his wife (02), the fluffy dog as his "brother" and the old man (03).
## User rules said in this chat
Saved in `V/PIGEON.md`: keep building to the finished video once idea and look are picked; look is final.
## Files that matter
`V/PIGEON.md` (style + rules), `V/pigeon2d/clay.py` (heads), `V/pigeon2d/claybody.py` (bodies, poses, props), `V/out/pigeon-03/` (`script.md`, `AGENT_BRIEF.md`, `blender/world.py`, `kit_r1..r6.py`, `sfx.json`, `POST.md`), `V/HELPERS.md`, `V/scripts/lead_pull.sh`, `V/scripts/render_slice.sh`.
## Still running
Nothing. Helpers archived, no reminders, no worktrees.
## Traps
- The context watcher is not loaded when a session starts in `/home/user`: run `used()` from `.claude/hooks/context_watch.py` on the transcript at every milestone. Part 15 went to 463k because nobody did.
- `lens` counts on the picture WIDTH (36 mm). Photo ground is only true with the camera within 1 m of the origin.
- Each render helper message wakes the lead and costs context: ask helpers to report once at the end, and give each helper its full list of shots at the start.
- ElevenLabs key has no forced_alignment right; `mouth_curve.py` already works round it. The lead cannot hear: say so.
- `lead_pull.sh` trips over test shots numbered 90+: move them out of `renders/tmp`.
- Repo is public. Never `cd` into an agent's worktree.
## How to check it works
Final: 1080x1920, about 65 s, about -15 LUFS, no black / frozen / silent parts (blackdetect, freezedetect, silencedetect), `lead_check` clean, a 30-picture sheet with captions looked at.
