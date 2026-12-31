"""13: "First match was a duck laying on some lettuce." (T0 17.00) In the giant phone: the white duck lies on her lettuce like a pin-up between orange slices, kicks a foot, turns her head to us, WINKS on 'lettuce' (2.06). Parsley falls, hearts rise. The hero stares from in front"""
from kit_r2 import *
T0 = 17.00; WINK = 2.06
def parsley(F, M, k, seed):
    for i in range(3): a = 2.1 * i; F.blob((1.7 * math.cos(a), 1.7 * math.sin(a), .3 * i), (1.6, 1.5, .5), ('#3f9a38', '#5cb84a', '#2f8a3a')[(i + seed) % 3], 1, .22, M @ Sc(k), seed=seed + i)
    F.tube([(0, 0, 0), (-2.4, .4, -.2), (-4.4, 0, .3)], .32, '#5cb84a', 5, M=M @ Sc(k), lump=0)
def inside(F, t):
    a = pop(t, .02, .16); by = lambda d: pop(t, d, .14)
    F.M = Tr(-6, 0, 38.5); bx(F, (-9.5, 0, -8), (39, 93, 16), '#ffd9e6', seed=2)
    for i, (y, z, r, d) in enumerate(((-33, 22, 14, .30), (34, 12, 13, .42), (-15, 26, 12, .52), (9, 28, 12, .60))):
        q = by(d); q > .03 and orange(F, (-23 + 1.6 * i, y, z * 1.0 + 6), r * q, Ry(-10) @ np.eye(4), i)
    if a > .03: F.M = Tr(-12, 0, 40.0) @ Sc((.60, .86, .8 * a)); lettuce(F, 47, 17)
    if a > .03:
        F.M = Tr(-14, -3.5, 41.5 + 9 * hop((t - .05) / .28)) @ Rx(0) @ Sc(1.42); turn = snap(t, .46, .14); w = snap(t, WINK, .09) * (1 - snap(t, WINK + .34, .10)); hd = (-22 + 40 * snap(t, .20, .12) - 22 * snap(t, 1.05, .12) + 6 * wave(t, .3), 4 + 5 * wave(t, .45) - 5 * w, 9 * wave(t, .28) + 13 * w)
        br = 1 + .012 * wave(t, .7); F.M = F.M @ Sc((br, 1, br)); duck(F, .5, head=hd, lid=.42 + .5 * blink(t, .72, 1.45), wink=w, kick=.75 + .85 * math.sin(2 * math.pi * 1.35 * t), gaze=(.25, 0), open=0)
    F.M = np.eye(4)
    for i in range(13):                                                      # parsley comes down, swings, each in its own time
        q = rnd(i + 11); v = q.uniform(17, 29); y0 = q.uniform(-39, 39); z = 134 - (v * (t + 2.6 * q.rand())) % 104; dx = q.uniform(-20, 1)
        if z > 46: parsley(F, Tr(dx, y0 + 4 * math.sin(2.2 * t + i), z) @ Rz(120 * t * q.uniform(-1, 1) + 50 * i) @ Ry(40 * math.sin(3 * t + i)) @ Rx(30 * math.cos(2.3 * t + 2 * i)), q.uniform(.7, 1.15), i)
    for i in range(9):                                                       # hearts
        q = rnd(i + 60); t1 = .38 + .23 * i; u = (t - t1) / 1.25
        if 0 < u < 1: heart(F, Tr(1 + 5 * q.rand(), q.uniform(-37, 7) + 3 * math.sin(5 * t + i), 66 + 56 * u) @ Rz(22 * math.sin(4 * t + i)), q.uniform(4, 7.5) * min(1, u * 6) * min(1, (1 - u) * 6), ('#ff3f6e', '#ff7fa8', '#e3172e')[i % 3])
    if t > WINK + .20:                                                      # one big heart shot off by the wink
        u = (t - WINK - .20) / .42; heart(F, Tr(12 + 45 * u, 38 - 16 * u, 100 + 22 * ease(u)) @ Rx(-14 + 24 * u), 3 + 9 * ease(u))
def draw(t):
    appland(t, x=0, y=2.45, yaw=-90, f=lambda F: inside(F, t), k=.80, hole=(0, 200, 175), bg='#ff8fb8')
    def f(F):
        j = snap(t, .40, .10); w = snap(t, WINK + .06, .08); o = hero(F, .5, pitch=2 - 6 * w, puff=1 + .04 * w, head=(5 * wave(t, .4) - 26 * snap(t, .95) + 26 * snap(t, 1.32), -6 - 8 * w, 9 * snap(t, .95) - 9 * snap(t, 1.32) + 7 * snap(t, 1.62) * (1 - w)), hx=(3 * j + 2 * w, 2 * j + 4 * w), tuft=.9 * j * 0 + 1.6 * w, tail=14 * w + 5 * wave(t, 2.2) * w, st=.05)
    put('hero', f, -.175, 1.33, .008, 66)
def cam(t): k = ease(t / 2.67); aim((.07 - .06 * k, -.22 + .06 * k, .98), (.005, 2.2, .575 + .040 * k), 97 + 19 * k, 2.45, 5)
if __name__ == '__main__': import world as W; W.run(13, draw, cam, place='cloud')
