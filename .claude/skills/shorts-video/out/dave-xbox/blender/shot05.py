"""SHOT 05 (13.80-15.78 s): "Fine. He waits."  Locked camera, Dave does not move at all; night falls round him, a web grows from his head to the lamp.
usage: /opt/bpy/bin/python shot05.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q2 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
R = room(hide=('tv', 'left'), eyes=('open', 'half', 'shut')); L = lights('evening', tv_e=18)
for o in bpy.data.objects:
    if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True
table_dressing()
for n_ in ('Pizza_lidm', 'Pizza_lidr'): bpy.data.objects[n_].hide_render = True          # the open lid would only block the picture
d = dave(); nk = Neck(d); grin = Grin(d); p = controller(); c = Cat(); T.anim_setup(F)

# ---- Dave: one key, frozen
d.pose(lean=6, side=1); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2); nk.to(1, (.03, .98, 1.27), eul(5, 7, -14), .16, .10)
p.location = (0, .70, .74); p.rotation_euler = (rad(30), 0, 0); d.reach('L', (.11, .77, .70)); d.reach('R', (-.11, .77, .70)); d.expr('line', .42, .6, (-.25, .0), .1); d.key(1)
grin.free(1, (0, .50, .865), (-14, -7, -10))

# ---- sky, moon, stars
L['moon'] = spot('MoonIn', (-4.2, 7.2, 4.6), (0.1, .3, 0.3), 1, (0.42, 0.58, 1.0), 40, 0.1, 0.12)
L['sweep'] = LP.point('Sweep', (-2.2, -1.2, .7), 0, (1, .5, .2), .05)
for l in L.values(): l.visible_camera = False
bg = bpy.context.scene.world.node_tree; cr = next(n for n in bg.nodes if n.type == 'VALTORGB').color_ramp
eve = [LP.lin(x) for x in ('#ff5a2e', '#c02a3c', '#54194a', '#12081e')]; nig = [LP.lin(x) for x in ('#33559a', '#22387c', '#152350', '#070b22')]
amb = next(n for n in bg.nodes if n.type == 'BACKGROUND' and not n.inputs['Color'].is_linked).inputs['Color']
order = sorted(range(len(cr.elements)), key=lambda i: cr.elements[i].position)
mo = bpy.data.objects['Moon']; Rn = random.Random(4); stars = empty('Stars')
for i in range(34): box(f'Star{i}', (.16, .16, .16), (Rn.uniform(-24, 10), 38, Rn.uniform(4, 24)), glow('StarG', '#fff3cf', 3), stars, (0, rad(45), 0))
for ch in stars.children: ch.location.z -= 0

# ---- web: hub between his head and the lamp
web = mat('Web', '#e6efff', floor=.55, rough=.4); hub = V((1.02, 1.02, 1.86))
anc = [V(q) for q in ((.27, .92, 1.58), (.16, .96, 1.86), (.42, 1.5, 2.55), (1.15, 1.6, 2.62), (1.9, 1.5, 2.5), (1.98, 1.42, 1.87), (1.95, 1.4, 1.60), (1.35, 1.1, 1.14), (.62, 1.06, 1.18))]
threads = []
def thread(a, b, f0, f1, r=.0042):
    v = b - a; o = cyl(f'Th{len(threads)}', r, r, 1, a, web, 4, base=True); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); threads.append((o, v.length, f0, f1))
thread(anc[0], anc[6], 5, 9, .006)
for i, q in enumerate(anc): thread(hub, q, 7 + i * .55, 10 + i * .55)
tip = [(12, hub)]
for r_ in range(1, 6):
    k = .16 * r_ + .02
    for i in range(9):
        a, b = hub + (anc[i] - hub) * k * (.92 + .16 * ((i * 7 + r_) % 3) / 2), hub + (anc[(i + 1) % 9] - hub) * k * (.92 + .16 * (((i + 1) % 9 * 7 + r_) % 3) / 2); f0 = 11.0 + ((r_ - 1) * 9 + i) * .19; thread(a, b, f0, f0 + .4, .0034); tip.append((f0, a))
sp = empty('Spider', hub); blk = mat('SpK', '#1b1420', floor=.05, rough=.4, spec=.5); ball('SpB', .062, (0, 0, -.05), blk, sp, (1, .8, 1.25), 9, 7); ball('SpH', .042, (0, -.02, .045), blk, sp, seg=8, ring=6)
for sx in (1, -1): e = eyeball(f'SpE{sx}', .022, sp, (sx * .022, -.05, .06), iris='#120606', white='#d8301f')
legs = []
for sx in (1, -1):
    for j in range(4):
        q = empty(f'SpL{sx}{j}', (sx * .03, 0, .02 - .015 * j), sp); a1 = V((sx * .10, -.05, .07 - .035 * j)); a2 = V((sx * .17, 0, .09 - .085 * j))
        for n_, (u_, v_) in enumerate(((V(), a1), (a1, a2))): o = cyl(f'SpLm{sx}{j}{n_}', .007, .005, (v_ - u_).length, u_, blk, 4, q, base=True); o.rotation_euler = (v_ - u_).to_track_quat('Z', 'Y').to_euler()
        legs.append((q, sx, j))

mix = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
c.place((.70, 1.06, .5), -20); ck = R['clock']; h0, m0 = ck['h'].rotation_euler.y, ck['m'].rotation_euler.y
for f in range(1, F + 3):
    n = ease(f, 3.5, 19); day = 1 - ease(f, 3.5, 11); t = (f - 1) / 12
    for j, i in enumerate(order[:4]): cr.elements[i].color = (*mix(eve[j], nig[j], ease(f, 3, 14)), 1); cr.elements[i].keyframe_insert('color', frame=f)
    mo.location = (-9.2 + 1.6 * n, 30, -5.5 + 11.6 * ease(f, 5, 20)); mo.rotation_euler = (0, rad(-14 + 20 * n), 0); k_(mo, f, 'location', 'rotation_euler')
    st = ease(f, 11, 17); stars.scale = (1, 1, 1); stars.location = (0, 0, -30 * (1 - ease(f, 8, 17))); k_(stars, f, 'location')
    def en(l, e, col=None):
        L[l].data.energy = e; L[l].data.keyframe_insert('energy', frame=f)
        if col: L[l].data.color = col; L[l].data.keyframe_insert('color', frame=f)
    en('sun', 9000 * day); L['sun'].location = (-5.2 + 3.4 * (1 - day), 7.2, 4.6 - 2.6 * (1 - day)); T.aim(L['sun'], V((.4 + 1.0 * (1 - day), -.6, .2 + 1.6 * (1 - day)))); k_(L['sun'], f, 'location', 'rotation_euler')
    en('moon', 6500 * ease(f, 11, 20)); en('lamp', 42 - 38 * n); en('fill', 20 + 34 * n, mix((.45, .9, .75), (.12, .24, 1.0), n)); en('tv', 18 - 3 * n)
    amb.default_value = (*mix((.05, .04, .09), (.02, .04, .16), n), 1); amb.keyframe_insert('default_value', frame=f)
    w_ = ease(f, 4, 17); en('sweep', 130 * math.sin(math.pi * min(1, max(0, (f - 3.5) / 14))), mix((1, .45, .15), (.5, .55, 1), w_)); L['sweep'].location = (lerp(-2.3, 2.3, w_), -.75, .62 + .25 * w_); k_(L['sweep'], f, 'location')
    ck['m'].rotation_euler.y = m0 + rad(360 * 2.33 * ease(f, 3, 20)); ck['h'].rotation_euler.y = h0 + rad(70 * ease(f, 3, 20)); k_(ck['m'], f, 'rotation_euler'); k_(ck['h'], f, 'rotation_euler')
    for o, Ln, f0, f1 in threads: g = max(0, min(1, (f - f0) / (f1 - f0))); o.scale = (1, 1, max(.001, Ln * g)) if g else (.001, .001, .001); k_(o, f, 'scale')
    if f <= 5: q = V((1.02, 1.0, 2.75))
    elif f < 11: q = lerp(V((1.02, 1.0, 2.75)), hub, ease(f, 5, 9))
    elif f < 20: i = max(j for j, x in enumerate(tip) if x[0] <= max(f, 12)); q = tip[i][1]
    else: q = lerp(tip[-1][1], hub, ease(f, 19, 22))
    sp.location = V(q) + V((0, -.05, 0)); sp.rotation_euler = (0, rad(15 * math.sin(f * 1.9)) * (f < 22), 0); k_(sp, f, 'location', 'rotation_euler')
    for q_, sx, j in legs: q_.rotation_euler = (0, rad(14 * math.sin(f * 2.4 + j * 1.7 + sx) * (f < 22)), 0); k_(q_, f, 'rotation_euler')
    tick = 1 if int((f - 1) / 3) % 2 else -1; lid = .5 if f < 12 else .7
    c.pose(lid=lid, turn=6 * tick, tilt=7 * tick, look=(.55 * tick, .1), tail=9 * tick); c.tail[0].rotation_euler = (rad(20), 0, rad(-72 * tick)); c.key(f)
gaze(1, 'open'); gaze(11, 'half'); gaze(18, 'shut')
cam = camera((-.25, -1.36, 1.40), (.24, 1.15, 1.10), 18.6, (0, 1, 1.4), 5.6, 5)
W.run(__file__, F, (1, 11, F))
