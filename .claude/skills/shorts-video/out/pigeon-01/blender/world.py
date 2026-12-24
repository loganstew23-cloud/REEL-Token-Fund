"""PIGEON 01 shared set. Everything is a function of t (seconds inside the shot): no keyframes.
  import world as W; from world import *
  def draw(t): ...build every figure at time t...
  def cam(t): aim(loc, at, lens, focus, fstop)
  W.run(NN, draw, cam, place='square', yaw=68, lamp=(1.84, 5.0), box=(-.23, 1.24))
Command line: shotNN.py -- still 40 8 0.1,1.2,2.4    -> renders/tmp/still/shotNN_1.20.png (one process, all times)
              shotNN.py -- anim 75 16                -> renders/tmp/shotNN/f_0002.jpg ... (FRANGE=lo-hi for a slice; several processes share the work)"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(V, '../../pigeon2d')]
import numpy as np, bpy, relief as Q, folk as FK
from cast import M, _c as FK_c, pigeon as _pigeon
from folk import folk, terrier, step, foot, WHO
from lp2d import mesh, T, R as Rot, S, chain, mix, rgb, ease
WHO.update(
 kim=dict(skin='#8a5a3e', top='#ff7a1c', leg='#f2efe8', shoe='#ff3d8b', trim='#ffd23c', hair='#241a1c', cut='claw', wide=.9, eye='#4a2f1c', fit=1, crop=1, rib='#1b1a22', bag='#38d6c4', print='moto', legprint='star', ink='#ff7a1c'),
 dre=dict(skin='#d8a27e', top='#3b46f0', leg='#2a2833', shoe='#c8ff3c', trim='#3b46f0', hair='#c9952f', cut='crop', wide=1.04, eye='#4f86a8', fit=1, hood=1, chain='#ffd24a', print='web', legprint='flame'))
aim, rod, model = Q.aim, Q.rod, Q.model; t = 0.0
# ---- time helpers
def wave(t, f, o=0): return math.sin(2 * math.pi * (f * t + o))
def snap(t, a, d=.12): return ease((t - a) / d)                                              # quick turn at time a (pigeon head)
def pop(t, a, up=.12, hold=.3, dn=.25): return ease((t - a) / up) * (1 - ease((t - a - up - hold) / dn))      # up, hold, back
def blend(A, B, k): return {n: A.get(n, 0) * (1 - k) + B.get(n, 0) * k for n in {*A, *B}}      # two poses
def blink(t, *at): return max([0] + [1 - abs(t - a) / .09 for a in at])
# ---- figures
class Fig(Q.Fig):
    """Q.Fig with a colour cast (cousins). key: unique name per figure; use a NEW key when the drawn parts change, or depths go to the wrong part."""
    def __init__(s, key=None, cast=(1, 1, 1)): super().__init__(key); s.lid = 0; s.cast = np.array(cast, float)
    def draw(s, m, mat=None, tint=None, **k):
        if 'phead' in FK_c and m is FK_c['phead']: s.head = mat                              # pigeon head matrix, for hats and things in the beak
        if (s.lid > .55 and m is FK_c.get('pspk')) or (s.lid > .82 and m is FK_c.get('ppup')): mat = mat @ S(.01)                         # glint and pupil must not poke through a shut lid
        super().draw(m, mat, s.cast * (1 if tint is None else rgb(tint)), **k)
def at(p, x, y, k, d=.1): return (x + p[0] * k, y - d, -p[1] * k)                              # figure point (units) -> world point; k = height / 100
def person(who, x, y, h, yaw=0, push=0, extra=None, flip=False, key=None, z=0, over=None, **pose):
    """feet at (x, y), looks right (+x), flip=True looks left. extra(F, hand) draws a held thing under the front hand's depth, over(F, r) draws last. Returns the hand matrix (world units = figure units)."""
    F = Fig(key or who); r = folk(F, 0, 0, who, pose, 'real', flip); F.push = push; hd = r['hand'](); F.push = 0
    if extra: extra(F, hd)
    if over: over(F, r)
    F.build(key or who, (x, y, z), h, yaw); return hd
PRIMED = set()
def bird(x, y, z, s=.42, yaw=0, key='pigeon', cast=(1, 1, 1), over=None, tilt=0, **pose):
    """the hero (s = .42 in every shot). pose = cast.pigeon: head, gaze, lid, step, bob, flap, tail, flip, beak, puff, rot. Over(F) draws on top (a hat)."""
    if key not in PRIMED: PRIMED.add(key); _pigeon(Fig(key), 0, 0, 1, lid=.95)                # freeze the lid depth from a shut eye, or a lid that sinks later hides behind the iris
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32)))                                   # below .02 the lid part vanishes and shifts all later parts
    F = Fig(key, cast); F.lid = pose['lid']; _pigeon(F, 0, 0, 1, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), s, yaw, tilt=tilt)
def phone(F, H, m='#20242e'): F.draw(M('phone' + m, [(-1.8, -3.6), (1.8, -3.6), (1.8, 3.6), (-1.8, 3.6)], m, puff=.6, rings=1), H @ Rot(-25))
def loaf(F, m, n=0):
    """a crusty loaf, about 17 units long, lying along x at matrix m"""
    F.draw(M('loaf%d' % (n % 3), [(-8.4, .4), (-7, -2.2), (-2.6, -3.2), (3, -3.1), (7.2, -2), (8.6, .3), (7, 2.3), (2, 3), (-4, 2.9), (-7.4, 2.2)], lambda x, y: mix('#e9a850', '#a85f22', min(1, max(0, (y + 3) / 6))), puff=3, rings=2, seed=n % 3 + 1), m)
    for j in range(3): F.draw(M('lcut%d' % j, [(-.9, -1.9), (.3, -2.3), (1.7, 1), (.6, 1.4)], '#f8dfa6', puff=.2, rings=1), m @ T(-4.2 + 4 * j, 0), decal=True)
def hatted(F, dx=0, dy=0, r=0, col='#8a52dc'):
    """the tall man's bucket hat on a pigeon head (pass as over=lambda F: hatted(F))"""
    H = chain(F.head, T(3 + dx, -63 + dy), Rot(-6 + r), S(2.6)); f = lambda a, b: mix(mix(col, '#ffffff', .13), mix(col, '#2b2140', .42), min(1, max(0, (b + 11) / 12)))
    F.draw(M('hbk', [(-5.8, 0), (-5.4, -7.6), (-3.8, -9.4), (4, -9.8), (6, -8), (6.8, -.4), (0, 1)], f, puff=4.4, rings=3, seed=4), H); F.draw(M('hbi', [(-6, -1.8), (0, -.8), (6.8, -2.2), (11.2, 2.2), (6, 1.4), (0, 1.8), (-5, 2.6), (-10, 3.6)], mix(col, '#ffffff', .1), puff=2, rings=2, seed=4), H)
# ---- place, run
PLACE = dict(square=dict(hdri='piazza_bologni_8k', yaw=68, sun=(4.6, 36, -52), strength=1.05, ground=.62),
             alley=dict(hdri='stone_alley_02_8k', yaw=270, sun=(3.2, 58, -35), strength=1.35, ground=.6))
def run(nn, draw, cam, place='square', yaw=None, lamp=None, box=None, props=None, **over):
    """lamp / box = (x, y) or None; props() loads extra models once"""
    global t
    a = sys.argv[sys.argv.index('--') + 1:]; mode, pct, spp = a[0], int(a[1]), int(a[2]); P = {**PLACE[place], **over}; P['yaw'] = P['yaw'] if yaw is None else yaw
    s = Q.world(P.pop('hdri'), P.pop('yaw'), samples=spp, pct=pct, **P); s.render.threads_mode = 'FIXED' if 'RTHREADS' in os.environ else 'AUTO'; s.render.threads = int(os.environ.get('RTHREADS', 4)); s.render.use_motion_blur = False
    if lamp: model('street_lamp_01', (*lamp, 0), 0, 4.4)
    if box: model('utility_box_01', (*box, 0), 180, .80)
    if props: props()
    keep = set(bpy.data.objects)
    def clear():
        for o in [o for o in bpy.data.objects if o not in keep]: m = o.data; bpy.data.objects.remove(o); m and bpy.data.meshes.remove(m)
        for m in [m for m in bpy.data.materials if not m.users and m.name != 'relief']: bpy.data.materials.remove(m)
    def frame(tt, fp): draw(tt); cam(tt); s.render.filepath = fp; bpy.ops.render.render(write_still=True); clear()
    draw(0.0); clear()                                                                      # depths are frozen from t = 0 in every process
    if mode == 'still':
        d = os.path.join(V, 'renders/tmp/still'); os.makedirs(d, exist_ok=True)
        for x in a[3].split(','): fp = f'{d}/shot{nn:02d}_{float(x):.2f}.png'; frame(float(x), fp); print('STILL', fp)
        return
    n0 = 2; N = json.load(open(V + '/shots.json'))[nn - 1]['frames'] * 2; lo, hi = map(int, os.environ.get('FRANGE', f'{n0}-{n0 + N - 1}').split('-')); d = f'{V}/renders/tmp/shot{nn:02d}'; os.makedirs(d, exist_ok=True)
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 94
    for n in range(lo, min(hi, n0 + N - 1) + 1):
        fp = f'{d}/f_{n:04d}.jpg'
        try: os.close(os.open(fp, os.O_CREAT | os.O_EXCL))                                     # placeholder: other processes skip this frame
        except FileExistsError: continue
        frame((n - n0) / 24, fp)
