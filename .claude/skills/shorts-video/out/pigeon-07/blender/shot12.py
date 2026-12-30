"""12: So they gave me a chair that spin (T0 21.58, 2.00 s). A red swivel chair rolls in under a spotlight, he hops on from the desk, SPINS on 'spin' (1.30); the office behind presents and claps"""
from kit_r2 import *
T0 = 21.58; CX, CY = .06, 1.62; UP = 14; SEAT_ = (48 + UP) / 100; SP = 1.30
def turn(t): u = max(0, t - SP); return 360 * 2.1 * (u * u / .24 if u < .12 else u - .06)
def draw(t):
    m = talk(T0 + t)['open']; floor(); back('wall', 4.6); side(1, 2.6, y=2.5); side(-1, 2.6, y=2.5); beam(CX, CY)
    r = ease((t + .12) / .62); cx = CX + 1.05 * (1 - r) ** 1.3; roll = -260 * (1 - r); hop = clamp((t - .66) / .24); sit = snap(t, .88, .10) - snap(t, .98, .14); a = turn(t); land = 5 * sit
    put('chair', lambda F: swivel(F, a + roll + 6 * wave(t, 3) * sit, '#e0342e', 1.0, UP - 3 * sit), cx, CY, -.02, -90)
    x0, z0 = -.47, .60; off = .10 * snap(t, SP - .12, .12); x = x0 + (CX - x0) * hop; z = z0 + (SEAT_ - z0) * hop + .26 * 4 * hop * (1 - hop) - .03 * sit; crouch = snap(t, .54, .1) - snap(t, .66, .05); fl = snap(t, .64, .06) - snap(t, .88, .08); sp = snap(t, SP + .04, .16)
    w = 35 + 45 * wave(t, 7) if fl > .02 else 0; wings = (w * fl - 60 * (1 - fl), w * fl - 60 * (1 - fl)) if fl > .02 else (-52 + 58 * sp + 5 * wave(t, 5), -52 + 58 * sp - 5 * wave(t, 5)) if sp > .02 else None
    look = 40 * (1 - snap(t, .5)) - 14
    def h(F): hero7(F, .56, z=-6 * crouch - 5 * sit, pitch=10 * crouch + 6 * fl, roll=-6 * sp, head=(look * (1 - sp), 12 * crouch + 8 * (1 - snap(t, .5)) - 6 * m, 7 * sp), hx=(4 * crouch, -6 * crouch - 3 * sit), wings=wings, sw=(26 * wave(t, 2.2) * fl) + 34 * sp, lid=.36 - .28 * snap(t, .22) + .28 * snap(t, .95) + .9 * blink(t, .48, 1.08), tail=22 * hop + 38 * sp, open=m, st=.05)
    yw = -62 * (1 - hop) - 90 * hop + a; put('hero', h, x + off * math.cos(math.radians(yw)), CY + off * math.sin(math.radians(yw)), z, yw)
    put('box', lambda F: desk(F, 46, 46, 60), x0 - .04, CY, 0, -90)
    cl = 5 * abs(wave(t, 2.6)); on = snap(t, SP, .15)
    stander(t, 'boss', -.62, 2.75, -72, st=.32, hands=((24, 36, 92 + 4 * on), (30, -14, 88)), palm=((0, -.4, 1), (0, .4, 1)), grip=(.1, .1), smile=.9, twist=10, head=(18, 8, 0))
    stander(t, 'hr', .74, 2.8, -112, st=.32, p=.4, hands=((30, 4 + cl * on, 92 + 8 * on), (30, -4 - cl * on, 92 + 8 * on)), palm=((0, -1, 0), (0, 1, 0)), smile=1, head=(-14, 10, 5 * wave(t, 1.1)))
    for i, (who, x_, y_) in enumerate((('gran', -.98, 3.35), ('bigman', -.10, 3.45), ('water', .42, 3.3), ('poopman', 1.12, 3.4))):
        c = 5 * abs(wave(t, 2.2 + .25 * i, .2 * i)) * on; stander(t, who, x_, y_, -90 - 16 * x_, st=.42, p=.3 * i, name='p%d' % i, hands=((28, 4 + c, 90 + 10 * on), (28, -4 - c, 90 + 10 * on)), palm=((0, -1, 0), (0, 1, 0)), smile=.8, head=(3 * wave(t, .4, .2 * i), 6 + 5 * on * abs(wave(t, 1.2, .2 * i)), 8 * wave(t, .8, .25 * i)))
def cam(t): k = t / 2.0; aim((-.12 + .14 * k, -.12 + .10 * k, 1.12), (-.02 + .06 * k, 1.8, .80), 49 + 4 * k, 1.75, 6)
if __name__ == '__main__': import world as W; W.run(12, draw, cam, fill=(.95, -32, 26), strength=.36, sun=(.3, 52, -35), props=lambda: spot(CX, CY, e=420))
