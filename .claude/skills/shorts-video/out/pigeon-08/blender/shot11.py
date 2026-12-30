"""11: That's prayers (T0 15.17, 1.17 s). Hero on one leg lifts a red receiver with his foot; on 'prayers' (.35) two tiny folded hands shoot out of the ear cup and beg, he looks at them from 1 cm, then at us"""
from kit_r2 import *
T0 = 15.17; COL = ('#18a08a', '#ffd24a', '#ff7ab0', '#2f63e0', '#8a4fd0', '#ff7a1e')
def curl(F, a, b, n=112):
    """curly cord that lies on the desk, never sinks in"""
    a, b = A3(a), A3(b); d = b - a; u = unit(np.cross(d, (0, 0, 1))); w = unit(np.cross(u, d)); P = []
    for i in range(n + 1): k = i / n; q = a + d * k + 1.1 * (u * math.cos(math.pi * i / 4) + w * math.sin(math.pi * i / 4)); q[2] = max(q[2] - 22 * k * (1 - k), .5) if q[2] - 22 * k * (1 - k) > 2 else 1.6 + 1.1 * math.sin(math.pi * i / 4); P.append(q)
    F.tube(P, .45, RED, 5, lump=0, mat='horn')
def cam(t): aim((.12 - .06 * t, .82, 1.27), (.085, 2.1, 1.175), 63 + 4 * t, 1.33, 9)
def draw(t):
    heaven(hole=(0, 420, 240)); desk_(0, 2.25, d=110); m = talk(T0 + t)['open']
    for i, (x, y) in enumerate(((-.46, 2.55), (-.2, 2.62), (.10, 2.66), (.40, 2.6), (.62, 2.45), (-.62, 2.3))):
        j = 2.5 * abs(math.sin(17 * t + 2 * i)); put('bk%d' % i, lambda F: (phone_(F, COL[i]), receiver(F, Tr(-3, 0, 16.4 + 1.5 * j) @ Rx(12 * math.sin(26 * t + i)) @ Sc(1.12), COL[i])), x, y, DTOP + j / 100, -90 + 9 * i - 20)
    up = snap(t, -.12, .24); pk = snap(t, .33, .10); over = pk * (1 + .25 * math.sin(math.pi * clamp((t - .33) / .22))); near = snap(t, .46, .11); us = snap(t, .86, .11)
    f = (25 + 6 * up, -6, 9 + 13 * up + .8 * wave(t, 1.4)); R = Tr(f[0] * .56 + 5.5, f[1] * .56, f[2] * .56 + 3.6) @ Ry(-10 + 5 * wave(t, 1.1)) @ Rz(90) @ Rx(180)
    def g(F):
        o = hero8(F, .56, st=.045, open=m * .8, feet=((-1, 4, 0), f), roll=14 + 2 * wave(t, 1.2) - 8 * near, lid=.36 - .30 * snap(t, .34, .06) + .22 * us, tail=-6, pitch=-9, z=6, head=(-4 - 52 * us, 8 + 8 * near - 14 * us, 16 * near * (1 - us)), hx=(-3 - 5 * pk * (1 - near) - 5 * near - 7 * us, -1 - 7 * near + 5 * us), wings=None)
    put('hero', g, -.10, 2.1, DTOP, -32)
    def r(F):
        receiver(F, R @ Sc(1.0), RED); cup = R @ Tr(0, 11.4, -3) @ Rx(180) @ Tr(0, 0, -2 + 2 * over)
        if pk > .02: begging(F, cup @ Rz(40), t, arm=26 * pk + .5, k=.62 * min(1, pk * 1.5))
        curl(F, ap(R, (0, -11.4, 2.5)), (38, 15, 5))
    put('rec', r, -.10, 2.1, DTOP, -32); put('ph', lambda F: phone_(F, RED), .40, 2.02, DTOP, -100)
if __name__ == '__main__': import world as W; W.run(11, draw, cam)
