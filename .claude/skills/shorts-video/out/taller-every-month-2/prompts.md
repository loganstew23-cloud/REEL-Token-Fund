# Prompts — Taller Every Month, Part 2

## Concept
Part 1 ended: 12'6", can't fit in the house, the doctor says five inches a month was the slow part. Part 2: now he grows a FOOT A DAY.
He is a giant in his own suburb: comic everyday life (pancakes by wheelbarrow, class through a window, the bullies call him sir, the
old lady's cat, the news helicopter), still nonchalant. Then at night a black van and a scientist: he's not the first; thirty years ago
a boy in this town kept growing; where is he now? The scientist points at the mountains, and one of them is breathing; its eyes open.
Comment bait (shot 8): he looks INTO the camera and asks viewers to guess his height. Ends: "Follow for part three."

## Style sheet (same as Part 1)
Roblox-style blocky 3D characters (cylinder heads with decal faces: dot/oval eyes, simple mouths; block torsos and limbs; bright flat
plastic colours, no outlines) in a sunny low-poly suburb with puffy clouds, soft daylight, warm saturated colours, shallow depth of field.
Night: storybook blue night, big white moon, stars, warm lamp light, yellow headlights. Vertical 9:16. Smooth, expressive cartoon
acting. No captions, no subtitles, no logos, no watermarks; the only writing allowed is a number on a prop.

## Cast (fixed sentences)
- ME (narrator, W2.giant(h)): black messy hair, orange hoodie (hood, pocket, white strings), navy jeans, white sneakers with red soles;
  skin shows at the wrists and ankles (clothes outgrown). 10 m (shot 1), 12 m (2-9), 14 m (10-17). Nonchalant: 'chill' / 'meh'.
- MOM (W.mom()): purple top, cream apron, dark jeans, brown hair in a bun.
- TYLER / JAY / MARCUS (W.friend(0/1/2)): red cap + blue tee / spiky blond + green tee / purple tee + gold chain. Part 1's bullies.
- OLD LADY (W.townie(1)): pink top, grey trousers, white-grey bun.
- CAT (W2.cat): orange blocky cat with a white belly.
- SCIENTIST (W2.scientist()): long white lab coat, blue tie, wild white hair, black glasses.
- BOY30 (W2.boy30(h)): buzz-cut brown hair, green tee with white stripes, light jeans, red sneakers (the boy from thirty years ago).
- TEACHER: red top, bun, gold glasses (from W2.classroom). KIDS: H['kids'] from W2.classroom.

## Shots (one place, one camera, one clear action; key frame numbers are in 12 fps units)

**01 (F51) "The doctor was right. Now I grow a whole foot every single day."** EARLY MORNING, BACK YARD (y 27..45 behind the house;
W.sky(elev=18, azim=-80)). Me, 10 m, asleep on my back on the back lawn under Part 1's blue tarp (W.tarp), now far too small: it only
covers my chest; my legs run past the shed, the sneakers hang over the back fence. Birds (small blocks) sit on my shoulder.
"right": camera starts LOW in the front street looking over the house roof ridge; slow crane UP over the roof to reveal me sitting up
behind it (tarp slides off, birds flap away). "foot": I stretch both arms up ('cheer' then 'stand'), yawn ('open'), arms come down;
the roof ridge is below my chest even when I sit. "every single day": I scratch my head, look down at the house, flat 'meh'.

**02 (F39) "By Friday, our house only came up to my belly button."** FRONT, DAY. Me, 12 m, standing in the BACK yard right behind the
house (x ~0, y ~31), so from the street the roof ridge (z 5.4) lines up with my belly button. Mom steps out of the front door onto the
porch, shades her eyes, looks up up up ('open'). I rest one forearm on the roof ridge like a kitchen counter, look down at her ('chill').
Camera: on the sidewalk, 16-18 mm, low, tilting from Mom up to my face, slight push. Land "belly button" on the forearm-on-ridge pose.

**03 (F32) "Mom makes my pancakes in a wheelbarrow now."** BACK YARD, DAY. I sit cross-legged on the back lawn (12 m). Mom pushes
W2.wheelbarrow with a W2.pancakes tower (16+) across the lawn toward my knee, puffing (head down, 'tired'). On "wheelbarrow" I pinch the
WHOLE tower between finger and thumb, lift it past the camera to my mouth, one bite, chew, 'chill'. Camera: low behind Mom, tracking,
then tilts up with the pancakes.

**04 (F47) "School still makes me show up. I just watch class through the window."** CLASSROOM (W2.classroom(), interior, day).
Kids at their desks (sit pose, facing the board east), teacher points at the board. My huge face fills the WEST window (giant placed
outside, sunk into the ground so only the head is at window height: see looktests/look2.py 'class'), eyes half-lidded ('meh').
"show up": kids slowly turn their heads to the window; one kid drops a pencil. "window": I blink once (eyes 'sleep' for 2 frames) and
give a tiny bored smirk; the teacher keeps teaching without looking. Camera: inside the room near the board, slow push toward the window.

**05 (F35) "The kids who called me short? They call me sir now."** SIDEWALK in front of the house, DAY. Tyler, Jay and Marcus stand next
to my right sneaker (it is as tall as their chests). On "short?" they look up, nervous ('worried'). On "sir" all three snap a salute /
'bow' together. I look down, chill smirk, one slow nod. Camera: at ground level behind my sneaker, then tilts up to my face.

**06 (F44) "Then the old lady who used to pat my head asked me to get her cat down."** NEIGHBOUR LAWN, DAY (house x -24 north side).
A very tall tree (W.tree h 14) with the cat on its top branch, tail flicking. The old lady at its foot tugs my shoelace, points up
('point', 'frown'). I bend down to look at her, then look up at the cat. Camera: low behind the old lady, then tilts up the trunk to the cat;
my head enters the top of frame.

**07 (F31) "So I did. Then I patted her head."** Same spot. I pluck the cat off the branch with two fingers, lower it into her arms
('happy' her). "patted": my fingertip comes down from the top of frame and pats her bun twice (she squashes a bit each pat, 'shock'),
I give a 'chill' smirk. Camera: medium at her height, my finger and hand enter from above; quick tilt up to my smirk on the last frames.

**08 (F50) "Quick, guess how tall I am right now. Closest guess in the comments gets pinned."** FRONT LAWN, DAY. COMMENT BAIT.
Tyler on top of the house roof ridge on tiptoe holds the hook of W2.tape_measure straight up beside me; Jay at the bottom holds the case;
the tape (9 m, numbers 10 and 20 visible) ends only at my CHEST. Tyler strains. "Quick": I lean down TOWARD THE CAMERA (look straight into
the lens, 'chill', eyebrows up). "guess": I shrug ('shrug'). "comments": I point at the camera ('point', toward the lens), small grin.
Camera: starts close on the tape numbers, tilts and pulls back to the full gag, then I lean into a close-up.

**09 (F36) "The news sent a helicopter just to get my good side."** STREET, DAY. W2.helicopter (the 7 on its door) circles my head; I turn
my head to follow it, then strike the 'cool' pose with my chin up and my best side to it, eyes half-lidded. Rotors spin (W2.spin).
Camera: orbiting at head height around me, the helicopter passing close in the foreground.

**10 (F39) "Then one night, a black van pulled up on our lawn."** NIGHT, FRONT YARD (W2.night, W2.lamp_glow). Me, 14 m, sitting on the
lawn, back against the house roof. W2.van drives down the street, swings up onto the lawn (bump), headlights sweep across my face,
stops beside my sneaker. I look down ('worried'). Camera: low on the lawn, headlights flare past it.

**11 (F37) "A man in a lab coat got out and knocked on my shoe."** NIGHT. The van door opens; the scientist steps out, walks to my
sneaker (its red sole is as tall as his knees, the toe over his head), knocks three times with a knuckle (small arm jabs on "knocked").
My face looks down from above ('worried'). Camera: low at the shoe in profile, then tilts up to my face.

**12 (F46) "He said I'm not the first. It happened in this town once before."** NIGHT. I lie on my belly with my chin on my folded hands on
the lawn, so my face is as big as the van. The scientist holds W2.old_photo up to my eye. "first": my eyes widen ('open'). "once before":
he nods slowly. Camera: over the scientist's shoulder; my huge eye in the background, the photo in focus.

**13 (F42) "Thirty years ago, a boy my age just kept growing."** FLASHBACK, DAY (rendered in colour, lead adds sepia + grain): the same
street; BOY30 at 12 m stands in the road looking at his huge hands ('worried'), townspeople frozen on the sidewalk, a car stopped at his
feet. "kept growing": he grows a little more in two pops (scale 1.0 -> 1.05 -> 1.1) and looks at the camera. Camera: slow push in, low.

**14 (F23) "I asked him where that boy is now."** NIGHT. Close on my face lying on the lawn ('worried'), eyes to the scientist small in the
foreground, who lowers the photo and looks away. Camera: slow push on my face.

**15 (F35) "He didn't answer. He just pointed at the mountains."** NIGHT. The scientist slowly raises his arm and points north (away from
camera). My head lifts and turns to follow. Camera: from behind us, rises and tilts to the mountain range under the moon (W2.mountains),
ending wide on the range with us small at the bottom.

**16 (F22) "And one of them was breathing."** NIGHT, MOUNTAINS. The middle mountain (the BREATHER, eyes CLOSED) slowly rises and falls
(W2.breathe, amp ~0.045); its pines shake; a puff of dust at its foot. Camera: static wide, a very slow push. Dread.

**17 (F21) "Follow for part three."** NIGHT, MOUNTAINS. The breather's EYES OPEN (W2.open_eyes, frames 4-9) and glow yellow; camera
snaps a fast push-in toward the eyes and holds.
