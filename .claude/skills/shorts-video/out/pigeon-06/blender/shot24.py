"""24: Oh, shit. Was that out loud? (T0 47.67, 2.08 s). Push in, his eyes go wide; a whole loaf slides out from under his wing on 'loud'"""
from kit_r4 import *
T0 = 47.67; X, Y = .03, 1.15; L0 = 1.36                                    # loaf starts to slide
def loaf_pose(t):
    """(x sideways out of the wing, z over the rail, tilt) in cm / deg: slides out, tips, drops on the rail, one bounce"""
    u = ease((t - L0) / .20); f = max(0, t - 1.55); z0, zr = 19 - 4 * u, 4.2; z = z0 - 330 * f * f; T = math.sqrt((15 - zr) / 330)
    if f > T: b = f - T; z = zr + 45 * b * (1 - b / .16) if b < .16 else zr
    ti = 26 * u * (1 - ease((f - .04) / .12)); return 3 + 18 * u + 3.5 * ease(f / .3), max(z, zr), ti
def draw(t):
    m = talk(T0 + t)['open']; sh = snap(t, .42, .14); ld = ease((t - L0) / .15); dn = snap(t, 1.66, .10) - snap(t, 1.90, .10); sl = snap(t, 1.05) - snap(t, 1.24)
    put('stand', stand, X + .06, Y + .27, 0, -90)
    with slide(.31, .75):
        put('bench', bench_, 0, BY, 0, -90); put('throne', throne, 0, BY + .55, .98, -90); judge(t, up=.2 + .1 * t, st=.35, lean=10 + 5 * t, head=(4, 8, 6 * ease((t - 1.5) / .3)), lid=.12 + .9 * blink(t, .9), brow=.4)
        stander(t, 'blue', -.76, BY - .62, -68, st=.35, p=.4, head=(8, 3, -9 * ease((t - 1.6) / .25)), lid=.02 + .9 * blink(t, .35, 1.3), brow=.9)
        stander(t, 'bailiff', .28, BY - .60, -104, st=.35, p=1.2, head=(4, 4, 10 * ease((t - 1.7) / .25)), lid=.02 + .9 * blink(t, .7, 1.5), brow=.6)
    def h(F):
        o = hero(F, .5, pitch=-3 * sh, roll=-3 * ld * (1 - dn), head=(4 - 20 * dn + 12 * sl, 3 - 7 * m - 5 * sh + 24 * dn, -4 * sl - 6 * dn), hx=(-3 * sh + 3 * dn, 3 * sh - 2 * dn), lid=.36 - .50 * sh + 1.1 * blink(t, .42, 1.9), gaze=(0, -.5 * dn), st=.045, open=m)
        crumbs(F, o['body'], 7)
        if t > L0 - .02:
            x, z, ti = loaf_pose(t); loaf(F, Tr(3.5 - 1.5 * ld, -x, z) @ Rz(-90) @ Ry(ti) , .80)
            q = np.random.RandomState(4); w = t - 1.74
            if 0 < w < .4: [F.blob((q.uniform(0, 7), -24 + q.uniform(-12, 12), 3 + q.uniform(25, 60) * w - 200 * w * w), (.5, .45, .4), '#e8b25a', 1, .15, seed=i) for i in range(9)]
    put('hero', h, X, Y, .935, -86)
def cam(t): k = ease(t / 1.35); d = t / 2.08; aim((.03 - .03 * d, -.22 + .20 * k + .03 * d, 1.42), (-.025 * k, 1.15, 1.262 - .004 * k), 64 + 10 * k, 1.27 - .2 * k, 7)
if __name__ == '__main__': import world as W; W.run(24, draw, cam, fill=(1.8, -32, 26))
