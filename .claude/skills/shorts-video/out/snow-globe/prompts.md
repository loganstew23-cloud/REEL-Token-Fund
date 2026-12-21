# Snow Globe: self-prompts + shot prompts

## 1. Concept
Topic: a Christmas town that lives inside a snow globe and doesn't know it. Viewer: Roblox-story Shorts, 10-25.
Hook emotion: SHOCK in frame 1 (the world is already shaking, he's flung into the air), then curiosity (glass sky, fog).
Hook frame 1: chaos already moving (no calm opening). Differs from Sneeze Town (a close-up gag): a whole-world event + insane camera.
Want: survive the yearly shake. Obstacle: this year it doesn't stop. Payoff: the reveal (a giant kid, a broken globe, a giant dog).
Escalation: tie-downs -> shaking won't stop -> sideways -> upside down -> crack -> giant eye -> shatter -> carpet -> the dog.
Mute test: every beat is a picture (ropes, seatbelt dog, hand on glass, tilt, flip, crack, eye, shards, carpet, nose).

## 2. Voice
ElevenLabs Will +1.5 st, calm + a little enthusiastic, 58.56 s (`voice.mp3`, `words.json`, `shots.json`).
Word key frame for a shot: listed below as word@frame (12 fps units, 1 = shot start).

## 3. Camera language (the user asked for INSANE, smooth camera)
Every shot has a signature move, eased (no linear snaps except whip-pans), motion blur on, never static: barrel rolls, spiral cranes,
whip-pans (2-3 frame swish with blur), dolly-zooms (move + lens change together), locked-to-the-world rolls, freefall orbits,
snap zooms. Shakes with B.shake (low frequency <= 8 Hz) on impacts. Key cameras with T.cam_key every 2-4 frames on fast moves.
Never inside walls, heads, the glass (stay > 1 m inside r 48 from the sphere centre) or the giant objects.

## 4. Shot prompts

### q1 (shots 1-4)
**01 (F66) "In this town, once a year, the whole world shakes. And then it snows."**
Words: In@1 town@6 once@14 year@19 whole@29 world@35 shakes@40 and@52 then@54 snows@58.
HOOK, frame 1 must already be wild. The globe shakes violently (key W.H['globe'] loc jitter +-1.2 m and rot +-4 deg at ~3-4 Hz,
f1-50): every house hops 1-3 m on its ropes (ropes go taut, staggered timing), the Christmas tree rocks, gifts and townies are
flung into the air, snow blasts upward and swirls (swirl 6-8, fast up/down speed). ME is flung up past the camera (the approved look
pose at f~18: open face, limbs spread) and tumbles. Camera: starts low at the plaza edge and DIVES + BARREL-ROLLS 360 deg around ME
(f1-40), passing the tower + tree, roll keyed on the camera's local Z. f40 = the approved look composition (camera (1.5,-22.9,6.4)
looking (-2,4,11), 16 mm, roll -24). On "and then it snows" (f50-54) everything SLAMS down (houses land with a squash, me lands on my
back in a snow bank by the tree, a gift lands on my chest), the shake stops dead, then a beat of stillness; f54-66 snow drifts down
gently (speed 0.8, swirl 1.5) and the camera eases up + back into a slow crane above the plaza: tower, tree lights, warm windows,
the glass sky curving overhead with its glare. Faces: open/scream during the shake, then 'flat' (unbothered, it's yearly) as he sits up.

**02 (F49) "So everyone ties their house down. Even the dog wears a seatbelt."**
Words: everyone@7 ties@12 house@16 down@20 Even@28 dog@33 wears@37 seatbelt@41.
Dusk, calm snow. Montage-feel in ONE continuous move: camera WHIP-PANS along the ring road past 3 houses where neighbours are
tying ropes: dad (W.dad) at house1 hammers a stake with a mallet (3 hits, f8-20), a townie pulls a rope taut with both hands
(lean back, 'determined'), another ties a knot at a stake. On "Even the dog" (f28) a fast whip-pan (f26-29, blur) lands LOW on MY
HOUSE's porch: the tan dog W.dog('dog') sits on the porch deck in its red harness, a grey seatbelt strap W.seatbelt from its back
(W.H['dog_belt']) to a buckle on the porch post (W.H['porch_post']); it wags its tail, looks at the camera, tilts its head; on
"seatbelt" (f41) mom clicks the buckle (hand at the post) and pats the dog. Camera ends at dog eye level, slow push.

**03 (F54) "The sky here is made of glass. You can touch it from the clock tower."**
Words: sky@6 glass@21 touch@37 clock@44 tower@48.
f1-30: camera tilts UP from the plaza Christmas tree, rising fast in a SPIRAL around the clock tower (360 deg over f1-40), the clock
faces whipping past, the glass sky coming closer (glare streak, the fog beyond). Me is already on the roof platform (W.PLAT_Z).
f30-54: camera arrives behind + below me on the platform: I reach up and press my palm FLAT on the glass (A.reach to a point on the
sphere: W.glass_z), fingers spread, a little frost ring spreading from the hand (a flat white disc on the glass that scales up),
flakes drifting past. I look back at the camera, 'smile'. Show the glass
thickness (camera so close the curved glass fills the top of frame, reflections of the town in it).

**04 (F63) "Past the glass, there's only white fog. Grandpa says that's the end of the world."**
Words: glass@9 fog@29 Grandpa@39 says@45 end@52 world@57.
At the north edge: the glass wall comes down to the snow drift (r 45.9). f1-30: camera DOLLIES THROUGH the glass (cut the move so
it pushes up to the glass and the frame fills with fog: slow push with lens 24 -> 50 dolly-zoom), the fog's huge dark shapes
drifting (rotate W.H['fog'] slowly ~10 deg over the shot so the blobs move). f30-63: reverse angle: Grandpa (W.grandpa) on his bench
W.H['bench'] facing the glass, me next to him (sitting); he lifts his arm and points at the fog with a slow nod ('flat', wise), I look
at the fog then at him ('worried' a little). Camera: low behind the bench, slow arc around to their faces, the fog glowing behind.

### q2 (shots 5-8)
**05 (F51) "This year, the shaking started at breakfast. And it didn't stop."**
Words: year@7 shaking@14 started@20 breakfast@26 and@37 didn't@41 stop@45.
KITCHEN (W.kitchen()). Family at the table (me, mom, dad, a little sister optional: W.townie). f1-12 calm breakfast, me spooning
cereal. On "shaking" (f14) the cereal bowl starts to RATTLE (tiny jitter), milk ripples; camera SNAP-ZOOMS into the bowl (f14-20,
24 -> 85 mm) as the milk jumps and cereal hops out. f20-37: everything jolts: mugs slide, the fridge door swings open, dad grabs
the table, everyone looks up 'worried'. On "didn't stop" camera WHIP-PANS (f37-40) to the window: outside the houses jump on their
ropes (the window backdrop houses Kit_h0/1 hop) and snow streaks sideways. Keep the whole kitchen shaking (key a 'KitchenRoot' or
shake the camera + props) to f51.

**06 (F61) "On day two, the whole town slid sideways. Houses rolled like dice."**
Words: day@5 two@8 whole@16 town@20 slid@26 sideways@30 Houses@41 rolled@48 dice@54.
THE GLOBE TILTS: key W.H['globe'] rotation about X or Y from 0 to ~70 deg (f8-40, eased, with a wobble). Camera LOCKED TO THE WORLD
(world-space, NOT parented) so the whole town visibly rotates in frame like the horizon rolling over. People slide across the snow
and grab lampposts (A.plant on the downhill side, bodies stretched 'scream'/'open'), the snow streams sideways (snow_fall handles it).
f41-61: 2-3 outer-ring houses' ropes SNAP (hide the ropes + a flick) and the houses TUMBLE end over end down the slope like dice
(rotate them 90 deg steps with bounces, landing against the glass edge), roofs spilling snow. Camera: a high orbit that follows
one tumbling house; rumble shake.

**07 (F44) "On day three, we were upside down, and the snow fell up."**
Words: day@6 three@8 we@14 upside@18 down@23 snow@32 fell@37 up@41.
The globe is UPSIDE DOWN (W.H['globe'] rot X = 180). Camera starts UPRIGHT in world space then ROLLS 180 deg over f1-30 so the town
ends right-side-up on screen (the viewer feels the flip). The town hangs: me and townies clinging to lampposts / the tree / a fence,
legs dangling 'down' (= toward the glass sky), hair + scarves hanging, a gift dropping away. On "snow fell up" (f32-44) the snow
streams from the ground UP into the sky (in-frame) = snow_fall with the flipped globe (just call it after the globe keys). Me
looks at the falling snow, then at the camera ('open'). Keep the base/table invisible (fog covers outside).

**08 (F45) "Then we heard it. A crack, right across the sky."**
Words: Then@3 heard@7 crack@20 right@29 across@31 sky@38.
The globe has been slammed upright again (f1: small bounce of W.H['globe'] settling, snow still swirling). The plaza: everyone
frozen, then all heads snap UP at once on "heard" (f7). Camera: fast TILT UP from the faces (low, close, f8-18) to the glass sky.
On "crack" (f20): a jagged CRACK appears at the top of the glass and RACES across the sky (f20-40): build it in your kit as a set of
thin emissive white-blue jagged strips lying on the sphere (radius 47.9) that reveal progressively (scale from 0 / show per
segment), with small branches; light LEAKS through (a soft bright glow along it, emission strength rising). A few glass
crumbs fall. Camera holds looking up, slight shake on the crack. Faces 'open'.

### q3 (shots 9-12)
**09 (F59) "The fog wasn't fog. It was a room. And something was looking in."**
Words: fog@6 wasn't@11 fog@16 It@26 room@31 something@43 looking@50 in@54.
Inside the town looking out through the crack-side glass. W.fog_reveal from 0 to 1 over f8-30: the fog melts away and the GIANT DARK
BEDROOM appears outside (W.outside(room=True, kid=True)): the desk lamp's warm glow, the window with the moon, the bed, all
enormous. On "something was looking in" (f40-59) the GIANT KID's face slides up to the glass from the side (only part of the head
fits: the eye, cheek, hair, a huge curious mouth). Camera: SLOW DOLLY-ZOOM back (move back while lens 18 -> 40) from the glass,
town rooftops in the foreground (me + townies small, looking up 'open'), vertigo feel. The face is lit by the desk lamp.

**10 (F35) "An eye. Bigger than our whole town."**
Words: eye@7 bigger@16 whole@24 town@28.
EXTREME PUSH: camera from the plaza (behind me, me tiny in the foreground) rushes up toward the glass toward the giant EYE that fills
the sky (eyes_wide face: big black oval with the white glint), f1-30, ending close on the glint where the tiny town REFLECTS
(a mirrored, scaled copy is too heavy: fake with a small glossy disc on the pupil or rely on the glass reflection). The eye BLINKS
once (f20-24, hide/show eyes_shut). On "bigger than our whole town", show scale: the tower + houses are smaller than the eye.

**11 (F23) "Then the sky shattered."**
Words: sky@10 shattered@16.
SLOW MOTION. f1-8: the kid's finger taps the glass (or the globe slips off the desk edge). f10: the glass SHATTERS: break the dome
into ~60-120 curved shards (your kit: cut the sphere into cells, or make shard plates from sphere patches) that burst outward and
tumble in slow motion with sparkles; the town's snow bursts out. ME falls through the shards (lift + rotation, 'open'), the camera in
FREEFALL ORBITING around me (spinning 180 deg around him, f8-23), the room spinning behind.

**12 (F35) "We landed on a carpet the size of a country."**
Words: landed@6 carpet@13 size@21 country@27.
ROOM mode. f1-8: me lands face-first in the giant CARPET tufts (W.carpet around (0, -360), pile 7 m: the tufts tower over him like
trees), poof of snow + glitter. Then a DRONE PULL-UP REVEAL (f8-35, fast ease, lens 20 -> 14): pieces of the town scattered on the
rug: broken houses on their sides, the clock tower snapped in two, the Christmas tree on its side still lit, a lamp post, townies
getting up; beyond, the rug goes on forever, a giant SOCK lying like a mountain (build in your kit: rounded tube with heel + toe,
grey with a red stripe), a giant toy block with the number 7 (already in the room). Dark night room, warm lamp glow from above.

### q4 (shots 13-15)
**13 (F50) "Above us, a giant kid was holding what was left of our sky."**
Words: Above@4 giant@16 kid@22 holding@28 left@36 sky@43.
WORM'S-EYE: camera at carpet level behind me (I stand among the tufts, looking up, 'open'), TILT UP slowly (f1-35) along the giant
kid: knees, pyjamas, arms, holding the broken globe BASE with jagged glass rim (and a big shard) in both hands, looking down at it
'worried'/'frown' (he's sad it broke, not evil, but scary at this scale). Desk lamp light from the side, moon from the window.
On "what was left of our sky" (f32-50) he turns the base; snow flakes fall from it down toward us (big flakes falling past camera).

**14 (F27) "Then the floor started shaking again."**
Words: floor@8 started@13 shaking@17 again@22.
Carpet level. THUD (f8): the tufts tremble, the town debris jumps, everyone turns around ('worried'). THUD (f16), THUD (f22) closer
(camera shakes on each, B.shake bursts). Rack focus (f10-20) from me (near) to the dark far end of the room where a HUGE shape
approaches in the dark (the giant dog's silhouette, eyes catching the light). Darker.

**15 (F41) "And this dog was not wearing a seatbelt."**
Words: dog@9 not@18 wearing@21 seatbelt@26.
The GIANT DOG (W.dog('bigdog', 600, coat='#4a4038', harness=False)) head comes down out of the dark; its WET black NOSE fills the
frame, sniffing (nose nudges in/out, nostrils), f1-20; we see me tiny in the foreground at the bottom looking up. On "seatbelt"
(f26) the jaw OPENS (W.H['bigdog']['jaw'] rotation) and the camera PUSHES INTO THE MOUTH (f26-41), tongue below, the dark throat
fills the frame -> fully black by the last 3 frames (key a black card or the mouth interior). Calm, dark, final.
