# Paperclip Short — Blender build contract (shot 1, first frame)
Run Blender as a Python module: `/opt/bpy/bin/python script.py` (bpy 5.3, Cycles CPU + OpenImageDenoise work; 4 CPU cores shared — keep test renders small: 540x960, <=64 samples).
Units metres. Blender axes: X = screen right, Y = depth (positive = away from camera), Z = up. Camera sits at about (0.07, -2.6, 1.36) looking toward (0.05, 0, 1.2), vertical 9:16 frame, ~36° vertical FOV.

## Layout (fixed — everyone builds to this)
- Floor z=0. Back wall plane at y = +2.0, facing the camera. Left side wall at x = -1.7. Window in the back wall, centre (x 0.85, z 1.85), ~1.2 w x 1.3 h.
- Desk: top surface z = 0.79, spans x -0.85..0.85, y -0.75..0.0 (front edge y=-0.75 is nearest the camera). Front modesty panel hides the sitter's legs.
- HERO sits behind the desk on a chair at (0, 0.2, 0), facing the camera (-Y). Seat height ~0.47. Head centre about z 1.36. Torso enters behind the desk top.
- HERO's raised hand (screen right, +X): fist near (0.30, 0.12, 1.36), holding the red paperclip upright. Resting hand on the desk near (-0.12, -0.05, 0.80).
- Desk props (screen left to right): laptop at about (-0.18, -0.4) turned ~20° so its screen faces partly toward camera; sticky notes near front edge; a hand-drawn house sketch on lined paper leaning on a coffee mug at about (0.22, -0.5); mug (0.34, -0.38); pencil cup (0.45, -0.2).
- Background (will be blurred by DOF, but must be rich): bookshelf full of books screen-left against the back wall (x≈-0.95), couch with pillows under the window (x≈0.85, y≈1.4), floor lamp, plant, framed picture, wall clock, cardboard boxes, laundry/clutter = cramped apartment living room.

## Style target ("DEFAULT" look) — see default-look-1..4.png in this folder
Glossy, richly detailed stylised 3D scenes (game-engine look), soft daylight, warm saturated colours, shallow depth of field. Characters: big white egg-shaped heads (taller than wide), small black dot eyes, simple expressive mouths, thick clean black outlines, flat-colour clothes with soft toon shading, thin stick-like limbs. COPY THE LOOK ONLY: never the reference characters' clothing, faces or buildings. No text anywhere in the frame (no captions, no logos, no words on screens/posters); the only writing allowed is a number on a prop.
`v2_threejs_frame.jpg` is the previous attempt (too simple/flat) — the user wants "super high detail, intense quality".

## Characters (fixed sentences)
HERO: A lanky young man with a round white head, dot eyes and messy brown hair, wearing a bright red hoodie, blue jeans and white sneakers.
ROOMMATE A: A short stocky roommate with a round white head, dot eyes, a buzz cut and thick eyebrows, wearing a mustard-yellow T-shirt and grey sweatpants.
ROOMMATE B: A tall skinny roommate with a round white head, dot eyes, shaggy black hair and round glasses, wearing a teal flannel shirt and khaki shorts.
Shot 1 action: HERO sits at the desk facing camera, holds up one shiny red paperclip next to the laptop, then sets it down beside the house sketch. First frame = paperclip held up, big proud grin.

## Assets already downloaded (Poly Haven CC0, real-world scale glTF): assets/models/<id>/<id>_1k.gltf
sofa_02 Sofa_01 classic_laptop painted_wooden_shelves wooden_bookshelf_worn potted_plant_02 potted_plant_04 throw_pillows_01 cardboard_box_01 stationery_supplies office_notepads wall_clock hanging_picture_frame_01 WoodenTable_02 painted_wooden_table modern_ceiling_lamp_01 side_table_01 trashbag gamepad
Textures (assets/tex): laminate_floor_02, beige_wall_001, wood_table_001 (Diffuse/nor_gl/Rough jpg), env.hdr (indoor HDRI).
More Poly Haven assets: `curl https://api.polyhaven.com/files/<id>` → gltf/1k urls on dl.polyhaven.org (allowed). List: https://api.polyhaven.com/assets?t=models (or t=textures, t=hdris). cdn.polyhaven.com and media.sketchfab.com are blocked.
