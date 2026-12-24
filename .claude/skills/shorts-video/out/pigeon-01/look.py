"""Look test: real square, low-poly 2.5D cast.  /opt/bpy/bin/python look.py -- out.png [pct] [samples] [t] """
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../pigeon2d'))
import relief as Q, bpy
from cast import *
from folk import folk, terrier, step, foot
ST = os.environ.get('ST', 'real')
from lp2d import R as Rot, ease
a = sys.argv[sys.argv.index('--') + 1:]; pct = int(a[1]) if len(a) > 1 else 50; spp = int(a[2]) if len(a) > 2 else 24; t = float(a[3]) if len(a) > 3 else 1.0
YAW = float(os.environ.get('YAW', 68)); s = Q.world('piazza_bologni_8k', YAW, samples=spp, pct=pct, strength=1.05, ground=.62, sun=(4.6, 36, -52))
def at(p, x, y, k, d): return (x + p[0] * k, y - d, -p[1] * k)
def person(who, x, y, h, yaw=0, push=0, extra=None, flip=False, **pose):
    F = Q.Fig(who); r = folk(F, 0, 0, who, pose, ST, flip); F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    F.build(who, (x, y, 0), h, yaw); return hd
def phone(F, H): F.draw(M('phone', [(-1.8, -3.6), (1.8, -3.6), (1.8, 3.6), (-1.8, 3.6)], '#20242e', puff=.6, rings=1), H @ Rot(-25))
LX = 1.84; Q.model('street_lamp_01', (LX, 5.0, 0), 0, 4.4)
PX, PY, PZ = -.29, 1.18, .80; Q.model('utility_box_01', (PX + .06, PY + .06, 0), 180, PZ)
sn = lambda f, o=0: math.sin(2 * math.pi * (f * t + o)); snap = lambda a, d=.12: ease((t - a) / d)
def pop(a, up=.12, hold=.3, dn=.25): return ease((t - a) / up) * (1 - ease((t - a - up - hold) / dn))         # quick up, hold, back
def blend(A, B, k): return {n: A.get(n, 0) * (1 - k) + B.get(n, 0) * k for n in {*A, *B}}
def cast_at():
    """Everyone at time t (seconds)."""
    # shouter: storms in, stops, leans back for air, then lets the phone have it
    U = 1.8 / 100; W = 1.9; go = min(t, W); v = .30; st = 4 * 10 * U; ph = go * v / st; k = ease((t - W + .1) / .3); syl = abs(sn(2.6)); yell = pop(2.4, .1, 1.3, .3); air = pop(1.95, .22, .12, .12)
    w = step(ph, 10, 8); stand = dict(foot('F', 11, 0, 3), **foot('B', -10, 0, 3, 0), bob=3 - 1.0 * yell * syl, lean=6, head=0)
    P = blend(w, stand, k); P.update(lean=P['lean'] + 3 * sn(1.3) * (1 - k) - 12 * air + 8 * yell + 2 * yell * syl, head=4 * sn(2.6) + 10 * air * -1 + 7 * yell, armF=56 - 6 * yell + 4 * sn(2.6), elbF=-62 + 4 * yell, armB=(1 - k) * P['armB'] + k * (34 + 30 * yell * sn(2.6)), elbB=-30 - 50 * k)
    person('shouter', -.56 - v * go, 4.9, 1.80, 6, flip=True, extra=phone, mouth=max(.22, min(1, .25 + .45 * syl + .5 * yell - .2 * air)), smile=-.8, brow=-1.5, eye=1.05 + .28 * yell, gaze=(1, .3), blush=.45 + .55 * yell, breath=1.4 * air - .4 * yell, **P)
    # hugger: rocks with the pole, rubs his cheek on it, pats it, one foot pops up; one eye checks who is looking
    ro = sn(.42); pk = pop(1.7, .08, .7, .2); fp = pop(2.9, .3, .9, .4); sq = pop(.5, .25, .3, .3)
    pat = max(0, sn(2.2)) * pop(1.1, .15, 1.3)
    person('hugger', LX - .285, 5.06, 1.76, push=4, lean=7 + 1.6 * ro + 1.2 * sq, head=9 + 4 * sn(.84, .15) * (1 - pk) - 9 * pk, lid=1 - pk, gaze=(-1.3, 0), mouth=.1, smile=1, brow=.9 + .5 * pk, blush=1, breath=.8 * sq, armF=13 - 2 * ro - 5 * sq, elbF=-112 + 12 * pat, wrF=38 - 30 * pat, armB=2 - 2 * ro, elbB=-92, wrB=-28, bob=2, **foot('F', -5, 0, 2), **foot('B', -10 - 3 * fp, 14 * fp, 2, 50 * fp))
    # lady: each pull of the dog yanks her forward, she digs the heels in and hops
    pu = (t * 1.1) % 1; n = int(t * 1.1); e = ease(pu / .3); lx, ly = .52 - .13 * (n + e), 6.2; j = math.exp(-pu * 5.5) * ease(pu / .06); hop = math.sin(math.pi * min(1, pu / .3)); bb = 5 - 2.5 * hop
    hd = person('lady', lx, ly, 1.68, flip=True, lean=-25 + 27 * j, head=20 - 34 * j + 3 * sn(2.2), bob=bb, armF=70 + 12 * j, elbF=-22 + 20 * j, armB=64 + 14 * j, elbB=-20 + 18 * j, **foot('F', 18 - 3 * hop, 3 * hop, bb, -16), **foot('B', -1 + 5 * hop, 5 * hop, bb, 4), brow=1.5, eye=1.08 + .3 * j, mouth=.3 + .7 * j, smile=-.6, blush=.5, gaze=(1.2, .8), breath=.6 * j)
    F = Q.Fig('dog'); dx = lx - .82 - .05 * j; c = terrier(F, 0, 0, t * 3.4, True); F.build('dog', (dx, ly - .05, .012 * abs(sn(3.4))), 1.7, tilt=5 * j)
    Q.rod('leash', at((hd @ [0, 0, 1])[:2], lx, ly, .0168, .13), at(c, dx, ly - .05, .017, .08), .007, (.6, .04, .05))
    # tall: pecks crumbs off the ground like a pigeon, looks round in snaps, pecks again
    pk1 = pop(.45, .16, .10, .18) + pop(.95, .14, .08, .18) + pop(2.7, .16, .10, .18) + pop(3.2, .14, .08, .2); hs = snap(1.6, .1) - 1.7 * snap(2.0, .1) + .7 * snap(2.4, .1)
    person('tall', -2.18, 7.0, 2.0, 6, flip=True, lean=3 + 50 * pk1, head=2 + 30 * pk1 + 13 * hs, bob=5 * pk1, wob=1 + .8 * pk1, ph=t * 7, armF=4 - 40 * pk1, armB=-4 - 44 * pk1, gaze=(1, 0))
    # walker: on the way somewhere, nodding to music, never looks
    wx = 1.62 + .50 * t; q = step(wx / (4 * 9 * .0174), 9, 4); q['head'] = 6 + 6 * abs(sn(1.0))
    person('walker', wx, 9.4, 1.74, 0, mouth=.1, smile=.7, **q)
    F = Q.Fig('pigeon'); blink = max(0, 1 - abs(t - 1.9) / .09) + max(0, 1 - abs(t - 3.4) / .09)
    pigeon(F, 0, 0, 1, head=-14 + 26 * snap(.7) - 34 * snap(1.7) + 20 * snap(2.9), gaze=(1, -.35), lid=min(.95, .34 + .6 * blink), tail=2 * sn(.5), puff=1 + .015 * sn(.45)); F.build('pigeon', (PX, PY, PZ), .42, -8)
Q.aim((0, 0, 1.62), (0, 5, 1.12), 36, 2.3, 9)
def cam(): Q.aim((-.05 + .035 * t, -.12 + .02 * t, 1.62), (.02, 5, 1.12), 36, 2.3, 9)
keep = set(bpy.data.objects)
def clear():
    for o in [o for o in bpy.data.objects if o not in keep]:
        m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
if 'anim' in a:                                                       # out dir, pct, samples, _, anim, first, last, step
    lo, hi, st = map(int, a[a.index('anim') + 1:][:3]); t = 0.0; cast_at(); clear(); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93
    for n in range(lo, hi, st):
        fp = os.path.abspath(f'{a[0]}/f_{n:04d}.jpg')
        if os.path.exists(fp): continue
        t = n / 24; cast_at(); cam(); s.render.filepath = fp; bpy.ops.render.render(write_still=True); clear()
    sys.exit()
cast_at(); cam()
if os.environ.get('FACE'): x, y, z = map(float, os.environ['FACE'].split(',')); Q.aim((x * .72, y - 1.5, z + .02), (x, y, z), float(os.environ.get('LENS', 75)))
s.render.filepath = os.path.abspath(a[0]); bpy.ops.render.render(write_still=True)
