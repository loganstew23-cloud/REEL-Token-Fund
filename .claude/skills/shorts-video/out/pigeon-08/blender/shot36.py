"""36: "So I gave Gary the big ass wings" (T0 56.17). Close on Gary, his jacket swells and ticks; on 'big' (1.23) GIANT wings burst out of it, the camera jumps back, he takes off, laughs, the briefcase falls, everybody up there makes room"""
from kit_r5 import *
T0 = 56.1667; TB = 1.23
def draw(t):
    b = clamp((t - TB) / .20); pop = 1 - (1 - b) ** 3; ring_ = pop * math.exp(-5 * max(0, t - TB - .15)) * math.cos(22 * (t - TB - .15)); fly = max(0, t - 1.70); z = .45 * fly + .75 * fly * fly; flap = 1.15 * pop + .16 * ring_ - 1.0 * ease((t - 1.62) / .18) + 1.0 * ease((t - 1.84) / .26) - .95 * ease((t - 2.16) / .2); flap = flap if b else 0
    bul = clamp((t - .30) / .9) * (1 - pop); tick = bul * wave(t, 9 + 5 * t); look = snap(t, .52) - snap(t, .92); laugh = snap(t, 1.42, .16); joy = ease((t - 1.5) / .3)
    sq = -4 * ss(1.0, 1.22, t) * (1 - pop) - 5 * ease((t - 1.5) / .12) * (1 - ease((t - 1.66) / .10))
    ha = abs(wave(t, 4.2)) * laugh
    hands = ((8 + 6 * joy + .6 * tick, 28 + 26 * joy, 62 + 62 * joy - 5 * pop * (1 - joy)), (8 + 6 * joy, -28 - 24 * joy, 60 + 66 * joy)); k_ = 9 * wave(t, 1.6) * joy
    def g(F):
        o = person(F, 'gary', **(dict(hip=(0, 0, 62.4 + sq + .5 * tick), lean=4 + 5 * bul - 10 * pop * (1 - joy) - 2 * joy, twist=2.2 * tick, head=(-44 * look * (1) + 5 * laugh * wave(t, .9), 4 * (1 - pop) - 13 * laugh - 4 * ha, 6 * look + 4 * laugh * wave(t, 1.3)), hands=hands, palm=((0, -1 + joy, -joy - .001), (0, 1 - joy, -joy - .001)), grip=(.45 - .4 * joy, .9 * (1 - joy)), feet=((-6 * joy + k_, 9, 0, 28 * joy), (-6 * joy - k_, -9, 0, 28 * joy)), lid=.10 * (1 - pop) + .15 * laugh + .85 * blink(t, .36), brow=.6 + .4 * pop, smile=-.35 + .35 * snap(t, .6) + 1.0 * laugh, open=(.55 * pop * (1 - laugh)) + laugh * (.55 + .35 * ha), round=.6 * pop * (1 - laugh), st=.24) | dress('gary'))); extra(F, 'gary', o)
        if b > 0: wings(F, o['torso'], .5 + 3.3 * pop + .25 * ring_, flap)
        else:                                                              # something wants out of the jacket
            for s in (1, -1):
                F.blob((-13 - 5 * bul, s * (11 + 3 * bul), 34 + 2 * tick * s), (7 + 7 * bul, 8 + 5 * bul + 1.5 * tick * s, 11 + 6 * bul), '#8a8f9c', 3, .06, o['torso'], seed=4)
                for j in range(3): u = ss(.45 + .15 * j, .9 + .1 * j, t); u > .05 and F.tube([ap(o['torso'], p) for p in ((-10, s * (13 + 2 * j), 40 + 3 * j), (-12, s * (22 + 7 * u), 47 + 5 * j + 3 * u), (-13, s * (24 + 15 * u - 2 * j), 50 + 7 * j + 2 * tick))], (1.6, 2.8, .4), '#ffffff', 7, .3, side=(1, 0, 0), seed=j)
    put('gary', g, 0, 2.6 - .55 * ease((t - 1.7) / .7), z, -90 + 5 * wave(t, .3) * joy)
    # briefcase: slips from the hand at 1.5, hits the street, tips over
    s0 = t - 1.50; h = .33 if s0 < 0 else max(0, .33 - 4.9 * s0 * s0); g0 = math.sqrt(.33 / 4.9); a = 0 if s0 < g0 else min(82, 700 * (s0 - g0) ** 2)
    if s0 < 0: H = A3(hands[1]) + [0, 0, 2]; put('case', lambda F: briefcase(F, Tr(*H) @ Rz(6)), 0, 2.6, 0, -90)
    else: put('case', lambda F: (setattr(F, 'M', Tr(0, 4.5, 0) @ Rx(-a) @ Tr(0, -4.5, 28)), briefcase(F, np.eye(4)))[0], -.29, 2.52, h, -84 + 130 * min(s0, .42))
    for i in range(34):                                                    # white feathers blown out by the burst
        q = np.random.RandomState(i + 7); s = t - TB
        if s > 0: an, v, w, y = q.uniform(-.2, 3.35), q.uniform(.6, 2.0), q.uniform(-1, 1), q.uniform(-.5, .6); r = v * (1 - math.exp(-3.5 * s)); put('fe%d' % i, lambda F: pfeather(F, Rz(200 * w * s + 40 * i) @ Ry(50 * math.sin(4 * s + i)) @ Rx(60 + 50 * math.sin(5 * s + 2 * i)), q.uniform(.6, 1.3), '#ffffff', '#dfe6f4'), r * math.cos(an), 2.72 + (.4 + .5 * y) * r, max(.03, 1.05 + r * math.sin(an) - .28 * s * s))
    if t > 1.0:
        for w, x, y, zz, p in (('gran', -1.9, 8.5, 4.9, .1), ('cop', 2.1, 9.5, 4.2, .4), ('teen', .5, 11, 7.0, .7), ('tourist', -.9, 12, 8.6, .25)): flyer_(t, w, x + .15 * wave(t, .5, p), y, zz, -90 + 24 * (1 if x < 0 else -1), p=p, st=.6)
    for i, (x, z_, r) in enumerate(((7.6, 27, 150), (4.6, 30.5, 105))): put('moon%d' % i, lambda F: moon(F, (0, 0, 0), r), x, 34, z_, -90)
def cam(t): k = ease((t - TB + .02) / .22); up = ease((t - 1.72) / .68); aim((.10 - .10 * k, .60 - 1.20 * k, 1.30 - .78 * k), (.02, 2.6, 1.27 + .22 * k + .42 * up), 74 - 32 * k - 1.0 * up, None)
if __name__ == '__main__': import world as W; W.run(36, draw, cam, place='street')
