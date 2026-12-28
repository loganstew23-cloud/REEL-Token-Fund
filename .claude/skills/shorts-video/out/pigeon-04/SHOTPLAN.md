# Pigeon 04 "The Statue": lead's plan (turn into AGENT_BRIEF.md: copy the rules of ../pigeon-03/AGENT_BRIEF.md)
Word times: `words.json` (video time; spelling as heard, the script is `script.md`). Cuts are set in `shots.json` (33 shots).
## Places (add to PLACE in world.py; 8k hdr on the lead's machine)
- square = `palermo_square_8k`: sunny. Pano x (of 2000): red church 0-470, white school with BIG LETTERS 500-1050 (never show), two pale houses + sky 1050-1620 (USE this side), black ad board ~1830 (hide).
- hall = `konzerthaus_8k`: columns + stairs + red carpet in the middle (pano x 1000), grey light: warm sun light on top, strength up. Famous building: keep it soft / cropped to columns + carpet.
- jail = `debris_basement_corridor_8k`: white block wall with tube light at pano x 1050-1400 = back wall of the cell. Junk left and doors right must stay hidden behind bars, bunk or crop.
- dusk (shot 21) = square with strength about .3, low warm sun, candle glows.
## New cast (WHO in clay, WEAR in claybody, set from world.py)
- statue man = any person run through `stone(F, i0, amt)`: turns the colours of the parts added since i0 to light stone grey, but NOT the eyes ('wet'). F.P holds (points, tris, colours, material, rest); the face skin part has rest = head space, so a wiped patch = real brown skin blended back in an ellipse on the brow / cheek.
- cop (navy, police cap, gold star, moustache), auntie (big yellow church hat, purple suit), tank (huge, orange jumpsuit, black beard, scale .0125), sculptor / clerk, 2-3 townspeople in new clothes. All kind and dignified.
- KEVIN = the pigeon with a warm brown cast (`Fig(cast=(1.15,.85,.65))`) + thin gold chain. `put()` needs a cast= argument.
- cat: new entry in clay.DOG + claybody.BR (short muzzle, prick ears, thin tail), black or ginger.
- Mayor hero = tiny black top hat + red sash. From shot 28 he is painted stone (stone()), hat too, eye alive.
## Props
Plinth (stone, 45 cm high, tally marks scratched in groups of five = clue), splat (white, neat, with one drip), notebook with tallies (no letters), ticket, bars, bunk + pillow, tray with 3 meals, candles, framed pigeon picture, podium + mic, bread loaves (`bread`), stone block + chisel, cushion.
## Shots
| # | T0 | picture |
|---|---|---|
|01|0|Hero ON the stone man's head, telling us; on "shitting" (1.34) a splat lands on the stone brow. CLUE: Kevin on a ledge / lamp behind, watching. Busy square.|
|02|2.58|Close on the stone face: eyes pop open, on "wiped" (3.98) the stone hand wipes, brown skin shows.|
|03|4.83|He tilts his head up at the bird; the man's mouth says BRO (6.16-6.7).|
|04|6.92|Hero's face, huge, eye wide, looks down between his own feet.|
|05|9.5|Man pulls a fat notebook out of his stone jacket.|
|06|11|COUNTING: pages of tallies flip by, he licks a pencil, points at the last page on "2,104" (12.36-14).|
|07|14.33|Hero, a bit hurt, small shrug: "I thought it was more".|
|08|15.67|Man steps off the plinth and walks (17.0-17.7), extras freeze, an ice cream drops.|
|09|18.08|Auntie, arms up, her mouth yells HE'S ALIVE (18.98-19.8).|
|10|20.08|Whole crowd snaps its heads to the camera on "me" (21.14).|
|11|21.58|Hero looks behind himself, then back at us.|
|12|23|Cop bends down, holds out the ticket.|
|13|25.08|Hero swallows it in two gulps, cop stares.|
|14|26.08|Mugshot against a lined wall: front, then a snap to profile on "crime" (27.26).|
|15|27.92|JAIL: barred door slides shut in front of him, he nods like a hotel guest.|
|16|29.5|Bunk, then tray with three meals; camera slides.|
|17|31|Cat outside the bars, arm through, cannot reach; hero one step too far away.|
|18|33.08|Hero settled on the pillow like a hen, guard walks past behind.|
|19|35.75|Low camera: the tank fills the picture, looks down.|
|20|37.58|Tank clings to the top of the bars, hero strolls below.|
|21|39.42|DUSK: crowd with candles sways and sings, framed picture of him.|
|22|42.92|Hero at the bars, annoyed, "lunch at noon".|
|23|45|HALL: crowd carries him on a cushion over their heads; top hat drops on him on "mayor" (47.24).|
|24|47.75|Podium: slaps the desk with a wing; bread starts to rain on "bread" (48.76).|
|25|49.33|Bread buries him up to the neck.|
|26|51.25|Sculptor shows a proud, terrible little stone pigeon.|
|27|52.92|SQUARE: hero walks up the empty plinth, waves it off, turns to us.|
|28|56|He stands, stone painted; time lapse: people race by, leaves, snow, a cobweb. Only the eye moves.|
|29|59.5|Close, still; on "hit" (60.5) a splat lands on his hat / head. Eye slides up.|
|30|61.58|Wing wipes his face (61.8), blue feathers show; looks up (63.0-63.6).|
|31|63.75|Same framing as shot 03 but with him: beak says BRO (64.62).|
|32|65.33|Low angle: KEVIN on top of him.|
|33|66.5|Framing of shot 01, Kevin now where hero was, beak opens on the last word -> loops.|
