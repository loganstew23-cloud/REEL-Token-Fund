"""Helpers of agent r6 (shots 29-33): the painted mayor with a wing that wipes, splat on his face, a bird on his hat."""
from world import *
from clay import _pf
from p3_r1 import ramp
WIPE = ((.36, -.62, .24), (.84, .62, .80))                                  # a bit bigger than in the brief so the blue reads
HAT_K = .073
def hatm(HM, tip=0): return HM @ Tr(-.16, 0, .80) @ Ry(-7 + tip)
def wingarm(F, B, r1, r2, nrm, s=-1, spread=1.0, ln=1.0):
    """wing as an arm: shoulder of B (pigeon()['body']) -> elbow r1 -> r2 (bird units in B); nrm = side the feathers show flat; feathers fan out past r2"""
    g, d, d2 = '#8f9bb8', '#5d6884', '#454e68'; r0 = A3((9, 14 * s, 8)); r1, r2 = A3(r1), A3(r2); n = unit(nrm); F.tube([r0, (r0 + r1) / 2 + [0, 1.0 * s, 0], r1, (r1 + r2) / 2, r2], (7.5, 7.2, 6.4, 5.4, 4.2), d, 8, .8, B, seed=4)
    u = unit(r2 - r1); u = unit(u - n * (u @ n)); v = np.cross(n, u)
    for j in range(9):
        q = j / 8; a = math.radians((-46 + 74 * q) * spread); b = r1 + (r2 - r1) * (.30 + .70 * min(1, q * 1.6)); w = u * math.cos(a) + v * math.sin(a); l = (15 + 9 * math.sin(math.pi * min(1, .25 + .75 * q))) * ln
        F.tube([b, b + w * l * .55 + n * .8, b + w * l], (4.0, 4.6, 1.9), (d2, d, mix(d, '#ffffff', .15))[j % 3], 7, .36, B, seed=j, side=n)
def boss(F, wipe=0, wing=None, sp=None, tip=0, hatz=0, **k):
    """painted mayor. wipe 0..1 = the clean patch grows; wing = dict(r1, r2, nrm) replaces the folded right wing; sp = dict(k, drip) splat on his brow. Returns pigeon() dict + hat"""
    i0 = len(F.P); o = pigeon(F, .5, **(dict(lid=.36, st=.045) | k))
    if wing: del F.P[i0 + 21:i0 + 25]; wingarm(F, o['body'], **wing)
    if k.get('head', (0, 0, 0))[1] < -4: F.blob((-.30, 0, -1.30), (.95, .89, .62), '#22a07f', 3, .02, o['head'], seed=3)      # closes the gap under the head when he looks up
    sash(F, o['body']); o['hat'] = hatm(o['head'], tip) @ Tr(0, 0, hatz); top_hat(F, o['hat'], HAT_K)
    stone(F, i0, 1, [(WIPE[0], tuple(max(.01, wipe) * r for r in WIPE[1]))] if wipe > .02 else None)
    if sp: splat(F, o['head'], _pf(0, 10), sp.get('at', (.78, -.40, .56)), r=sp.get('r', .40), k=sp['k'], drip=sp.get('drip', 1), th=.085, seed=3)
    return o
def onhat(o, x=0, y=0): return ap(o['hat'] @ Sc(HAT_K), (x, y, 13.0))
def kev(t, o, yaw=-58, s=.5, at=None, **k):
    """Kevin stands on the hat of o (= boss at MAYOR_AT), both feet on the tilted hat top"""
    p = wpt(onhat(o), *MAYOR_AT); n = Rz(MAYOR_AT[3])[:3, :3] @ unit(o['hat'][:3, 2]); n = np.linalg.inv(Rz(yaw)[:3, :3]) @ n; fe = [(x, y, z - (x * n[0] + y * n[1]) / n[2]) for x, y, z in k.pop('feet', ((-3, 6, 0), (6, -6, 0)))]; q = p if at is None else at
    return put('kevin', lambda F: kevin(F, s, feet=fe, **(dict(st=.045) | k)), *q, yaw, cast=KEVIN)
FOLD = dict(r1=(-8, -23, 2), r2=(-28, -20, -8), nrm=(0, -1, .1))
def mixwing(a, b, u): return {k: tuple(A3(a[k]) + (A3(b[k]) - A3(a[k])) * u) for k in ('r1', 'r2', 'nrm')}
