"""kit q6 (shots 14, 15): game island, fighter gear, pink rabbit knight, kid's god room, eyes that glow in the dark, pad arm, cat grin."""
import math, random
import bpy
import world as W
from world import *

# ------------------------------------------------------------------ KEY HELPERS
def key(o, f, loc=None, rot=None, scale=None, hide=None):
    """Set and key what is given. rot in degrees or a rotation matrix (kept continuous)."""
    if loc is not None: o.location = V(loc); o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot.to_euler('XYZ', o.rotation_euler) if isinstance(rot, Matrix) else [rad(a) for a in rot]; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert('scale', frame=f)
    if hide is not None: hide_tree(o, hide, f)

def hide_tree(o, h, f):
    for c in [o] + list(o.children_recursive):
        if c.type != 'EMPTY': c.hide_render = h; c.keyframe_insert('hide_render', frame=f)

def cam_matrix(loc, look, roll):
    return (V(look) - V(loc)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')

def cam_keys(cam, frames, path, focus=None):
    """Camera keyed on every frame of `frames`; path(f) -> (loc, look, roll); focus(f) -> point."""
    e = None
    for f in frames:
        loc, look, roll = path(f); cam.location = V(loc); m = cam_matrix(loc, look, roll); cam.rotation_euler = m.to_euler('XYZ', e) if e else m.to_euler(); e = cam.rotation_euler.copy()
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        if focus: cam.data.dof.focus_distance = (V(focus(f)) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)

def on_screen(cam_state, lens, x, y, dist):
    """World point at screen (x, y) (0..1 from the left / top) and depth dist, for a camera state (loc, look, roll)."""
    loc, look, roll = cam_state; k = 18 / lens; return V(loc) + cam_matrix(loc, look, roll) @ V(((2 * x - 1) * k * 9 / 16, (1 - 2 * y) * k, -1)) * dist

def track(pts, f):
    """Piecewise value at f from {frame: value or tuple}, smooth (Catmull-Rom)."""
    ks = sorted(pts); T_ = lambda v: v if isinstance(v, (tuple, list)) else (v,)
    if f <= ks[0]: r = T_(pts[ks[0]])
    elif f >= ks[-1]: r = T_(pts[ks[-1]])
    else:
        i = max(j for j, k in enumerate(ks) if k <= f); a, b = ks[i], ks[i + 1]; u = (f - a) / (b - a); p1, p2 = T_(pts[a]), T_(pts[b])
        p0 = T_(pts[ks[i - 1]]) if i else p1; p3 = T_(pts[ks[i + 2]]) if i + 2 < len(ks) else p2
        ta = (b - ks[i - 1]) if i else (b - a); tb = (ks[i + 2] - a) if i + 2 < len(ks) else (b - a); r = []
        for q0, q1, q2, q3 in zip(p0, p1, p2, p3):
            m1 = (q2 - q0) / ta * (b - a); m2 = (q3 - q1) / tb * (b - a)
            if (q1 - q0) * (q2 - q1) <= 0: m1 = 0        # no overshoot at turning points
            if (q3 - q2) * (q2 - q1) <= 0: m2 = 0
            r.append((2 * u ** 3 - 3 * u * u + 1) * q1 + (u ** 3 - 2 * u * u + u) * m1 + (-2 * u ** 3 + 3 * u * u) * q2 + (u ** 3 - u * u) * m2)
    return r[0] if len(r) == 1 else tuple(r)

# ------------------------------------------------------------------ FIGHTER GEAR
def colander(d):
    """Steel colander on Dave's head; his hair spikes come out through it."""
    r = d.head_r; st = mat('Colander', '#aeb7c4', LP.pix_noise('col', 8, .86, 1), 7.0, rough=.35, metal=.35, spec=.5); dk = mat('ColHole', '#20242e', floor=.02); e = empty('ColRoot', (0, .02 * r, -.06 * r), d.head, (rad(-5), 0, 0))
    prof = [(1.40, 1.04, 1.02), (1.62, 1.0, .99), (1.86, .84, .84), (2.04, .60, .60), (2.13, .30, .30)]
    loft('ColB', [(z * r, a * r, b * r) for z, a, b in prof], st, e, seg=11); loft('ColRim', [(1.34 * r, 1.14 * r, 1.12 * r), (1.43 * r, 1.14 * r, 1.12 * r)], st, e, seg=11)
    for row, (z, rr, n) in enumerate(((1.56, 1.015, 14), (1.76, .93, 11), (1.95, .74, 8))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (row % 2)) / n; nrm = V((math.cos(a), math.sin(a), .25 + .45 * row)).normalized()
            cyl(f'ColH{row}{i}', .055 * r, .055 * r, .016 * r, (rr * r * math.cos(a), rr * r * math.sin(a), z * r), dk, 6, e, nrm.to_track_quat('Z', 'Y').to_euler())
    for s in (1, -1): box(f'ColE{s}', (.24 * r, .5 * r, .08 * r), (s * 1.22 * r, 0, 1.385 * r), st, e)
    return e

def lid_shield(name='Lid'):
    """Saucepan lid: the front looks along local -Y."""
    e = empty(name); st = mat('LidS', '#c3ccd8', LP.pix_noise('col', 8, .86, 1), 7.0, rough=.3, metal=.35, spec=.5)
    loft(name + '_b', [(-.012, .25, .25), (.012, .25, .25), (.03, .22, .22), (.055, .10, .10)], st, e, seg=12, rot=(rad(90), 0, 0)); cyl(name + '_n', .022, .016, .05, (0, -.075, 0), mat('Spk', '#20222a'), 6, e, (rad(90), 0, 0)); ball(name + '_k', .038, (0, -.11, 0), mat('Spk', '#20222a'), e, seg=7, ring=5)
    return e

def spoon(name='Spoon'):
    """Wooden spoon along local +Z, the hand holds it at the origin."""
    e = empty(name); w = mat('SpoonW', '#c98d4c', LP.pix_planks('spw', 16, 4), 5.0); cyl(name + '_h', .02, .026, .52, (0, 0, .14), w, 6, e); ball(name + '_b', .085, (0, 0, .47), w, e, (1, .4, 1.35), 8, 6); ball(name + '_i', .06, (0, -.022, .475), mat('SpoonI', '#96602c'), e, (1, .3, 1.3), 8, 6); return e

def palm(g, sd):
    """World position of the middle of the mitten (after pose/reach)."""
    bpy.context.view_layer.update(); h = g.arm[sd][2]; return h.matrix_world @ V((0, 0, -g.leg_r if hasattr(g, 'leg_r') else -.057))

# ------------------------------------------------------------------ RABBIT KNIGHT
def rabbit(name='Bun'):
    """The kid's fighter: pink rabbit-suit knight, twice Dave's size, steel shoulders and chest, buck teeth, neon eyes like the kid's headset."""
    pk = mat('BunPink', '#ff6fae', LP.pix_noise('bun', 16, .84, 1), 2.2); pale = mat('BunPale', '#ffd3e4', LP.pix_noise('bun', 16, .88, 1), 2.2); st = mat('BunSteel', '#c4cede', LP.pix_noise('col', 8, .86, 1), 2.5, rough=.3, metal=.35, spec=.5); gold = mat('BunGold', '#ffc21f', rough=.35, metal=.3)
    g = Guy(name, '#ff86bb', HEADS['round'], '#a01f5c', eye_r=.25, eye_u=20, eye_v=4, mouth_v=-28, nose=0, eye_w='#8ff6ff', rim='#c93f80', iris='#0a1030', hip=1.10, torso=1.15, neck=.04, head_r=.62, width=1.0, limb_r=.15,
            torso_shape=[(-.10, .50, .42), (.12, .64, .56, 0, -.05), (.45, .62, .55, 0, -.05), (.85, .50, .40), (1.08, .30, .25), (1.13, .2, .18)],
            mats=dict(shirt=pk, sleeve=pk, fore=pk, pants=pk, thigh=pk, shin=pk, shoe=pale))
    r = g.head_r; g.ear = {}
    for s in (1, -1):
        e = empty(f'{name}_ear{s}', (s * .40 * r, .05 * r, 1.78 * r), g.head, (0, rad(s * 10), 0)); g.ear[s] = e
        loft(f'{name}_ea{s}', [(0, .17 * r, .11 * r), (.5 * r, .26 * r, .13 * r), (1.0 * r, .25 * r, .11 * r)], pk, e, seg=7); loft(f'{name}_ei{s}', [(.12 * r, .10 * r, .05 * r, 0, -.09 * r), (.5 * r, .16 * r, .05 * r, 0, -.11 * r), (1.0 * r, .15 * r, .05 * r, 0, -.09 * r)], pale, e, seg=6)
        t = empty(f'{name}_et{s}', (0, 0, .98 * r), e); g.ear[2 * s] = t; loft(f'{name}_eb{s}', [(0, .25 * r, .11 * r), (.5 * r, .19 * r, .09 * r), (.85 * r, .05 * r, .04 * r)], pk, t, seg=7); loft(f'{name}_ej{s}', [(0, .15 * r, .05 * r, 0, -.09 * r), (.45 * r, .11 * r, .04 * r, 0, -.08 * r), (.7 * r, .02 * r, .02 * r, 0, -.03 * r)], pale, t, seg=6)
    loft(name + '_helm', [(1.30 * r, 1.05 * r, 1.0 * r, 0, .03 * r), (1.48 * r, 1.03 * r, .99 * r, 0, .02 * r), (1.56 * r, .98 * r, .95 * r)], st, g.head, seg=11); loft(name + '_helmg', [(1.34 * r, 1.085 * r, 1.035 * r, 0, .03 * r), (1.40 * r, 1.085 * r, 1.035 * r, 0, .03 * r)], gold, g.head, seg=11)
    ball(name + '_nose', .12 * r, g.surf(0, -9, .02)[0], mat('BunNose', '#7a1846'), g.head, (1.4, .8, .9), 6, 4)
    loft(name + '_plate', [(.38, .60, .50, 0, -.10), (.62, .62, .50, 0, -.09), (.92, .50, .37, 0, -.05), (1.04, .34, .27)], st, g.spine, seg=8); loft(name + '_belt', [(.02, .645, .575, 0, -.05), (.14, .655, .585, 0, -.05)], gold, g.spine, seg=8)
    ball(name + '_heart', .13, (0, -.575, .72), gold, g.spine, (1, .4, 1), 6, 4)
    for sd, sx in (('L', 1), ('R', -1)):
        ball(f'{name}_pad{sd}', .30, (sx * .03, 0, .03), st, g.arm[sd][0], (1, 1, .8), 8, 6); cyl(f'{name}_spk{sd}', .08, .0, .24, (sx * .16, 0, .2), gold, 5, g.arm[sd][0], (0, rad(sx * 35), 0), base=True)
        loft(f'{name}_cuff{sd}', [(-.08, .19, .19), (.10, .21, .21)], st, g.arm[sd][2], (0, 0, .06), seg=7)
    ball(name + '_tail', .2, (0, .55, .1), pale, g.spine, ico=True); g.head.scale = (1.15, 1.1, 1.0); g.expr('teeth', .25, -.6); return g

def bun_ears(g, f, flop, sway=0):
    """flop: bend of the ear tips in degrees; key them."""
    for s in (1, -1):
        g.ear[s].rotation_euler = (rad(sway), rad(s * 10), 0); g.ear[2 * s].rotation_euler = (rad(flop * .35), rad(s * (18 if s > 0 else 62) + flop * .4), 0)
        for k in (s, 2 * s): g.ear[k].keyframe_insert('rotation_euler', frame=f)

def hammer(name='Ham'):
    """Huge yellow toy hammer: handle along local +Z from the grip (origin), head at z HAM_Z across local X."""
    e = empty(name); y = mat('HamY', '#ffd100', LP.pix_noise('ham', 8, .9, 1), 2.0, rough=.35, spec=.4, floor=.16); o = mat('HamO', '#ff7a1a', rough=.4, spec=.4); k = mat('HamK', '#20222e', rough=.5)
    cyl(name + '_h', .065, .065, 1.75, (0, 0, .55), k, 7, e); ball(name + '_p', .11, (0, 0, -.34), o, e, seg=7, ring=5)
    loft(name + '_b', [(-.60, .40, .40), (-.52, .46, .46), (-.34, .46, .46), (-.30, .33, .33), (.30, .33, .33), (.34, .46, .46), (.52, .46, .46), (.60, .40, .40)], y, e, (0, 0, HAM_Z), seg=11, rot=(0, rad(90), 0))
    for s in (1, -1): loft(f'{name}_r{s}', [(-.05, .475, .475), (.05, .475, .475)], o, e, (s * .43, 0, HAM_Z), seg=11, rot=(0, rad(90), 0))
    for i, a in enumerate((-90, 90)): ball(f'{name}_e{i}', .16, (0, math.sin(rad(a)) * .30, HAM_Z), mat('HamEw', '#fff8e0', floor=.3), e, (1, .5, 1.1), 9, 6); ball(f'{name}_ep{i}', .07, (0, math.sin(rad(a)) * .385, HAM_Z - .02), k, e, (1, .4, 1), 7, 5)
    return e
HAM_Z = 1.42

# ------------------------------------------------------------------ GAME WORLD
def moon_eyes(moon):
    """Open eyes for the face moon: dict L, R (white balls to scale in z) and pupils; look with moon_look()."""
    E = {}; w = glow('MoonW', '#fffdf0', 1.7); k = glow('MoonP', '#3a1020', .4)
    for s in (1, -1):
        b = empty(f'MoonEb{s}', (s * 1.1, -1.03, .6), moon); ball(f'MoonEk{s}', .72, (0, .02, 0), glow('MoonK', '#5a2a30', .5), b, (1, .3, .95), 12, 8); ball(f'MoonEw{s}', .62, (0, -.08, 0), w, b, (1, .3, .92), 12, 8); p = ball(f'MoonEp{s}', .24, (0, -.27, 0), k, b, (1, .25, 1), 9, 6); E[s] = (b, p)
    for s in (1, -1): bpy.data.objects[f'MoonE{s}'].hide_render = True
    return E

def moon_look(E, f, x, z, open_=1.0):
    """Pupils x, z in -1..1 (x + = to the right on screen)."""
    n = max(1, math.hypot(x, z))
    for b, p in E.values(): key(b, f, scale=(1, 1, max(.06, open_))); key(p, f, loc=(.34 * x / n, -.25, .32 * z / n))

def game():
    """Island (pivot 'Isle' = rocks, tower, grass), pillars, fog, moon. Island top z 0, radius 2.7."""
    LP.sky([(0, '#4a1c86'), (0.06, '#a8327e'), (0.20, '#ff6a2c'), (0.46, '#ff9a34'), (0.68, '#a8326a'), (0.92, '#2c1058')], ambient=(.34, .20, .36), stars=False)
    G = {}; I = empty('Isle'); G['isle'] = I; gr = mat('IsGrass', '#5fc23a', LP.pix_noise('og', 16, .75, 1), 1.6); dirt = mat('IsDirt', '#8a4a5e', LP.pix_noise('dg', 16, .7, 1), 1.0); R = random.Random(8)
    loft('IsTop', [(-.30, 2.62, 2.62), (-.12, 2.78, 2.78), (0, 2.66, 2.66)], gr, I, seg=17); loft('IsRock', [(-3.6, .15, .15, .4, .2), (-2.6, .8, .7, .2, .1), (-1.5, 1.5, 1.6, 0, 0), (-.6, 2.4, 2.3), (-.2, 2.6, 2.6)], dirt, I, seg=11)
    for i in range(70):
        a, q = R.uniform(0, 6.28), 2.55 * math.sqrt(R.random()); b = R.uniform(.12, .26); cyl(f'IsB{i}', .028, .002, b, (q * math.cos(a), q * math.sin(a), -.01), mat(f'IsBl{i % 2}', ('#8be04a', '#3f9a34')[i % 2]), 4, I, (R.uniform(-.4, .4), R.uniform(-.4, .4), 0), base=True)
    for i in range(9):
        a = R.uniform(0, 6.28); x, y = 2.4 * math.cos(a), 2.4 * math.sin(a); cyl(f'IsFs{i}', .012, .012, .2, (x, y, 0), mat('IsBl1', '#3f9a34'), 4, I, base=True); ball(f'IsFl{i}', .06, (x, y, .22), mat('EyeW#fbf7ea', '#fbf7ea', floor=.3), I, (1, .8, 1), 7, 5); ball(f'IsFp{i}', .028, (x, y - .045, .22), mat('Ink', '#2a1210', floor=.05), I, seg=6, ring=4)
    tw = empty('Tower', (-1.75, 1.3, 0), I, (rad(-3), rad(-9), 0)); G['tower'] = tw; wh = mat('TowW', '#f4ead8', LP.pix_bricks('tb', 16), 1.3); rf = mat('TowR', '#e0407a', LP.pix_shingles('ts', 16), 1.5)
    loft('TowA', [(0, .62, .62), (.9, .5, .5), (2.3, .46, .46, .10), (3.2, .52, .52, .02), (3.35, .66, .66, .02), (3.7, .66, .66, .02)], wh, tw, seg=9); loft('TowC', [(3.7, .82, .82, .02), (4.9, .12, .12, .22), (5.3, .02, .02, .5)], rf, tw, seg=9)
    b = empty('TowEye', (.08, -.47, 2.55), tw); ball('TowEw', .25, (0, 0, 0), mat('EyeW#fbf7ea', '#fbf7ea', floor=.3), b, (1, .5, 1.2), 9, 6); G['tow_eye'] = ball('TowEp', .11, (0, -.13, 0), mat('Ink', '#2a1210', floor=.05), b, (1, .5, 1.1), 7, 5); box('TowD', (.44, .1, .8), (0, -.56, .4), mat('TowDm', '#6a2a50'), tw)
    pale = mat('PilW', '#efe0f0', LP.pix_noise('pl', 8, .88, 1), .3)
    prof = lambda r, h, t: [(0, 1.5 * r, 1.5 * r), (.05 * h, 1.4 * r, 1.4 * r), (.09 * h, .95 * r, .95 * r), (.55 * h, .62 * r, .62 * r), (.72 * h, .58 * r, .58 * r), (.735 * h, 1.05 * r, 1.05 * r), (.765 * h, 1.0 * r, 1.0 * r), (.78 * h, .62 * r, .62 * r)] + t
    for i, (x, y, h, r, k) in enumerate([(-13, 24, 34, 2.4, 0), (12, 21, 25, 2.1, 1), (-21, 44, 46, 3.4, 1), (23, 46, 50, 3.6, 0), (6.5, 34, 19, 1.7, 0)]):
        top = [(.82 * h, 1.0 * r, 1.0 * r), (.88 * h, 1.15 * r, 1.15 * r), (.95 * h, .85 * r, .85 * r), (h, .2 * r, .2 * r)] if k == 0 else [(.84 * h, .8 * r, .8 * r), (.93 * h, 1.2 * r, 1.2 * r), (.935 * h, .9 * r, .9 * r), (h, .3 * r, .3 * r)]
        loft(f'Pil{i}', prof(r, h, top), pale, None, (x, y, -20), seg=10)
    for i in range(26):
        a = R.uniform(-.2, 3.34); q = R.uniform(9, 46); s = R.uniform(4, 8); ball(f'Fog{i}', 1, (q * math.cos(a) * .9, q * math.sin(a), R.uniform(-13, -9.5) - q * .02), mat(f'FogM{i % 3}', ('#7a3ac0', '#5c2aa0', '#9a48c8')[i % 3], floor=.55), None, (s * 1.5, s, s * .42), ico=True)
    m = moon_face(); G['moon'] = m; G['eyes'] = moon_eyes(m); bpy.data.materials['MoonM'].node_tree.nodes['Emission'].inputs['Strength'].default_value = 1.0
    G['key'] = LP.area('GKey', (5.5, -7, 6.5), (0, 0, 1.4), 900, (1.0, .78, .50), 1.6); G['rim'] = LP.area('GRim', (-6, 5, 6), (0, 0, 1.6), 900, (1.0, .30, .62), 1.6); G['fill'] = LP.area('GFill', (-6, -7, 1.5), (0, 0, 1.2), 260, (.40, .55, 1.0), 3)
    return G

def star4(name, m, parent=None, inner=.16, n=4):
    """Flat n-point star of radius 1 facing -Y."""
    e = empty(name, parent=parent); pts = [(0, 0, 0)] + [((1 if i % 2 == 0 else inner) * math.sin(math.pi * i / n), 0, (1 if i % 2 == 0 else inner) * math.cos(math.pi * i / n)) for i in range(2 * n)]
    o = poly(name + '_m', pts, [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)], m, e); T.camera_only(o); return e

# ------------------------------------------------------------------ THE KID'S ROOM (far away at KID)
KID = V((400, 0, 0))
def kid_room():
    """The tiny god: throne of energy cans, neon walls, can halo. Returns dict(kid, pad, ring, cans)."""
    K = {}; root = empty('KRoom', KID); wl = mat('KWall', '#3a1d6e', LP.pix_noise('kw', 16, .8, 1), .8); box('KBack', (9, .1, 8), (0, 2.6, 3), wl, root); box('KL', (.1, 8, 8), (-3.4, 0, 3), wl, root); box('KR', (.1, 8, 8), (3.4, 0, 3), wl, root); box('KFl', (9, 8, .1), (0, 0, -.05), mat('KFlo', '#241246'), root); box('KCe', (9, 8, .1), (0, 0, 6), wl, root); box('KFr', (9, .1, 8), (0, -5, 3), wl, root)
    cy, mg, lm = glow('NeoC', '#19f0ff', 3.2), glow('NeoM', '#ff2fa0', 3.2), glow('NeoL', '#b8ff2a', 2.6)
    for i in range(4):                      # neon chevrons that point at the kid
        for s in (1, -1): cyl(f'KN{i}{s}', .035, .035, 1.9, (s * (.78 + .0 * i), 2.5, 1.2 + .75 * i), (cy, mg)[i % 2], 6, root, (0, rad(s * -48), 0))
    can_m = [(mat('EC0', '#17181f', rough=.3, metal=.3), lm), (mat('EC1', '#3a0f5c', rough=.3, metal=.3), cy), (mat('EC2', '#17181f', rough=.3, metal=.3), mg)]; tin = mat('CanS', '#d5d8e0', rough=.3); R = random.Random(4)
    def can(nm, loc, rot=(0, 0, 0), s=1.0, k=0, par=root):
        e = empty(nm, loc, par, rot); e.scale = (s,) * 3; a, b = can_m[k % 3]; loft(nm + '_b', [(-.17, .062, .062), (-.155, .078, .078), (.135, .078, .078), (.165, .058, .058)], a, e, seg=9); cyl(nm + '_t', .056, .056, .01, (0, 0, .168), tin, 9, e)
        poly(nm + '_z', [(.02, 0, .11), (-.04, 0, -.01), (-.003, 0, -.01), (-.02, 0, -.11), (.042, 0, .025), (.004, 0, .025)], [(0, 1, 2, 5), (2, 3, 4, 5)], b, e, (0, -.081, 0)); return e
    for row in range(3):                    # seat block
        for j in range(7): can(f'KS{row}{j}', (-.63 + .21 * j + (.1 if row % 2 else 0), -.12 - .16 * (2 - row) * .9, .17 + .335 * row), k=row + j)
        for j in range(5): can(f'KSb{row}{j}', (-.42 + .21 * j, .16, .17 + .335 * row), k=j)
    for i in range(13):                     # sun rays of cans behind the head
        a = rad(-96 + 16 * i)
        for q in range(2): can(f'KB{i}{q}', (math.sin(a) * (.72 + .36 * q), .42 + .05 * q, 1.72 + math.cos(a) * (.72 + .36 * q)), (0, a, 0), 1.0 + .18 * q, i + q)
    for s in (1, -1):
        for j in range(3): can(f'KA{s}{j}', (s * .52, -.42 + .17 * j, 1.17), (rad(0), 0, 0), .8, j + (s > 0))
    k = kid(); K['kid'] = k; k.root.parent = root; K['ring'] = halo = empty('KHalo', (0, .05, 2.52), root)
    for i in range(16): a = 2 * math.pi * i / 16; cyl(f'KH{i}', .022, .022, .175, (.44 * math.cos(a), .44 * math.sin(a), 0), glow('NeoG', '#ffd84a', 3.5), 5, halo, (rad(90), 0, a))
    p = controller('KPad'); p.parent = root; p.scale = (1.55,) * 3; K['pad'] = p; K['root'] = root
    fing = empty('KFing', (0, 0, 0), root); sk = k.m['skin']; cyl('KFa', .034, .030, .15, (0, 0, .125), sk, 7, fing); cyl('KFb', .030, .024, .06, (0, 0, .02), sk, 7, fing); ball('KFk', .034, (0, 0, .05), sk, fing, seg=7, ring=5); ball('KFn', .022, (0, -.024, .012), mat('Nail', '#ffe6da'), fing, (1, .5, 1.2), 6, 4); K['finger'] = fing
    K['bubble'] = ball('KBub', .16, (0, 0, 0), mat('Gum', '#ff74b4', rough=.25, spec=.6), root, seg=10, ring=8)
    LP.area('KKey', KID + V((1.5, -2.6, 2.9)), KID + V((0, 0, 1.5)), 85, (1.0, .74, .62), .8); LP.area('KC', KID + V((-2.4, -1.0, 2.0)), KID + V((0, 0, 1.4)), 90, (.15, .85, 1.0), .8); LP.area('KM', KID + V((2.4, 1.6, 2.8)), KID + V((0, 0, 1.6)), 120, (1.0, .15, .6), .8)
    K['flash'] = LP.point('KFlash', KID + V((0, -.75, 1.75)), 0, (.55, 1, .75), .05); return K

# ------------------------------------------------------------------ SHOT 15: 3 A.M. ROOM
def night_table(R):
    """Empty box with crusts, 4 cans (one lies down)."""
    z, _ = pizza(open_=172, slices=0); z.location = (-.2, -.06, .43); z.rotation_euler = (0, 0, rad(186)); cr = mat('Crust', '#d9913f'); r = random.Random(3)
    for i, (x, y, a) in enumerate([(-.1, .1, 20), (.12, .02, 100), (-.02, -.12, 160), (.13, -.15, 50), (-.15, -.08, 80)]):
        e = empty(f'Cr{i}', (x, y, .045), z, (0, 0, rad(a)))
        for k in (-1, 0, 1): box(f'Cr{i}{k}', (.055, .035, .035), (.047 * k, -.012 * abs(k), 0), cr, e, (0, 0, rad(-18 * k)))
        ball(f'CrB{i}', .012, (r.uniform(-.1, .1), .06, -.012), cr, e, ico=True)
    red, tin = mat('CanR', '#19b8c9', rough=.3, metal=.3), mat('CanS', '#d5d8e0', rough=.3)
    for i, (x, y, l) in enumerate([(.42, -.05, 0), (.54, .10, 0), (.33, .06, 0), (.38, -.20, 1)]):
        e = empty(f'NCan{i}', (x, y, .505 if not l else .476), None, (rad(90) if l else 0, 0, rad(38) if l else 0)); cyl(f'NCb{i}', .045, .045, .15, (0, 0, 0), red, 10, e); cyl(f'NCt{i}', .038, .038, .005, (0, 0, .077), tin, 10, e)

def dead_fish(R):
    f = R['fish']; f['root'].rotation_euler = (0, rad(7), 0); f['mid'].rotation_euler = (0, rad(-16), 0); f['head'].rotation_euler = (0, rad(-24), 0); f['jaw'].rotation_euler = (0, rad(-38), 0); f['tail'].rotation_euler = (0, rad(34), 0)

def patched_clock(R):
    k = R['clock']['root']; k.rotation_euler = (0, rad(13), 0); p = mat('Plaster', '#f0c9a0'); q = mat('PlasterP', '#fbe6cc')
    for i, a in enumerate((52, -38)): e = empty(f'Pl{i}', (.13, -.055, .14), k, (0, rad(a), 0)); box(f'PlB{i}', (.20, .01, .055), (0, 0, 0), p, e); box(f'PlP{i}', (.06, .013, .055), (0, 0, 0), q, e)

def dark_paper(states):
    """Second picture layer of the wallpaper: only the eyes, glowing. Returns fn(f, state) (use instead of gaze) and the materials' dark switch sockets."""
    m = LP._M[('m', 'Paper')]; N, L = m.node_tree.nodes, m.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); im0 = next(n for n in N if n.type == 'TEX_IMAGE'); vec = im0.inputs['Vector'].links[0].from_socket; prev = None; fac = {}
    for st in states:
        src = W._eyes(st); px = list(src.pixels[:]); img = bpy.data.images.new('glowE_' + st, 32, 32)
        for i in range(0, len(px), 4):
            r, g, b = px[i:i + 3]
            if r > .97: px[i:i + 3] = (.86, 1.0, .62)                      # white of the eye
            elif r > .9: px[i:i + 3] = (1.0, .16, .06)                     # iris
            else: px[i:i + 3] = (0, 0, 0)
        img.pixels = px; img.update(); t = N.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Closest'; t.projection = 'BOX'; L.new(vec, t.inputs['Vector'])
        if prev is None: prev = t.outputs['Color']; fac[st] = None; continue
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'gz_glow_' + st; fac[st] = mx.inputs[0]; A = [i for i in mx.inputs if i.type == 'RGBA']; L.new(prev, A[0]); L.new(t.outputs['Color'], A[1]); prev = next(o for o in mx.outputs if o.type == 'RGBA')
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'gz_dark'; A = [i for i in mx.inputs if i.type == 'RGBA']; L.new(p.inputs['Emission Color'].links[0].from_socket, A[0]); L.new(prev, A[1]); L.new(next(o for o in mx.outputs if o.type == 'RGBA'), p.inputs['Emission Color'])
    def g(f, state):
        W.gaze(f, state)
        for st, s in fac.items():
            if s is not None: s.default_value = float(st == state); s.keyframe_insert('default_value', frame=f)
    # the eyes are bright for us, but they hardly light the room
    val = N.new('ShaderNodeValue'); val.outputs[0].default_value = p.inputs['Emission Strength'].default_value; lp = N.new('ShaderNodeLightPath'); mr = N.new('ShaderNodeMapRange'); L.new(lp.outputs['Is Camera Ray'], mr.inputs['Value']); mr.inputs['To Min'].default_value = .22
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(val.outputs[0], mu.inputs[0]); L.new(mr.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], p.inputs['Emission Strength'])
    return g, mx.inputs[0], val.outputs[0]

def click_off(f, paper, keep=('CatEye', 'Ink', 'Paper', 'CatTooth'), eye=1.25):
    """At key frame f every light, lamp, sky and self-light goes out; only the wall eyes and the cat's eyes glow on."""
    fac, strength = paper; g = f - .5
    def sw(sock, a, b):
        for t, v in ((1, a), (g, a), (f, b)): sock.default_value = v; sock.keyframe_insert('default_value', frame=t)
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            e = o.data.energy
            for t, v in ((1, e), (g, e), (f, 0)): o.data.energy = v; o.data.keyframe_insert('energy', frame=t)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == 'BACKGROUND': sw(n.inputs['Strength'], n.inputs['Strength'].default_value, .0)
    for k, m in LP._M.items():
        if k[0] == 'i' or k[1] in keep: continue
        for n in m.node_tree.nodes:
            s = n.inputs['Strength'] if n.type == 'EMISSION' else n.inputs['Emission Strength'] if n.type == 'BSDF_PRINCIPLED' else None
            if s is not None and s.default_value > 0: sw(s, s.default_value, 0.0)
    sw(fac, 0.0, 1.0); sw(strength, strength.default_value, eye)
    p = next(n for n in LP._M[('m', 'CatEye')].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); sw(p.inputs['Emission Strength'], .35, 1.5)

def strut(o, f, a, b, hide=None):
    """Unit cylinder (z 0..1) stretched from a to b."""
    d = V(b) - V(a); key(o, f, a, d.to_track_quat('Z', 'Y').to_matrix(), (1, 1, max(1e-3, d.length)), hide)

def pad_arm():
    """Thin black cartoon arm with a white glove for the pad. Returns fn(f, shoulder, hand, roll, hide)."""
    k = mat('PadBlack', '#25262c', rough=.45, spec=.4); w = mat('Glove', '#fbf7ee', floor=.12); a = cyl('PAa', .011, .011, 1, (0, 0, 0), k, 7, base=True); b = cyl('PAb', .011, .011, 1, (0, 0, 0), k, 7, base=True); j = ball('PAj', .013, (0, 0, 0), k, seg=7, ring=5); h = empty('PAh'); cyl('PAc', .022, .026, .02, (0, 0, 0), w, 8, h); ball('PAm', .034, (0, 0, -.034), w, h, (1.05, .62, 1.05), 8, 6)
    for i, x in enumerate((-.024, -.008, .008, .024)): cyl(f'PAf{i}', .010, .009, .04, (x, 0, -.075 + abs(x) * .3), w, 6, h)
    cyl('PAt', .010, .009, .035, (.036, 0, -.035), w, 6, h, (0, rad(-50), 0))
    def go(f, s, t, rot, hide):
        s, t = V(s), V(t); m = (s + t) / 2 + V((0, .0, .085)); strut(a, f, s, m, hide); strut(b, f, m, t, hide); key(j, f, m, hide=hide); key(h, f, t, rot, hide=hide)
    return go

def cat_grin(c):
    """The grin the cat hid all night: far too many teeth, glowing. Returns the teeth from the middle outwards: [(distance 0..1, object)]."""
    m = glow('CatTooth', '#fff6d8', 1.5); out = []; n = 14; W_ = .165
    pt = lambda x, z: (x, -.135 * math.sqrt(max(.02, 1 - (x / .195) ** 2)) - .045, z)
    mid = lambda x: .018 + .085 * (abs(x) / W_) ** 2.1; h = lambda x: .040 * math.sqrt(max(.03, 1 - (x / (W_ * 1.02)) ** 2))
    for i in range(n):
        x0 = -W_ + 2 * W_ * i / n + .0014; x1 = -W_ + 2 * W_ * (i + 1) / n - .0014
        for s in (1, -1): out.append((abs(x0 + x1) / 2 / W_, poly(f'CTooth{i}{s}', [pt(x0, mid(x0) + s * .0016), pt(x1, mid(x1) + s * .0016), pt(x1, mid(x1) + s * h(x1)), pt(x0, mid(x0) + s * h(x0))], [(0, 1, 2, 3)], m, c.head)))
    return out

def cord():
    """Light cord with a knob; pivot at the ceiling."""
    e = empty('Cord', (0, 0, 2.7)); cyl('CordS', .009, .009, 3.0, (0, 0, .35), mat('CordM', '#f4e6c8', floor=.15), 6, e); ball('CordK', .042, (0, 0, -1.17), mat('CordKn', '#ff5a3a', floor=.12), e, (1, 1, 1.25), 8, 6); return e

def sad_mouth(g):
    """Clean beaten mouth 'sad' (the kit's 'frown' is filled as a fan and looks like a moustache)."""
    mv = g.mouth_v - 2; ink = mat('Ink', '#2a1210', floor=.05); c = lambda u: mv + 3 - 8 * (u / 19) ** 2
    g.mouths['sad'] = [g._strip(f'mSad{i}', [(a, c(a) + 1.4), (a + 7.7, c(a + 7.7) + 1.4), (a + 7.7, c(a + 7.7) - 1.4), (a, c(a) - 1.4)], ink) for i, a in enumerate((-19, -11.4, -3.8, 3.8, 11.4))]
