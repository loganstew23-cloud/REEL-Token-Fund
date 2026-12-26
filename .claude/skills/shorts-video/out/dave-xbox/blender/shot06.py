"""SHOT 06 (15.78-21.12 s): "Then the doorbell rings. It's his neighbor, Gary, who wants to talk about his fucking lawn."
Cut A: the living bell swallows a lump and screams. Cut B (17.40): the door opens, Gary's neck comes in under the frame. Cut C (20.02): turf in Dave's face on "lawn".
usage: /opt/bpy/bin/python shot06.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
from kit_q2 import *
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
R0, R1, CB, CC, LAWN = 9, 18, 20, 51, 57            # ring 16.42-17.14, cut B, cut C, "lawn"

R = room(hide=('left', 'tv'), eyes=('left', 'half', 'right', 'wide', 'up', 'open')); L = lights('evening', tv_e=0)
for o in bpy.data.objects:
    if o.name.startswith(('TV', 'Stand', 'Con', 'Router')): o.hide_render = True
L['sun'].data.energy = 3600; L['lamp'].data.energy = 30; L['fill'].data.energy = 30
box('Lawn', (30, 40, .1), (17.8, 0, -.12), mat('LawnG', '#6fae35', LP.pix_noise('og', 16, .75, 1), 1.5)); box('Step', (1.2, 1.6, .1), (3.35, -.95, -.05), mat('Conc', '#cfc3ac'))
for i, y in enumerate((-9, -2, 5)): box(f'H{i}', (4, 5, 3), (17, y, 1.5), mat(f'HH{i}', ['#e8c890', '#d98a6a', '#9ab8c0'][i])); LP.prism(f'HR{i}', 4, 5, 1.6, (17, y, 3), mat('OutRoof', '#7a3a34'), ridge='y', over=.3)
L['ds'] = LP.area('DoorSun', (2.4, -3.2, 2.6), (3.2, -.9, 1.1), 95, (1.0, .60, .30), 1.2); L['gf'] = LP.area('GF', (1.0, 1.0, 1.9), (3.1, -.95, 1.2), 50, (.50, .60, 1.0), 1.0)
for l in L.values(): l.visible_camera = False
g = gary(); d = dave(); gn = Neck(g, 14, .092, .078); dn = Neck(d); T.anim_setup(F)

# ---- the bell: a brass mouth above the door
bl = bell(); bl['root'].location = (2.655, -.95, 2.44); bl['root'].rotation_euler = (0, 0, rad(-90))
wire = [box(f'Wire{i}', (.03, .03, .125), (2.638, -.36 + .012 * math.sin(i * 1.3), .06 + i * .12), mat('Wire', '#e2c08a'), None) for i in range(20)]
for i, y in enumerate((-.40, -.50, -.60)): box(f'WireT{i}', (.03, .11, .03), (2.638, y, 2.44), mat('Wire', '#e2c08a'))
lump = ball('Lump', .075, (0, 0, 0), mat('Wire', '#e2c08a'), None, (.8, 1, 1.2), 8, 6)
waves = [arc_ring(f'Wv{i}', glow('WaveG', '#ffd21f', 2.2)) for i in range(8)]
tf = turf(); ga = Hose('GArm', g.m['fore'], 12, .062, .052); hand = ball('GPalm', .10, (0, 0, 0), g.m['skin'], None, (.75, 1, 1), 7, 5)
cr = [ball(f'Crumb{i}', .016 + .008 * (i % 3), (0, 0, 0), mat('Dirt', '#6a4028') if i % 3 else mat('Blade', '#8fd044', floor=.12), ico=True) for i in range(16)]
gmesh = [o for o in g.root.children_recursive + gn.seg if o.type == 'MESH' and o.name != 'Gary_neckm' and not any(o in l for l in g.mouths.values())]; armR = [bpy.data.objects[n] for n in ('Gary_uaR', 'Gary_faR', 'Gary_mitR', 'Gary_elbR')]

G0 = (3.42, -.95, 0); FLAT = -.95
def gary_body(f, lean, side=0, twist=0, hz=1.02):
    g.pose(lean=lean, side=side, twist=twist); g.place(G0, -90); g.hips.location.z = hz
    for sd, y in (('L', -1.14), ('R', -.76)): g.step(sd, (3.5, y, .07))
def face_to(a, b, roll=0, nod=0):
    """head rotation (3x3) at point a looking at point b."""
    v = V(b) - V(a); yaw = math.degrees(math.atan2(v.x, -v.y)); pit = math.degrees(math.atan2(-v.z, math.hypot(v.x, v.y))); return eul(0, 0, yaw) @ eul(pit + nod, 0, 0) @ eul(0, roll, 0)
talk = ['teeth', 'open', 'teeth', 'yell', 'smile', 'open', 'teeth', 'o']
P1 = V((1.62, -.38, 0)); camP = V((.35, -1.05, 1.45))
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 5.2)
    # ---- A: bell
    ring_ = ease(f, R0 - .6, R0 + .6) * (1 - ease(f, R1 - 1, R1 + 1)); shk = ring_ * (1 if f % 2 else -1)
    lu = (f - 1) / 7; zl = .1 + 2.34 * min(1, lu / .8); yl = -.36 if lu < .8 else lerp(-.36, -.66, min(1, (lu - .8) / .2)); lump.location = (2.625, yl, zl); lump.hide_render = f > 8 or f < 1; k_(lump, f, 'location', 'hide_render')
    gulp = math.sin(math.pi * max(0, min(1, (f - 6) / 3))); mo = .10 + .10 * math.sin(t * 6) * (f < 6) + .25 * gulp + 1.05 * ring_
    bl['set'](f, mo, 1 + .22 * gulp + .10 * shk, 10 * shk, 46 * shk, -60 + 85 * (1 - ease(f, 5, R0)) * (f < R0) + 45 * ease(f, R1, R1 + 1))
    for i, w in enumerate(waves):
        f0 = R0 + (i // 2) * 2.4; u = (f - f0) / 4; sd = 1 if i % 2 else -1; on = 0 <= u < 1; w.hide_render = not on or f >= CB; k = .22 + .38 * max(0, u); w.location = (2.50, -.95 + sd * (.34 + .16 * max(0, u)), 2.42); w.rotation_euler = (rad(90 if sd > 0 else -90), 0, rad(90)); w.rotation_euler = (0, 0, 0)
        w.scale = (1, sd * k * 1.5, k * 1.5); k_(w, f, 'hide_render', 'location', 'scale')
    # ---- door
    if f < CB: dr = 1.2 * shk * .5
    else: dr = 86 * ease(f, 21.5, 26) + 9 * math.exp(-max(0, f - 26) * .5) * math.sin(max(0, f - 26) * 1.6) - 3 * ease(f, 30, 40)
    R['door'].rotation_euler = (0, 0, rad(max(0, dr))); k_(R['door'], f, 'rotation_euler')
    for ch in R['door'].children:
        ch.hide_render = f >= CC; k_(ch, f, 'hide_render')          # the open leaf would stand between camera C and Gary
    # ---- Gary: stands too tall, only a neckless body in the door; the neck dips under the frame, the head rises inside on "Gary"
    inn = ease(f, 26, 31.5); rise = ease(f, 31, 34.6); over = math.exp(-abs(f - 35.2) * .7); lean = 30 + 26 * inn
    gary_body(f, lean + 2 * wob, side=2 * wob, hz=1.12 - .10 * inn)
    A0, AM, A1, A2 = V((3.34, -.95, 2.26)), V((3.12, -.95, 1.40)), V((2.56, -.95, 1.42)), V((2.02, -.86, 1.62)); tk = ease(f, 38, 41)
    gp = V(lerp(lerp(lerp(A0, AM, ease(f, 25.5, 28.5)), A1, ease(f, 28, 31.5)), A2 + V((0, .04 * wob, .05 * over + .02 * math.sin(f * 1.3) * tk)), rise))
    fr = face_to(gp, lerp(V((1.4, -.9, .2)), lerp(camP + V((0, 0, .15)), P1 + V((0, 0, 1.6)), .55 * tk), rise), 22 * (1 - rise) + 13 * wob * tk - 8 * over, 20 * (1 - rise) * inn)
    lift = ease(f, 49, 55); hit = ease(f, LAWN - 2.2, LAWN); C = f >= CC
    if C:                                             # side view: he leans right in, then rams the turf forward
        gary_body(f, 62 + 3 * hit, hz=1.0); gp = V((2.04 - .06 * hit, -.80, 1.60 + .03 * wob)); fr = face_to(gp, (1.2, -1.02 - .75 * hit, 1.60), -10 + 18 * hit, 0)
    gn.to(f, gp, fr, .20 + .35 * inn, .22 + .20 * rise)
    bk0 = ease(f, LAWN, LAWN + 2); TP = V((2.36, -.60, 1.10)) if not C else V(lerp((2.02, -.52, 1.16 - .06 * math.sin(math.pi * min(1, (f - CC) / 4))), (1.345 - .09 * ease(f, LAWN, LAWN + 2), -.52, 1.60 + .02 * bk0), hit)) + V((-.05 * math.exp(-max(0, f - LAWN) * .6) * (hit >= 1), 0, .012 * math.sin(f * 1.9)))
    if not C: TP = V((2.98 - .68 * ease(f, 26, 30.5), -.72, .95 + .15 * rise + .02 * wob)); 
    g.reach('L', (2.62, -1.40, 1.30) if f > 26 or f < CB else (2.95, -1.2, 1.2)); g.reach('R', TP + V((.06, 0, -.10)), None if not C else (0, -.2, -1))
    m = 'teeth' if f < 38 else talk[int((f - 38) / 2) % 8] if f < 49 else 'yell' if C and f < CC + 4 else 'teeth'
    if C: bpy.context.view_layer.update(); S0 = g.arm['R'][0].matrix_world.translation.copy(); ga.to(f, S0, V((-.6, .25, -.8)), TP + V((.13, .02, -.07)), V((-1, 0, .35)), .35, .30)
    ga.hide(f, not C); hand.hide_render = not C; hand.location = TP + V((.13, .0, -.05)); k_(hand, f, 'location', 'hide_render')
    for o in gmesh: o.hide_render = f < CB or (C and o in armR); k_(o, f, 'hide_render') if f in (1, CB - 1, CB, CC - 1, CC) else None
    for i, o in enumerate(cr):
        u = f - LAWN + .4; a = i * 2.4; o.hide_render = not 0 <= u < 9; vx, vz = .028 * math.cos(a), .035 + .045 * abs(math.sin(a * 1.3)); u = max(0, u); o.location = (1.17 + vx * u * 1.4, -.50 - .03 * u * (i % 3), 1.62 + vz * u - .0125 * u * u); o.rotation_euler = (a + u, u * .7, 0); k_(o, f, 'location', 'rotation_euler', 'hide_render')
    g.expr(m, 1 if f in (37, 46) else 0, .6 - 1.2 * (C and f < LAWN), (0, 0) if not C else (0, -.1), .9 if f < 38 else .5 + .4 * wob); g.key(f)
    tf['set'](f, TP, (0, 0, 8 * wob) if not C else (0, -72 * hit, 0), look=(0, .1) if not C else (-.5, .5) if f < LAWN - 1 else (.0, .0), lid=1 if f == 43 else 0 if f >= LAWN - 1 else .35, hide=f < CB, side=C)
    # ---- Dave
    A = f < CB; j = math.exp(-max(0, f - 34) * .5) * (f >= 34); bk = ease(f, LAWN - .6, LAWN + .8); sp_ = math.exp(-max(0, f - LAWN) * .45) * math.cos((f - LAWN) * 1.7) * (f >= LAWN)
    if not C:
        d.pose(lean=-3 * j, arms={'L': (0, 6 + 10 * j, 8), 'R': (0, 6 + 10 * j, 8)}); d.place(P1, 118); hp = P1 + V((.05 + -.03 * j, -.03, 1.52 + .02 * wob + .06 * j)); dn.to(f, hp, face_to(hp, gp + V((0, 0, .2)), -8 + 4 * wob, 4)); d.expr('line', .55 * (1 - j), -.4, (.1, 0), j)
    else:
        q = (LAWN - f) / 12; fl = bk * (1 + .2 * sp_); d.pose(lean=2 - 12 * fl, arms={'L': (10 + 60 * fl, 10 + 40 * fl, 20 + 20 * fl), 'R': (10 + 70 * fl, 10 + 46 * fl, 20 + 20 * fl)}); d.place((.98, -.52, 0), 90)
        hp = V((1.02 - .20 * fl, -.52, 1.44 + .05 * fl)); dn.to(f, hp, eul(0, 0, 90 - 24) @ eul(4 - 24 * fl, 6 * fl, 0), .12, .12); d.expr('line' if f < LAWN - 2 else 'o' if f < LAWN else 'grit', .5 if f < LAWN - 3 else 0 if f < LAWN else 1 if f < LAWN + 3 else .15, -.3 if f < LAWN - 3 else 1, (.5, -.1) if f < LAWN + 4 else (-.4, 0), bk)
    d.key(f)
    for ch in d.root.children_recursive + dn.seg:
        if ch.type == 'MESH' and ch.name != 'Dave_neckm' and not any(ch in l for l in d.mouths.values()): ch.hide_render = A; k_(ch, f, 'hide_render') if f in (1, CB - 1, CB) else None
    if A:                                             # key() shows the glints again: hide them with their owners
        for n in ('Dave_glL', 'Dave_glR', g.name + '_glL', g.name + '_glR'): gl = bpy.data.objects[n]; gl.hide_render = True; k_(gl, f, 'hide_render')
gaze(1, 'half'); gaze(R0, 'right'); gaze(R0 + 1, 'wide'); gaze(R0 + 3, 'left'); gaze(CB, 'left'); gaze(34, 'wide'); gaze(38, 'open'); gaze(LAWN, 'wide')
camA = camera((1.0, -1.35, 1.85), (2.7, -.95, 2.3), 27, (2.6, -.95, 2.44), 5.6); camB = camera(camP, (2.9, -.8, 1.32), 21, (2.3, -.95, 1.7), 5.6); camC = camera((1.42, -2.2, 1.5), (1.45, -.5, 1.6), 19.8, (1.4, -.6, 1.6), 5.6)
EUL = {}      # angles of the key before: no camera flip on half frames
def shot(cam, f, loc, look, roll, foc): cam.location = loc; T.aim(cam, V(look)); cam.rotation_euler = (cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(roll), 3, 'Z')).to_euler('XYZ', EUL.get(cam.name, cam.rotation_euler)); EUL[cam.name] = cam.rotation_euler.copy(); k_(cam, f, 'location', 'rotation_euler'); cam.data.dof.focus_distance = (V(foc) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
for f in range(1, F + 3):
    u = ease(f, 1, CB); r = ease(f, R0 - .5, R0 + .5) * (1 - ease(f, R1 - 1, R1 + 1)) * (1 if f % 2 else -1)
    if f <= CB: shot(camA, f, lerp((1.15, -1.45, 1.72), (1.50, -1.30, 1.95), u), (2.7, -.92 + .012 * r, 2.33 + .012 * r), 7 - 3 * u + .8 * r, (2.55, -.95, 2.44))
    v = (f - CB) / (CC - CB); j = math.exp(-abs(f - 35) * .5)
    if CB - 1 <= f <= CC + 1: shot(camB, f, lerp(camP, (.50, -1.06, 1.50), ease(v, .2, .9)), lerp((2.9, -.80, 1.36), (2.6, -.80, 1.50), ease(v, .2, .8)), -7 + 5 * v, lerp((2.7, -.95, 1.6), (2.0, -.9, 1.7), ease(f, 30, 35)))
    if f >= CC - 1: k = math.exp(-max(0, f - LAWN) * .6) * math.cos((f - LAWN) * 2.4) * (f >= LAWN); w = ease(f, CC, F); shot(camC, f, V(lerp((1.58, -2.28, 1.48), (1.50, -2.27, 1.52), w)) + V((.03 * k, 0, .02 * k)), V(lerp((1.56, -.5, 1.58), (1.44, -.5, 1.60), w)) + V((0, 0, .03 * k)), 6 - 5 * w, (1.4, -.6, 1.6))
cuts((1, camA), (CB, camB), (CC, camC))
W.run(__file__, F, (R0 + 4, 36, LAWN + 3))
