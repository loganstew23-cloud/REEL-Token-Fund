"""21: She sent me a ride (T0 30.50). The red moped races down the night street on its back wheel, slides round and stops in front of the hero on 'ride' (.70), front wheel bangs down, smoke; driver in the closed helmet nods. Hero: bow tie, combed, rose in his beak, blown back by the wind"""
from kit_r3 import *
T0 = 30.50; TS = .68
def path(t):
    """x, y, yaw of the moped"""
    u = clamp(t / TS); q = (1 - u) ** 1.7; sl = ease((u - .55) / .45); return .21 + .30 * q * math.cos(3 * u) - .05 * sl, 1.95 + 4.3 * q, -90 - 48 * sl
def cam(t): u = ease(t / 1.25); aim((.10 - .12 * u, .0, .52 + .04 * u), (.0, 1.8, .52 - .02 * u), 53 + 5 * u, None)
def draw(t):
    x, y, yw = path(t); s = t - TS; wh = 30 * (1 - ease((s + .04) / .14)) if s < .10 else 5.5 * math.exp(-7 * (s - .10)) * abs(math.sin(16 * (s - .10))); jig = 1.0 * math.sin(60 * t); nod = snap(t, .92, .11) * (1 - snap(t, 1.06, .12)); dive = math.exp(-6 * max(0, s)) * math.sin(14 * max(0, s)) if s > 0 else 0
    def mo(F):
        F.M = Tr(-31, 0, 0) @ Ry(-wh) @ Tr(31, 0, .4 * abs(jig) * (s < 0)) @ Rx(7 * math.sin(4 * t) * (s < 0)); M0 = F.M; moped(F, spin=-min(t, TS) * 34, steer=-14 * snap(t, TS, .1)); F.M = M0 @ Tr(-10, 0, 23.5) @ Ry(8 * dive)
        g = lambda q: (60 + 6 * dive, 31 * q, 26); armkev(F, tips=(g(1), g(-1)), poles=((-.1, .45, -1),) * 2, backs=((-1, .3, -.7),) * 2, spread=.35, feet=((20, 15, 1), (20, -15, 1)), head=(-20 * snap(t, .80, .1), 2 + 26 * nod - 8 * dive, 0), pitch=-6, st=.06)
    put('moped', mo, x, y, 0, yw)
    def smoke(F):                                                          # puffs stay where the back wheel was
        for i in range(26):
            r = np.random.RandomState(200 + i); ti = .10 + i * .029 + .02 * r.rand(); a = t - ti
            if a <= 0 or ti > TS + .10: continue
            px, py, pw = path(ti); c, s_ = math.cos(math.radians(pw)), math.sin(math.radians(pw)); f = clamp(a / .75)
            if f >= 1: continue
            R_ = (3.5 + 13 * f ** .5) * r.uniform(.6, 1.15) * (1 - f ** 4) * (1 if ti > .35 else .7); F.blob((100 * (px - .34 * c) + r.uniform(-9, 9) + 16 * f * r.uniform(-.4, 1), 100 * (py - .34 * s_) + r.uniform(-6, 9), 3 + R_ * .5 + 16 * f * r.rand()), (R_, R_, R_ * .85), '#f4ece4', 3, .035, seed=i, mat='hair')
    put('smoke', smoke, 0, 0)
    w = snap(t, TS - .06, .10) * (1 - ease((t - TS - .12) / .30)); m = talk(T0 + t)['open']
    def he(F): o = hero(F, .5, pitch=-4 - 13 * w, head=(26 - 44 * snap(t, .98, .12) + 6 * snap(t, .30, .1) - 6 * snap(t, .45, .1), 1 - 10 * w, -4 * w), hx=(-5 * w, 0), feet=((-2, 7, 0), (7 - 5 * w, -7, 0)), lid=max(.36 - .26 * w, .97 * blink(t, .22, 1.16)), open=.75 * m, st=.045, tuft=3.0 - 1.5 * w, puff=1.05); bowtie(F, o); rosebeak(F, o['head'])
    put('hero', he, -.215, 1.12, 0, -62)
if __name__ == '__main__': import world as W; W.run(21, draw, cam, place='night')
