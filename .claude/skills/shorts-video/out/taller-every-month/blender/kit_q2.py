"""Story kit for shots 05-08 of 'Taller Every Month' (q2).   import kit_q2 as K
Only small story props + acting helpers; the shared world is world.py (never edited here). World workarounds live here:
  hallway_lights(k)  world.hallway() is blown out (5 x 160 W area lights + glowing panels + a 300 W window light in a cream box):
                     scale those lights down so faces and lockers keep their colour.
"""
import bpy, math, os
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ world fixes
def hallway_lights(k=0.45, panel=0.6, window=0.5, near=None):
    """near=(y0, y1): delete ceiling lights outside that y range and the window light (render cost), and turn the
    ceiling panels' emission off (they stay white, lit by the room) so they are no longer sampled as lights."""
    if near:
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT' and (o.name == 'hall_window' or (o.name.startswith('hall_l') and not near[0] <= o.location.y <= near[1])):
                bpy.data.objects.remove(o)
        panel = 0.0
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('hall_l'): o.data.energy *= k
        if o.type == 'LIGHT' and o.name == 'hall_window': o.data.energy *= window
    m = bpy.data.materials.get('Panel')
    if m:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Emission Strength'].default_value *= panel

def boost_emit(mat_name, k):
    m = bpy.data.materials.get(mat_name)
    if m:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Emission Strength'].default_value *= k

def cull_hall(keep):
    """Render cost: hide hallway props the camera never sees (keep(y) -> bool on the object's world y), and the outdoor view."""
    pre = ('locker', 'lvent', 'lhandle', 'cdoor', 'cwin', 'trophy_case', 'hall_out')
    for o in bpy.data.objects:
        if o.name.startswith(pre) and (o.name.startswith('hall_out') or not keep(o.matrix_world.translation.y)):
            o.hide_render = True

def lean_interior(s):
    """Closed rooms trap light paths (every ray bounces to the limit): cap bounces like render_anim does, a bit tighter."""
    c = s.cycles; c.max_bounces = int(os.environ.get("MB", 3)); c.diffuse_bounces = int(os.environ.get("DB", 2)); c.glossy_bounces = 1; c.transmission_bounces = 1
    c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
    c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.adaptive_min_samples = 4

def sealed_room():
    """Closed interior: the sun and the sky can't reach inside, but Cycles still traces a shadow ray to each from every hit.
    Drop the sun and stop sampling the world (it still shows through windows as seen colour)."""
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN': bpy.data.objects.remove(o)
    w = bpy.context.scene.world
    try: w.cycles.sampling_method = 'NONE'
    except Exception: pass

def light_scale(prefix, k):
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith(prefix): o.data.energy *= k

# ------------------------------------------------------------------------------------------------ acting helpers
def walk(c, f0, f1, a, b, period=12, rot_z=None, over=None, up=0.035, sw=24, expr=None):
    """Walk cycle like B.walk but with per-key pose overrides (dict or f -> dict). Stride sw scales with the character."""
    a, b = Vector(a), Vector(b)
    if rot_z is None:
        d = b - a; rot_z = math.degrees(math.atan2(d.x, -d.y))
    q = max(1, period // 4); f = f0; i = 0
    while f <= f1:
        t = (f - f0) / max(1, f1 - f0); s = [1, 0, -1, 0][i % 4]
        c.root.location = a.lerp(b, t); c.root.rotation_euler = (0, 0, rad(rot_z))
        d = dict(la=(-s * sw, 8), ra=(s * sw, 8), le=20, re=20, ll=(s * sw * 0.9, 0), rl=(-s * sw * 0.9, 0),
                 lk=45 * (0.25 if s > 0 else (1 if s < 0 else 0.7)), rk=45 * (0.25 if s < 0 else (1 if s > 0 else 0.7)),
                 body=(3, s * 5, 0), lift=(up if s == 0 else -up * 0.4), head=(-1, 0, 0))
        if over: d.update(over(f) if callable(over) else over)
        c.pose(**d); c.key(f)
        if expr and i == 0: c.face(f, expr)
        f += q; i += 1
    return c

def snap_obj(o):
    """Constant (snapping) keys for o: B.finish treats FACE members as toggles."""
    B.FACE.add(o.name)

def key_vis(o, f, on=True):
    o.scale = (1, 1, 1) if on else (0.001,) * 3; o.keyframe_insert('scale', frame=f)

def face_to(a, b):
    """rot_z (deg) that makes a character at a face the point b (0 = facing -Y)."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))

def phone_upright(c, name, side='R', s=1.0):
    """A phone in c's fist, oriented for c's CURRENT pose (call right after posing, e.g. c.at(..., 'selfie')):
    upright in world, screen facing back at the holder. Parented to the forearm so it follows the hand."""
    from mathutils import Matrix
    ph = W.phone(name); ph.scale = (s, s, s)
    bpy.context.view_layer.update()
    F = c.root.matrix_world.to_3x3() @ Vector((0, -1, 0)); F.z = 0; F.normalize()
    Z = Vector((0, 0, 1)); Y = F; X = Y.cross(Z)
    R = Matrix((X, Y, Z)).transposed()
    E = c.el[side].matrix_world.to_3x3().normalized()
    ph.parent = c.el[side]; ph.matrix_parent_inverse.identity()
    ph.location = Vector((0, 0, -1.02 * c.U)); ph.rotation_euler = (E.inverted() @ R).to_euler()
    return ph

def plant(c, ground=0.0):
    """Shift c's root z so the lowest shoe point touches `ground` for the CURRENT pose (tiptoes, odd poses). Returns the z."""
    bpy.context.view_layer.update(); lo = 1e9
    for sd in ('L', 'R'):
        o = bpy.data.objects[f'{c.name}.shoe{sd}']; mw = o.matrix_world
        lo = min(lo, min((mw @ v.co).z for v in o.data.vertices))
    c.root.location.z += ground - lo; return c.root.location.z

def flash(ph, name, pops, size=0.06):
    """White camera-flash pops around a phone (seen from both sides): emissive blob, on for 2 frames each."""
    U = 1.0
    halo = T.sphere(name, size, (0, 0.0, 0.03), M('FlashWhite', '#ffffff', emit=30.0, haze=False), (1, 0.45, 1), seg=12, ring=8)
    halo.parent = ph; halo.visible_shadow = False
    snap_obj(halo); key_vis(halo, 1, False)
    for f in pops:
        key_vis(halo, f, True); key_vis(halo, f + 2, False)
    return halo

def flash_light(name, loc, pops, energy=60.0):
    """A small point light that blinks with the flashes (lights the hero's face)."""
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = 0; ld.shadow_soft_size = 0.3; ld.color = (1, 1, 1)
    o = bpy.data.objects.new(name, ld); T.link(o); o.location = loc
    ld.keyframe_insert('energy', frame=1)
    for f in pops:
        ld.energy = energy * T.gain(); ld.keyframe_insert('energy', frame=f)
        ld.energy = 0; ld.keyframe_insert('energy', frame=f + 2)
    if ld.animation_data and ld.animation_data.action:
        for fc in B._fcurves(ld.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return o

def talk(c, f0, f1, step=2, a='open', b='smile'):
    """Fast chatter: mouth snaps open/closed every `step` frames."""
    f = f0; i = 0
    while f <= f1:
        c.face(f, a if i % 2 == 0 else b); f += step; i += 1

# ------------------------------------------------------------------------------------------------ render block
GLOWS = ('Panel', 'PhoneScreen', 'FlashWhite', 'ClockGlow', 'LampGlow', 'Headlight')
def haze_not_lights():
    """RENDER COST FIX: toolkit.add_haze mixes an Emission shader into EVERY material, so Cycles samples every mesh in the
    scene as a light (worst in closed rooms). The haze only matters as seen colour, never as light: stop sampling it."""
    n = 0
    for m in bpy.data.materials:
        if m.name.startswith(GLOWS): continue
        try: m.cycles.emission_sampling = 'NONE'; n += 1
        except Exception: pass
    return n

def render_block(s, mode, KEYF, script_file):
    haze_not_lights()
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)
