"""Beats 7-14: the crew (7-11), the king wakes up (11-14)."""
from show import *
def ez(t): t = min(1, max(0, t)); return smooth(t ** .8)                                      # no jerk at the start, soft landing on the beat
def keyed(b, keys, snap=.5):
    """keys [(beat, pose[, snap])]: moves in the last `snap` beats, lands ON the beat, holds."""
    for (b0, p0, *_), (b1, p1, *q) in zip(keys, keys[1:]):
        if b < b1: d = min(q[0] if q else snap, b1 - b0); return mix(p0, p1, ez((b - b1 + d) / d))
    return keys[-1][1]
# ---- the crew, arms crossed all the time
def cross(dz=0., **k): x = dict(X_); x.update(hl=V(-.20, -.47, -.27 + dz), hr=V(.20, -.42, -.13 + dz)); return P(**x, **k)
def ROCK(s, up=0.):   # weight on one leg, other heel up, chest twisted against it, chin down
    fl, fr = (.23, 0, 0, 24, 0), (-.23, 0, 0, -24, 0); a = (-.21, -.05, 0, -8, 24); c = (.21, -.05, 0, 8, 24)
    return cross(hip=(.12 * s, 0, -.10 + up), hroll=9 * s, lean=1, side=-13 * s, cyaw=20 * s, head=(-15 * s, 4, 7 * s), fl=fl if s > 0 else c, fr=a if s > 0 else fr)
def LOW(s): return cross(-.07 if s < 0 else 0, hip=(-.13 * s, 0, -.17), hroll=-9 * s, side=25 * s, lean=-5, cyaw=13 * s, head=(-15 * s, 4, -13 * s), fl=(.29, 0, 0, 28, 0), fr=(-.29, 0, 0, -28, 0))
TALL = cross(.03, hip=(0, 0, -.03), lean=-7, head=(0, -5, 0), fl=(.29, 0, 0, 28, 0), fr=(-.29, 0, 0, -28, 0))
def pop(p, b, k=1.):   # what every beat does to every pose: knees drop, chin down, crossed arms jerk up; half beat = small echo
    n = pul(b) + .35 * pul(b + .5, 7) * (1 - pul(b)); d = V(0, 0, .035 * n); return merge(p, hip=p['hip'] - V(0, 0, .09 * n * k), head=p['head'] + V(0, 12 * n * k, 0), lean=p['lean'] - 5 * n * k, hl=p['hl'] + d, hr=p['hr'] + d)
def rock(b): k = [(q, ROCK(1 if q % 2 else -1)) for q in range(5, 13)]; return pop(keyed(b, k, .55), b)
CREW = ((-.84, -.35), (0, -1.25), (1.08, -.32))
def crew(S, b, u):
    S.moose(m_sit(b), TH); [S.fish(i, rock(b), p, yaw) for i, (p, yaw) in enumerate(zip(CREW, (4, -6, -12)))]
    S.floppers('crew', 16, 5, keep=[(0, -.8, 1.75), (-.6, -3.6, 1.6)], y=(-2.2, 1.7)); S.W.key.data.energy = 520
    return (-.85 + .1 * u, -5.15 + .14 * u, .5), (-.05, -.9, 1.15), 32
LINE = ((2.42, .5), (1.05, -.55), (-.17, -1.6)); ORD = (.5, .25, 0)
def lean(S, b, u):
    S.moose(m_sit(b), TH)
    for i, p in enumerate(LINE): S.fish(i, pop(keyed(b, [(8, TALL), (9 + ORD[i], LOW(1), .3), (10, LOW(-1), .42), (11, LOW(1), .3)]), b, .75), p, -22)
    S.floppers('lean', 14, 8, keep=[(2.42, .5, 1.), (1.05, -.55, 1.), (-.17, -1.6, 1.), (-.8, -3.4, 1.5)], y=(-1.8, 1.9)); S.W.key.data.energy = 520
    return (-1.3, -4.75 + .1 * u, .75), (.71, -.4, 1.2), 35.5, 1.5
# ---- the king
def king(S, b, u):
    n = pul(b); s = m_sit(b); tap = max(pul(b), .6 * pul(b + .5, 7)); s = merge(s, side=-11, cl=.1 + .8 * tap, cr=1.35, hl=(.64, -.44, -.59 + .05 * tap), fr=(-.3, -.62, 0, -16, -24 * (1 - tap)), head=(-6, 4 + 16 * n, -15 + 3 * n), hr=(-.25, -.43, .05 - .05 * n), er=(-.55, .1, -1))
    glas = merge(s, side=-2, cyaw=0, lean=0, head=(4, -5, 0), hr=(-.40, -.50, .42), cr=.45, er=(-.8, -.1, -1)); pk = m_perk(b)
    p = s if b < 12.45 else mix(s, glas, ez((b - 12.45) / .55)) if b < 13.4 else mix(glas, pk, ez((b - 13.4) / .55))
    S.moose(p, TH, jaw=.9 * ez((b - 12.7) / .3), glasses=1 + .45 * ez((b - 11.75) / .25) * (1 - ez((b - 12.75) / .25)))   # they slip on the nod of 12, the finger push of 13 puts them back
    S.punch = 1.3 if b > 12.8 else 1.
    z = ez((b - 12.4) / .6); return (-1.0 + .4 * z, -1.9 + .7 * z, 3.0 - .2 * z), (-.13 + .10 * z, 3.4, 2.5 + .3 * z), 38 + 6 * z
SHOTS = [(7, 9, crew), (9, 11, lean), (11, 14, king)]
