# Taller Every Month (Part 1): prompts

## Concept (PROMPTS.md stage 1)
Topic: a short teen, bullied by his friends and the whole town, grows 5 inches every month. Viewer: Roblox / Shorts audience, 10-20.
Hook emotion: CURIOSITY (a height-mark wall that climbs past the door and across the ceiling), then PAIN (bullied), DESIRE (girls, friends,
clout), then SHOCK / dread (too tall, doctor's call). Hook frame 1: the old pencil marks bunched at 5'0", camera already rising.
Want: to be taller. Obstacle: it doesn't stop. Payoff: the bullies need a ladder; then the house is too small; cliffhanger for part 2.
Ladder: m2 girls say hi -> m3 everyone wants a picture -> m4 the coach stalks him -> m6 ducking doors -> m8 bed in the garage ->
m12 rides in a truck bed -> m18 doesn't fit in his house -> the doctor: "five inches a month was the slow part".
Mute test: the height marks, door frames, the ladder, the truck and the small house carry it with the sound off.
Voice: ElevenLabs Will + 1.5 semitones (`eleven.py voice --voice bIHbv24MWmeRgasZH58o --pitch 1.5 --target 58`), 58.54 s.
Captions after render: `STYLE=word python3 scripts/subtitles.py out/taller-every-month` (Roblox style, one yellow word).
Last line "Follow for part two." is the user's own request (an exception to the doc's no-call-to-action rule).

## Style sheet
Roblox-style 3D: blocky toy people (cylinder heads with black oval decal eyes and line mouths, block limbs, flat bright colours, no
outlines) in a sunny low-poly suburb with soft daylight, a gradient blue sky with puffy white clouds, warm saturated colours, motion blur
and shallow depth of field. Vertical 9:16. Smooth, snappy cartoon acting. No captions, no subtitles, no logos, no watermarks; the only
writing allowed is a number on a prop (height labels, the '16' balloon).

## Cast sentences
- ME: a teenage Roblox boy with black messy hair, an ORANGE hoodie (hood, front pocket, white cords), navy jeans and white sneakers; his
  height changes by month (W.hero(month)); once tall he is nonchalant: half-lidded eyes, slight smirk, relaxed arms, slow nods.
- TYLER: red cap, blue tee, dark jeans. JAY: spiky blond hair, green tee. MARCUS: purple tee with a gold chain. (The friends / bullies.)
- GIRLS: pink top + long blond hair; yellow top + dark bun; teal top + long red hair.
- MOM: purple top, cream apron, brown hair in a bun. BARBER: bald, big black moustache, white smock. COACH: red tracksuit, white cap, whistle.

## Shots (one place, one camera idea, every verb acted)
**01 BEDROOM (present day), 0.00-4.14, F50.** "Every month since I turned sixteen, I've grown exactly five inches."
Close on the pencil height marks on the wall left of the bedroom door (W.H['marks_x'], wall face y = W.H['marks_y']): the old marks
bunched at 4'6"-5'0" (three marks stacked on 5'0"). The camera starts low and level with them, then cranes UP along the marks as they jump
(5'5", 5'10", 6'3"...) past the door top, tilting back until it looks up at the CEILING where the marks carry on to 12'6". On "five inches"
(last words) the final 12'6" mark pops in (scale x 0 -> 1.15 -> 1). Hide the balloons and gifts (05 only). Warm morning room light.

**02 DOWNTOWN sidewalk, 4.14-8.12, F48.** "Before that, I was five foot nothing, and the whole town let me know."
Me at month 0 walks +X along the north sidewalk past the shop fronts (x 75 -> 88, y 7.0), hands down, eyes on the ground ('meh').
Townspeople on the sidewalk and by the doors (townie 0..7, the old lady, a shop owner in a doorway) turn their heads to him one by one,
point and laugh ('point', 'grin'/'happy'); the old lady pats the top of his head as he passes. Camera: low tracking dolly from the
road side at his eye height, moving with him; on "whole town" it cranes up and back to show the whole row of people pointing at the tiny kid.

**03 SCHOOLYARD edge (by the court fence/hoop), 8.12-11.11, F36.** "My friends only kept me around because I made a good armrest."
Me (m0) stands between TYLER and JAY, MARCUS in front scrolling his phone. Tyler and Jay chat to each other OVER my head, then on
"armrest" both drop an elbow onto the top of my head (forearms flat on the hair, 'armrest' pose tuned so the forearm really rests ON
the head) and lean on me; my head sinks a little (nod down), I stare flat at the camera ('meh'). Camera: slow push-in from the front, 35 mm.

**04 BARBER SHOP, 11.11-13.67, F31.** "Even the barber still sat me on the booster seat."
The BARBER lifts me (m0) by the armpits (I dangle, legs straight, 'flat' face) and plops me onto the blue booster seat on the red chair
(W.H['booster_top'], sit, facing the mirror); a tiny bounce. He grins and snips his scissors above my hair (scissors in his right hand:
two thin chrome blades, make them in the kit). Camera: from the side and slightly in front, sliding toward the mirror so the reflection
shows my sulky face too.

**05 BEDROOM, birthday morning, 13.67-16.58, F35.** "Then on my birthday, my feet were hanging off the bed."
Start on the red '16' balloon tied to the foot of the bed, camera tilts DOWN the string to the foot of the bed: my feet (white socks or
sneakers off — keep the shoes as they are) poke out past the footboard, then wiggle. Then I sit up fast in bed ('shock'), look down at my
feet, then at the camera (confused 'worried'). Me = W.hero(1) lying on W.H['bed'] (lie_at, feet end ~0.2 m past the bed foot). Gifts on the floor.

**06 SCHOOL HALLWAY, 16.58-20.33, F45.** "Month two, five ten, and girls start saying hi in the hallway."
Me (m2, now average height) walks toward the camera down the corridor (y -306 -> -296), relaxed, 'chill' face. The three girls at the
lockers on both sides turn as I pass, smile and wave ('wave_a'/'wave_b' alternating); one tucks her hair (head tilt). I give each a tiny
chin nod, not stopping. A few students (townie/friend extras) at lockers in the background. Camera dollies backward ahead of me, slight low angle.

**07 SCHOOL front lawn / steps, 20.33-24.45, F49.** "Month three, six three, and suddenly everybody wants a picture with me."
Me (m3) stands still, 'pockets', 'chill'. A crowd of students (girls, townies, AND the three friends) push in around me holding phones up in
'selfie' poses, each phone with a white flash pop (emissive card on 2-3 frames, staggered); Tyler squeezes in next to me for a selfie and has
to stand on tiptoe. Camera: orbit around the crowd, ending on my calm face over everyone's heads.

**08 SCHOOL HALLWAY, at my locker, 24.45-27.06, F31.** "I don't really say much. Tall guys don't have to."
Close: me (m3) leaning a shoulder on my locker ('cool'), a girl in front talking fast (head bobbing, hands moving). I say nothing; one slow nod
on "say much", then on "Tall guys don't have to" a slow smirk ('chill') and I look away. Camera: low-angle hero shot, slow push-in on my face, 50 mm, DOF.

**09 MAPLE STREET, late afternoon, 27.06-31.09, F48.** "Month four, six eight, and the basketball coach is following me home."
Me (m4) walks home along the north sidewalk (+X, x -16 -> -6), backpack optional. The COACH (clipboard, basketball under his arm) follows 6 m
behind, tiptoeing; every time I glance back (twice) he freezes behind a tree / the mailbox / a parked car, peeking out; on "following me home"
he jogs closer, grinning, holding the basketball out. Camera: wide side tracking from the road, moving with me; sun low (W.sky(elev=24, azim=-70)).

**10 HERO HOUSE front door, 31.09-35.29, F50.** "Month six, seven six. I start ducking under every door."
Me (m6, 2.45 m > the 2.1 m door) walk up the path to the front door; on "seven six" I reach the door, open it (W.H['door']) and BONK my
forehead on the top of the frame (head snaps back, B.shake small, 'tired' wince); then on "ducking under every door" I bend down ('duck',
lift ~ -0.033 * h) and squeeze through into the house. Camera: from the lawn, side-on to the door, so my head vs the door top reads.

**11 GARAGE / driveway, 35.29-39.36, F49.** "Month eight, eight four. My mom moves my bed into the garage."
The garage door rolls up (W.H['garage_door'] z 0 -> 2.45). MOM pushes my bed (W.bed(...) with blanket and pillow) up the driveway into the
garage, cheerful ('grin'); I (m8, 2.8 m, ankles + wrists showing) follow carrying my pillow, ducking under the 2.6 m garage opening, 'meh'.
Camera: low on the driveway looking into the garage, slow push following the bed in.

**12 MAPLE STREET, 39.36-43.71, F52.** "Month twelve, ten feet. I ride to school in the back of a truck."
The red pickup (W.truck) drives +X down Maple Street (about 6 m/s, wheels turning); MOM driving (visible through the side window); me (m12,
3.5 m) sit in the truck bed, knees up above the cab roof, back on the tailgate, arms on my knees, 'chill'. Houses and trees slide past;
a neighbour stops watering and stares. Camera: drone tracking alongside at 3-4 m height, slowly swinging to the front three-quarter.

**13 SCHOOLYARD court, 43.71-46.55, F34.** "The kids who called me short need a ladder to talk to me."
Me (m12) stand on the court, hands relaxed. TYLER climbs up a ladder (W.ladder) leaning next to me (climb cycle up 3 rungs) until his face is
level with mine and starts talking (mouth 'open', hand gestures); JAY holds the ladder, MARCUS looks up from below. I look down at Tyler with a
tiny smile ('chill'). Camera: low behind the kids tilting up past the ladder to my face.

**14 HERO HOUSE front, 46.55-50.45, F47.** "Month eighteen, twelve six, and I don't fit in my house anymore."
Me (m18, 4.55 m, taller than the eaves): I kneel at the front door and try to squeeze in (head and one arm into the doorway), pull back out,
stand up — my head is level with the roof ridge — then sit down on the front lawn with a sigh, legs out across the lawn ('tired').
MOM looks up at me from the porch, hands on her cheeks ('worried'). Camera: starts close on the stuck squeeze, pulls far back and up to
show how small the house is next to me.

**15 BACK YARD, dusk, 50.45-54.10, F44.** "Then the doctor finally calls back, and he doesn't sound calm."
W.sky(dusk=True); house windows glowing. I (m18) sit on the back lawn against the house, a blue tarp over my lap like a blanket. A tiny phone in
my big hand buzzes (vibrates, screen flashing), I look at it, answer, lift it to my ear ('phone' pose); my face goes from 'meh' to 'worried'.
Camera: slow push-in from the yard, ending medium on my face and the tiny phone.

**16 BACK YARD, dusk, close, 54.10-56.87, F33.** "He says five inches a month was the slow part."
Close-up on my face, phone at my ear: eyes go wide ('shock'), I slowly lower the phone. Dolly-zoom (camera moves back while the lens zooms
in, 35 -> 70 mm) so the house behind me stretches. Low, warm dusk light.

**17 BACK YARD, dusk, wide, 56.87-58.54, F20.** "Follow for part two."
Wide: I sit by the tiny house; the ground shudders (B.shake), and I pop a little bigger (root scale 1.0 -> 1.06 with a small overshoot) — the
shingles rattle; I look at my hands, then straight at the camera, eyebrows up ('shock' -> 'worried'). Hold on that look.
