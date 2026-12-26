"""SHOT 13 (45.42-47.52 s): "Dave finally gets into a match."  Gold face, neck shoots up, tears; yanked off the couch; bursts out of the TV inside the game.
usage: /opt/bpy/bin/python shot13.py -- a|b|c|<frame>|1,8,15,...|anim [pct] [spp]"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W, bpy
from world import *
import kit_q5 as K
mode, pct, spp = args(); s = W.setup(spp, pct); F, at = begin(__file__)
C1, C2 = 12, 18                                        # cuts: "gets" = flying to the TV, "match" = inside the game
FIN = at(45.98)

# ---- set
R = room(hide=('tv',), hour=(3, 0), clock_on=False, eyes=('shut', 'half', 'open', 'wide')); L = lights('night', tv='#ffc23c'); W.sky('night'); L['tv'].visible_camera = False
k = K.broken_clock(); k['root'].rotation_euler = (0, rad(15), 0); fi = R['fish']; fi['root'].rotation_euler = (0, rad(7), 0); fi['tail'].rotation_euler = (0, 0, rad(28)); fi['jaw'].rotation_euler = (0, rad(-26), 0)
wall, frame = K.tv_hole(); pic, isl, pm = K.picture(); game, gmoon, pup, gi = K.game_side(); tab = K.table_3am()
d = dave(); p = controller(); g = K.fighter(d, lid=False); gkey = LP.area('GKey', (.9, -4.7, 2.5), (0, -3, 1.7), 0, (1, .80, .45), .8)
for sd in 'LR':      # the TV mirrored in his eyes
    b = bpy.data.objects[f'Dave_eg{sd}']; box(f'Refl{sd}', (.034, .004, .020), (-.022, -.079, .030), glow('Refl', '#ffb040', 3), b, (rad(-20), 0, rad(-14)))
gear = K.kids(g['helm']) + K.kids(g['spoon']); teeth = d.mouths['teeth']; BT = K.bits(30)

# ---- acting
T.anim_setup(F); K.show(gear + game, C2, F + 9, F); K.show(pic + wall + frame, 1, C2, F); eye = {}
K.show([bpy.data.objects[f'DaveTuft{i}'] for i in range(8)], 1, C2 + 3, F)      # under the colander
up = V((0, 0, 1))
for f in range(1, F + 3):
    t = (f - 1) / 12; wob = math.sin(t * 9)
    if f < C1:         # ---- bathed in gold
        a = ease(f, FIN - 2.2, FIN - .8) * (1 - ease(f, FIN - .8, FIN + .4)); h = ease(f, FIN - .8, FIN + 1.2); o = .12 * math.sin(max(0, f - FIN - 1) * 1.9) * math.exp(-max(0, f - FIN - 1) * .7) * (f > FIN + 1); pl = ease(f, C1 - 2.6, C1 - .6)
        d.pose(lean=6 + 8 * a - 5 * h + 40 * pl, nod=2 + 12 * a - 9 * h - 36 * pl, tilt=7 - 11 * h + 3 * wob * h, turn=4 * wob * h); d.stretch(.02 + .40 * h + o + .10 * pl); d.sit((0, 1.16), seat=.5, feet=.42, spread=.2)
        pz = 1.0 - .06 * a + .14 * h; py = .62 - .05 * h - .14 * pl; p.location = (0, py, pz); p.rotation_euler = (rad(40), 0, rad(5 * wob * h))
        d.reach('L', (.105, py + .06, pz - .05)); d.reach('R', (-.105, py + .06, pz - .05))
        m, lid, br = ('line', .42, -.1) if f < 3 else ('o', .05, 1) if f < FIN - .9 else ('teeth', 0, 1)
        if FIN - 2 <= f < FIN - .9: m, lid = 'line', .75
        d.expr(m, lid, br, (0, .1 * h), 1.1 * h + .5 * (f >= 3)); gr = 1 + .16 * h
    elif f < C2:       # ---- yanked off the couch, head first
        u = (f - C1) / (C2 - 1 - C1); q = u ** 1.5; le = lerp(38, 84, ease(u, 0, .7)); hy, hz = lerp(.88, -.22, q), .74 + .30 * ease(u, 0, .6)
        d.pose(lean=le, nod=-le + 12, tilt=5 * wob, turn=16 * (1 - q), side=4 * wob, legs={'L': (lerp(36, -78, ease(u, 0, .6)), 10, 30 + 34 * math.sin(f * 2.3)), 'R': (lerp(20, -70, ease(u, 0, .6)), 12, 30 - 34 * math.sin(f * 2.3))})
        d.stretch(.45 + .55 * q); d.place((0, hy, 0)); d.hips.location.z = hz
        dr = V((0, -math.sin(rad(le)), math.cos(rad(le)))); pp = V((0, hy, hz + .06)) + dr * .92 - up * .20 * math.sin(rad(le)); p.location = pp; p.rotation_euler = (rad(-10), 0, rad(6 * wob))
        d.reach('L', pp + V((.105, .06, -.04))); d.reach('R', pp + V((-.105, .06, -.04))); d.expr('teeth', 0, 1, (0, 0), 1); gr = 1.16
    else:              # ---- halfway out of the TV, inside the game
        n = f - C2; b = 1 - math.exp(-1.5 * (n + .35)) * math.cos(1.5 * n); c = min(1, .55 * n / 1 if n < 2 else 1); br = math.sin(n * 1.0)
        le = lerp(70, 40, b); d.pose(lean=le, nod=-le + 8 - 14 * math.exp(-abs(n - 3) * 1.2), tilt=-9 + 5 * math.sin(n * .8), turn=5 * math.sin(n * .7), legs={'L': (-70, 10, 40), 'R': (-60, 12, 20)})
        d.stretch(.12 + .24 * b + .02 * br); d.place((0, lerp(-1.95, -2.36, b), 0)); d.hips.location.z = .90 + .012 * br
        lh, rh = V((.47, -3.02, lerp(1.0, 1.52, b) + .03 * math.sin(n * 1.7))), V((-.46, -3.02, lerp(1.0, 1.74, b) + .05 * math.sin(n * 1.7 + 1)))
        d.reach('L', lh, (1, .2, -.6)); d.reach('R', rh, (-1, .2, -.6)); bpy.context.view_layer.update(); hm = d.arm['L'][2].matrix_world @ V((0, -.02, -.10)); p.location = hm; p.rotation_euler = (rad(62), rad(-14), rad(10))
        sd_ = V((-.32 + .16 * math.sin(n * 1.7), -.25, 1)); g['spoon'].rotation_euler = (d.arm['R'][2].matrix_world.to_3x3().normalized().inverted() @ Matrix.Rotation(rad(-15), 3, 'Z') @ sd_.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(rad(90), 3, 'Z')).to_euler('XYZ', g['spoon'].rotation_euler); g['spoon'].keyframe_insert('rotation_euler', frame=f)
        dz = 0 if n >= 3 else .9 * (1 - (n / 3) ** 2); bz = .07 * abs(math.sin((n - 3) * 1.5)) * math.exp(-(n - 3) * .7) if n > 3 else 0
        g['helm'].location.z = 1.36 * d.head_r + (dz + bz) / 1.34; g['helm'].keyframe_insert('location', frame=f); g['helm'].rotation_euler = (0, rad(7 - 40 * dz + 60 * bz), 0); g['helm'].keyframe_insert('rotation_euler', frame=f)
        d.expr('teeth', .8 if n == 3 else 0, 1, (0, 0) if n > 3 else (0, .3), 1); gr = 1.16
    for o_ in teeth: o_.scale = (gr, 1 + (gr - 1) * .3, 1 + (gr - 1) * .35); o_.keyframe_insert('scale', frame=f)
    d.key(f); p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    bpy.context.view_layer.update()
    for sd, sx in (('L', 1), ('R', -1)): eye[f, sx] = bpy.data.objects[f'Dave_eb{sd}'].matrix_world @ V((sx * .05, -.05, -.05))
    # gold bits: sucked into the TV, then spat out into the game
    for i, (o_, a, b2, ph) in enumerate(BT):
        if f < C2: q = (ph + (f - 1) / 9) % 1; w = q ** 2; o_.location = (lerp((1.5 * a if abs(a) > .35 else math.copysign(.5, a) + a), .3 * a, w), lerp(1.2 - .3 * ph, -2.0, w), lerp(1.25 + .95 * b2, 1.13 + .25 * b2, w)); hid = q > .93 or (f < C1 and o_.location.y < .25)
        else: n = (f - C2 + .6) / 12; o_.location = (a * .6 + a * 2.6 * n, -2.8 - 1.5 * ph * n, 1.2 + b2 * .5 + 2.4 * b2 * n + .5 * n - 2.4 * n * n); hid = False
        o_.hide_render = hid; o_.keyframe_insert('hide_render', frame=f); o_.keyframe_insert('location', frame=f); o_.rotation_euler = (f * .5 + i, f * .4, i); o_.keyframe_insert('rotation_euler', frame=f)
    K.key(gmoon, f, (-.62, -2.56, 2.18 + .14 * ease(f, C2, C2 + 4)), (0, 3 * wob, 0))
    for q in pup: K.key(q, f, q.location)
    K.key(isl, f, rot=(0, 3 * wob, 20 * t)); K.key(gi, f, (.28, -3.25, .56 + .02 * math.sin(t * 5)), (0, 4 + 2 * wob, 25 + 14 * t))
K.tears(F, lambda f, sx: eye[max(1, min(F + 2, f)), sx], [(FIN + .3, C1 - 1, .8, -.45, 1.5), (C2, F + 2, .8, -.35, 1.3)], rate=2.8)
for f, st in ((1, 'shut'), (3, 'half'), (5, 'open'), (int(FIN), 'wide')): gaze(f, st)
# ---- light
GO = LP.lin('#ffbe3a')
for f, e, fl, rm, mn, gk in ((1, 70, 8, 26, 1800, 9), (int(FIN), 105, 8, 26, 1800, 26), (C1 - 1, 120, 8, 26, 1800, 26), (C1, 130, 10, 40, 1800, 0), (C2 - 1, 160, 10, 40, 1800, 0), (C2, 30, 0, 30, 0, 56), (F + 2, 30, 0, 30, 0, 56)):
    K.key_light(L['tv'], f, e, rgb=GO); K.key_light(L['fill'], f, fl); K.key_light(L['rim'], f, rm); K.key_light(L['moon'], f, mn); K.key_light(gkey, f, gk)
for f, loc, lk, c in ((1, (2.3, 1.6, 2.4), (0, .6, .8), (.75, .3, 1)), (C2 - 1, (2.3, 1.6, 2.4), (0, .6, .8), (.75, .3, 1)), (C2, (-1.5, -3.6, 1.0), (0, -2.9, 1.6), (.7, .35, 1)), (F + 2, (-1.5, -3.6, 1.0), (0, -2.9, 1.6), (.7, .35, 1))): K.key_light(L['rim'], f, 30 if f > C1 else 26, loc, lk, c)
for f, loc, lk in ((1, (.5, -1.5, 1.9), (0, 1, 1.75)), (C1 - 1, (.5, -1.5, 1.9), (0, 1, 1.75)), (C1, (.9, -4.7, 2.5), (0, -3, 1.7)), (F + 2, (.9, -4.7, 2.5), (0, -3, 1.7))):
    gkey.location = loc; T.aim(gkey, V(lk)); gkey.keyframe_insert('location', frame=f); gkey.keyframe_insert('rotation_euler', frame=f)
gkey.visible_camera = False
# ---- cameras
def move(cam, a, b, fn):
    """fn(u) -> loc, look, roll, focus."""
    cam.data.dof.use_dof = True; pe = None
    for f in range(a, b + 1):
        loc, lk, ro, fo = fn((f - a) / (b - a)); cam.location = V(loc); T.aim(cam, V(lk)); m = cam.rotation_euler.to_matrix() @ Matrix.Rotation(rad(ro), 3, 'Z'); e = m.to_euler('XYZ', pe) if pe else m.to_euler()
        cam.rotation_euler = e; pe = e.copy(); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.dof.focus_distance = (V(fo) - V(loc)).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
cA = camera((0, -.5, 1.3), (0, 1.1, 1.4), 24, (0, .9, 1.6), 4.0); cB = camera((.9, 1.2, 1.6), (0, -2, 1.1), 20, (0, -1, 1.1), 5.0); cC = camera((.1, -4.6, 1.4), (0, -2.8, 1.5), 21, (0, -3, 1.8), 6.0)
hu = lambda u: ease(1 + u * (C1 - 2), FIN - .5, FIN + 2)
move(cA, 1, C1 - 1, lambda u: ((.10 - .14 * u, -.30 - .20 * hu(u) - .12 * ease(u, .78, 1), 1.36 + .24 * hu(u)), (.02, 1.1, 1.42 + .42 * hu(u) - .10 * ease(u, .8, 1)), 7 - 13 * ease(u), (0, .85 - .6 * ease(u, .78, 1), 1.6 + .3 * hu(u))))
move(cB, C1, C2 - 1, lambda u: (lerp((.62, 1.93, 1.86), (.50, 1.05, 1.66), ease(u)), lerp((-.02, -1.2, 1.02), (.02, -1.6, 1.02), u), lerp(-8, 5, u), (0, lerp(.2, -1.6, u), 1.1)))
move(cC, C2, F + 2, lambda u: (lerp((.10, -4.75, 1.30), (.02, -4.56, 1.40), 1 - (1 - u) ** 3), (0, -2.9, 1.56), lerp(9, 4, ease(u)), (0, -3.05, 1.8)))
cuts((1, cA), (C1, cB), (C2, cC))
W.run(__file__, F, (10, C2 - 2, F))
