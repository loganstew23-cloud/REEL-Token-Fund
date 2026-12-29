"""31: Judge threw his dress at me and quit. (T0 59.75, 1.83 s). Vest, loud boxer shorts, socks: he throws the robe ('threw' .37), it lands over the hero (.67), he waves and walks off; the hero's head pops out on 'quit' (1.35)"""
from world import *; from kit_r5 import *
T0 = 59.75; HX, HY = .27, 1.40; JX, JYY = -.17, 2.50; T1, LD, TW = .38, .68, .98
def draw(t):
    court(witness=0, desk_=0); put('stand', stand, HX + .26, HY + .27, 0, -90); m = talk(T0 + t)['open']; a = max(0, t - LD); land = t >= LD
    turn = ease((t - TW + .12) / .28); go = max(0, t - TW); v = .62; ph = go * v / (stride(24) / 100) + .18; w = walk(ph, 24); g = ease((t - TW) / .16); base = dict(feet=((0, 10, 0, 0), (0, -10, 0, 0)), hip=(0, 0, 62.5), lean=2, twist=0)
    wq = pose(w); kw = dict(feet=tuple(tuple((1 - g) * A3(c) + g * A3(d)) for c, d in zip(base['feet'], wq['feet'])), hip=(0, 0, 62.5 * (1 - g) + wq['hip'][2] * g))
    th = ease((t - .22) / .17); wind = ease(t / .2) * (1 - th); rec = ease((t - .55) / .25); wv = ease((t - .88) / .2)
    hr = A3((14, -33 - 3 * wind, 146 + 3 * wave(t, 2))) * (1 - th) ** 2 + A3((44, -44, 150)) * 2 * th * (1 - th) + A3((44, -6, 98)) * th * th; hr = hr * (1 - rec) + A3(swing(w, 1, 14, 60)) * rec + A3((12, -20, 4)) * 4 * rec * (1 - rec)
    hl = A3((12, 30, 60)) * (1 - wv) + A3((-13 + 9 * wave(t, 2.6), 40, 142)) * wv
    def f(F):
        k2 = kw | dict(lean=2 - 6 * wind + 10 * th * (1 - rec) + 1 * g, twist=-20 * wind + 26 * th * (1 - rec) + wq['twist'] * g); o = person(F, 'judge31', **k2, hands=(tuple(hl), tuple(hr)), palm=((.3, 1, 0) if wv > .2 else None, (1, .2, 0) if t < .5 else None), grip=(.4 - .35 * wv, .7 if t < T1 else .25), elbow=((-.3, 1, -.5), (-.3, -1, -.3)), head=(-8 * wind + 4 - 4 * g - 40 * 0 + 62 * turn * (1 - .3 * ease((t - 1.6) / .2)), 2, 4 * wave(t, .8)), lid=.34 + .9 * blink(t, .72, 1.5), brow=-.3 + .4 * turn, smile=-.4 + 1.2 * turn, st=.26); undies(F, o, k2)
    yaw = -78 - 92 * turn; c, s = math.cos(math.radians(-172)), math.sin(math.radians(-172)); put('judge', f, JX + go * v * c, JYY + go * v * s * -.6, 0, yaw)
    # robe: hangs from his fist, flies, lies over the hero
    if t < T1:
        hw = A3((JX, JYY, 0)) + .01 * (Rz(yaw)[:3, :3] @ hr); put('robe', lambda F: fly_robe(F, .10 + .5 * t, .9), hw[0], hw[1] - .02 + .06 * wind, hw[2] - .23, -90, tilt=-84 + 16 * wind + 60 * th, roll=6 * wave(t, 2))
    elif not land:
        u = (t - T1) / (LD - T1); p0 = A3((JX + .06, JYY - .50, 1.22)); p1 = A3((HX, HY, 1.43)); p = p0 + (p1 - p0) * u + A3((0, 0, .9 * u * (1 - u))); put('robe', lambda F: fly_robe(F, u, 1 - .12 * u), *p, -90 + 25 * math.sin(3.1 * u), tilt=-50 + 55 * u, roll=18 * math.sin(5 * u))
    sq = math.exp(-9 * a) * math.cos(20 * a) * land; pop = snap(t, 1.26, .12); wig = land * (1 - pop)
    def h(F):
        yw = -6 - 60 * snap(t, .10) * (1 - snap(t, .56)) + 58 * snap(t, 1.40) * 0 + 16 * pop
        if not land or pop > 0: hero(F, .5, z=-6 * max(0, sq), pitch=-3 - 6 * snap(t, .5) * (not land), head=(yw - 70 * snap(t, 1.52) * (1 - snap(t, 1.74)), -5 * m - 14 * snap(t, .5) * (not land), 10 * pop * (1 - snap(t, 1.52))), hx=(0, -26 * (1 - pop) * land), lid=.36 - .24 * snap(t, .48) * (not land) + .9 * blink(t, 1.45, 1.6), st=.045, open=m)
        if land: _M = F.M; F.M = _M @ Rx(5 * wig * wave(t, 3.1)) @ Ry(6 * wig * wave(t, 2.3) - 5 * m * wig); drape(F, pop, max(-.4, sq)); F.M = _M
    put('hero', h, HX, HY, .935, -86)
    stander(t, 'bailiff', .62, 2.62, -118, st=.42, p=.3, head=(-52 * snap(t, .5, .25), 3, 0), lid=.2 + .7 * snap(t, .55, .2), brow=.5)
def cam(t): k = t / 1.83; aim((.13 - .04 * k, -.14 + .06 * k, 1.28), (.0, 2.2, .985), 52 + 2 * k, 1.9, 7)
if __name__ == '__main__': import world as W; W.run(31, draw, cam, fill=(1.7, -32, 26))
