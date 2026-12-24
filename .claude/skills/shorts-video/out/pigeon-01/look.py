"""Look test: real square, low-poly 2.5D cast.  /opt/bpy/bin/python look.py -- out.png [pct] [samples] [t] """
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../pigeon2d'))
import relief as Q, bpy
from cast import *
from folk import folk, terrier
ST = os.environ.get('ST', 'real')
from lp2d import R as Rot, ease
a = sys.argv[sys.argv.index('--') + 1:]; pct = int(a[1]) if len(a) > 1 else 50; spp = int(a[2]) if len(a) > 2 else 24; t = float(a[3]) if len(a) > 3 else 1.0
YAW = float(os.environ.get('YAW', 68)); s = Q.world('piazza_bologni_8k', YAW, samples=spp, pct=pct, strength=1.05, ground=.62, sun=(4.6, 36, -52))
def at(p, x, y, k, d): return (x + p[0] * k, y - d, -p[1] * k)
def person(who, x, y, h, yaw=0, push=0, extra=None, **pose):
    F = Q.Fig(who); r = folk(F, 0, 0, who, pose, ST); F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    F.build(who, (x, y, 0), h, yaw); return hd
def phone(F, H): F.draw(M('phone', [(-1.8, -3.6), (1.8, -3.6), (1.8, 3.6), (-1.8, 3.6)], '#20242e', puff=.6, rings=1), H @ Rot(-25))
LX = 1.84; Q.model('street_lamp_01', (LX, 5.0, 0), 0, 4.4)
PX, PY, PZ = -.29, 1.18, .80; Q.model('utility_box_01', (PX + .06, PY + .06, 0), 180, PZ)
sn = lambda f, o=0: math.sin(2 * math.pi * (f * t + o)); snap = lambda a, d=.12: ease((t - a) / d)
def cast_at():
    """Everyone at time t (seconds)."""
    talk = .55 + .45 * abs(sn(1.7)) * (1 if t % 2.6 < 2 else .1)
    person('shouter', -.62, 4.9, 1.80, -6, extra=phone, lean=8 + 2 * sn(.85), head=6 + 5 * sn(1.7, .1), mouth=max(.2, talk), brow=-1, gaze=(1, .2), armF=64 + 4 * sn(1.7), elbF=-52 + 5 * sn(1.7, .2), armB=-20 + 34 * sn(.85, .1), elbB=-60 + 25 * sn(.85, .3), legF=20, legB=-18)
    person('hugger', LX - .26, 5.06, 1.76, push=4, lean=5 + 1.6 * sn(.25), head=12 + 3 * sn(.25, .1), lid=1, mouth=.1, brow=1, armF=76 + 5 * max(0, sn(1.2)), elbF=-20, armB=94, elbB=0, legF=-4, legB=9)
    pull = (t * 1.25) % 1; n = int(t * 1.25); lx, ly = -.02 + .10 * (n + ease(pull / .35)), 6.0; jerk = math.exp(-pull * 5)     # the dog pulls in jerks, her heels skid
    hd = person('lady', lx, ly, 1.68, lean=-20 + 9 * jerk, head=14 - 14 * jerk, armF=66 + 6 * jerk, elbF=-6, armB=-44 - 30 * jerk, elbB=-70, legF=32, kneeF=4, legB=8, kneeB=12, brow=1, mouth=.35 + .6 * jerk)
    F = Q.Fig('dog'); c = terrier(F, 0, 0, t * 3.2); F.build('dog', (lx + 1.0 + .04 * jerk, ly - .05, 0), 1.7)
    Q.rod('leash', at((hd @ [0, 0, 1])[:2], lx, ly, .0168, .13), at(c, lx + 1.0 + .04 * jerk, ly - .05, .017, .08), .007, (.6, .04, .05))
    person('tall', -1.95, 7.0, 2.0, 6, lean=2 + 2.5 * sn(.4), head=4 + 14 * (snap(1.2) - snap(2.4)), bob=.5 * sn(.8))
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
if os.environ.get('FACE'): x, y, z = map(float, os.environ['FACE'].split(',')); Q.aim((x * .72, y - 1.5, z + .02), (x, y, z), 75)
s.render.filepath = os.path.abspath(a[0]); bpy.ops.render.render(write_still=True)
