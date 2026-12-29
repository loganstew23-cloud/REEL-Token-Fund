"""07: One of them lose, he holler, "Objection." (T0 12.75, 2.42 s). A slap takes orange's toupee off, he jumps on the table and yells OBJECTION (1.49)"""
from kit_r1 import *
T0 = 12.75; SLAP = .30; J0, J1 = .92, 1.22; SAY = 1.47
bald = lambda F, M: None
def cam(t):
    a = ease((t - J0) / .32); z = ease((t - SAY + .04) / .14); d = t / 2.42; l = mixp((.10, -.10, 1.42), (.02, -.08, 1.40), a); at = mixp((.08, 1.9, 1.32), (.02, 1.75, 1.80), a); at = mixp(at, (-.01, 1.6, 2.00), z); aim(l, at, 54 - 10 * a + 72 * z + 3 * d, 1.9 - .15 * a, 8)
def draw(t):
    m = talk(T0 + t)['open']; say = ease((t - SAY + .05) / .05); j = max(0, math.exp(-6 * (t - SLAP)) * math.cos(13 * (t - SLAP))) if t > SLAP else 0
    put('dk', lambda F: desk(F, 190, 70), 0, 1.75, 0, -90)
    u = clamp((t - J0) / (J1 - J0)); cr = ease((t - J0 + .22) / .16) * (1 - ease((t - J0) / .10)) + .8 * ease((t - J1) / .05) * (1 - ease((t - J1 - .06) / .14)); up = .74 * ease(u * 1.7) + .30 * math.sin(math.pi * u); ox = .30 - .28 * ease(u); oy = 2.42 - .70 * ease(u); air = math.sin(math.pi * u)
    yaw = 196 + 74 * ease((t - .55) / .2)                                                                # 180 = at blue, 270 = at us
    feel = ease((t - .45) / .10) * (1 - ease((t - .84) / .10)); arm = ease((t - 1.30) / .14); sh = say * wave(t, 9)
    def org(F, o):
        F.blob(ap(o['head'], (2.5, -2.8, 9.2)), (1.5, 1.2, .5), '#c99a76', 1, .02, mat='horn')
    hl = mixp(mixp((22, 18, 92), (12, 13, 159), feel), (20, 30, 84), arm); hr_ = mixp(mixp((22, -18, 92), (12, -13, 159), feel), (12, -21, 157 + 1.5 * sh), arm)
    f = [(0, 9, 0, 0), (0, -9, 0, 0)] if not 0 < u < 1 else [(4 + 8 * air, 11, 16 * air, 14 * air), (-6 * air, -11, 10 * air, 24 * air)]
    stander(t, 'orange', ox, oy, yaw, z=up, st=.21, f=org, hat=bald, feet=f, hip=(1.0 * say, 1.0 * wave(t, .5), 62.6 - 13 * cr + .5 * sh), lean=4 + 12 * cr + 3 * say, twist=0, hands=(hl, hr_), palm=((-.2, -1, -.3) if feel > .5 else None, (-.2, 1, -.3) if feel > .5 else (1, 0, 0) if arm > .5 else None), grip=(.3 + .6 * arm, .3 + .2 * arm),
        head=(0, 3 + 16 * j - 6 * say + 1.2 * sh, 9 * j), open=min(1.3, 1.5 * m + .18) * say * (1 - ease((t - 2.10) / .08)) if t > SAY - .06 else 0, round=.35 * say * (t < 1.72), brow=-.2 - .4 * say + .9 * feel, lid=.04 + .8 * max(0, j) + .85 * blink(t, .78), gaze=(0, .5 * feel))
    # blue: the last slap, then smug, then blown back by the noise
    q = ease((t - SLAP + .12) / .12) * (1 - ease((t - SLAP - .16) / .25)); bx_ = -.36
    stander(t, 'blue', bx_, 2.45, -6 - 40 * ease((t - .6) / .3), st=.26, f=lambda F, o: papers(F, Tr(*o['hold'][0]) @ Rz(-20 * q) @ Ry(-100 + 72 * q) @ Rx(70 - 35 * q) @ Sc(1.3), t, bend=-8 * q), hands=(mixp((4, 25, 158), (27, 8, 158), q) if t < .8 else mixp((4, 25, 158), (22, 20, 96), ease((t - .8) / .2)), (18, -22, 94)), palm=((.6, -.6, -.2), None), grip=(.7, .5), lean=4 + 5 * q - 9 * say, brow=-.5 + 1.3 * say, smile=.5 * (1 - say), head=(0, -2 - 8 * say, 0), lid=.15 + .5 * say * (.5 + .5 * sh))
    # the toupee: flies up, spins, lands on the desk corner
    if t > SLAP - .01:
        w = t - SLAP; T1 = .62; e = min(1, w / T1); p = mixp((.33, 2.46, 1.52), (.50, 1.74, .775), e); p = (p[0] + .22 * math.sin(math.pi * e), p[1], p[2]); hop = .46 * math.sin(math.pi * e)
    else: p, e, hop = wld((2 + 6, 0, 154), .30, 2.42, 196), 0, 0
    put('wig', lambda F: toupee(F, Rx(300 * e * (e < 1)) @ Rz(140 * e) @ Sc(1.95) @ Tr(0, 0, -6.4 * e)), p[0], p[1], p[2] + hop - (.18 if t <= SLAP - .01 else 0), 196)
    # hero on the desk: looks at the wig, ducks in the wind of the shout
    g = 55 * snap(t, .34) - 20 * snap(t, .74) - 75 * snap(t, 1.0) + 40 * snap(t, 1.5)
    put('hero', lambda F: crumbs(F, hero(F, .5, st=.05, open=talk(T0 + t)['open'] * (t < SAY - .06), head=(g, 4 - 30 * snap(t, 1.0), 0), lid=.36 - .1 * snap(t, .34))['body']), -.36, 1.52, .74, -78)
    # public
    row(3.7, 420); sitter(t, 'tony', .75, 3.65, -90, st=.45, cry=1); sitter(t, 'gran', -.95, 3.65, -90, st=.45, hands=((30, 5, 78 + 3 * wave(t, 1.5)), (30, -5, 78 - 3 * wave(t, 1.5))), head=(8, 14 - 20 * say, 0)); sitter(t, 'oldman', .10, 3.65, -90, st=.45, lid=.98 - .95 * say, head=(4, 22 * (1 - say), 16 * (1 - say)), p=.5)
    stroll(t, 'bailiff', 1.6, 4.5, 180, v=.75, st=.45)
if __name__ == '__main__': import world as W; W.run(7, draw, cam, place='room')
