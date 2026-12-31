"""11: "Any nuts?" (T0 14.67) Giant phone: a bowl of peanuts, two big nuts bounce on 'nuts' (.31). The hero in front hears it, slowly bends down and looks between his own legs"""
from kit_r2 import *
T0 = 14.67; NUTS = .31
def bowl(F, t):
    """glass-white bowl full of peanuts, foot at z 0, r 27"""
    a = np.linspace(0, 2 * math.pi, 41)[:-1]; V = [(r * math.cos(q), r * math.sin(q), z) for r, z in ((11, 0), (20, 6), (26, 16), (28, 23), (26.6, 23), (24, 16)) for q in a]; n = 40
    F.add(V, [t_ for g in range(5) for i in range(n) for j in [(i + 1) % n] for t_ in ((g * n + i, g * n + j, (g + 1) * n + i), (g * n + j, (g + 1) * n + j, (g + 1) * n + i))], '#2fb7c4', 'horn'); ring(F, (0, 0, 11), 23.2, 1.0, '#ffffff', 'z', n=36)
    F.blob((0, 0, 18), (23.5, 23.5, 7), '#c08a48', 3, .05); k = lag(t, NUTS + .30, 6, 9)
    for i in range(46): q = rnd(i + 200); a_ = 2.4 * i; r = 22 * math.sqrt((i + .5) / 46); peanut(F, Tr(r * math.cos(a_), r * math.sin(a_), 25.5 - .012 * r * r + 1.6 * abs(k) * q.rand()) @ Rz(q.uniform(0, 360)) @ Rx(q.uniform(60, 115)) @ Rz(q.uniform(0, 360)), .92 + .25 * q.rand(), i, ('#d9a45c', '#cf9650', '#e0b06a')[i % 3])
def jump(t, d, h, l): u = (t - NUTS - d) / l; return h * hop(u) if u < 1 else .34 * h * hop((u - 1) / .55)
def inside(F, t):
    bx(F, (-17, 0, 40.4), (33, 91.4, 35), '#ffd9e6', seed=2); bx(F, (-16.4, 0, 58 - 1.4), (34, 91.6, 2.6), '#ffffff', seed=3)
    _ = F.M; F.M = Tr(-15, 13, 57.6) @ Sc(1.05); bowl(F, t); F.M = _
    for s, h, d, l, w in ((1, 27, 0, .34, 300), (-1, 20, .06, .30, -250)):                      # THE two nuts
        z = jump(t, d, h, l); u = clamp((t - NUTS - d) / l); sq = -.16 * math.exp(-((t - NUTS - d + .04) / .035) ** 2) - .18 * math.exp(-((t - NUTS - d - l) / .03) ** 2)
        peanut(F, Tr(-9, 13 + 12 * s, 91 + z) @ Rx(-13 * s + (360 if s > 0 else -360) * ease(u)) @ Sc((1 - sq * .5, 1 - sq * .5, 1 + sq)) @ Rz(40 * s), 2.7 if s > 0 else 2.2, 5 + s, '#e0a85a')
def draw(t):
    appland(t, x=.0, y=2.35, yaw=-90, f=lambda F: inside(F, t), k=.72, hole=(0, 200, 170), press=0)
    look, dn = snap(t, .40, .10), ease((t - .47) / .22); up = snap(t, .74, .08) * 0; m = talk(T0 + t)['open'] * (1 - .8 * dn)
    def f(F):
        o = hero(F, .5, open=m, pitch=2 + 16 * dn, z=0 - 1.5 * dn, feet=((1, 10 + 3 * dn, 0), (1, -10 - 3 * dn, 0)), head=(118 * (1 - look) - 6 * wave(t, 2) * (t < .3) - 14 * ease((t - .62) / .15) * dn, 4 + 92 * dn, 0), hx=(-3 * dn, -18 * dn), lid=.36 - .22 * dn + .6 * blink(t, .43), tail=26 * dn, st=.045, puff=1 + .02 * wave(t, 1.3), gaze=(0, -.4 * dn))
        dn > .3 and eyes(F, o['head'], .5, (0, -.4))
    put('hero', f, -.155, 1.62, .008, -66)
def cam(t): k = t / .83; aim((.06, -.30 + .04 * k, .66), (-.005, 1.9, .485), 94 + 2 * k, 1.95, 6)
if __name__ == '__main__': import world as W; W.run(11, draw, cam, place='cloud')
