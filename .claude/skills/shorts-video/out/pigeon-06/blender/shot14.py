"""14: Then they call my ass up. (T0 26.67) hero nibbles a crust on the desk; 'call' .43 everybody's head whips round; .80 the light hits him; 'ass' 1.07 a crust falls out of his feathers"""
from world import *; from kit_r3 import *
T0 = 26.67; H = (0, 1.55, .74); CALL = .43; LIT = .80; DROP = 1.07
def crowd(t):
    c = snap(t, CALL, .13); w = 1 - c; eyes = -.06 * c; kw = dict(st=.36)
    def hd(x, y, yaw, a, p=0, z=8): b = snap(t, CALL + p, .13); return tuple(mix3(a, (look(x, y, yaw, 0, .6), z, 0), b))
    lid = lambda p, a=.10: a * (1 - snap(t, CALL + p)) + .9 * blink(t, 1.45 + 2 * p)
    fist = 3 * wave(t, 3.2) * w
    stander(t, 'blue', -.74, 2.95, 5, hands=((25 + fist, 8, 98), None), grip=(.9, .4), head=hd(-.74, 2.95, 5, (0, 3 + fist, 0)), lid=lid(0), brow=-.7 * w + .4 * c, p=.2, **kw)
    stander(t, 'orange', -.02, 3.02, 182, hands=(None, (24 - fist, -9, 100)), grip=(.4, .9), head=hd(-.02, 3.02, 182, (0, 3 - fist, 0), .02), lid=lid(.02), brow=-.7 * w + .4 * c, p=.6, **kw)
    stander(t, 'bailiff', .50, 3.05, -100, head=hd(.50, 3.05, -100, (25, -14, 8), .05, 6), lid=mix3((.85,), (.05,), snap(t, CALL + .05))[0], brow=.5 * c, **kw)
    stander(t, 'typist', .98, 2.8, -60, hands=((22, 12, 104), (24, -9, 108)), head=hd(.98, 2.8, -60, (-10, 24, 6), .03), lid=lid(.03, .35), brow=.6 * c, f=lambda F, o: nails(F, o), **kw)
    court(y=4.75, witness=0, desk_=0); q = snap(t, CALL, .13); put('blk', lambda F: block(F, (0, 0, 0)), .30, 4.68, 1.58)
    judge(t, y=4.75, st=.36, up=.25 * q, lean=mix3((8,), (16,), q)[0], hands=((36, 19, 63), mix3((38, -18, 72), (48, -14, 88), q)), head=mix3((22, 16, 10), (0, 14, 0), q), lid=.75 - .5 * q, brow=-.7 * q, f=lambda F, o: hammer(F, Tr(*o['hold'][1]) @ Rz(12) @ Ry(-30 + 22 * q)))
def draw(t):
    spot(snap(t, LIT, .05)); crowd(t); m = talk(T0 + t)['open']; put('desk', lambda F: desk(F, 130, 56), 0, 1.60, 0, -90)
    fr = snap(t, CALL + .10); nib = (1 - fr) * max(0, wave(t, 4.2)); dn = snap(t, 1.34) - snap(t, 1.62); sq = snap(t, LIT, .06) * (1 - ease((t - 1.02) / .1)); sh = bump(t, DROP - .06, .06, .16); yaw = 40 * (1 - snap(t, .62)) + 24 * dn
    def h(F):
        o = hero(F, .56, z=-3.5 * sq + 1.2 * sh, pitch=2 - 3 * sq + 4 * sh, puff=1 + .06 * sh, head=(yaw, 16 * nib + 2 + 24 * dn, 3 * sh * wave(t, 9)), hx=(-4 * sq + 2 * nib + 3 * dn, -6 * sq - 2 * nib - 4 * dn), lid=clamp(.36 - .34 * (snap(t, CALL + .10) - snap(t, 1.02)) - .2 * (snap(t, 1.60)) + .8 * blink(t, 1.34)), gaze=(0, 0), st=.045, open=max(m, .28 * nib), wings=(-14 + 30 * sh, -20) if sh > .05 else None); crumbs(F, o['body'])
        u = t - DROP                                                       # the crust: slips from under his left wing, bounces on the desk, lies there
        if u > -.02:
            z0, zf = 20, 3.2; T = math.sqrt(2 * (z0 - zf) / 700); v = max(0, u)
            if v < T: z, a, x = z0 - 350 * v * v, v / T * 200, 11 + 22 * v
            else: w = v - T; z, a, x = zf + max(0, 95 * w - 350 * w * w), 200 - 20 * ease(w / .27), 11 + 22 * T + 14 * min(w, .27)
            crust(F, Tr(x + 1, 13.5 + 8 * min(v, .5), z) @ Rz(50 + 130 * min(v, .45)) @ Ry(a), .9); fly(F, u, (11, 13, 20), 12, 3, 26, 30, (.4, 1.0), .6)
    put('hero', h, *H, -84)
def cam(t): k = ease(t / 1.83); aim((.02 - .06 * k, .11 + .10 * k, 1.58), (.01, 1.55, 1.175 - .01 * k), 65 + 4 * k, 1.75, 6)
if __name__ == '__main__': import world as W; W.run(14, draw, cam, props=spot_setup)
