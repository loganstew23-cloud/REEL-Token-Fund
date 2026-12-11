# Paperclip Short — all 12 shots (production plan)
Read CONTRACT.md first (style rules, axes, how to run Blender). Shot 1 is DONE: see shot1.py (how the scene is assembled), final.jpg (approved look).
LOOK RULES (approved by the user): characters read FLAT 2D (shot1.py `flatten()`: mostly emission + 22% diffuse, thick black hull outlines); sets/props read RICH 3D (PBR, bevels, clutter, real shadows), background blurred (fg/bg split render). View transform Standard + "Medium Contrast", exposure -1.0 (AgX/Neutral turn reds pink). No words anywhere; only numbers on props where listed.
METHOD: limited animation. Each shot = 2-3 KEY POSES rendered as stills (1080x1920), then 2D camera moves + pose cuts in the edit. Voice timings per shot are in shot-timings below.

| Shot | Time (s) | Set | Characters | Camera | Key poses (a → b → c) |
|---|---|---|---|---|---|
| 1 | 0.00-5.13 | living room desk (DONE) | HERO | medium, eye level, front | a: paperclip held up, grin (DONE) · b: sets clip down beside the house sketch, hand on desk, smug smile |
| 2 | 5.13-9.29 | living room, wide from the doorway; coffee table centre | HERO right, A + B left | wide, eye level, from the doorway | a: A slaps rent envelope marked "1" on the coffee table, B grinning · b: B shakes HERO's hand over the table, A arms crossed |
| 3 | 9.29-13.53 | living room (blurred) | A (HERO's raised arm with clip just visible frame-right) | close-up on A from slightly below | a: A doubled over laughing, pointing right · b: A wiping a tear, still pointing |
| 4 | 13.53-17.54 | sunny sidewalk with shopfronts (no readable signs), trees | HERO, STRANGER (green beanie) | side view | a: HERO walks in from left offering the paperclip · b: HERO holds up a fish-shaped pen toward camera, stranger walks off with clip |
| 5 | 17.54-22.07 | park bench, trees, path | HERO seated | fixed medium | a: holds fish pen · b: holds brass doorknob · c: green camping stove in his lap, proud |
| 6 | 22.07-26.14 | apartment kitchen (cabinets, fridge, sink, dishes) | B leaning on counter left, HERO right | medium | a: B grinning, pointing at the camping stove on the counter; HERO arms crossed · b: B laughing, HERO deadpan |
| 7 | 26.14-30.16 | street corner, crosswalk, lamp posts | HERO + 3 strangers | wide | a: strangers walk toward camera hugging new items (stove, doorknob, pen), beaming; HERO waves behind · b: same, strangers closer |
| 8 | 30.16-35.23 | front steps of an apartment building (brick, stoop, railing) | HERO, REPORTER (notepad + mic), crowd of raised phones | low angle | a: reporter holds mic to HERO · b: crowd of phones rises behind them, HERO grinning |
| 9 | 35.23-39.27 | living room wide; wall calendar with big red "13" | HERO, A, B | wide | a: A and B by the calendar smirking, pointing at "13" · b: HERO holds up a single paper film contract, unsure |
| 10 | 39.27-43.37 | living room floor, top-down | HERO (from above) | close-up from above | a: HERO looks down at the film contract, a tumbleweed at left · b: tumbleweed rolled past to the right, HERO sad |
| 11 | 43.37-48.07 | prairie main street (small-town storefronts, grain silo, big sky) | HERO, townspeople | high angle | a: chain of earlier items (paperclip → fish pen → doorknob → stove → … → house key) floating in a line left to right, townspeople waving far end · b: HERO walking along the line toward the key |
| 12 | 48.07-53.19 | front lawn of a white prairie house, porch, house number "14" | HERO on porch, A + B on the lawn | wide from the street | a: HERO on the porch holding up a key; A + B trudge toward him from camera side holding rent envelopes · b: A + B handing over envelopes, HERO beaming |

Characters (fixed sentences in CONTRACT.md). Extras: STRANGER = round white head, dot eyes, green beanie, brown jacket. 3 strangers = varied simple outfits. REPORTER = round white head, short grey hair, navy blazer, notepad + microphone (no logo). TOWNSPEOPLE = 5-8 simple extras (overalls, plaid, sun hats). All extras use the same builder/look as HERO.
Props needed (3D, rich): red paperclip (exists in env.py), fish-shaped pen, brass doorknob, green camping stove, rent envelopes with "1", film contract (paper with a film-strip doodle, no words), house key, mic, notepad, phones, tumbleweed, wall calendar showing "13".
