import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import env, chars
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = args[0] if args else "fg"; samples = int(args[1]) if len(args) > 1 else 48; pct = int(args[2]) if len(args) > 2 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
env.build_environment(); chars.build_hero(pose="shot1_first_frame")
if "ENV_CHAIR" in bpy.data.collections:
    for o in bpy.data.collections["ENV_CHAIR"].all_objects: o.hide_render = True
# paperclip: brighter red for the neutral view transform, in the fist
for m in bpy.data.materials:
    if m.name.startswith("ENV_paperclip_red") and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED": n.inputs["Base Color"].default_value = (0.62, 0.01, 0.012, 1)
pc = bpy.data.objects["PAPERCLIP"]; pc.scale = (1.8, 1.8, 1.8); pc.location.z -= 0.012
for m in bpy.data.materials:
    if m.name.startswith("HERO_hoodie") and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "RGB": n.outputs[0].default_value = (0.75, 0.02, 0.025, 1)
            if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked: n.inputs["Base Color"].default_value = (0.75, 0.02, 0.025, 1)

# ---- look pass: flat 2D cartoon cast vs rich 3D set ----
def flatten(m, emit=1.9, diff=0.22):
    nt = m.node_tree; P = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); O = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if not P or not O: return
    E = nt.nodes.new("ShaderNodeEmission"); D = nt.nodes.new("ShaderNodeBsdfDiffuse"); M = nt.nodes.new("ShaderNodeMixShader"); E.inputs[1].default_value = emit
    bc = P.inputs["Base Color"]
    if bc.is_linked: src = bc.links[0].from_socket; nt.links.new(src, E.inputs[0]); nt.links.new(src, D.inputs[0])
    else: E.inputs[0].default_value = bc.default_value; D.inputs[0].default_value = bc.default_value
    M.inputs[0].default_value = diff; nt.links.new(E.outputs[0], M.inputs[1]); nt.links.new(D.outputs[0], M.inputs[2]); nt.links.new(M.outputs[0], O.inputs["Surface"])
for m in bpy.data.materials:
    if not m.use_nodes: continue
    if m.name.startswith(("HERO_skin", "HERO_hair", "HERO_hoodie", "HERO_jeans", "HERO_sneaker", "CHAR_teeth", "CHAR_tongue", "CHAR_drawstring", "CHAR_eye_black")): flatten(m)
def dim(m, k):
    nt = m.node_tree; P = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not P: return
    bc = P.inputs["Base Color"]; mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    mul.inputs[7].default_value = (k, k, k * 0.97, 1)
    if bc.is_linked: nt.links.new(bc.links[0].from_socket, mul.inputs[6])
    else: mul.inputs[6].default_value = bc.default_value
    nt.links.new(mul.outputs[2], bc)
for m in bpy.data.materials:
    if m.name.startswith("ENV_sketch_paper"): dim(m, 0.72)
    if m.name.startswith("ENV_paper_white"): dim(m, 0.8)
    if m.name.startswith("ENV_laptop_screen"):
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Strength"].default_value = 0.35
        dim(m, 0.68)
    if m.name.startswith("ENV_wall_paint"):
        for n in m.node_tree.nodes:
            if n.type == "VALTORGB":
                n.color_ramp.elements[0].color = (0.60, 0.40, 0.35, 1); n.color_ramp.elements[-1].color = (0.70, 0.49, 0.42, 1)
# extra desk detail: crumpled paper balls (failed trade ideas), a coin jar, a sticky note on the laptop lid
import random; rr = random.Random(4)
pm = bpy.data.materials.get("ENV_paper_white")
for i, (x, y) in enumerate([(-0.52, -0.58), (0.12, -0.66), (0.58, -0.5)]):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.028, location=(x, y, 0.79 + 0.024))
    b = bpy.context.object; b.name = f"FG_paperball_{i}"; t = bpy.data.textures.new(f"crumple{i}", "VORONOI"); t.noise_scale = 0.012
    d = b.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.012; b.modifiers.new("s", "SUBSURF").levels = 1
    if pm: b.data.materials.append(pm)
    bpy.data.collections["ENV_DESK"].objects.link(b); bpy.context.scene.collection.objects.unlink(b)
# world + lights
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
et = nt.nodes.new("ShaderNodeTexEnvironment"); et.image = bpy.data.images.load(os.path.join(HERE, "assets/tex/env.hdr")); nt.links.new(et.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.6
def light(name, kind, energy, loc, aim=None, size=1.0, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    if aim: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
s = light("Sun", "SUN", 4.0, (0, 0, 5), color=(1.0, 0.92, 0.8)); s.data.angle = math.radians(3); s.rotation_euler = (math.radians(-55), 0, math.radians(200))
light("Fill", "AREA", 200, (-0.9, -2.2, 2.2), (0, 0.2, 1.1), 2.0, (1.0, 0.96, 0.93))
light("Key", "AREA", 320, (1.5, -1.5, 2.4), (0.05, 0.15, 1.2), 1.2, (1.0, 0.93, 0.85))
light("Rim", "AREA", 160, (-0.6, 1.2, 2.2), (0, 0.15, 1.3), 1.0, (1.0, 0.85, 0.65))
light("Room", "AREA", 120, (0.3, 0.8, 2.55), None, 3.0, (1.0, 0.92, 0.85))
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = "VERTICAL"; cd.angle_y = math.radians(36); frm, to = Vector((0.07, -2.6, 1.36)), Vector((0.05, 0, 1.2))
cam.location = frm; cam.rotation_euler = (to - frm).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = False
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = pct
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "Medium Contrast"; sc.view_settings.exposure = -1.0
# foreground = desk + props + paperclip + hero; background = rest of the room (blurred later)
fg = set(o.name for o in bpy.data.collections["ENV_DESK"].all_objects) | set(o.name for o in bpy.data.collections["CHAR_HERO"].all_objects) | {"PAPERCLIP"}
for o in sc.objects:
    if o.type not in ("MESH", "CURVE", "CURVES", "META", "FONT", "SURFACE"): continue
    if mode == "fg": o.is_holdout = o.name not in fg
    else: o.visible_camera = o.name not in fg
r.film_transparent = mode == "fg"
r.filepath = os.path.join(HERE, f"shot1_{mode}.png"); t = time.time(); bpy.ops.render.render(write_still=True); print("DONE", mode, round(time.time() - t))
