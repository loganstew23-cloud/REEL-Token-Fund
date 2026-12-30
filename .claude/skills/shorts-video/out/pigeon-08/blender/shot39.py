"""39: he looked at the cows. (T0 61.42) God nose to nose with a floating cow; on 'cows' (.60) she licks him from the beard up to the hat, the sunglasses fly off, God is delighted. Hero stands on God's straw hat"""
from kit_r6 import *
T0 = 61.42; K = .0115; GP = (-.50, 2.45, 0); CP = (.975, 2.50, .575); GY, CY = -16, 188
def draw(t):
    heaven(hole=(0, 300, 260)); sky(t, cows=0); put('far', lambda F: cow(F, np.eye(4), t + 1, turn=30, legs=16), -1.1 + .12 * t, 9, 3.0, -30 - 8 * t, tilt=12 * wave(t, .3))
    lk = ease((t - .56) / .20); back_ = ease((t - .86) / .14); on = clamp((t - .50) / .06) * (1 - ease((t - .92) / .10)); hit = math.sin(math.pi * clamp((t - .56) / .34)); joy = ease((t - .82) / .14); near = ease(t / .5)
    hip = (0, 0, 62.5 + .5 * wave(t, .7)); ln = 6 + 5 * near - 6 * hit; hd = (3 * wave(t, .6) * (1 - lk) - 6 * joy, 0 - 15 * hit + 2 * near - 4 * joy, 7 * wave(t, .8) * (1 - on) + 5 * hit)
    def g(F):
        o = holiday(F, glasses_=t < .64, down=.55, st=.2, hip=hip, lean=ln, hands=((22, 34, 74 + 24 * joy), (26 - 4 * joy, -33, 74 + 40 * joy)), palm=((.6, -.6, 0), (.6, .6, 0)), grip=(.2, .2), head=hd, brow=.55 - .3 * on + .5 * joy, lid=.02 + max(.93 * on * (t > .6), .9 * blink(t, .34)), smile=.3 + .7 * max(joy, .6 * hit), open=0); return o
    o = put('god', g, *GP, GY, k=K); HW = lambda p: toworld(ap(o['head'], p), GP, GY, K)
    # ---- cow: comes close, stares, licks
    x = CP[0] + .16 * (1 - near) - .03 * lk + .05 * joy; cz = CP[2] + .02 * wave(t, .6); hs = []
    put('cow', lambda F: hs.append(cow(F, np.eye(4), t, chew=(1 - on) * (t < .5) + joy, nod=-2 + 10 * clamp((t - .46) / .1) * (1 - lk) - 20 * lk * (1 - back_), turn=0, lid=.38 - .2 * on, legs=10)), x, CP[1], cz, CY)
    if on > .02:
        A = toworld(ap(hs[0], (33, 0, -20)), (x, CP[1], cz), CY, .01); y = 1.0 * (-10 + 18.5 * lk); C = HW((13.0 - .10 * max(0, y) ** 1.4, 0, y)); C = A + (C - A) * on; mid = (A + C) / 2 + [.0, 0, -.05 + .02 * lk]; tip = C + [.02 - .05 * (1 - lk), 0, .055]
        put('tongue', lambda F: F.tube([p * 100 for p in (A, mid, C, tip)], (5, 6.4, 7.0, 4.4), '#ff7a96', 14, .34, side=(0, 1, 0), lump=.03, mat='wet'), 0, 0, 0)
        def spit(F):
            q = np.random.RandomState(6)
            for i in range(10): u = t - .60 - .02 * i; (0 < u < .4) and drop(F, tuple(C * 100 + [q.uniform(-60, 40) * u, q.uniform(-70, 10) * u, q.uniform(40, 130) * u - 300 * u * u]), q.uniform(.5, 1.2), '#cfeaf6')
        put('spit', spit, 0, 0, 0)
    if t >= .64: u = t - .64; p = HW((0, 0, 0)); put('shades', lambda F: sunglasses(F, Sc(1.95) @ Tr(-5, 0, 0)), p[0] + .10 + .25 * u, p[1] - .25 * u - .05, p[2] + 1.75 * u - 1.6 * u * u, 40 * u, k=K, tilt=-520 * u, roll=200 * u)
    # ---- hero on the hat
    top = HW((-1.1, 0, 16.7)); wob = 10 * hit; j = snap(t, .62); put('hero', lambda F: hero8(F, .5, y=30 * t, roll=14 + 10 * hit, pitch=4 - 8 * hit, puff=1 + .10 * hit, wings=(20 + 36 * wave(t, 7), 20 - 36 * wave(t, 7)) if .60 < t < .92 else None, head=(26 - 60 * snap(t, .12) + 48 * snap(t, .44) - 4 * j - 42 * snap(t, .98), 6 + 16 * snap(t, .44) - 14 * snap(t, .98), 8 * j), lid=.36 - .3 * j + .32 * snap(t, 1.0) + .9 * blink(t, .3), open=talk(T0 + t)['open'], st=.05), *(top - [0, 0, .005]), -62, tilt=-wob * .4)
def cam(t): k = ease(t / 1.2); aim((.08 - .04 * k, .35, 1.62), (-.01 - .02 * k, 2.45, 1.65 + .01 * k), 52 + 5 * k, 2.1, 9)
if __name__ == '__main__': import world as W; W.run(39, draw, cam, fill=(2.0, -20, 12))
