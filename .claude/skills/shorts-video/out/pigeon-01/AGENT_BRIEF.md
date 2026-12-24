# Pigeon 01: build brief (all agents)
Read first: `../../PIGEON.md` (style, user rules), `blender/world.py` (the shared set; its docstring = how to run), `look.py` (`cast_at()` = worked poses: hugger, shouter, lady + dog on a leash, tall man, walker). `../../pigeon2d/folk.py` = people (pose keys: lean head armF elbF wrF armB elbB wrB legF kneeF ankF ..B, mouth brow smile eye blush lid gaze bob breath wob ph; `step(t)` walk, `foot(n, x, y, bob, ank)` plants a foot). `../../pigeon2d/cast.py` = pigeon.
This is NOT the toolkit.py / keyframe way. A shot = `draw(t)` + `cam(t)`, both plain functions of seconds, then `W.run(NN, draw, cam, ...)`. No toon outlines, no blocky.py.

## Rules for every shot
- 9:16, 1080x1920. The one thing the line is about is BIG: a face or body fills a good half of the picture. Different angle from the shot before. Slow camera drift, no shake; never faster than about .15 m a second unless the plan says so.
- Something funny HAPPENS in every shot, starting in the first .3 s. No frozen people. Key action on the word given (times are seconds inside the shot).
- Pigeon: head moves in snaps of .12 s, body still. Half-shut lid .32 is his normal face. Narration is his thoughts: the beak stays SHUT. The hero is grey-blue; same size s=.42 everywhere.
- Hands touch what they hold, no stiff arms, feet on the ground, nobody inside a prop or in front of the person the shot is about. Clothes, hats, leash stay attached in every frame.
- Lower 22% of the picture = subtitles: no face or key action there.
- No words, logos or shop signs in view. If you turn `yaw`, check the photo for signs. The camera stays within 1 m of the origin sideways and in depth; height .5 to 2 m is fine, lower only if the ground still looks right.
- A close-up = long lens (60-90) + `focus` on the face, f 2.8-4, not a camera in the middle of the square.
- Hugger numbers that work: lamp at (LX, 5.0), hugger at x = LX - .285, y 5.06, push=4, armF 13, elbF -112, wrF 38, armB 2, elbB -92, wrB -28. Move camera and lens, not the numbers.
- When the drawn parts of a figure change in the shot, give it a new `key`.
- Kevin = `bird(key='kevin', cast=(1.15,.85,.7), over=hatted)`: brown-pink with the tall man's purple hat. Cousins: other casts, e.g. (.62,.62,.7), (1.2,1.2,1.2), (.95,.8,.72), (.8,.95,1.1), (1.1,1.0,.8), each its own key, own height (.36 to .46) and own moves.
- Shared places: square = default yaw 68, lamp=(1.84, 5.0), box=(-.23, 1.24) with the pigeon on it at (-.29, 1.18, .80). alley = `place='alley'`.

## Shots (frames at 24 fps; words with their time inside the shot)
| # | sec | frames | words | picture |
|---|---|---|---|---|
|01|2.83|68|Bro been hugging that pole (1.04) for eleven minutes (2.1)|THE HOOK. Pigeon on his box in front left, back half to us, head snapping from the hugger to us. Hugger large behind him on the right, squeezing, rubbing his cheek on the pole, one foot popping up. Unc, lady, dog, tall man live their own lives far behind, none overlapping (fix `cast_at`: shouter walks into the tall man).|
|02|2.09|50|Pole ain't hugged him back ONE time (1.3)|Tight on hugger's cheek squashed on the pole, eyes shut in bliss, hand patting it. On "ONE" he opens one eye and looks up at the lamp, waiting. Nothing. Sad brow.|
|03|2.16|52|That's a one-sided relationship, bro (1.6)|Pigeon close, hugger soft behind. Slow head shake in snaps, look to camera, slow blink on "bro".|
|04|4.42|106|I'm a pigeon (.4). Six years on this block (1.9), born and raised, second gutter on the left (3.5-4)|Hero portrait: low angle up at him on his box, houses behind, chest puffed, proud slow push in. On "gutter" the head snaps to the left and up, then back.|
|05|2.08|50|And I still can't figure out who running it (1.5)|The square from his view, over his shoulder: Unc paces, lady is dragged, tall man pecks the ground, a walker passes. His head snaps to each one in turn.|
|06|3.34|80|Unc right here (.4)? Been cussing out his own hand (2) since breakfast (2.7)|Unc (`shouter`) close, waist up, screaming at the phone in his hand, free arm chopping, leaning back for air, then again.|
|07|1.41|34|And the hand talking back (1.0)!|Very close on hand + phone: phone jumps and buzzes in the hand, screen side lit, small drawn sound streaks shoot out; Unc's face behind recoils.|
|08|.84|20|I heard it!|Pigeon snaps into picture, very close, eye wide open (lid 0), feathers up (puff).|
|09|2.75|66|Shorty tied herself to a wolf (1.3). A little one (2.1).|Lady dragged across the picture by a tiny dog at full pull, heels sliding; on "a little one" the dog fills the lower-middle, proud, legs racing.|
|10|3.0|72|Wolf use the bathroom (.6), she pick it up (1.6), and take it home (2.4)|Dog stands very pleased; lady bends down with a little bright bag, picks up a small brown cartoon lump, holds it up at arm's length with a disgusted face, walks off with it behind the dog, who struts like a boss. Mild and cute.|
|11|2.66|64|So that's the wolf's block (.9). I pay my respects (2.0).|Pigeon on the ground facing the dog (dog a little taller, chin up). On "respects" a deep slow bow, tail up. Dog nods.|
|12|2.67|64|Them two been stuck at the mouth (1.2) a whole song (2.0)|`kim` and `dre` (in world.py) in a long cartoon kiss: heads tilted, eyes shut, arms round each other, slowly rocking to a song, one foot up. Mild, sweet, silly. Pigeon at their feet looks up.|
|13|1.67|40|That's how my mama used to feed me (1.1)|Memory, warm and soft: a nest (drawn twigs) on a gutter edge, mama pigeon (another cast) puts her beak in the wide open beak of a small fluffy chick (short, yellowish, same messy head feathers), pumping.|
|14|1.41|34|He still look hungry (.8)|Kiss ends with a pop; `dre` leans back in with lips out and big eyes, she leans away. Pigeon looks at us.|
|15|2.42|58|But big man in the long coat (1.1)? Nah (1.9).|Tall man, low angle, camera rises from the pink bird feet up the coat to the hat and orange eyes. On "Nah" his head snaps sideways like a pigeon.|
|16|3.75|90|Bro bought eleven loaves (1.0) of bread, and put every single one (2.6) in his coat (3.3)|Tall man at a small table (`model('small_wooden_table_01')` or a drawn one) piled with loaves: arms stuff loaf after loaf in the coat, faster and faster, the coat grows fatter (own bumps or wob), each loaf goes in with a jolt; the last one gets pushed in with the head.|
|17|2.58|62|I said, ohhh (.6). He the plug (1.9).|Pigeon close: slow realising: eye wide, then lid sinks to a knowing squint, slow nod in two snaps. Tall man waddles past far behind with a loaf sticking out.|
|18|3.0|72|So I followed him (.6). He hit the alley (1.5), undid one button (2.6)|Alley. Tall man waddles away down it, looks back; the pigeon sneaks after, flat to the ground, freezes when he looks. On "button" close-up cut: wing tip or sleeve pops one gold button, it flies.|
|19|1.75|42|and the whole man fell apart (1.1)|Same alley, full figure: coat bursts open, the top half slides off, hat flies, feathers and loaves go everywhere, a cloud of wings.|
|20|3.59|86|It was Kevin (.4)! Kevin, and ten of my cousins (2.0)! In one coat (3.1)!|Alley: feathers settle; Kevin in the hat on top of a wobbling tower of pigeons with the empty coat hanging round them, caught. On "ten of my cousins" heads pop out of it one by one, all look at us in snaps. Count: Kevin + 10.|
|21|3.75|90|And ain't nobody invite me (1.3). We was just at the cookout (2.8), Kevin (3.2).|Front: our pigeon alone, hurt, head slowly down; behind him the cousins feast on loaves. On "Kevin" he turns his head to Kevin, who stops chewing and looks away.|
|22|4.1|98|So now, when I see a man (1.3) hugging a lamp post (1.9)? I check his feet (3.2).|Back on the square, hugger at the pole as in 01. Pigeon walks in on the ground (head bobs) to the hugger's shoes and looks. On "feet" a trouser leg slides up: a PINK BIRD FOOT in the shoe's place. Pigeon snaps to us, lid drops. The end picture can loop into 01.|

## Working
- `cd out/pigeon-01/blender && RTHREADS=2 /opt/bpy/bin/python shotNN.py -- still 40 8 0.1,0.8,1.6` (all times in one go, about 30 s; pictures in `renders/tmp/still/`). One Blender at a time each. Never `anim`.
- LOOK at the stills (join them with ffmpeg hstack). Check at least 6 times across the shot, and 3 frames in a row (.04 s apart) for flicker. Fix and look again until you would post it. Then hand over.
- Shared helpers of your own go in `blender/kit_qN.py`. Do not edit world.py, folk.py, cast.py, relief.py: report bugs.
- Keep a frame under about 1.5 s of drawing time before the render.
- Commit your shot files and kit only. Report: branch, commit, worktree path, the still times worth looking at, what is not perfect. Keep the report under 15 lines.
