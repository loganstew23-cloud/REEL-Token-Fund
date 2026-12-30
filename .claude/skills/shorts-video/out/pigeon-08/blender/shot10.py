"""10: the phones start ringing (T0 13.58, 1.58 s). Forty old telephones in all colours on God's desk: first one hops, then three, on 'ringing' (1.04) all go mad, receivers fly up; hero in the middle, feathers up, head snaps from one to the next"""
from kit_r2 import *
T0 = 13.58; COL = ('#ff2a22', '#18a08a', '#ffd24a', '#2f63e0', '#ff7ab0', '#8a4fd0', '#ff7a1e', '#23242e', '#7ccf4a', '#f4f4f2')
def phones():
    q = np.random.RandomState(7); L = []
    for r in range(5):
        for c in range(8):
            x = (c - 3.5) * .262 + .07 * (r % 2) + q.uniform(-.02, .02); y = 1.62 + r * .235 + q.uniform(-.02, .02)
            if math.hypot(x, y - 2.09) < .12: continue
            L.append((x, y, 0, q.uniform(-22, 22), q.uniform(0, 1)))
    L += [(0, 2.09, 0, 5, .4), (-.50, 2.44, 19, 12, .3), (.55, 2.47, 19, -15, .7), (-.75, 2.22, 19, 8, .5), (.82, 2.24, 19, -10, .1), (.30, 2.56, 19, 4, .9), (-.27, 2.56, 19, -8, .2)]; return L
def cam(t): aim((.12 - .10 * t, .42 + .05 * t, 1.50), (0, 2.1, 1.20), 54 + 2 * t, 1.70, 11)
def draw(t):
    heaven(hole=(0, 420, 230)); desk_(0, 2.1, w=236, d=125); m = talk(T0 + t)['open']; P = phones()
    for i, (x, y, z, yw, p) in enumerate(P):
        on = {13: .10, 9: .34, 21: .52, 30: .66, 5: .78, 17: .86}.get(i, .98 + .10 * p); u = t - on; a = 0 if u < 0 else (.55 if t < 1.0 else 1) * min(1, u / .04)
        j = a * 3.4 * abs(math.sin(math.pi * (5.4 + p) * u + p)); r = a * (1.5 + 8.5 * abs(math.sin(math.pi * (4.1 + 1.6 * p) * u))); tl = a * 22 * math.sin(2 * math.pi * (4.3 + p) * u + 6 * p); col = COL[(i * 7 + 3 * (i // 8) + i // 3) % 10]
        def g(F): phone_(F, col, turn=a * 40 * wave(t, 3.1, p)); hr = i == len(P) - 7; hr or receiver(F, Tr(-3, 0, 16.4 + r) @ Rx(tl) @ Rz(tl * .5) @ Sc(1.12), col)
        put('ph%d' % i, g, x, y, DTOP + (z + j) / 100, -90 + yw + 4 * a * math.sin(31 * u + i), k=.0088, roll=a * 5 * math.sin(27 * u + 3 * i))
    st_ = ((.0, -50), (.14, 38), (.36, -62), (.54, 48), (.70, -24), (.82, 66), (1.04, -70), (1.16, 52), (1.28, -8), (1.40, 78)); y0 = y1 = st_[0][1]
    for a_, b_ in st_:
        if t >= a_: y0, y1, ta = y1, b_, a_
    f = snap(t, 1.0, .10); sh = f * wave(t, 11)
    put('hero', lambda F: hero8(F, .56, st=.05, open=m, lid=.36 * (1 - f) + .02, puff=1 + .30 * f + .02 * sh, wings=(-38 + 62 * f + 8 * sh, -38 + 62 * f - 8 * sh) if f > .02 else None, head=(y0 + (y1 - y0) * snap(t, ta, .09), 10 - 8 * m - 6 * f, 3 * sh), hx=(0, 5 * f), y=30 * t, roll=14 + 5 * sh), 0, 2.10, DTOP + .146 + .02 * f * abs(wave(t, 5.6)), -90)
if __name__ == '__main__': import world as W; W.run(10, draw, cam)
