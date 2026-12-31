"""42: It was Kevin (T0 62.50). At the restaurant door the red helmet goes up over his head: KEVIN. Flat helmet hair, one cowlick pops up; on 'Kevin' (.46) the camera snaps to his sleepy face, he chews on one of our fries"""
from kit_r6 import *
T0 = 62.5; X, Y, Z = 0, 2.45, .54
def cam(t):
    k = snap(t, .44, .13); d = t * .02; aim((.10 - .06 * k, .62 + 1.17 * k + d, 1.10 - .06 * k), (.012 * k, Y, 1.10 - .118 * k), 104 - 28 * k, (1.62 - 1.17 * k), 9)
def face(F, t):
    up = ease(t / .20); sh = boing(t, .24, 5.5, 7); lift = 1.05 + 2.0 * up + .10 * boing(t, .2, 4, 6); zoom = t > .5; chew = .5 + .5 * math.sin(2 * math.pi * 3.1 * t); slow = ease((t - .74) / .12) * (1 - ease((t - .90) / .13))
    HX = .42 * 15.5; hz = 47 + (lift - 1.05) * 15.5; a = lambda q: dict(to=(24 + HX - 2, 22.5 * q, hz), dirn=(.12, .12 * -q, 1), l=(40, 44), grip=.35, pole=(-.2, q, -.25), n=4)
    lid = key(t, (.06, .97), (.30, .80), (.42, .50)) + .42 * slow
    o = bird(F, 'kevin', arms=(a(1), a(-1)) if t < .52 else (None, None), hair=.05 + .95 * snap(t, .26, .10) + .30 * boing(t, .36, 6, 5), head=(0 + 9 * sh, -1 + 3 * chew * .6, 9 * sh + 5 * snap(t, .5, .15)), hx=(0, .25 * chew), lid=lid, open=.10 + .10 * chew * (t > .3), gaze=(0, 0), st=.045 if t < .46 else .038, puff=1.12 + .015 * wave(t, .8))
    if t < .52: helmet(F, o['head'] @ Tr(0, 0, lift) @ Ry(-14 * up))
    m = o['head'] @ Tr(.55, 0, -.16) @ Ry(3.2 + 2.0 * chew) @ Tr(-.55, 0, .16); fry(F, m @ Tr(1.34, .10, -.185) @ Rz(24) @ Ry(7 + 7 * chew), 1.42 - .30 * ease((t - .5) / .55), .085)
    for i in range(3):                                                        # crumbs jump off the fry
        u = (t * 1.7 + i / 3) % 1; q = np.random.RandomState(i + int(t * 1.7 + i / 3) * 7); 0 < u < .7 and t > .3 and F.blob(ap(m, (2.0, .2 + .3 * q.rand(), -.25)) + [3 * u, q.uniform(-3, 3) * u, 4 * u - 26 * u * u], (.28, .24, .24), '#ffd67a', 1, .1)
def draw(t):
    put('dbag', lambda F: dbag(F), X, Y + .02, 0, -90); put('door', gdoor, X + .36, 4.3, 0, 90); put('kev', lambda F: face(F, t), X, Y, Z, -90 + 4)
if __name__ == '__main__': W.run(42, draw, cam, fill=(1.7, -30, 22))
