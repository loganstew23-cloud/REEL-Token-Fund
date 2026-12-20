# Sneeze Town: self-prompts + shot prompts

## 1. Concept
Topic: a town where every sneeze makes whatever is in front of you 10x bigger, and then the whole town sneezes at once.
Target viewer: Roblox-story Shorts viewers, 10-25. Hook emotion: curiosity + shock (a donut balloons 10x in his hand in 1 s).
Hook frame 1: me alone in front of the pink donut shop, donut held up, already in the 'ah...' build-up (approved look).
Why it differs from the last hook (Taller Every Month opened on height marks on a wall): an object exploding in size from a sneeze.
Want: live normally in a town where sneezes are weapons. Obstacle: pollen from the flower town. Payoff: the town-wide sneeze and the
giant world; end: he is about to sneeze at the viewer.
Escalation: donut -> pizza -> arms -> cat -> the WHOLE TOWN -> mailboxes/pigeons/bee -> the viewer.
Mute test: every sneeze is shown as build-up -> blast -> growth pop, so it reads without sound.

## 2. Voice
ElevenLabs Will + 1.5 semitones, light natural delivery, 52.51 s (`voice.mp3`, `words.json`, `shots.json`).

## 3. Shot prompts (FRAMES at 12 fps; word key frames: round((word_s - cut_in) * 12) + 1 from words.json)

### q1
**01 (F75) "In this town, every time someone sneezes, whatever's in front of them gets ten times bigger."** HOOK.
Donut shop front. f1 = the approved look (`D/blender/looktests/look.py`: me at (-12.6, 14.2, 0.05) rot -6, 'ah' pose, ra=(80,0,-42) re=12,
donut r 0.11 held with BT.hold(c, d, 'R', (0, 0, -1.32), (pi, 0, 0)); camera (-12.0, 12.05, 1.32) -> (-12.5, 14.2, 1.45), 30 mm).
f1-9 'ah' builds (head tilts further back, chest rises), camera pushes in slightly. f10 ACHOO (B.sneeze-style, but keep the donut arm up):
puff blasts the donut, donut GROWS 10x (B.grow factor 10, from the hand) over f10-17 -> 2.2 m wide; its weight yanks his arm down and
he stumbles back 2 steps and sits down hard on the cobbles (f14-22), the giant donut landing upright against his lap/held in both hands,
face 'shock' then 'grin'. Camera: small shake f10-14, then pulls back and cranes up (f24-60) to reveal the square: a townie on a bench
behind him sneezes at the coffee cup in her hand on "ten" (key frame from words.json) and the cup grows 10x too (1.4 m), she leans back
surprised. f60-75: me takes a big bite out of the donut (a bite notch: hide a wedge / key a dark mouth overlap) chewing, 'happy'.
Hook rule: frames 1-24 show ME and the donut alone (no other person in frame until the pull-back).

**02 (F38) "So nobody covers their mouth. We aim."** Square, north row background. Three townspeople in a row (townie 2, 5, 9)
at the fountain/benches, each 'aims' like a sniper: one eye shut (face 'determined'), head lined up at an object 0.6-1 m in front:
townie A at a coffee cup on a bench armrest, townie B at a garden gnome on the plaza, townie C holding up a single coin? (use a small gold
disc) at arm's length. On "nobody covers" an old townie (4) starts lifting her elbow to cover; the others turn and glare ('angry');
she lowers it. On "aim" all three ACHOO together -> cup, gnome, coin grow 10x (pops staggered by 1 frame); they high-five / cheer.
Camera: drone sweep along the row at chest height, 24 mm.

**03 (F49) "My dad sneezed at a pizza once. We ate it for a month."** KITCHEN. Family at the table: dad seat 0 (south, facing +Y) with a
normal pizza (r 0.18) in front of him on the table, mom seat 2, sis seat 3, me seat 5 (east end). Dad leans in, 'ah' (f4-10), ACHOO on
"sneezed" -> pizza grows 10x (r 1.8 m): it spreads over the whole table and beyond (it is a rigid disc at table-top height, so
everyone leans back / sis ducks under it; nobody intersects it: push their pelvis back / raise the disc edge with a slight droop by
splitting it into slices if needed). On "We ate it for a month" (~f30-49): everyone eating slices, chewing, tired faces ('tired'/'meh'),
the CALENDAR pages flip (4 pages, f30-46, H['cal_pages'] 0..3 rotation_euler.x 0 -> -rad(170), each 3 frames), pizza shrinking in
3 steps (eaten) to half. Camera: swoosh in from the window side, then slow push toward the calendar + pizza, 22 mm.

**04 (F50) "The gym guys sneeze at their arms, which honestly isn't fair."** FITNESS CORNER. Brad and Chad flex (bicep curl pose:
arm out 90, elbow 120, fist by head) admiring their arms; each brings his face to his own upper arm and ACHOOs on it (Brad on "gym",
Chad on "arms") -> that arm's upper+lower arm+hand scale up ~3x THICK (scale x,y 3, z 1.5 on c.sh[side]'s mesh children, keep the
shoulder attached; read as huge, not 10x long). Brad's one huge arm overbalances him: he tips sideways in 6 frames and lies on the mat
('shock'). On "honestly isn't fair": camera finds ME at the pull-up bar, hanging, skinny arms, failing to pull up, face 'meh', then drop.
Camera: orbit around the bros, then dolly to me, 26 mm.

### q2
**05 (F36) "But you learn fast where not to point your face."** BUS STOP. Me on the bench (H['bus_seat']), a pigeon on the bench next to me,
a woman (townie 2) with a shopping bag at the right, the bus stop sign left. Nose tickle: head jerks 'ah' -> he whips his face AWAY from
the pigeon (toward the woman), panics, away from her (toward the sign), panics, then tilts his face straight UP to the empty sky and holds
it there with 'hold_nose', relieved 'flat'. 3 quick turns, each 4-5 frames, eyes 'worried'. The pigeon and woman scoot away.
Camera: slow push from the street side, 30 mm, slight handheld.

**06 (F50) "My neighbor sneezed at his cat. Now the cat owns the house."** NEIGHBOUR HOUSE. f1-14: Mr. Gruber on his front lawn holding
his normal cat (W.cat s 1.0) up at face height with both hands, cooing ('smile'); 'ah' f6-11; ACHOO on "sneezed" -> the cat GROWS 10x
(3 m at the shoulder) out of his hands (he falls on his back). The giant cat then bounds onto the roof in one arc (f22-32) and settles in
a loaf on the ridge (W.cat_lie; H['roof_ridge']), tail flicking, slow blink, licking a paw on "owns the house". Gruber crawls into the
DOGHOUSE (21, -39) and pokes his head out sadly ('frown') at the end. Camera: low push on Gruber, then crane up with the cat jump,
ending on a wide of cat on roof + Gruber in the doghouse (24 mm).

**07 (F53) "So this town has one rule. No flowers. Ever."** SIGN (-6, -21). Camera pushes in on the no-flowers sign ("one rule").
On "No flowers": the KID walks in from the left happily holding a TULIP (W.tulip) up at face height; the COP strides in and plucks it
out of his hand; kid 'frown', cop 'angry'. On "Ever.": the cop drops it into a bin (bin at (-9, -21.5)) and slams the lid, then turns and
stares straight into the camera ('angry', arms crossed). Camera: push, then a small whip to the cop's stare, 30 mm.

**08 (F44) "Then this spring, the wind blew in from the next town over."** HILLS. Camera on the clock-tower level looking NORTH over
the back roofs to the hills and the flower town (fields, windmill spinning). Wind: trees sway (key small rotations), the town-hall flag
flutters, a few leaves/petals fly past the camera. On "wind blew": a HUGE yellow POLLEN CLOUD (W.pollen_cloud size 60-80) rises over
the hilltop behind the flower town and rolls toward us, growing, pollen dots drifting ahead of it. End: the cloud fills the top of
frame, first pollen dots slide past the lens. Camera: slow drone push forward + slight rise, 24 mm, haze on.

### q3
**09 (F28) "And it smelled like flowers."** SQUARE, pollen in the air (yellow dots everywhere, light yellow tint). Three close-ups in one
shot via quick whip pans along a row of townspeople: (1) ME sniffing (head micro-nods up), eyes 'chill' -> 'eyes_wide'; (2) the cop
sniffing, freezing; (3) Mrs. Patterson, head starting to tilt back 'ah'. Each face holds 6-8 frames. Camera: 45 mm whips.

**10 (F39) "The whole town sneezed at the exact same time."** SQUARE high wide from above the statue: 25-35 people across the plaza
(W.extras + named cast), all heads tilting back 'ah' together (f1-18, slightly unsynced), then on "sneezed" ALL ACHOO at once: puffs
everywhere, a big B.ring shockwave from the square (r 60), pigeons scatter up, the donut on the roof and the flags jolt. On "same time":
camera shakes, and the first objects pop big (a bench, a lamp, a hat). Camera: crane down + push, 22 mm.

**11 (F50) "Mailboxes the size of houses. Pigeons the size of planes."** SOUTH STREET after the sneeze: the mailboxes are 10x (12 m,
taller than the houses), a giant garden gnome over a roofline. On "Mailboxes": camera flies past the giant mailboxes (flags flipping up).
On "Pigeons": a 10x pigeon (wingspan ~9 m, W.pigeon s 10) swoops over the roofs like a plane, wings flapping (W.flap), its shadow sweeping
the street, townspeople ducking. Fast drone flythrough down the street, 24 mm.

**12 (F30) "Mrs. Patterson sneezed at a bee."** SQUARE by the bakery: Mrs. Patterson, handbag, a small bee (W.bee s 1) hovering in front
of her face buzzing (wings per=1). 'ah' f3-9, ACHOO on "sneezed" -> the bee grows 10x (3 m) and hovers over her, looking down at her;
she slowly backs away step by step ('worried'), clutching the bag. Camera: low angle from behind her shoulder, tilting up to the bee.

### q4
**13 (F24) "Nobody goes outside anymore."** Aerial over the empty town: giant bee buzzing between buildings, giant pigeon walking down the
street, the giant cat on the neighbour roof, giant mailboxes, the giant donut; no people outside; one window where a curtain twitches.
Camera: slow drone drift (always moving), 22 mm.

**14 (F30) "I've been holding mine in for three days."** BEDROOM at night: me sitting on the edge of the bed, finger pressed under my nose
('hold_nose' with A.reach so the finger touches under the mouth/nose area), face 'strain', small trembles (2-frame head jitters), used
tissues on the floor. Camera: slow push in, 35 mm, warm lamp + cool moon light.

**15 (F36) "And right now, I'm looking at you."** BEDROOM: me slowly turns from profile to look straight into the lens on "looking"
(eyes 'chill' -> 'ah'), lets go of the nose; head tilts back 'ah'... (f20-34), camera pushing to an extreme close-up of the face; the last
2 frames the head snaps back to the max 'ah' (the sneeze is about to hit the viewer). End on that frame (no achoo).

## 5. Self-review checklist: PROMPTS.md section 5 + sneeze-specific
[ ] puff starts at the mouth and reaches the target  [ ] growth from the base (no sinking/floating)  [ ] 10x reads (compare to a person)
