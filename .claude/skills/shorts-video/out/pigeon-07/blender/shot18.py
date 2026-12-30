"""18: Boss hollered, "Bold!" (T0 34.00, 1.67 s). The boss leans over the golden report, looks at the plop, takes off her glasses (.40), throws her head up: BOLD (.90), then everybody claps. Hero looks from her to us; Kevin types on at the right"""
from kit_r3 import *
T0 = 34.0; HX, HY, TZ = -.10, 1.66, .74; TOP = TZ + .180; BD = .88; HYAW = -74
def cam(t): d = t / 1.67; k = ease((t - .84) / .14); aim((.04 - .05 * d, -.05, 1.42), (.02, 2.3, 1.19 + .05 * k), 88 + 3 * d + 7 * k * (1 - .5 * ease((t - 1.2) / .3)), 2.2, 7)
def clapper(t, who, x, y, yaw, p, t0=1.18, **k): fan(t, who, x, y, yaw, t0 + .1 * p, 'over', p, st=.36, calm=dict(brow=1, round=.6, smile=-.2, head=(0, 12, 0)), **k)
def draw(t):
    floor(); back('wall', 5.4, band='#8a4fd0'); side(1, 2.6, y=2.4); side(-1, 2.6, y=2.4); T = talk(T0 + t)['open']; say = BD - .02 <= t <= 1.40; m = 0 if say else T
    put('tb', lambda F: longtable(F, 320, 112), 0, 1.92, 0, 90); put('rep', lambda F: report(F, 0, .84), HX + .05, HY, TZ, -90); c, s = math.cos(math.radians(HYAW)), math.sin(math.radians(HYAW))
    put('plop', lambda F: poop(F, (0, 0, 0), .72), .085, HY - .03, TOP)
    ln = ease((t - .02) / .34); lk = ease((t - .22) / .16); tk = ease((t - .34) / .10); off = ease((t - .46) / .16); up = ease((t - BD + .10) / .13); mo = clamp(1.25 * T) if say else 0; sh = wave(t, 5) * up * (1 - ease((t - 1.25) / .2))
    lean = 8 + 20 * ln - 17 * up
    HM = Tr(*ap(Tr(-6, 0, 62) @ Ry(lean), (2.2, 0, 51.5))) @ Ry(8 + 13 * lk - 19 * up) @ Sc(1.95) @ Tr(2.4, 0, 11.2); gl = A3(ap(HM, (11.6, 7.2, -1))); rest = A3((38, 19, 76)); hi = A3((40, 25, 112 + 5 * sh)); lo = A3((38, 27, 104))
    hd = rest * (1 - tk) + gl * tk if off <= 0 else gl * (1 - off) + lo * off; hd = hd * (1 - up) + hi * up; lh = A3((38, -19, 76)) * (1 - up) + A3((22, -36, 150 + 4 * sh)) * up
    def bs(F):
        o = person(F, 'boss', hip=(-6, 0, 62), lean=lean, hands=(tuple(hd), tuple(lh)), palm=((0, 0, -1) if tk < .5 else (.2, -1, 0), (0, 0, -1) if up < .5 else (1, 0, .3)), grip=(.05 if tk < .5 else .8, .05), head=(3 * wave(t, .5) * (1 - up), 8 + 13 * lk - 19 * up - 5 * mo, -5 * ln * (1 - up) + 4 * up), open=mo, round=.35 * mo, smile=1.0 * up if not say else .35, brow=.6 * lk * (1 - up) + (.3 if say else 0) * up, lid=(.12 + .22 * lk * (1 - off)) * (1 - up) + .9 * blink(t, .80), gaze=(0, 0), st=.2)
        boss_extra(F, o, gl=off <= 0)
        if off > 0: p = A3(o['hold'][0]); glasses(F, Tr(*(p + [2.5, -7.0, 4])) @ Rz(-12 * off) @ Rx(24 * up) @ Sc(1.9) @ Tr(-11.5, 0, 1), '#ffffff')
    put('boss', bs, .13, 2.62, 0, -90)
    a = snap(t, .12); b = snap(t, 1.36); j = .035 * math.sin(math.pi * clamp((t - BD - .02) / .18))
    put('hero', lambda F: hero7(F, .5, st=.045, open=m, head=(100 * a * (1 - b) - 12 * b, -16 * a * (1 - b) + 2 * b, 8 * b), hx=(-3 * snap(t, BD) * (1 - b), 0), lid=.36 - .2 * snap(t, BD) * (1 - b) + .9 * blink(t, .55, 1.38), puff=1 + .06 * snap(t, BD) * (1 - b)), -.20, HY + .03, TOP + j, HYAW)
    clapper(t, 'hr', -.62, 3.35, -80, .2); clapper(t, 'water', .70, 3.1, -104, .6); clapper(t, 'chart', -.24, 3.9, -86, .4)
    kevindesk(t, .62, 4.5, -98, h=112, s=.58)
if __name__ == '__main__': import world as W; W.run(18, draw, cam)
