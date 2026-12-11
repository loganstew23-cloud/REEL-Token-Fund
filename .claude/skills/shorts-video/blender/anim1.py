# Shot 1 motion: HERO holds the red paperclip up, then sets it down beside the house sketch, then a smug look to camera.
# Animated in Blender itself (free, no watermark): hero rebuilt per drawing on twos (12 drawings/s), composited on a static plate.
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector as V, Euler
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
job = args[0]; samples = int(args[1]) if len(args) > 1 else 6; pct = int(args[2]) if len(args) > 2 else 100
frames = [int(x) for x in args[3].split(",")] if len(args) > 3 and args[3] else None
src = open(os.path.join(HERE, "shot1.py")).read(); src = src[:src.index("# foreground = desk")]
sys.argv = ["x", "--", "fg", str(samples), str(pct)]; exec(compile(src, "shot1_setup", "exec"))
import chars
sc = bpy.context.scene; sc.cycles.samples = samples; sc.render.resolution_percentage = pct
OUT = os.path.join(HERE, "anim1"); os.makedirs(OUT, exist_ok=True)
FLAT = ("HERO_skin", "HERO_hair", "HERO_hoodie", "HERO_jeans", "HERO_sneaker", "CHAR_teeth", "CHAR_tongue", "CHAR_drawstring", "CHAR_eye_black")
def reflatten():
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith(FLAT) and not m.get("flat"):
            if m.name.startswith("HERO_hoodie"):
                for n in m.node_tree.nodes:
                    if n.type == "RGB": n.outputs[0].default_value = (0.75, 0.02, 0.025, 1)
                    if n.type == "BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked: n.inputs["Base Color"].default_value = (0.75, 0.02, 0.025, 1)
            flatten(m); m["flat"] = 1
for m in bpy.data.materials:
    if m.name.startswith(FLAT): m["flat"] = 1          # shot1 setup already flattened these
def chair(o): return o.name.startswith("HERO_chair")
def hero_objs(): return [o for o in bpy.data.collections["CHAR_HERO"].all_objects if not chair(o)]
clip = bpy.data.objects["PAPERCLIP"]; CLIP_S = clip.scale.copy()

# ---------------- timeline (seconds) ----------------
def ease(k): k = min(1, max(0, k)); return k * k * (3 - 2 * k)
def lerp(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
UP = (0.30, 0.12, 1.36); MID = (0.24, -0.06, 1.17); DOWN = (0.07, -0.27, 0.845); REST = (0.15, -0.15, 0.85)
T_DOWN0, T_DOWN1, T_REL, T_SET1 = 2.35, 3.45, 3.55, 4.25
def grip_at(t):
    if t < T_DOWN0:   # proud hold: little waggle + bob, "look at this"
        w = math.sin(t * 7.0) * 0.012 * (1 - ease((t - 1.9) / 0.45)); b = math.sin(t * 3.2) * 0.008
        return (UP[0] + w, UP[1], UP[2] + b + 0.02 * ease(t / 0.4) - 0.02)
    if t < T_DOWN1:   # arc down toward the desk beside the house sketch (anticipation lift first)
        k = (t - T_DOWN0) / (T_DOWN1 - T_DOWN0)
        if k < 0.18: return lerp(UP, (UP[0], UP[1], UP[2] + 0.03), ease(k / 0.18))
        k2 = ease((k - 0.18) / 0.82); a = lerp((UP[0], UP[1], UP[2] + 0.03), MID, min(1, k2 * 2)); return lerp(a, DOWN, max(0, k2 * 2 - 1))
    if t < T_REL: return DOWN
    return lerp(DOWN, REST, ease((t - T_REL) / (T_SET1 - T_REL)))
def pose_at(t):
    P = dict(chars.POSES["shot1_first_frame"]); P["grip"] = grip_at(t)
    look_clip = t < T_SET1 - 0.2
    gx, gy, gz = P["grip"]
    P["head_tilt"] = 6.0 + 3 * math.sin(t * 2.1) if t < T_DOWN0 else (2.0 if look_clip else -3.0)
    P["head_pitch"] = 3.0 if t < T_DOWN0 else (3.0 - 9.0 * ease((t - T_DOWN0) / 0.8) if look_clip else -2.0)
    P["head_yaw"] = -4.0 if look_clip else 0.0
    P["lean"] = 0.05 + 0.07 * ease((t - T_DOWN0) / 1.0) - 0.06 * ease((t - T_SET1) / 0.5)
    blink = 3.0 < t < 3.12
    if t < T_SET1 - 0.2: expr = dict(mouth="grin", look=(0.010 if gz > 1.1 else 0.006, 0.006 if gz > 1.1 else -0.008), brow_lift=0.006, blush=0.0)
    else: expr = dict(mouth="smug", eyes="half", look=(0.0, 0.0), brow_lift=0.004, blush=0.0)
    if blink: expr = dict(expr, eyes="closed")
    P["expr"] = expr
    return P
def place_clip(t):
    if t < T_REL:
        g = V(grip_at(t)); clip.location = g + V((0, 0, -0.012 - 0.015)); clip.rotation_euler = Euler((0, math.radians(12 + 6 * math.sin(t * 7.0) * (t < T_DOWN0)), 0))
    else:   # lying flat on the desk beside the sketch
        clip.location = V((0.05, -0.33, 0.7925)); clip.rotation_euler = Euler((math.radians(-90), 0, math.radians(18)))
    clip.scale = CLIP_S

def rebuild(t):
    for o in list(bpy.data.collections["CHAR_HERO"].all_objects): bpy.data.objects.remove(o, do_unlink=True)
    g = bpy.data.objects.get("HERO_GRIP")
    if g: bpy.data.objects.remove(g, do_unlink=True)
    for blk in (bpy.data.meshes, bpy.data.curves):
        for d in list(blk):
            if d.users == 0: blk.remove(d)
    chars.build_character(chars.HERO_PARAMS, pose_at(t)); reflatten()

def setup_layer(kind):
    hs = set(o.name for o in hero_objs())
    for o in sc.objects:
        if o.type not in ("MESH", "CURVE", "CURVES", "META", "FONT", "SURFACE"): continue
        o.is_holdout = False; o.visible_camera = True; o.visible_shadow = True
        if kind == "hero":                              # hero + clip only, everything else cuts them out
            o.is_holdout = not (o.name in hs or o.name == "PAPERCLIP")
            if o.name in hs: o.visible_shadow = False
        elif kind == "plate":                           # desk + chair sharp, room held out (blurred plate comes from shot1_bg.png)
            fg = set(x.name for x in bpy.data.collections["ENV_DESK"].all_objects) | set(x.name for x in sc.objects if chair(x))
            if o.name in hs or o.name == "PAPERCLIP": o.visible_camera = False; o.visible_shadow = False
            else: o.is_holdout = o.name not in fg
    sc.render.film_transparent = True

if job == "plate":
    rebuild(0.0); setup_layer("plate"); sc.render.filepath = os.path.join(OUT, "plate_fg.png"); bpy.ops.render.render(write_still=True)
else:
    N = round(5.13 * 12)
    for f in (frames or range(N)):
        t = f / 12.0; tt = time.time(); rebuild(t); place_clip(t); setup_layer("hero")
        sc.render.filepath = os.path.join(OUT, f"hero_{f:03d}.png"); bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - tt, 1), flush=True)
