# Handoff, 2026-12-29: Pigeon 05, idea to be picked (part 19 -> 20)
## Goal
Make the fifth PIGEON Short, to the finished video. User's last message, word for word: "New pigeon vid". It came right after Pigeon 04 was delivered; they gave no feedback on 04.
## Where it stands
Branch `claude/cool-davinci-0x0ryr`, same content as `main` (merged at the 04 delivery) plus this file. V = `.claude/skills/shorts-video`.
- Pigeon 04 "The Statue": done, checked, sent, merged, 8 helpers archived. `V/out/pigeon-04/STATUS.md`.
- Pigeon 05: five ideas written (below). Nothing built, no folder yet.
## Pigeon 05 ideas, batch 2 (2026-12-29; the user answered batch 1 with "New ideas": never offer Wedding, Airport, Gym, Museum, Hospital, Beach, Supermarket again)
1. The Bank: robber shouts "where the bread at?"; pigeon thinks they want the same thing, becomes the robber boss, demands bread, gets a van of it. The robber's mask comes off: Kevin's cousins or the old man.
2. My Son The Drone: adopts a crashed drone as his son, teaches it to fly; it flies off at night, he follows: a thousand-drone sky show spells DAD.
3. The Haunted House: family screams about a ghost, he looks for the ghost; everybody looks through him: he is the ghost, hit a window on Tuesday.
4. The Hat: a magician pulls him out of a hat, he goes back in to look: a whole city of rabbits and lost doves in there, with rent.
5. The Funeral: a man in a box, everybody brings food; he climbs in the soft box, sits up on the man's chest during the service, church runs.
Lead's pick: 1. Profile picture still not picked (set v2, 1-6).
## Next step
1. DONE. Batch 2 shown, wait for the pick.
2. After the pick: write `V/out/pigeon-05/script.md` (about 65-70 s, first person, loop ending), show it, carry on without waiting for a yes.
3. Voice, `shots.json`, world + look shot, `AGENT_BRIEF.md`, 6 build agents, 8 render helpers, sound, assemble, captions, checks, send, one merge to main. Read `V/PIGEON.md`, `V/SKILL.md`, `V/HELPERS.md` first; copy the way of `V/out/pigeon-04/`.
## Profile picture (user, 2026-12-29: "Before i pick, make me a cartoony animated pigeon pfp, give me options to choose from")
Six options made and sent, stills: `V/out/pigeon-pfp/pfp_1..6.png`, `options.png` (1 classic, 2 beanie, 3 top hat, 4 shades, 5 crown, 6 screaming). Made by `V/out/pigeon-04/blender/pfp.py` (`still 100 24 1,2,3`; needs `scripts/pigeon_setup.sh palermo_square` first), then `V/out/pigeon-pfp/bg.py <still dir> <out dir> 1024`. User then: "Make it a little more cartoony looking" -> second set in `V/out/pigeon-pfp/v2/` (`toonhead` in pfp.py: round smooth head, big eyes, ink outline; pfp.py now makes only this look, pictures only, NOT the look of the videos). Offered: the picked one as a moving loop (blink, head turn).
## Waiting on the user
Which profile picture, and does it have to move? Then:
Which idea? (mixing is fine: for 04 they took one and added bits of others)
1. **The Wedding.** People throw rice at two humans. He thinks it is a feeding and the bride is the bowl. He eats all of it, gets carried off in the bouquet, lady catches him. Now he is engaged. Ends at the next wedding, his own. Loop: "They throwing food at her again."
2. **The Airport.** He finds the nest of the giant metal birds. Birds that eat people and spit them out somewhere else. He gets in line, gets scanned, gets a window seat, and is angry: "Six hours. Bird ain't flap ONCE." Lands, walks out: same block, plane had turned round.
3. **The Gym.** Humans lift heavy things, put them back, and pay for it. He thinks they are too fat to fly and train for it. He becomes coach. Biggest man runs off the roof ramp flapping, and for one second he flies.
4. **The Museum.** Everybody stares at a wall in silence. He leaves his own work on a white canvas. It sells for four million. He is a famous artist now and has to "do it again" in front of a crowd, and he can't go.
5. **The Hospital.** He flies into a window, wakes up with a tiny cast. Free bed, soup, button that brings a lady. He fakes being sick to stay. Then the man in the next bed looks at him: under the bandages it is a pigeon doing the same thing.
Lead's own pick: 1 or 2.
## Decisions
- Look is final (clay bodies, realistic faces, beak moves with the voice). No design questions. User on 03: "Good, Keep it looking like that". Swearing stays. New place every video.
- Kevin was the twist in 01 and 04, Denise in 02: give him a small part at most in 05.
## User rules said in this chat
None new.
## Files that matter
`V/PIGEON.md` (series rules), `V/out/pigeon-04/` (script.md, SHOTPLAN.md, brief_text.md, make_brief.py, make_sfx.py, blender/world.py + props.py, POST.md) = the pattern to copy, `V/pigeon2d/clay.py` + `claybody.py` (do not print whole), `V/HELPERS.md`, `.claude/KNOWLEDGE.md`.
## Still running
Nothing. No helpers, reminders, PRs or jobs.
## Traps
- Pigeon 04 frames of shots 11, 26 and 14 (32-45) and its mp4s existed only on this machine: the user has the finished video, render again only if 04 must be changed.
- A chat about 8 handoffs deep may not be able to start sessions. Test `create_session` with the first render helper early; if refused, tell the user to open a fresh chat on this branch.
- Never `git push --force`; helper branches `claude/frames-a..i` are fixed and reused.
- Do not run `.claude/hooks/context_watch.py` without input: it hangs.
- Repo is public.
## How to check it works
Same as 04: 1080x1920, 24 fps, about -15 to -16.5 LUFS, no black / frozen / silent parts, `lead_check` clean, one picture per shot with captions looked at, last frame matches the first.
