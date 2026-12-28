"""15: Then he sat UP (.2-.7)! I shit myself (1.2-1.8)"""
import world as W; from world import *
import kit_p4 as K4, kit_p3 as P3
SZ, X0, C = .64, .76, (.70, -.70, 1.40)
rr = np.random.RandomState(11); FE = [(rr.uniform(-1, 1), rr.uniform(0, 1), rr.uniform(-1, 1), rr.uniform(0, 360)) for _ in range(14)]
@P3.primed(0, 1.6)
def draw(t):
    K4.towelman_up(t); T0 = .68; u = t - T0; H_ = .42
    air = 4 * .15 * (u / H_) * (1 - u / H_) if 0 < u < H_ else 0; scare = snap(t, T0, .07); land = pop(t, T0 + H_, .04, .03, .16); us = snap(t, 1.92)
    hero(X0, 1.18, SZ + air, yaw=-2, flip=True, turn=1 - .4 * us, head=(16 + 3 * snap(t, .22, .08)) * (1 - scare) - 9 * scare + 6 * land + (1.2 * wave(t, 9) if T0 + H_ < t < 1.75 else 0), gaze=(1, -.2 - .5 * scare) if t < 1.92 else (.5, 0),
         lid=.05 + .6 * (1 - scare) + .3 * blink(t, 2.12), flap=-(56 + 34 * wave(t, 9)) * scare * (1 - ease((u - H_) / .14)), puff=1 + .16 * scare * (1 - .5 * ease((u - .5) / .5)) - .16 * land, tail=14 * scare * (1 - ease((u - .5) / .3)) - 9 * pop(t, 1.60, .08, .12, .2))
    if u > 0:
        for j, (a, b, c, r) in enumerate(FE):
            e = 1 - math.exp(-6 * u); th = 2 * math.pi * (j * .382 % 1) + .3 * a; R_ = .22 + .20 * b; x = X0 + .03 + R_ * 1.05 * math.cos(th) * e + .035 * math.sin(4 * t + r) * e; z = SZ + .27 + (.06 + R_ * (.75 + .45 * math.sin(th))  * math.sin(th)) * e - (.20 + .14 * b) * max(0, u - .10); y = 1.16 + .20 * c * e - .06
            lie = z < SZ + .02; z = max(z, SZ + .02); F = Fig('xf%d' % j); K4.plume(F, j, chain(S(1, .5), Rot(8 * a)) if lie else Rot(r + 420 * e * a + 30 * math.sin(3 * t + r))); F.build('xf%d' % j, (x, y, z), .62 + .22 * b)
    d = (t - 1.60) / .11; sx = X0 + .19                                      # the drop
    if 0 < d < 1: o = cyl('drop', (sx, 1.065, SZ + .17 - .17 * d * d), .011, .034, '#fbfaf4', n=9, rough=.25, r2=.004)
    K4.splat(sx, 1.065, SZ, ease((d - 1) / .9)) if d > 1 else None
def cam(t): k = t / 2.42; p = ease((t - .42) / .4); aim((C[0], C[1] + .10 * k, C[2]), (C[0] - (.085 - .055 * p) * 4.0, C[1] + 4.0, C[2] - (.150 - .025 * p) * 4.0), 79 + 2 * k, 2.4, 11)
if __name__ == '__main__': W.run(15, draw, cam, props=lambda: P3.flat_shop(z=SZ))
