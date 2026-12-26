"""SHOT 09 (28.70-33.16 s): "He sits down. His mom calls. 'Are you busy?'"
usage: /opt/bpy/bin/python shot09.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q3 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
SIT, HOPE, RING, CUT = 5, 11, at(30.98), 40              # 29.0 | 29.55 | 28.4 | 31.95
ARE, BUSY = at(32.18), at(32.5)

R = room(clock_on=False, eyes=('open', 'wide', 'left', 'right', 'down', 'half')); L = lights('night', tv_e=13); W.sky('night'); table_top(); clock_scar(); dead_fish(R['fish']); bar, spin = update_screen(R['tv'], '52', .52)
L['lampw'] = LP.point('LampW', (2.2, 1.40, 1.72), 16, (1.0, .5, .18), .14)
d = dave(); p = controller(); cat = Cat(); ph = phone(); call = call_face(ph); m = mom(); holy = LP.point('Holy', (0, .5, 1.3), 0, (1, .85, .4), .06)
key_l = LP.area('Key', (-.9, -1.0, 2.0), (0, 1, 1.3), 13, (1, .66, .45), .7); pglow = LP.point('PhG', (0, 0, .7), 0, (1, .35, .65), .05); mkey = LP.area('MKey', (1.5, 1.3, 2.1), (0, .3, 1.4), 0, (1, .72, .5), .5)
home = LP._M[('g', 'PadHome')]; scr = LP._M[('g', 'PhS#ff9ecb')]
neck = set(tree(m.neck)); body_ = [o for o in tree(m.root) if o not in neck and o.type != 'EMPTY']
for o in body_: o.hide_render = True
mouths = {o for l in m.mouths.values() for o in l}; momv = [o for o in neck if o.type != 'EMPTY' and o not in mouths]; hairs = [o for o in neck if o.name.startswith(('MomCurl', 'MomFringe'))]
glints = [o for o in neck if '_gl' in o.name]
halo = [cyl(f'Halo{i}', .07, .07, .004, (0, 0, 0), glow('HaloM', '#ff4fa0', 2.2), 14) for i in range(3)]
buzz = [box(f'Buzz{i}', (.012, .008, .07), (0, 0, 0), glow('BuzzM', '#ffd21f', 2.0)) for i in range(6)]

T.anim_setup(F)
def E(l, f, e, loc=None): l.data.energy = e; l.data.keyframe_insert('energy', frame=f); (K(l, f, loc) if loc is not None else None)
def corner(f):
    """Phone path in cut 1: lies flat, jolts awake, then walks on its two bottom corners to the middle of the table."""
    u = ease(f, RING + .5, CUT - 1); wk = ease(f, RING - .5, RING + 1.5); hop = abs(math.sin(math.pi * (f - RING) / 2)) * wk; side = 1 if int((f - RING) // 2) % 2 else -1
    return V((.27 - .22 * u + .01 * math.sin(f * 2.7) * wk, .12 + .09 * u, .447 + .165 * wk + .045 * hop)), (-90 + (80 + 4 * math.sin(f * 2)) * wk, side * 24 * hop * wk + 3 * math.sin(f * 3.1) * wk, 14 - 14 * u + side * 10 * wk)
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 6)
    if f < CUT:
        j = ease(f, 0, SIT); sq = max(0, 1 - abs(f - SIT - .6) / 1.8); on = ease(f, HOPE - 1, HOPE + 2); beat = ease(f, RING, RING + 6); jolt = max(0, 1 - abs(f - RING - 1) / 1.6); hope = on * (1 - beat)
        d.pose(lean=10 - 10 * j + 6 * on - 2 * beat, nod=10 * (1 - on) - 12 * hope + 14 * beat, turn=3 * wob * (1 - beat) - 8 * beat, tilt=6 - 12 * hope + 3 * wob * hope + 9 * beat, arms={'L': (30, 20, 40), 'R': (30, 20, 40)})
        d.stretch(.02 + .36 * back((f - HOPE) / 6) * (f > HOPE) * (1 - ease(f, RING + 1, RING + 9)) + .02 * wob * hope + .07 * jolt)
        d.sit((0, 1.16 - .10 * (1 - j)), seat=.5 + .34 * (1 - j) - .10 * sq, feet=.42 - .10 * (1 - j), spread=.2)
        hz = 1.02 + .22 * (1 - j) - .05 * sq + .10 * hope + .008 * wob; pl = V((0, .64 - .08 * (1 - j), hz)); K(p, f, pl, (40 + 14 * hope, 0, 4 * wob))
        d.reach('L', pl + V((.105, .05, -.05))); d.reach('R', pl + V((-.105, .05, -.05)))
        if f < HOPE: d.expr('line', .5 if f != SIT + 1 else 1, .3, (0, -.5), 0)
        elif f < RING + 1: d.expr('teeth', 1 if f in (HOPE + 9,) else .22 - .1 * on, .7, (.15 * wob, .3 if f < HOPE + 5 else 0), .9)
        elif f < RING + 4: d.expr('teeth', .02, .8, (.5 - .1 * (f - RING), -.8), 1)
        else: d.expr('frown' if f > RING + 6 else 'line', 1 if f == RING + 8 else .34 + .16 * beat, .9 * beat, (.35 - .3 * ease(f, RING, CUT), -.75), .4)
        cat.place((.74, 1.16, .5), -12); K(cat.root, f, (.74, 1.16, .5 + .13 * max(0, 1 - abs(f - SIT - 1.2) / 1.6))); look = f > RING
        cat.pose(lid=.5 - .4 * jolt, turn=-14 + 3 * wob if not look else -26, nod=0 if not look else 12, look=(-.5, .2 if not look else -.8), tail=28 + 14 * math.sin(t * 4), squash=1 + .12 * sq + .012 * wob)
        q, r_ = corner(f); K(ph, f, q, r_, 1.55); wk = ease(f, RING - .5, RING + 1.5); fl = .5 + .5 * math.cos(math.pi * (f - RING)); K(call, f, sc=1 + .12 * fl * wk)
        strength(scr, f, .02 + (.55 + .6 * fl) * wk); E(pglow, f, (1.6 + 1.4 * fl) * wk, q + V((0, -.16, .06))); strength(home, f, 5 * on if f % 9 else 3 * on)
        E(holy, f, 5.5 * hope, pl + V((0, -.10, .16))); E(key_l, f, 19); E(mkey, f, 0); K(call, f, hide=False)
        for i, o in enumerate(buzz): a = (i // 2 - 1) * 32; sx = 1 if i % 2 else -1; pu = (.5 + .5 * math.sin(f * 2.2 + i)) * wk; K(o, f, q + V((sx * (.15 + .03 * pu) * math.cos(rad(a)), 0, .12 * math.sin(rad(a)) * 1.6)), (0, 90 - sx * a, 0), max(.001, .4 + .8 * pu) if wk > .5 else .001)
        for i, o in enumerate(halo): K(o, f, (0, 0, -1), sc=.001)
        for o in momv: K(o, f, hide=True)
        m.expr('smile', .2); m.key(f)
        for o in [*mouths, *glints]: K(o, f, hide=True)      # key() shows the glints again
    else:
        g = back((f - CUT + .7) / 4.6, 1.5); sw = ease(f, CUT + 4, F + 1); S = .10 + 1.18 * g + .16 * sw; talk = math.sin(f * 1.9)
        base = V((.02, .17, .52)); K(ph, f, base + V((.004 * math.sin(f * 3), 0, .02)), (-34, 3 * math.sin(f * 2.4), 180), 1.55); strength(scr, f, 2.6); K(call, f, hide=False)
        # the neck leaves the screen: root sits so that the neck pivot is on the glass
        m.pose(lean=0, nod=6 - 5 * g + 4 * talk * .6 + 6 * sw, turn=14 * math.sin(f * .55) * .5 - 4, tilt=12 - 16 * ease(f, ARE, BUSY + 2) + 3 * wob); m.stretch(.02 + .16 * g)
        yaw = 180 - 46; m.place(base + V((-.06 * sw, .03 - .06 * sw, 0)) - V((0, 0, (m.hip + .06 + m.torso * .96) * S)), yaw); K(m.root, f, sc=S)
        i_ = f - ARE
        if i_ < 0: mo = 'smile'
        elif f < BUSY: mo = ['open', 'o', 'open', 'o'][int(i_) % 4]
        elif f < BUSY + 4: mo = ['open', 'smile', 'open', 'teeth'][int(f - BUSY) % 4]
        else: mo = 'teeth'
        m.expr(mo, 1 if f == int(BUSY) + 5 else (.0 if f > BUSY else .10), .35 + .3 * sw, (.35, .05) if f < BUSY + 6 else (.1, .0), .7); m.key(f)
        for o in momv: K(o, f, hide=False)
        for n, o in enumerate(hairs): k_ = 1 + .16 * math.sin(f * 1.6 + n * 1.3) + .25 * max(0, g - 1); K(o, f, sc=k_)
        for i, o in enumerate(halo): u = ((f - CUT) / 6 + i / 3) % 1; K(o, f, base + V((0, .02 + .02 * u, .03 + .04 * u)), (-34, 0, 0), .5 + 1.6 * u)
        for o in buzz: K(o, f, sc=.001)
        hit = back((f - CUT) / 3.5); nerv = .010 * math.sin(f * 2.9)
        d.pose(lean=2 - 7 * hit, nod=-2 - 2 * hit, turn=44 + 3 * wob, tilt=-5 * hit + 2 * math.sin(f * 2.5)); d.stretch(.05 * hit + nerv); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
        pl = V((nerv, .80, .98)); K(p, f, pl, (62, 0, 5 * nerv * 100)); d.reach('L', pl + V((.105, .05, -.04))); d.reach('R', pl + V((-.105, .05, -.04)))
        d.expr('o' if f < CUT + 3 else 'grit', 0, .9, (-.9 + .1 * math.sin(f), .1), 1); cat.place((-.78, 1.12, .5), 14); cat.pose(lid=0 if f < CUT + 5 else .3, turn=8, look=(.4, .6), nod=-14, tail=26 + 14 * math.sin(t * 5))
        E(pglow, f, 5 + 1.5 * talk, base + V((.18, .26, .10))); E(holy, f, 0); E(key_l, f, 0); E(mkey, f, 18); strength(home, f, 5)
    d.key(f); cat.key(f); K(spin, f, rot=(0, -40 * f, 0))
gaze(1, 'open'); gaze(HOPE + 1, 'wide'); gaze(HOPE + 4, 'open'); gaze(round(RING), 'down'); gaze(CUT, 'right')
for f, k in ((1, 0), (SIT, 0), (SIT + 1, -.05), (SIT + 3, .02), (SIT + 5, 0)): K(R['couch'], f, (0, 1.32, k))
# ---- cameras
A = camera((.1, -.7, 1.3), (0, 1, 1.3), 20, (0, .8, 1.3), 4.0); B = camera((1.25, 1.45, 1.62), (-.2, .35, 1.4), 18.5, (0, .4, 1.4), 4.0)
def pa(u):
    f = 1 + u * F; a = ease(f, 3, HOPE + 8); b = ease(f, RING - 3, RING + 3); c = ease(f, RING + 3, CUT)
    loc = lerp(lerp((-.18, -.72, 1.26), (-.06, -.42, 1.34), a), (.10 - .04 * c, -.74 + .06 * c, 1.02), b); look = lerp(lerp((.04, 1.0, 1.18), (0, 1.0, 1.44), a), (.05, .8, .98), b); return loc, look, 6 - 11 * ease(f, 1, CUT)
cam_path(A, F, pa, lambda u: lerp((0, .85, 1.4), (.1, .45, .9), ease(1 + u * F, RING - 2, RING + 3)))
w = lambda u: ease(max(0, min(1, (1 + u * F - CUT) / (F - CUT))))
cam_path(B, F, lambda u: (lerp((1.50, 1.38, 1.56), (1.42, 1.32, 1.50), w(u)), lerp((-.12, .60, 1.16), (-.12, .575, 1.22), w(u)), 5 + 4 * w(u)))
cuts((1, A), (CUT, B))
W.run(__file__, F, (HOPE + 6, CUT - 4, F - 3))
