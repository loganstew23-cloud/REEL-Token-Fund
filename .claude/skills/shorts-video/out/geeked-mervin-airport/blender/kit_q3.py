"""Quarter-3 kit for 'Geeked Mervin at the airport' (shots 7-9), low-poly, built only from lowpoly.py (LP) + world.py (W).
   import kit_q3 as K
general : key_tf, key_vis (hide_render on a tree), tremble (frozen-stiff shiver via delta_location), lie (LPChar lying
          face-up on a surface, root placed so the back touches z), bin_tray (open grey security bin), cap_rig (guard cap
          on its own pivot so it can pop off), checks screen()/visible() (from prev_k3).
shot 7  : belt_rollers (moving chevron studs on the X-ray belt so the belt visibly runs -X), flap_push (rubber flaps swing
          as something passes), xray glow inside the tunnel.
shot 8  : clip_to_screen (bones of the X-ray picture only render while inside the screen rectangle, so the skeleton can
          slide across), scan_bar (glowing scan line), screen_frame (big chunky monitor bezel + glow so it reads).
shot 9  : glass_pane (one real glass pane in the window bay Mervin presses against; no fog so the plane stays clear),
          smudge (greasy face / mitten prints), windsock (striped sock on a pole, flaps in the wind), plane_clear (move the
          parked plane back so its near wing tip is outside the window wall; world.Plane's tip pokes 0.5 m through it).
Keys in 12 fps units. LP.finish() eases everything; hide_render keys are constant."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix, Euler
import lowpoly as LP
import world as W
from prev_k3 import screen, visible      # noqa: F401  (re-exported)
from prev_k4 import lie_matrix            # noqa: F401

rad = math.radians


# ================================================================================================ general
def key_tf(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if sc is not None:
        o.scale = sc if hasattr(sc, '__len__') else (sc, sc, sc); o.keyframe_insert('scale', frame=f)


def tree(o):
    out = [o]; st = [o]
    while st:
        x = st.pop(); out += list(x.children); st += list(x.children)
    return out


def key_vis(o, f, show, recursive=True):
    for ob in (tree(o) if recursive else [o]):
        ob.hide_render = not show; ob.keyframe_insert('hide_render', frame=f)


def tremble(o, f0, f1, amp=0.012, seed=3, rot=0.0, every=1):
    """Stiff shiver: alternating little jolts on delta_location (+ optional delta_rotation z, deg) every `every` frames
    from f0 to f1, zero before and after. Works on top of the keyed path."""
    r = random.Random(seed); sg = 1
    o.delta_location = (0, 0, 0); o.keyframe_insert('delta_location', frame=f0 - 1)
    if rot: o.delta_rotation_euler = (0, 0, 0); o.keyframe_insert('delta_rotation_euler', frame=f0 - 1)
    for f in range(f0, f1 + 1, every):
        sg = -sg
        o.delta_location = (sg * r.uniform(0.5, 1) * amp, r.uniform(-amp, amp) * 0.6, r.uniform(-amp, amp) * 0.3)
        o.keyframe_insert('delta_location', frame=f)
        if rot:
            o.delta_rotation_euler = (0, 0, rad(sg * rot * r.uniform(0.5, 1))); o.keyframe_insert('delta_rotation_euler', frame=f)
    o.delta_location = (0, 0, 0); o.keyframe_insert('delta_location', frame=f1 + 1)
    if rot: o.delta_rotation_euler = (0, 0, 0); o.keyframe_insert('delta_rotation_euler', frame=f1 + 1)


def lie(c, hip_loc, head_dir=180.0, roll=0.0, pitch=0.0):
    """Lay an LPChar face-up: hips at hip_loc (world), head towards azimuth head_dir (0 = +X, 180 = -X)."""
    e = lie_matrix(head_dir, roll, pitch); R = e.to_matrix()
    c.root.rotation_euler = e; c.root.location = Vector(hip_loc) - R @ Vector((0, 0, c.hips.location.z))


def bin_tray(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), size=(0.6, 0.45, 0.15), rgb='#8a9098'):
    """Open grey airport security bin (bottom + 4 walls), origin at its bottom centre."""
    root = LP.empty(name, loc, parent, rot); w, d, h = size; t = 0.025
    M = LP.mat('BinQ3', rgb, LP.pix_noise('binq3', 8, 0.85, 1.0), 3)
    LP.box(f'{name}_bot', (w, d, t), (0, 0, t / 2), M, root)
    for k, (sz, lc) in enumerate((((w, t, h), (0, -d / 2 + t / 2, h / 2)), ((w, t, h), (0, d / 2 - t / 2, h / 2)),
                                  ((t, d, h), (-w / 2 + t / 2, 0, h / 2)), ((t, d, h), (w / 2 - t / 2, 0, h / 2)))):
        LP.box(f'{name}_wall{k}', sz, lc, M, root)
    return root


def cap_rig(c):
    """Put a guard's flat cap + brim on their own pivot (child of the head) so the cap can pop off. Returns the pivot."""
    cap = bpy.data.objects[f'{c.name}_cap']; brim = bpy.data.objects[f'{c.name}_brim']
    piv = LP.empty(f'{c.name}_capPiv', (0, 0, c.head_r * 1.86), c.head)
    bpy.context.view_layer.update()
    for o in (cap, brim):
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = piv.matrix_world.inverted() @ mw
    return piv


def hand_world(c, side):
    bpy.context.view_layer.update()
    return bpy.data.objects[f'{c.name}_mit{side}'].matrix_world.translation.copy()


# ================================================================================================ shot 7
def belt_studs(name, sec, frames, speed, n=14, rgb='#ffd21f'):
    """Yellow chevron studs riding on the X-ray belt (top z belt_z) from belt end to belt start, moving -X at `speed`
    m per frame; each wraps round (hidden for one frame) so the belt visibly runs. Stops nothing: constant speed."""
    x0, x1 = sec['belt_x']; L = x1 - x0; y = sec['belt_y']; z = sec['belt_z'] + 0.004
    M = LP.mat('BeltStud', rgb, floor=0.35); out = []
    for i in range(n):
        o = LP.empty(f'{name}{i}', (0, 0, 0))
        for sx in (-1, 1):
            b = LP.box(f'{name}{i}_{sx}', (0.05, 0.36, 0.008), (0.06, sx * 0.17, 0), M, o)
            b.rotation_euler = (0, 0, rad(-sx * 35))
        for f in range(1, frames + 1):
            u = ((i / n) * L - (f - 1) * speed) % L
            o.location = (x0 + u, y + 0.25 * (1 if i % 2 else -1) * 0, z); o.keyframe_insert('location', frame=f)
            near_wrap = u > L - speed * 1.5
            o.hide_render = near_wrap; o.keyframe_insert('hide_render', frame=f)
        LP.LINEAR.add(o.name); out.append(o)
    return out


def flap_push(flaps, hits, base=0.0):
    """Swing the rubber flaps: hits = [(f, deg)] keys applied to all flaps with a little per-flap lag/variation.
    + deg swings the bottom towards -X (into the tunnel)."""
    for k, fl in enumerate(flaps):
        for f, d in hits:
            v = d * (0.8 + 0.4 * ((k * 37) % 5) / 4)
            fl.rotation_euler = (0, rad(v), 0); fl.keyframe_insert('rotation_euler', frame=max(1, f + (k % 3) - 1))


# ================================================================================================ shot 8
def clip_to_screen(objs, ref, half_w, half_h, frames, margin=0.0):
    """Key hide_render per frame so each object only renders while its centre (in ref's local XZ) is inside the screen
    rectangle |x| < half_w, |z| < half_h. Call after the objects' motion is keyed."""
    s = bpy.context.scene
    for f in range(1, frames + 1):
        s.frame_set(f); bpy.context.view_layer.update(); Ri = ref.matrix_world.inverted()
        for o in objs:
            p = Ri @ o.matrix_world.translation
            o.hide_render = not (abs(p.x) < half_w - margin and abs(p.z) < half_h - margin)
            o.keyframe_insert('hide_render', frame=f)


def scan_bar(name, screen_e, half_w, half_h, f0, f1, frames, rgb='#b8ffd0'):
    """Thin glowing scan line sweeping right -> left over the screen between f0 and f1 (hidden otherwise)."""
    b = LP.box(name, (0.012, 0.004, half_h * 2 * 0.96), (half_w, -0.014, 0), LP.glow_mat('ScanBar', rgb, 5.0), screen_e)
    for f, x in ((f0, half_w * 0.97), (f1, -half_w * 0.97)):
        b.location.x = x; b.keyframe_insert('location', frame=f)
    LP.LINEAR.add(b.name)
    for f in sorted({1, f0, f1 + 1, frames}):
        b.hide_render = not (f0 <= f <= f1); b.keyframe_insert('hide_render', frame=f)
    return b


def screen_frame(sec, rgb='#ff4fa3'):
    """Loud dumb monitor dressing: a hot-pink plastic bezel around the screen and a green glow light spilling forward."""
    sc = sec['screen']; M = LP.mat('BezelPink', rgb, floor=0.35)
    for k, (sz, lc) in enumerate((((1.12, 0.05, 0.06), (0, -0.02, 0.37)), ((1.12, 0.05, 0.06), (0, -0.02, -0.37)),
                                  ((0.06, 0.05, 0.8), (-0.53, -0.02, 0)), ((0.06, 0.05, 0.8), (0.53, -0.02, 0)))):
        LP.box(f'Q3_bezel{k}', sz, lc, M, sc)
    L = LP.point('Q3_screenGlow', sc.matrix_world.translation + Vector((0, -0.6, 0)), 60, (0.45, 1.0, 0.6), 0.3)
    return L


# ================================================================================================ shot 9
def glass_mat(name='Q3WinGlass', rgb=(0.75, 0.9, 1.0), alpha=0.07):
    """Window glass: mostly transparent with a faint cool tint + gloss. No fog (the plane must stay clear)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.05; gl.inputs['Color'].default_value = (*rgb, 1)
    tr.inputs['Color'].default_value = (0.95, 0.98, 1.0, 1)
    mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
    L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    try: m.blend_method = 'BLEND'
    except Exception: pass
    return m


def glass_pane(name, x0, x1, y, z0, z1):
    """One glass pane in a window bay (between mullions) + two faint diagonal glare streaks so it reads as glass."""
    g = LP.box(name, (x1 - x0, 0.02, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), glass_mat())
    G = LP.glow_mat('Glare', '#f4fbff', 0.25)
    for k, (dx, dz, w) in enumerate(((-0.38, 0.36, 0.025), (-0.3, 0.33, 0.012))):
        s = LP.box(f'{name}_glare{k}', (w * (x1 - x0), 0.004, (z1 - z0) * 0.22), (dx * (x1 - x0), -0.014, dz * (z1 - z0)), G, g)
        s.rotation_euler = (0, rad(35), 0)
    return g


def smudge(name, loc, size=(0.16, 0.12), parent=None, rgb='#cfc6b4'):
    """Greasy print on the glass (flat oval facing -Y), hidden until shown with key_vis."""
    o = LP.cyl(name, 0.5, 0.5, 0.003, loc, LP.glow_mat('Smudge', rgb, 0.25), seg=7, parent=parent, rot=(rad(90), 0, 0))
    o.scale = (size[0], size[1], 1); return o


def windsock(name, loc, n=4, rot_z=0.0):
    """Orange-and-white striped windsock on a grey pole (pole 4 m). Returns the list of sock segment pivots (root first)."""
    root = LP.empty(name, loc, None, (0, 0, rad(rot_z)))
    LP.cyl(f'{name}_pole', 0.06, 0.05, 4.0, (0, 0, 2.0), LP.mat('Rod', '#6a6e76'), seg=5, parent=root)
    piv = []; par = LP.empty(f'{name}_p0', (0, 0, 3.9), root); piv.append(par)
    cols = [W.ORANGE, '#f4f1e8']
    for k in range(n):
        r0 = 0.32 - k * 0.05; r1 = r0 - 0.05
        LP.cyl(f'{name}_s{k}', r0, r1, 0.55, (0.275, 0, 0), LP.mat(f'Sock{k % 2}', cols[k % 2], floor=0.35), seg=7, parent=par, rot=(0, rad(90), 0))
        if k < n - 1:
            par = LP.empty(f'{name}_p{k + 1}', (0.55, 0, 0), par); piv.append(par)
    return piv


def sock_flap(piv, frames, amp=14.0, period=5.0, droop=6.0, seed=2):
    """Whip the windsock about in gusts (yaw + droop per segment, travelling wave)."""
    r = random.Random(seed)
    for f in range(1, frames + 1, 2):
        g = 1.0 + 0.4 * math.sin(f * 0.31)
        for k, p in enumerate(piv):
            a = amp * g * math.sin(f / period * 2 * math.pi - k * 0.9) + r.uniform(-2, 2)
            p.rotation_euler = (rad(a * 0.4), rad(droop * (k + 1) * 0.5 - 2), rad(a)); p.keyframe_insert('rotation_euler', frame=f)


def plane_clear(gt, dy=2.6):
    """world.Plane's near wing tip sits at y 6.48, 0.5 m INSIDE the window wall (y 7). Move the plane back +Y by dy."""
    gt['plane'].root.location.y += dy
