# Prompts — The Slide Tester

## 1. Concept
A teen summer worker's job is testing water slides before kids may ride them. Easy days (lazy river, baby slide, stinky tube)
until manager Greg shows him the new 90 ft loop slide. Greg swears it's safe from very far away. Trapdoor drop, soul leaves body,
surprise loop, lost flip-flop, launched across the pool like a skipping stone, face first into the nachos. Greg takes notes.
Next day it's the park's most popular ride, and Greg has moved the nacho stand closer.
Hook emotion: curiosity + desire (dream job, big splash). Then dread (the tower), shock (the drop, the loop), payoff laugh.
Humour stays dry: the narrator says it plainly; the picture does the joke. Never wink at the camera too hard.
Mute test: slide splash -> kiddie rides -> giant tower -> helmet lifeguard -> Greg far away -> stairs -> trapdoor -> ghost ->
loop -> flip-flop -> skipping -> nachos -> clipboard -> huge queue -> nacho stand at the slide's end.

## 2. Script + voice
50.5 s, ElevenLabs "Will" (young, relaxed male) pitched up 1.5 semitones (user: "a little higher pitched male voice"),
`eleven.py voice ... --voice bIHbv24MWmeRgasZH58o --pitch 1.5`. Word timings: `words.json` (s/e in video seconds).

## 3. Style sheet (Roblox style, kit `blender/blocky.py`; NOT the DEFAULT toon look)
Roblox-style blocky 3D characters: rounded block torsos and limbs, cylinder heads with simple decal faces (black oval eyes, black
mouth), toy-plastic materials, no outlines, in a bright sunny low-poly water park: gradient blue sky with puffy clouds and soft
cirrus, warm sun with soft shadows, cream tiled pool decks, glossy turquoise water, candy-coloured fibreglass slides, palms,
strong motion blur, shallow depth of field on close shots, fast smooth drone camera.
Vertical 9:16. Smooth, expressive cartoon acting. No captions, no subtitles, no logos, no watermarks; the only writing allowed is a number on a prop.

Characters (builders in `blender/world.py`, never change their looks):
- ME (narrator, `W.hero()`): a skinny teen with messy light-brown block hair, a teal staff tank top with bare arms, red board shorts with a white side stripe and yellow flip-flops.
- GREG (`W.greg()`): a big manager with a round belly, a dark-teal staff polo, khaki shorts, a teal cap, black sunglasses, a silver whistle on a cord and a clipboard.
- LIFEGUARD (`W.lifeguard()`): a tanned lifeguard in a red tank and red shorts wearing a big round white crash helmet with a red stripe, holding a red rescue tube.
- KIDS (`W.kid(i)`): small kids in bright swimsuits, each with different hair, a cap or goggles, some with orange arm floaties.
- GUESTS (`W.guest(i)`): adult park guests in swimwear and sun hats.

## 6. Shot prompts (setting / camera / action; ambient sound only). FRAMES = round(len x 12), keys in 12 fps units.
01 (46 fr, 0.00-3.82) "My summer job is going down every water slide before the kids are allowed to."
   Twisty tower (background east tower), its RED spiral slide into the 'twist' pool. Me rides the red slide arms UP, grinning,
   fast (W.ride slide='red', arms='up'), flies off the end and SPLASHES into the twist pool (~fr 22, W.splash). Camera: starts close
   behind/above me on the slide (drone chase, 24 mm), whips round to the pool. On "before the kids are allowed to" (~fr 30-46): reveal a
   row of 6 kids pressed against a keep-back rope (W.rope_line) at the pool edge, leaning over it, jealous/pouting, one kid
   stamping, while me pops up in the water with a big grin and a thumbs up. HOOK: big motion from frame 1.
02 (70 fr, 3.82-9.67) "Most days it's easy, just the lazy river, the baby slide, and the tube that smells like feet."
   One continuous drone fly-over of the kiddie area (three hero copies, one in view at a time). fr 1-22: me floats in a pink tube
   on the LAZY RIVER, lying back, bored, slowly turning, arms behind head ("easy"). fr 22-44: me (way too big) sits on the tiny
   BABY SLIDE, knees up at his chin, scoots down and plops into the baby pool (small splash), a toddler-size kid watching.
   fr 44-70: me shoots out of the green TUBE SLIDE mouth pinching his nose with one hand, face scrunched (frown), green stink
   lines wobbling up from the mouth (H['tube']['stink']: animate up and wiggle), splash in the tube pool.
03 (37 fr, 9.67-12.75) "Then my manager Greg walks me over to the new one."
   Pool deck south of the main pool. Greg (clipboard in his left hand) walks with his right hand on my shoulder, both walking +Y
   along the pool's west side towards the big slide. Camera low behind-left, tracking, then tilting UP on "the new one" (~fr 26)
   to reveal the loop and the 90 ft tower towering over them. Me tilts his head way back, mouth opens ('open').
04 (50 fr, 12.75-16.95) "It's ninety feet tall, and the lifeguard at the bottom is wearing a helmet."
   fr 1-24: camera rises fast up the stair tower from the yellow '90' sign at its foot (sign readable fr 1-8) to the capsule on
   top (glint of the platform banner '90'). fr 24-50: whip down to the LIFEGUARD CHAIR at the pool: the lifeguard sits in his
   white crash helmet, knocks on the helmet twice with his knuckles, then gives a slow, nervous thumbs up ('worried').
05 (24 fr, 16.95-18.91) "Greg says it's totally safe."
   Tight close-up of Greg (85 mm, very shallow DOF so the background is a soft green/blue blur): big grin, two thumbs up, firm nod,
   clipboard under one arm. (He is actually standing by the ENTRANCE GATE far south, y ~ -60: keep the gate arch out of focus.)
06 (28 fr, 18.91-21.23) "Greg is standing really far away."
   Starts on the same tight framing of Greg, then the camera flies BACK very fast (dolly + zoom out) along +Y over the park, past
   the snack bar and pool, ending behind me at the FOOT OF THE STAIRS (y ~ 38): me in the foreground turns his head to look back at
   tiny far-away Greg still giving thumbs up by the gate. Me: flat, unimpressed face. Hold a beat.
07 (33 fr, 21.23-24.01) "So I climb all two hundred stairs."
   '200' sign at the stair foot readable at the start. Me climbs the switchback stairs (W.big_slide H['stairs'] step tops):
   energetic first flight, then sped-up time (cut-jump the climb: fr 8-24 skip through flights), slower and slumped near the top,
   arriving at the top landing bent over, hands on knees, panting (tired face). Camera orbits up the stair tower.
08 (38 fr, 24.01-27.17) "I cross my arms, and the floor just drops."
   Inside/at the capsule on the top platform. Me steps onto the red trapdoor, turns to face the open side (-Y), crosses his arms on
   his chest, glances down at his feet (worried). On "the floor just drops" (~fr 30): both trapdoor halves swing DOWN (H['trap'])
   and me drops straight down out of frame in 2 frames (cartoon: arms still crossed). Camera: close, slightly low, on the capsule
   from outside, at the end looking down the hole.
09 (41 fr, 27.17-30.58) "For about two seconds, I'm pretty sure I left my body."
   Me plunges down the near-vertical drop (W.ride from s=0 to drop_end, power 1.6, accelerating), screaming ('scream'). His SOUL
   (a see-through white glowing copy of me, same pose, arms crossed) lags behind and floats up out of him, hanging in the air above
   the drop looking around confused (~fr 6-30), then zips back down the slide and snaps into his body (~fr 34). Camera falls
   alongside, then looks back up at the soul.
10 (15 fr, 30.58-31.79) "Then there's a loop."
   Over my feet looking down the track (camera just behind/above my head, riding): the LOOP rises up dead ahead, filling the frame
   fast. Speed lines of water spray from my feet.
11 (21 fr, 31.79-33.53) "Nobody told me about the loop."
   Close-up on my face while riding (camera rides just ahead of me, looking back at me): eyes wide ('shock' -> 'scream'), head
   lifted, arms uncrossing in panic. The loop's curve rushes past behind.
12 (49 fr, 33.53-37.58) "I go upside down, lose a flip-flop, and fly out the bottom way too fast."
   Wide side view of the loop (camera at x ~ +16, slowly pushing). Me rides through the loop (loop_start -> loop_end): at the top,
   upside down (~fr 12-16) a YELLOW FLIP-FLOP pops off my right foot (hide hero.ffR, spawn W.flipflop and throw it spinning up and
   away; it lands on the tower platform or keeps tumbling). Me shoots down the runout and LAUNCHES off the lip (~fr 40) into the
   air at high speed over the pool, body flat, arms out.
13 (42 fr, 37.58-41.07) "I skip across the pool like a rock and land face first in the nachos."
   Side tracking shot across the main pool (camera at x ~ +14, moving -Y with me). Me skims flat on the water: 3 skips with
   splashes getting smaller (W.splash), each bounce lower, then sails over the far coping and SLAMS face first onto the snack bar
   counter into the main nacho tray (~fr 34): chips burst up, cheese blob squashes, the snack vendor (a guest behind the counter)
   jumps back with hands up. Small camera shake on the hit.
14 (51 fr, 41.07-45.29) "Greg walks over, looks at me, looks at the slide, and writes something down."
   At the snack bar. Me lies face down across the counter, a nacho chip stuck on his head, legs dangling. Greg walks in from the
   left (fr 1-14), stops, looks down at me (fr 16-24), turns his head up to look at the slide/tower (fr 26-34), then lifts the
   clipboard and writes with a pen, deadpan (fr 36-51). Camera: medium two-shot, slow push in, the loop visible far behind.
15 (31 fr, 45.29-47.87) "Next day, it's the most popular ride in the park."
   Next morning (lower warm sun, elev ~28). Drone sweep high along a HUGE queue of kids and guests filling the queue ropes,
   snaking along the stair tower and around the pool, people cheering, jumping, waving; a kid rides out of the runout and launches
   into the pool with a splash. Energy, crowds (use many W.kid/W.guest, cheap: W.extras).
16 (32 fr, 47.87-50.54) "Greg moved the nacho stand closer."
   The snack bar now stands IN the shallow end of the main pool right where riders land (W.snack_bar(loc=(1.5, 3.5, 0)) on short
   stilts or a little island platform). A kid launches off the lip and lands face first in the nacho tray (~fr 10), then pops up
   cheering with a chip in his mouth. Greg beside the stand, clipboard under his arm, nods proudly with a thumbs up. Me, in the
   background on the deck, missing one flip-flop, gives a tired thumbs up. Camera slow push, ends wide-ish. Final image.
