"""Story kit for shots 13-17 of 'Taller Every Month' (q4).   import kit_q4 as K
Only small story props + acting helpers; the shared world is world.py (never edited here).
  ladder_rung(lad, k)   world position of rung k on a W.ladder (top of the rung) -> feet go here.
  back_windows()        hero house back wall (y 27) has no windows and an empty back-door hole: add warm glowing windows
                        and a closed back door (dusk shots 15-17 need 'house windows glowing').
  tarp_blanket()        blue tarp over a seated giant's lap (flat top + a front drape), parented to his root (scales with him).
  talk(c, f0, f1)       mouth flaps (open / smile) every 2 frames.
  render_block()        a / b / c / <frame> / anim, like every shot.
"""
import bpy, math, os
from mathutils import Vector
import toolkit as T, blocky as B
import world as W

rad = math.radians
M = B.mat

# ------------------------------------------------------------------------------------------------ props / set dressing
def ladder_rung(lad, k):
    """Top of rung k (rungs at 0.3 + 0.3 k along the rails) in world space."""
    bpy.context.view_layer.update()
    return lad.matrix_world @ Vector((0, 0, 0.3 + 0.3 * k + 0.02))

def back_windows():
    """Warm lit windows + a closed back door on the hero house back wall (outer face y 27.1, faces +Y)."""
    glow = M('WarmWin', '#ffcf7a', emit=2.2); Mf = M('Frame#ffffff', '#ffffff', rough=0.4)
    for x in (-4.8, 4.2):
        r = B.empty(f'bw_{x}', (x, 27.12, 1.65))
        T.box(f'bw_{x}_g', (1.4, 0.04, 1.2), (0, 0, 0), glow).parent = r
        for (sx, sz, xx, zz) in [(1.56, 0.1, 0, 0.6), (1.56, 0.14, 0, -0.6), (0.1, 1.2, -0.7, 0), (0.1, 1.2, 0.7, 0), (0.06, 1.2, 0, 0), (1.4, 0.06, 0, 0)]:
            T.box(f'bw_{x}_f{xx}{zz}{sx}', (sx, 0.08, sz), (xx, 0.03, zz), Mf).parent = r
    # back door (fills the empty hole at x 0) with a small warm pane
    B.rbox('bd_leaf', (0.98, 0.07, 2.08), (0.0, 27.02, 1.04), M('FrontDoor', '#2e6fa8', rough=0.35), None, 0.03)
    T.box('bd_pane', (0.5, 0.02, 0.5), (0.0, 27.07, 1.55), glow)
    T.sphere('bd_knob', 0.05, (-0.38, 27.1, 1.0), M('Brass', '#d4a73a', rough=0.3, metal=0.8))
    for (sx, sz, x, z) in [(0.12, 2.2, -0.56, 1.1), (0.12, 2.2, 0.56, 1.1), (1.24, 0.12, 0.0, 2.16)]:
        T.box(f'bd_trim{x}{z}', (sx, 0.12, sz), (x, 27.12, z), Mf)
    T.box('bd_lamp', (0.2, 0.12, 0.3), (0.9, 27.16, 2.4), M('PorchGlow', '#fff0c0', emit=3.0))
    pl = bpy.data.lights.new('bd_porchlight', 'POINT'); pl.energy = 60 * T.gain(); pl.color = (1.0, 0.78, 0.5); pl.shadow_soft_size = 0.3
    o = bpy.data.objects.new('bd_porchlight', pl); T.link(o); o.location = (0.9, 27.5, 2.4)

def tarp_blanket(c, seat_y, front_y, z_top, width, name='tarp', leg_dx=None):
    """Blue tarp draped over the straight legs of a seated giant (legs toward +Y if front_y > seat_y): a grid mesh that
    humps over each leg, sags between them, falls to the lawn at the sides and past the feet; little wrinkles.
    Parented to c.root (keeps its world pose, scales with him)."""
    import bmesh
    Mt = M('Tarp#2e86de', '#2e86de', rough=0.6)
    leg_dx = leg_dx if leg_dx is not None else 0.5 * c.U
    x0 = c.root.location.x; d = 1 if front_y > seat_y else -1
    nx, ny = 28, 22; hw = width / 2; L = abs(front_y - seat_y) + 0.55
    bm = bmesh.new(); V = []
    def sm(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
    for j in range(ny + 1):
        v = j / ny; dy = v * L; row = []
        for i in range(nx + 1):
            u = i / nx; x = (u - 0.5) * width
            leg = max(sm(1 - (abs(x - leg_dx) - 0.25 * c.U) / (0.75 * c.U)), sm(1 - (abs(x + leg_dx) - 0.25 * c.U) / (0.75 * c.U)))
            hz = z_top * (0.82 + 0.18 * leg) * sm((hw - abs(x)) / (0.35 * width))
            past = dy - abs(front_y - seat_y)
            if past > 0: hz *= 1 - sm(past / 0.55)
            hz += 0.025 * math.sin(x * 9.0 + dy * 4.0) * math.sin(dy * 7.0 + 1.3)
            row.append(bm.verts.new((x0 + x, seat_y + d * dy, max(0.02, hz))))
        V.append(row)
    for j in range(ny):
        for i in range(nx):
            f = [V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]]
            bm.faces.new(f if d > 0 else f[::-1])
    o = T.mesh_obj(name, bm, Mt, smooth=True); o.modifiers.new('s', 'SOLIDIFY').thickness = 0.035
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = c.root; o.matrix_world = mw
    return o

def big_phone(name='phone', s=1.6):
    """W.phone at s x size (still tiny in a giant's hand), screen as a separate object for flashing."""
    p = W.phone(name); p.scale = (s, s, s); return p

# ------------------------------------------------------------------------------------------------ acting helpers
def talk(c, f0, f1, a='open', b='smile', step=2):
    f = f0; k = 0
    while f <= f1:
        c.face(f, a if k % 2 == 0 else b); f += step; k += 1

KNEEL = dict(la=(0, 6), ra=(0, 6), le=10, re=10, ll=(0, 4), rl=(0, 4), lk=86, rk=86)

def key_vis(objs, f, on):
    for o in objs:
        o.scale = (1, 1, 1) if on else (0.001,) * 3; o.keyframe_insert('scale', frame=f)
        B.FACE.add(o.name)

# ------------------------------------------------------------------------------------------------ render block
def render_block(s, mode, KEYF, script_file):
    D = os.path.dirname(os.path.dirname(os.path.abspath(script_file))); NN = os.path.basename(script_file)[4:6]
    if mode == 'anim':
        T.render_anim(os.path.join(D, 'renders', 'tmp', 'shot' + NN))
    else:
        f = KEYF[mode] if mode in KEYF else int(mode); s.frame_set(f)
        if os.environ.get('LEAN'):      # same light paths as T.render_anim (for honest frame timing), single thread
            c = s.cycles; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.volume_bounces = 0
            c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.adaptive_min_samples = 4
            s.render.threads_mode = 'FIXED'; s.render.threads = 1
        out = os.path.join(D, 'renders', f'shot{NN}-{mode}.jpg' if mode in KEYF else f'tmp/shot{NN}-f{f:02d}.jpg')
        os.makedirs(os.path.dirname(out), exist_ok=True); T.render(out); print('wrote', out)

# ------------------------------------------------------------------------------------------------ dusk back yard (shots 15-17)
SEAT15 = (-1.6, 28.4, 0.0)        # where I sit on the back lawn, back to the house (back wall outer face y 27.1), facing +Y

def backyard():
    """Dusk back yard of the hero house: sun low behind the camera (from the north-west), lit windows + porch lamp."""
    W.sky(dusk=True, azim=205)
    H = W.town(detail=1.0, downtown_on=False, school_on=False, houses=False, cars=False, x0=-40, x1=40)
    for k, (x, y, h) in enumerate([(-13, 9.8, 7.5), (9, 9.8, 8.0), (-20, 30, 7.0), (19, 33, 7.5)]):   # only the trees seen over the roof
        W.tree(f'bt{k}', (x, y, 0), h, k)
    back_windows()
    return H

SIT_LEGS = dict(ll=(88, 5), rl=(88, 5), lk=0, rk=0)

def seated_giant(month=18):
    """Me sitting on the back lawn, legs out under the tarp. Returns (c, phone, phone_flash)."""
    c = W.hero(month); U = c.U
    c.sit_at(SEAT15, 180, 'sit', **SIT_LEGS)
    bpy.context.view_layer.update()
    tarp_blanket(c, SEAT15[1] + 0.45 * U, SEAT15[1] + 2.15 * U + 0.45, 0.49 * U + 0.78 * U, 3.2 * U, 'tarp')
    ph = big_phone('phone', 3.0)
    W.hold(c, ph, 'R', (0, -0.12, -1.38), (0, 0, 0))          # pinched at the tip of my fist, along the forearm
    fl = T.box('phone_flash', (0.072, 0.004, 0.145), (0, -0.0105, 0), M('PhoneFlash', '#f2fbff', emit=6.0)); fl.parent = ph
    fl2 = T.box('phone_flash2', (0.072, 0.004, 0.145), (0, 0.0085, 0), M('PhoneFlash', '#f2fbff', emit=6.0)); fl2.parent = ph
    fl = [fl, fl2]
    return c, ph, fl

def seat_key(c, f, s=1.0, **pose):
    """Key the seated pose; root solved so the thighs stay ON the lawn at root scale s."""
    U = c.U; d = dict(SIT_LEGS); d.update(pose)
    c.root.scale = (s, s, s); c.root.keyframe_insert('scale', frame=f)
    c.root.location = (SEAT15[0], SEAT15[1], SEAT15[2] + s * (0.49 * U - 2.0 * U - d.get('lift', 0.0)))
    c.root.rotation_euler = (0, 0, rad(180)); c.pose(**d); c.key(f)
