"""13: I ain't worked since (T0 23.58, 1.33 s). Seen from the seat: hero and chair stand still in front of us, the whole office whirls round him (real motion blur), feathers blown back, totally calm"""
from kit_r2 import *
T0 = 23.58; PX, PY = 0, 1.05; Z = .62; RPS, SHUT = 1.1, .45
def office(t):
    """round room, middle = the chair"""
    for i in range(6): a = 60 * i + 20; c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); put('wl%d' % i, lambda F: winwall(F, t=t, w=430, n=2, rain=0) if i % 2 else wall(F, w=430), PX + 3.55 * c, PY + 3.55 * s_, 0, a + 180)
    for i, who in enumerate(('boss', 'gran', 'hr', 'teen', 'bigman', 'water', 'chart', 'auntie', 'tourist', 'jogger', 'lady', 'poopman', 'sculptor')):
        a = 360 / 13 * i + 6 * math.sin(3 * i); r = 1.95 + .28 * (i % 3); c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); cl = 6 * abs(wave(t, 2.1 + .1 * i, .2 * i)); up = (i % 3 == 0)
        stander(t, who, PX + r * c, PY + r * s_, a + 180, st=.45, p=.3 * i, name='o%d' % i, smile=.9, hands=((22, 22, 128 + cl), (22, -22, 128 - cl)) if up else ((28, 4 + cl, 98), (28, -4 - cl, 98)), palm=((1, 0, .2), (1, 0, .2)) if up else ((0, -1, 0), (0, 1, 0)))
    for i in range(5): a = math.radians(72 * i + 30); put('cb%d' % i, lambda F: cubicle(F, CLOTH[i], t + i, w=110), PX + 3.0 * math.cos(a), PY + 3.0 * math.sin(a), 0, math.degrees(a) + 180)
    q = np.random.RandomState(6)
    for i in range(64): a, r, z = q.uniform(0, 6.28), q.uniform(1.0, 1.75), q.uniform(.7, 2.05); put('pp%d' % i, lambda F: bx(F, (0, 0, 0), (12, 17, .4), ('#ffffff', '#ffffff', CLOTH[i % 5])[i % 3], Rx(q.uniform(-60, 60)) @ Ry(q.uniform(-60, 60))), PX + r * math.cos(a), PY + r * math.sin(a), z + .05 * wave(t, 1, q.uniform()), math.degrees(a))
def draw(t):
    sc = bpy.context.scene; old = set(bpy.data.objects); floor(); fl = [o for o in bpy.data.objects if o not in old]; old |= set(fl); office(t); new = [o for o in bpy.data.objects if o not in old]
    e = bpy.data.objects.new('hub', None); sc.collection.objects.link(e); e.location = (PX, PY, 0); a = math.radians(360 * RPS * t + 62); f0 = sc.frame_current; d = math.radians(360 * RPS / 24)
    from mathutils import Matrix
    for o in new: o.parent = e; o.matrix_parent_inverse = Matrix.Translation((-PX, -PY, 0))
    for f, v in ((f0 - 1, a - d), (f0 + 1, a + d)): e.rotation_euler = (0, 0, v); e.keyframe_insert('rotation_euler', frame=f)     # two marks only, so the renderer knows how fast the room turns
    ac = e.animation_data.action; fc = ac.fcurves if hasattr(ac, 'fcurves') else ac.layers[0].strips[0].channelbags[0].fcurves
    for c in fc:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = SHUT; sc.frame_set(f0)
    m = talk(T0 + t)['open']; put('chair', lambda F: swivel(F, 8, '#e0342e', 1.0, 14), PX, PY, -.02, -90); fl_ = wave(t, 7); f2 = wave(t, 9, .3)
    def h(F): hero7(F, .56, roll=4 + .8 * wave(t, .9), pitch=-3, head=(-8 + 14 * snap(t, .22) - 8 * snap(t, .98), 2 - 6 * m, 5), wings=(-34 + 6 * fl_, -22 + 7 * f2), sw=52 + 7 * fl_, tuft=1 + .5 * f2, tail=8 + 3 * fl_, lid=.40 + .9 * blink(t, .60, .97) + .08 * snap(t, .7), open=m, st=.045)
    put('hero', h, PX, PY, Z, -90)
def cam(t): k = t / 1.33; aim((.05 - .10 * k, .0 + .04 * k, 1.15), (0, 1.05, .985), 55 + 3 * k, 1.05, 6)
if __name__ == '__main__': import world as W; W.run(13, draw, cam)
