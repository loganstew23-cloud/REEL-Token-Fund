"""SHOT 07 (21.12-23.72 s): "Dave gets back. The controller's dead."
usage: /opt/bpy/bin/python shot07.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q3 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)

R = room(hide=('tv',), eyes=('open', 'wide', 'left', 'right', 'down', 'half')); L = dusk(); hide_tv(); table_top()
d = dave(); p = controller(); c = Cat(); turf, tey, worm = turf_hat(d); legs = beetle(p)
key_l = LP.area('Key', (-.9, -1.2, 2.2), (0, .9, 1.2), 26, (1, .62, .42), .7)
home = LP._M[('g', 'PadHome')]; btn = [m for k, m in LP._M.items() if k[0] == 'g' and k[1].startswith('Btn')]
body = [n for m in (mat('PadBlack', ''), mat('PadGrey', '')) for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']; col0 = [tuple(n.inputs['Base Color'].default_value) for n in body]
puffs = [ball(f'Puff{i}', .03, (0, 0, 0), mat('Puff', '#cfd2dc', floor=.25), ico=True) for i in range(6)]

T.anim_setup(F); SIT, DEAD = 12, at(23.14)
W0 = 8                                                   # walk 1..8, jump 8..12, pad flies 12..16, press 17..24, dead 25
def soul(f):
    """turf eye + worm + sod wobble"""
    t = f / 12; land = max(0, 1 - abs(f - SIT - .5) / 3)
    K(turf, f, rot=(4 + 10 * land * math.sin(f * 2), -7 + 5 * math.sin(t * 6), 0)); look = (18, 24) if f < SIT else (26, 0)
    K(tey, f, rot=(look[0] if f < 25 else 42, 0, look[1] if f < SIT else (12 if f < 25 else 0)))
    for i, j in enumerate(worm): K(j, f, rot=(14 * math.sin(t * 7 - i * .8), 10 + 13 * math.cos(t * 5 - i * .7), 0))
def grass(g): g.stretch(.05)

d.expr('teeth', .3, .2, (0, 0), .4)
d.walk(1, W0, (1.30, .60), (.30, .62), 4, swing=34, lean=8, nod=-2, turn=52, tilt=5, hand=grass)
c.place((.74, 1.16, .5), -12)
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 6); j = ease(f, W0, SIT); up = math.sin(math.pi * j); sq = max(0, 1 - abs(f - SIT - .6) / 1.6); got = ease(f, 14, 16); dead = ease(f, DEAD - .4, DEAD + 1.6); press = ease(f, 17, 20) * (1 - dead)
    if f > W0:
        mash = press * (1 if f % 2 else -1)
        d.pose(lean=8 - 16 * j + 10 * got + 4 * dead, nod=-2 - 10 * up + 6 * got + 14 * dead, turn=52 * (1 - j) + 2 * mash, tilt=5 + 3 * wob * (1 - dead) - 6 * dead, arms={'L': (60 * up, 30 + 40 * up, 20), 'R': (60 * up, 30 + 40 * up, 20)})
        d.stretch(.05 * (1 - j) + .16 * got * (1 - dead) + .02 * mash - .03 * dead + .10 * up)
        x, y = lerp((.30, .62), (0, 1.16), j)
        if f < SIT:
            d.place((x, y, .42 * up), -90 + 90 * j); d.hips.location.z = d.hip - .05 - .05 * j
            for sd, sx in (('L', 1), ('R', -1)):
                q = d.root.matrix_world
                bpy.context.view_layer.update(); d.step(sd, d.root.matrix_world @ V((sx * (.11 + .1 * up), -.12 - .36 * up - .28 * j, .12 + .10 * up)))
        else: d.sit((0, 1.16), seat=.5 - .10 * sq, feet=.42, spread=.2)
    soul(f)
    # ---- pad: thrown up by the cushion, lands in his hands
    fly = max(0, min(1, (f - SIT) / 4)); rest = V((-.34, 1.02, .52)); hold = V((0, .66, 1.03 + .008 * wob))
    if f <= SIT: K(p, f, rest, (0, 0, 24), 1); a = 0
    elif f < 16: q = rest.lerp(hold, fly) + V((0, 0, .62 * math.sin(math.pi * fly))); K(p, f, q, (38 * fly, 360 * fly, 24 * (1 - fly)))
    else:
        roll = ease(f, DEAD + 1.3, DEAD + 3.3); hop = math.sin(math.pi * roll); sag = ease(f, DEAD, DEAD + 1); mash = press * (.012 if f % 2 else -.012)
        show = ease(f, DEAD - .5, DEAD + 2); hold = V((0, .66 - .16 * show, 1.03 + mash + .19 * show - .03 * sag * (1 - roll) + .11 * hop + .03 * roll)); K(p, f, hold, (38 - 52 * roll, 360 + 180 * roll, 6 * wob * press + 16 * roll), 1 + .35 * show)
    # ---- hands
    if f >= 13:
        g = ease(f, 13, 16); palm = ease(f, DEAD, DEAD + 2); lift = 1.0 - .10 * palm + (.012 if f % 2 else -.012) * press
        for sd, sx in (('L', 1), ('R', -1)): d.reach(sd, lerp((sx * .34, .62, 1.12), (sx * (.105 - .035 * palm), .70 - .16 * palm, lift - .022 + .235 * palm), g))
    # ---- faces
    if f <= W0: pass
    elif f < SIT: d.expr('teeth', .1, .6, (0, .3), .8); d.key(f)
    elif f < DEAD: d.expr('teeth', 1 if f == SIT else .22 + .1 * press, .3 - .9 * press, (0, -.35 if f > 15 else .5), .5); d.key(f)
    else: d.expr('o' if f < DEAD + 1.5 else 'frown', 0 if f < DEAD + 2 else .30, .2 + .8 * dead, (0, -.62), 1); d.key(f)
    wl = max(0, 1 - abs(f - SIT - 1) / 2)
    c.pose(lid=.55 - .5 * wl + .15 * dead, turn=(22 if f < SIT else -34) + 2 * wob, nod=6 * dead, look=(.6 if f < 9 else -.6, -.2 * dead), tail=26 + 16 * math.sin(t * 5), squash=1 + .16 * wl * math.cos(f * 2) + .012 * wob); K(c.root, f, (.74, 1.16, .5 + .14 * wl)); c.key(f)
    # ---- the pad's life
    on = 1.0 if f < 17 else (1.0 if f < 19 else ([.15, 1.6, .5, .1, 1.2, .25][(f - 19) % 6])); on = 0 if f >= DEAD else on
    strength(home, f, 5 * on)
    for m in btn: strength(m, f, 1.4 * on)
    for n, c0 in zip(body, col0):
        g = lerp(c0[:3], (.24, .25, .29), dead)
        for k_ in ('Base Color', 'Emission Color'): n.inputs[k_].default_value = (*g, 1); n.inputs[k_].keyframe_insert('default_value', frame=f)
    out_ = back((f - DEAD - 2.2) / 2.0) if f > DEAD + 2.2 else .001
    for i, (h, n, sg) in enumerate(legs):
        tw = math.sin(f * 2.3 + i * 1.7) * out_; K(h, f, rot=(0 + 22 * (1 if i > 1 else -1) * out_ + 10 * tw, sg * (-24 - 12 * tw), 0), sc=max(.001, out_)); K(n, f, rot=(0, sg * (62 + 26 * tw), 0))
    for i, b in enumerate(puffs):                        # the sigh
        q = (f - DEAD - .2 * i) / 5; a = i * 1.05
        if 0 < q < 1: K(b, f, hold + V((.05 * math.cos(a) + .10 * q * math.cos(a), -.10 - .05 * q, .05 + .26 * q)), sc=(1.0 * math.sin(math.pi * min(1, q + .12))), hide=False)
        else: K(b, f, (0, .7, .9), sc=.01, hide=True)
gaze(1, 'right'); gaze(7, 'open'); gaze(SIT, 'wide'); gaze(SIT + 3, 'open'); gaze(DEAD, 'down')
for f, k in ((1, 0), (SIT, 0), (SIT + 1, -.05), (SIT + 3, .02), (SIT + 5, 0)): K(R['couch'], f, (0, 1.32, k))
# ---- camera
cam = camera((.4, -1.0, 1.3), (.3, 1.0, 1.2), 20, (0, .8, 1.2), 4.0)
def path(u):
    f = 1 + u * F; a = ease(f, 5, 13); b = ease(f, 18, 26)
    loc = lerp(lerp((.50, -1.02, 1.36), (.10, -.72, 1.22), a), (.12, -.22, 1.56), b); look = lerp(lerp((.86, 1.0, 1.40), (.05, 1.0, 1.18), a), (.02, .86, 1.44), b); return loc, look, 7 - 12 * ease(u)
cam_path(cam, F, path, lambda u: lerp((.3, .8, 1.3), (0, .74, 1.2), ease(u, .3, .7)))
W.run(__file__, F, (3, 18, F - 1))
