"""08 It ain't (.1-.4) the humans (.4-.9)"""
import world as W; from world import *; from kit_r2 import *; T0 = 15.75
YAW = -47; Q0 = math.radians(YAW); DX, DY = math.cos(Q0), math.sin(Q0); V0 = .66
def at(s, o=0): return .10 + DX * s - DY * o, 2.02 + DY * s + DX * o       # s metres along the track, o to its left
def draw(t):
    s = V0 * (t - .62); sw = wave(t, 1.9); ph = t * 1.75 / (dstride('sausage', True) / 100); tug = wave(t, 3.0); C = {}
    def fd(F): C.update(dog(F, 'sausage', dogpose('sausage', 'run', ph), wag=wave(t, 4), head=(-10 + 5 * sw, -8, 0), open=.45 + .15 * wave(t, 5), ear=.7 + .3 * wave(t, 6), st=.26, collar='#ffd24a'))
    x, y = at(s); put('sausage', fd, x, y, 0, YAW); col = A3(C['collar'])
    GAP = 84                                                               # the jogger stands this many cm behind the dog, heels dug in
    hx, hz = 45 + 1.5 * tug, 84 + 2 * tug; lift = max(0, wave(t, 1.9, .1)) * 12
    def fm(F):
        o = person(F, 'jogger', hip=(-19, 3 * sw, 53 + 1.5 * tug), lean=-25 + 3 * tug, twist=9 * sw, feet=((31, 12, lift * .9, -20), (24, -12, 12 - lift, -20)), hands=((hx, 4, hz), (hx - 7, -4, hz + 1)), palm=((0, -1, -.2), (0, 1, -.2)), grip=(.95, .95), head=(-6 * sw, 20 + 4 * tug, 8 * sw), brow=1, open=0, round=.25, gaze=(-.1, -.35), lid=-.22 + blink(t, .55), st=.28)
        a, b = A3(o['hold'][0]), A3(o['hold'][1]); F.tube([b, a, a + [6, 0, -3]], 1.3, '#ffd24a', 7); rope(F, a + [4, 0, -2], (GAP + col[0], col[1], col[2] + 2), 1.0 - tug, .9, '#ffd24a')
        r = np.random.RandomState(int(t * 24 + .5) // 2)
        for i in range(16):                                                  # grass torn up by the heels
            q = r.uniform(0, 1); p = A3((26 + 30 * q + r.uniform(-4, 4), r.choice((-1, 1)) * r.uniform(10, 30), 34 * q * (1 - q) * r.uniform(1, 4))); F.tube([p, p + r.uniform(-3, 3, 3) + [0, 0, 2]], .95, ('#5f8f3a', '#86a94e', '#7a5a3c')[i % 3], 5)
    x, y = at(s - GAP / 100); put('jogger', fm, x, y, 0, YAW)
    man_bench(t, 1.95, 7.6, -112); trot(t, 'poodle', .62, 5.4, 15, .5, head=(20 * wave(t, .8), 0, 0)); trot(t, 'fluffy', 2.4, 9.4, 178, 1.3, 'run', st=.45); lady(t, -1.75, 7.6, -20); spotty(t, -.95, 6.6, 170)
def cam(t): k = t / 1.33; aim((.10, -.50, .80), (-.16 + .40 * k, 2.0, .74 - .04 * k), 63, 2.7, 5.6)
if __name__ == '__main__': W.run(8, draw, cam)
