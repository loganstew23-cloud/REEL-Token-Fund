"""SHOT 14 (47.52-51.36 s): "Four seconds later, a 12-year-old blows his shit clean off the map."
a) hero Dave, the rabbit knight comes up behind him  b) the tiny god presses one button  c) boom: splat on our glass, past the moon, a twinkle.
usage: /opt/bpy/bin/python shot14.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q6 as Q
from kit_q6 import key, track
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
CB, CC = 16, 24; HIT, MAP = 25, round(at(50.86)); PRESS = 21          # cut frames, "blows", "map"

# ---- set
G = Q.game(); I = G['isle']; d = dave(); Q.gear(d); lid = Q.lid_shield(); sp = Q.spoon(); bun = Q.rabbit(); ham = Q.hammer(); K = Q.kid_room(); kd = K['kid']
for o in (bun.root, ham): o.parent = I
burst = Q.star4('Burst', glow('BurstY', '#fff3a0', 4), inner=.45, n=9); burst2 = Q.star4('Burst2', glow('BurstO', '#ff5a1e', 2.2), inner=.5, n=9)
tw = Q.star4('Twink', glow('TwinkW', '#ffffff', 6), inner=.17); tw2 = Q.star4('Twink2', glow('TwinkP', '#c02a78', 1.0), inner=.34)
puffs = [ball(f'Puff{i}', 1, (0, 0, 0), mat('PuffM', '#fff2e4', floor=.55), ico=True) for i in range(13)]
R = random.Random(5); clods = [(ball(f'Clod{i}', R.uniform(.05, .12), (0, 0, 0), mat(('IsGrass', 'IsDirt')[i % 2], '#fff'), ico=True), V((R.uniform(-1, 5), R.uniform(-3.5, 1), R.uniform(3, 7.5)))) for i in range(16)]

# ---- cameras
LA, LB, LC = 21, 24, 21
def camA(f):
    u = ease((f - 1) / (CB - 1)); return (lerp((.75, -3.15, .75), (.45, -2.75, .95), u), lerp((-.22, 0, 1.60), (-.04, 0, 1.95), u), 7 - 11 * u)
def camB(f):
    u = (f - CB) / (CC - CB); hit = max(0, 1 - abs(f - PRESS) / 1.5); return (Q.KID + V(lerp((.42, -1.95, 1.30), (.22, -1.62, 1.42), u)) + V((0, 0, -.03 * hit)), Q.KID + V((0, 0, 1.62 - .02 * hit)), -7 + 3 * u)
def camC(f):
    u = ease(f, 30, 38); q = max(0, f - HIT); sh = math.exp(-q * .55) * (f >= HIT); return (V((.30, -7.0, 1.75)) + V((.25 * math.sin(q * 5.1), 0, .28 * math.cos(q * 6.3))) * sh, V((.30, 0, 2.7 + 2.1 * u)) + V((.12 * math.sin(q * 4), 0, 0)) * sh, -6 + 9 * ease(f, HIT, F) + 3 * sh * math.sin(q * 4))

R2 = [random.Random(i + 9).random() for i in range(13)]; mouth_parts = {o for l in d.mouths.values() for o in l}
def hide_dave(h, f):
    for o in d.root.children_recursive:
        if o.type != 'EMPTY' and (h or o not in mouth_parts): o.hide_render = h or o.name.startswith(('Spoon', 'DaveTuft')); o.keyframe_insert('hide_render', frame=f)      # his fixed spoon and tufts stay hidden

# ---- acting
T.anim_setup(F); C0 = V((0, 0, 1.15)); dave_at = V((-.42, -.55, 0)); foe_at = V((-1.25, .75, 0)); stand = V((1.0, -.15, 0))
flight = {26: (.70, .56, 5.6), 27: (.60, .50, 3.0), 28: (.50, .43, 1.20), 29: (.50, .43, 1.15), 30: (.50, .43, 1.5), 31: (.62, .43, 3.0), 32: (.69, .37, 4.4), 33: (.74, .28, 6.2), 35: (.62, .175, 11), 37: (.42, .135, 21), 39: (.29, .13, 44), 41: (.235, .135, 90), 48: (.235, .135, 90)}; TW = (.235, .135)
MOON = {'a': (V((-9, 60, 37)), 1.0), 'c': (V((-3.5, 60, 28.5)), 1.13)}
for f in range(1, F + 3):
    t = (f - 1) / 12; A, B, C = f < CB, CB <= f < CC, f >= CC; wob = math.sin(t * 6)
    # --- Dave
    d.head.scale = (.90, .92, 1.34)
    if not C:
        pf = ease(f, 1, 6); scared = ease(f, 13, 15)
        d.pose(lean=-9 - 2 * wob, nod=-8 + 4 * wob, turn=-14 + 16 * pf, tilt=7 - 5 * pf); d.stretch(.10 + .16 * pf + .015 * wob); d.place(dave_at, 8)
        d.step('L', dave_at + V((.24, -.10, .07))); d.step('R', dave_at + V((-.25, .02, .07)))
        up = track({1: .0, 4: -.12, 7: 1.0, 9: .92, 16: .96}, f); d.reach('R', dave_at + V((-.42, -.16, 1.35 + .62 * up)), (-1, .2, -.3)); d.reach('L', dave_at + V((.34, -.40, 1.02 + .02 * wob)), (1, .2, -.6))
        d.expr('teeth', .22 - .22 * scared, .6 - 1.1 * pf, (.9 * scared, .45 * scared), .5 + .5 * pf); d.key(f); d.head.keyframe_insert('scale', frame=f)
        key(sp, f, Q.palm(d, 'R'), (10, -26 + 20 * up + 4 * wob, 0), 1.15); key(lid, f, Q.palm(d, 'L') + V((0, -.07, 0)), (-4, 6 * wob, 6), 1.1)
    else:
        cs = camC(f); M = Q.cam_matrix(*cs)
        if f <= HIT:
            h = f == HIT; d.pose(lean=-6 if not h else 6, side=0 if not h else -34, nod=0, turn=10, tilt=0 if not h else 26, arms={'L': (30, 40, 30), 'R': (60, 30, 40)} if not h else {'L': (30, 95, 20), 'R': (20, 80, 20)}, legs={} if not h else {'L': (10, -20, 20), 'R': (0, 34, 30)})
            d.stretch(.2 if not h else .55); d.place(stand + V((.28 * h, 0, .22 * h)), 4)
            if not h: d.step('L', stand + V((.24, -.10, .07))); d.step('R', stand + V((-.25, .02, .07)))
            d.expr('teeth' if not h else 'yell', .2 * (not h), -.4, (0, 0), 1); d.root.rotation_euler = (0, rad(14 * h), rad(4))
        else:
            x, y, dist = track(flight, f); p = Q.on_screen(cs, LC, x, y, dist); splat = 28 <= f <= 29; out = f >= 30
            wv = math.sin(f * 2.1); peel = f == 30
            if splat:       # glued to our glass: face, hands, socks
                d.pose(lean=0, nod=-4, tilt=-7 + 5 * (f - 28), arms={'L': (20, 120, 20), 'R': (20, 120, 20)}, legs={'L': (25, 38, 70), 'R': (25, 38, 70)}); d.stretch(.0); d.head.scale = (1.28, .55, 1.22)
                Rm = M @ Matrix.Rotation(rad(-90), 3, 'X'); d.expr('teeth', 0, 1, (.9, -.7) if f == 28 else (-.8, .7), 1); off = V((0, 0, 1.62))
            else:
                d.pose(lean=-14 * wv * (not peel), side=12 * wv * (not peel), nod=-12 * (not peel), tilt=14 * wv * (not peel), turn=0, arms={'L': (20 + 50 * wv, 110, 24), 'R': (20 - 50 * wv, 110, 24)}, legs={'L': (30 * wv, 34, 40), 'R': (-30 * wv, 34, 40)}); d.stretch(.36 if peel else .30 if out else .5)
                spin = -40 * (f - 30) if out else 0; Rm = M @ Matrix.Rotation(rad(-90), 3, 'X') @ Matrix.Rotation(rad(spin if out else -60 * (28 - f)), 3, 'Y') @ Matrix.Rotation(rad(-24 * (f - 30) if out else 0), 3, 'X'); d.expr('yell', 0, .9, (.4 * wv, .4), 1); off = V((0, 0, 1.25 if not peel else 1.98))
            d.root.rotation_euler = Rm.to_euler('XYZ', d.root.rotation_euler); d.root.location = p - Rm @ off
            if splat:
                for sd, hx, hy in (('L', .84, .40), ('R', .15, .37)): d.reach(sd, Q.on_screen(cs, LC, hx, hy + .02 * (f - 28), .98))
        d.key(f); d.head.keyframe_insert('scale', frame=f); hide_dave(f > MAP, f)
        # his gear leaves him: the lid rattles down on the grass, the spoon sticks in it
        q = max(0, f - HIT); land = 12; u = min(1, q / land)
        if q == 0: key(lid, f, Q.palm(d, 'L') + V((0, -.07, 0)), (-4, 0, 6), 1.1); key(sp, f, Q.palm(d, 'R'), (10, 20, 0), 1.15)
        else:
            rock = max(0, 1 - (q - land) / 9) if q >= land else 0
            key(lid, f, (1.3 + .5 * u, -1.0 - .2 * u, 1.2 + 9 * u * (1 - u) - 1.1 * u + .02), (-90 * u + 720 * (1 - u) + 16 * rock * math.sin(q * 2.6), 14 * rock * math.cos(q * 2.6), 0), 1.1)
            v = min(1, q / 10); key(sp, f, (.7 + .45 * v, -.6 - 1.0 * v, 1.4 + 11 * v * (1 - v) - .95 * v), (170 + 1080 * (1 - v), 12 * math.sin(q * 2.2) * math.exp(-.3 * max(0, q - 10)) + 10, 0), 1.15)
    # --- island recoils under the blow
    q = max(0, f - HIT); rk = math.exp(-q * .28) * math.sin(q * 1.15) * (f >= HIT); I.location = (0, 0, .05 * wob - .30 * rk); I.rotation_euler = (rad(1.5 * rk), rad(7 * rk), 0); I.keyframe_insert('location', frame=f); I.keyframe_insert('rotation_euler', frame=f); bpy.context.view_layer.update(); IM = I.matrix_world
    # --- rabbit
    if not C:       # comes up behind the island like a pink sunrise, hammer over the shoulder
        rs = track({1: 0, 5: .0, 9: .45, 12: .95, 13: 1.03, 16: 1.0}, f); bun.pose(lean=10, nod=6, turn=-4, tilt=-8 + 10 * rs); bun.place((.72, 2.5, -4.9 + 4.4 * rs), -10); tilt = track({1: 12, 11: 12, 15: -6}, f)
        base = V((1.42, 1.85, 2.45 - 4.9 + 4.4 * rs)); key(ham, f, base, (0, tilt, -14)); bpy.context.view_layer.update(); hm = ham.matrix_world
        bun.reach('L', hm @ V((0, 0, .1))); bun.reach('R', hm @ V((0, 0, -.22)), (-1, -.3, -.6)); bun.expr('teeth', .45, -.8, (-.35, -.5), 0)
    else:
        th = track({24: -128, 25: -224, 26: -292, 27: -328, 28: -338, 31: -326, 34: -185, 35: -172, 36: -181, 37: -178, 47: -178}, f); gp = track({24: (-.85, -.05, 1.75), 25: (-.45, -.15, 1.88), 26: (-.20, -.15, 2.05), 28: (-.35, -.10, 2.2), 31: (-.30, -.10, 2.25), 34: (-.12, -.15, 1.94), 47: (-.12, -.15, 1.93)}, f)
        w = ease(f, 32, 36); tw_ = track({24: -34, 25: 6, 26: 34, 28: 42, 31: 38, 36: 0}, f); wav = math.sin((f - 35) * 1.5) if f > 34 else 0
        bun.pose(lean=track({24: 16, 25: 12, 27: -4, 36: 0}, f), twist=tw_, nod=track({24: 12, 27: -6, 31: -18, 40: -20, 47: -14}, f), turn=8 - tw_ * .6 + 14 * w, tilt=-5 + 6 * wav * .5); bun.place(foe_at, 34); bun.hips.location.z = 1.10 - .16 * (1 - ease(f, 25, 28)) + .02 * wob
        for sd, x, y in (('L', .42, -.18), ('R', -.42, .12)): bun.step(sd, IM @ (foe_at + Matrix.Rotation(rad(34), 3, 'Z') @ V((x, y, .07))))
        key(ham, f, gp, (0, th, track({24: 0, 31: 0, 36: 4}, f))); bpy.context.view_layer.update(); hm = ham.matrix_world
        bun.reach('R', hm @ V((0, 0, -.12))); g2 = hm @ V((0, 0, .42)); wv = IM @ V((-.12 + .22 * wav, -.12, 3.25)); bun.reach('L', g2.lerp(wv, w), (1, -.2, -.6))
        bun.expr('teeth', .3 - .3 * math.exp(-q * .3) * (f >= HIT), -.9 + 1.4 * w, (.25 * w, .7 * w), .6 * w)
    bun.key(f); Q.bun_ears(bun, f, 30 * rk + 6 * wob, 26 * rk if C else -10 * (1 - ease(f, 10, 15)))
    # --- moon, tower eye
    ml, ms = MOON['c' if C else 'a']; key(G['moon'], f, ml, (0, 0, 0), ms)
    if not C: Q.game_look(G['eyes'], f, .7 * ease(f, 8, 11), -.7, 1 + .9 * ease(f, 10, 13))
    else:
        x, y = track(flight, max(26, f))[:2]; m2 = (.42, .30); us = ease(f, 43.5, 44.5); Q.game_look(G['eyes'], f, (x - m2[0]) * 5 * (1 - us), -(y - m2[1]) * 6 * (1 - us), track({24: 1.2, 25: 2.6, 30: 2.4, 40: 2.1, 43: 1.8, 44: 1.2, 47: 1.2}, f))
    mo = bpy.data.objects['GMoMo']; key(mo, f, scale=(track({1: 1, 23: 1, 24: .9, 26: .5, 40: .5, 44: 1.1, 47: 1.2}, f) if C else 1, 1, track({1: 1, 24: 1, 26: 3.4, 40: 3.0, 44: .8, 47: .8}, f) if C else 1))
    G['tow_eye'].location = (.012 * wob, -.112, .22); G['tow_eye'].keyframe_insert('location', frame=f)
    # --- FX of the blow
    p0 = stand + V((-.05, -.55, 1.0)); a = f - HIT
    for o, k, sz in ((burst, {24: .01, 25: 1.7, 26: 1.35, 27: .5, 28: .01}, 1), (burst2, {24: .01, 25: 2.1, 26: 2.3, 27: 1.2, 28: .01}, 1)): key(o, f, p0 + V((0, .0 if o is burst else .05, 0)), (0, 25 * a, 0), track(k, f), hide=not (0 <= a <= 2))
    for i, (o, v) in enumerate(clods):
        tt = max(0, a) / 12; key(o, f, stand + V((-.2, -.2, .05)) + v * tt + V((0, 0, -9 * tt * tt)), (300 * tt * (i % 3), 200 * tt, 0), hide=not (0 <= a <= 14))
    for i, o in enumerate(puffs):       # smoke spiral behind him
        f0 = 30.6 + i * .64; age = f - f0
        x, y, ds = track(flight, f0); key(o, f, Q.on_screen(camC(max(f, 30)), LC, x, y, ds), (40 * i, 60 * i, 0), max(.001, .034 * (.8 + .5 * R2[i]) * ds ** .92 * (min(1, (age + .5) / 1.2) * max(0, 1 - age / 11))), hide=not (0 <= age <= 10.5))
    ts = track({MAP - 1: .001, MAP: 6.0, MAP + 1: 14, MAP + 2: 7.5, MAP + 3: 10, MAP + 5: 7.5, MAP + 7: 9.5}, f)
    if C:
        for o, m, dz in ((tw, 1, 94.0), (tw2, 1.35, 94.8)): key(o, f, Q.on_screen(camC(f), LC, *TW, dz), (0, 12 + 10 * (f - MAP), 0), ts * m, hide=f < MAP)
    else:
        for o in (tw, tw2): key(o, f, (0, 0, -50), hide=True)
    # --- the tiny god
    b = f - CB; k0 = Q.KID; pz = track({16: 0, 20: 0, 21: -.035, 22: .01, 24: 0}, f)
    kd.pose(lean=6, nod=6 + 2 * pz * 20, turn=0, tilt=-5 + .6 * b); kd.sit((0, .02), seat=.98, feet=.30, spread=.13); kd.root.location.z = 0
    for sd, x in (('L', .16), ('R', -.16)): kd.step(sd, k0 + V((x, -.36, .74)))
    pp = V((0, -.58, 1.27 + pz)); key(K['pad'], f, pp, (42, 0, 0)); fz = track({16: .30, 19: .40, 20: .30, 21: 0, 22: .02, 24: .05}, f)
    Pm = (Matrix.Translation(pp) @ Euler((rad(42), 0, 0)).to_matrix().to_4x4()); tip = Pm @ V((-.055 * 1.55 * -1, -.015 * 1.55, .05)); fn = (Pm.to_3x3() @ V((-.55, .35, 1))).normalized(); fp = tip + fn * fz
    K['finger'].location = fp; K['finger'].rotation_euler = fn.to_track_quat('Z', 'Y').to_euler('XYZ', K['finger'].rotation_euler); K['finger'].keyframe_insert('location', frame=f); K['finger'].keyframe_insert('rotation_euler', frame=f)
    kd.reach('L', k0 + pp + V((.15, .02, -.05))); kd.reach('R', k0 + fp + fn * .235, (-1, .1, -.5)); kd.expr('line', .52 if f != PRESS + 2 else .9, -.3, (.15, -.75), 0); kd.key(f)
    bb = track({16: .3, 20: .72, 21: .82, 22: .01}, f); key(K['bubble'], f, (0, -.40 - .10 * bb, 1.60), scale=max(.01, bb), hide=f >= PRESS + 1)
    key(K['ring'], f, rot=(8, 6 * wob, 30 * t * 6)); K['flash'].data.energy = track({19: 0, 20: 0, 21: 13, 22: 7, 24: 1}, f); K['flash'].data.keyframe_insert('energy', frame=f)

# ---- cameras
ca = camera(*camA(1)[:2], LA, (-.4, -.6, 1.7), 5.6); Q.cam_keys(ca, range(1, CB + 1), camA, lambda f: (-.2, -.5, 1.8))
cb = camera(*camB(CB)[:2], LB, Q.KID + V((0, -.4, 1.6)), 5.6); Q.cam_keys(cb, range(CB - 1, CC + 1), camB, lambda f: Q.KID + V((0, -.45, 1.5)))
cc = camera(*camC(CC)[:2], LC); cc.data.clip_start = .02; Q.cam_keys(cc, range(CC - 1, F + 3), camC)
cuts((1, ca), (CB, cb), (CC, cc))
W.run(__file__, F, (13, 28, 43))
