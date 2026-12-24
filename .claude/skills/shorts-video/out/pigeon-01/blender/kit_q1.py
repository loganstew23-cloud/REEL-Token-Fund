"""Helpers for shots 01-04: hero pigeon whose head can TURN (turn 1 = ahead, 0 = at us, -1 = looks back over his shoulder), the pole hugger, the far extras, a loose feather."""
from world import *
import world as W, relief as Q
from cast import pigeon as _pg
PX, PY, PZ = -.29, 1.18, .80; LX = 1.84
class Bird(W.Fig):
    """the head parts (first tuft .. last eyelid) are squeezed sideways about the neck: that reads as a turning head"""
    turn = 1.0; on = False; jaw = True; lidn = False
    def draw(s, m, mat=None, tint=None, **k):
        if 'ptuft0' in FK_c and m is FK_c['ptuft0']: s.on = True
        if 'pwing' in FK_c and m is FK_c['pwing']: s.on = False
        if not s.jaw and 'pbeakb' in FK_c and m is FK_c['pbeakb']: mat = mat @ T(18, -50) @ S(.05) @ T(-18, 50)      # from below the lower beak would look open: tuck it in
        if s.on and s.turn != 1: q = s.turn if abs(s.turn) > .16 else (.16 if s.turn >= 0 else -.16); mat = T(s.px, 0) @ S(q, 1) @ T(-s.px, 0) @ mat
        # a little extra lift for the lid: with some gazes the pupil still pokes through a shut eye
        if 'pwing' in FK_c and m is FK_c['pwing']: s.lidn = False
        old = s.push; s.push = old + 1.8 * s.lidn; super().draw(m, mat, tint, **k); s.push = old
        if 'pspk' in FK_c and m is FK_c['pspk']: s.lidn = True
    def build(s, name, loc, height=1.75, yaw=0, units=100, tilt=0):
        """Q.Fig puts every part's back side at depth 0, far behind its front: from the side, below or above that is a ghost copy. Here the back stays with its part."""
        o = super().build(name, loc, height, yaw, units, tilt); k = height / units; me = o.data; n = len(me.vertices); v = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        base = np.concatenate([np.full(len(a) * 3, a[..., 2].min()) for a in s.t]); v[n // 2:, 1] -= np.maximum(0, base - 1.5) * k; me.vertices.foreach_set('co', v.ravel()); me.update(); return o
def hero(x=PX, y=PY, z=PZ, yaw=0, turn=1.0, tilt=0, key='pigeon', flip=False, over=None, jaw=True, **pose):
    if key not in W.PRIMED: W.PRIMED.add(key); _pg(W.Fig(key), 0, 0, 1, lid=.95)                # as in world.bird: lid depth from a shut eye
    pose['lid'] = max(.05, min(.95, pose.get('lid', .32))); F = Bird(key); F.turn = turn; F.jaw = jaw; F.px = (chain(S(-1, 1) if flip else np.eye(3), T(0, -26 + pose.get('bob', 0)), Rot(pose.get('rot', 0)), T(24, -48), Rot(pose.get('head', 0) * .35)) @ np.array([3, -44, 1.0]))[0]      # top of the neck
    _pg(F, 0, 0, 1, flip=flip, **pose)
    if over: over(F)
    return F.build(key, (x, y, z), .42, yaw, tilt=tilt)
def hugger(t, sq=0, pat=0, foot_up=0, rub=1, head=0, yaw=0, **face):
    """brief numbers; sq squeeze 0..1, pat 0..1 (hand off the pole a little), foot_up 0..1, rub = cheek on the pole.
    yaw turns him and his grip together round the pole (use minus the camera's angle, so the drawing stays square to the lens)"""
    ro = wave(t, .42); rb = rub * wave(t, 1.25, .1)
    p = dict(lean=7 + 1.4 * ro + 1.6 * sq, head=9 + 4.5 * rb + head, lid=1, gaze=(-1.3, 0), mouth=.1, smile=1, brow=.9 + .3 * rb, blush=1, breath=.8 * sq, armF=13 - 2 * ro - 5 * sq, elbF=-112 + 12 * pat, wrF=38 - 30 * pat, armB=2 - 2 * ro, elbB=-92, wrB=-28, bob=2 + .8 * sq)
    p.update(foot('F', -5, 0, p['bob'])); p.update(foot('B', -10 - 5 * foot_up, 17 * foot_up, p['bob'], 55 * foot_up)); p.update(face)
    c, n = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return person('hugger', LX - .285 * c - .06 * n, 5.0 - .285 * n + .06 * c, 1.76, yaw, push=4, **p)
def on_screen(f, y, C, A, lens):
    """world x that sits at screen fraction f (0 left, 1 right) for a thing at depth y; camera at C looking at A"""
    a = math.atan2(A[0] - C[0], A[1] - C[1]) + math.atan((f - .5) * 36 / lens); return C[0] + (y - C[1]) * math.tan(a)
def unc(t, x, y, yaw=6, v=.30, flip=True, key='shouter'):
    """paces and yells at the phone; v m/s to the left (flip) or right"""
    U = 1.8 / 100; syl = abs(wave(t, 2.6)); d = -1 if flip else 1; q = step(v * t / (40 * U) + .1, 10, 8)
    q.update(lean=q['lean'] + 3 * wave(t, 1.3) + 3 * syl, head=5 * wave(t, 2.6), armF=52 + 5 * wave(t, 2.6), elbF=-60, armB=30 + 34 * wave(t, 1.9), elbB=-70)
    person('shouter', x + d * v * t, y, 1.80, yaw, flip=flip, extra=phone, key=key, mouth=.3 + .7 * syl, smile=-.8, brow=-1.5, eye=1.2, gaze=(1, .3), blush=.8, **q)
def lady(t, x, y, yaw=0, rate=1.1, stepx=.13, dog=.82):
    """leans back, heels in; every pull of the tiny dog jerks her along to the left"""
    pu = (t * rate) % 1; n = int(t * rate); e = ease(pu / .3); lx = x - stepx * (n + e); j = math.exp(-pu * 5.5) * ease(pu / .06); hop = math.sin(math.pi * min(1, pu / .3)); bb = 5 - 2.5 * hop
    hd = person('lady', lx, y, 1.68, flip=True, lean=-25 + 27 * j, head=20 - 34 * j + 3 * wave(t, 2.2), bob=bb, armF=70 + 12 * j, elbF=-22 + 20 * j, armB=64 + 14 * j, elbB=-20 + 18 * j, **foot('F', 18 - 3 * hop, 3 * hop, bb, -16), **foot('B', -1 + 5 * hop, 5 * hop, bb, 4), brow=1.5, eye=1.08 + .3 * j, mouth=.3 + .7 * j, smile=-.6, blush=.5, gaze=(1.2, .8), breath=.6 * j)
    F = Fig('dog'); dx = lx - dog - .05 * j; c = terrier(F, 0, 0, t * 3.4, True); F.build('dog', (dx, y - .05, .012 * abs(wave(t, 3.4))), 1.7, tilt=5 * j)
    rod('leash', at((hd @ [0, 0, 1])[:2], lx, y, .0168, .13), at(c, dx, y - .05, .017, .08), .007, (.6, .04, .05))
def tall(t, x, y, flip=True, off=0, deep=1):
    """pecks at the ground like a pigeon, looks round in snaps"""
    u = t + off; pk = pop(u, .35, .14, .08, .16) + pop(u, .85, .14, .08, .18) + pop(u, 2.3, .14, .08, .18); hs = snap(u, 1.35, .1) - 1.7 * snap(u, 1.7, .1) + .7 * snap(u, 2.1, .1)
    person('tall', x, y, 2.0, 6, flip=flip, lean=3 + 50 * deep * pk, head=2 + 30 * pk + 13 * hs, bob=5 * pk, wob=1 + .8 * pk, ph=t * 7, armF=4 - 40 * pk, armB=-4 - 44 * pk, gaze=(1, 0))
def feather(x, y, z, r, s=.42, key='feather'):
    F = Fig(key); m = Rot(r); F.draw(M('fea', [(-9, 0), (-5, -2.6), (3, -3), (9, -.6), (4, 2.2), (-4, 2)], lambda a, b: mix('#8b97b9', '#dfe5f4', min(1, max(0, (a + 9) / 16))), puff=.8, rings=2), m)
    F.draw(M('feq', [(-13, -.4), (6, -.5), (6, .1), (-13, .5)], '#f3f0ea', puff=.2, rings=1), m, decal=True); F.build(key, (x, y, z), s)
