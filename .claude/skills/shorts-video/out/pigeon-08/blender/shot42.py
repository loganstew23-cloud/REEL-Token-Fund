"""42: They ain't never been this happy. (T0 65.67) the whole party over the ocean of soup: Gary with the giant wings carries the little girl (she has his hat), two sharks eat soup with spoons, hero rides on a shark, a cow wears God's sunglasses, people fly, two moons; on 'happy' (1.05) all go up"""
from kit_r6 import *
T0 = 65.67; Z = .22
def spoon(F, a, b, k=1.0, soup=1):
    """big spoon, handle end a, bowl at b"""
    a, b = A3(a), A3(b); d = unit(b - a); u = unit(np.cross((0, 0, 1), d)); n = np.cross(d, u); R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = d, u, n, b
    F.tube([a, (a + b) / 2, b - d * 8 * k], (2.6 * k, 1.9 * k, 2.2 * k), '#d5dbe6', 8, .6, lump=0, mat='horn', side=u); F.blob((0, 0, 0), (12 * k, 8.5 * k, 3.6 * k), '#d5dbe6', 3, .0, R, mat='horn'); soup and F.blob((0, 0, 1.6 * k), (10 * k, 7 * k, 3.4 * k), SOUP, 3, .02, R, mat='horn')
def draw(t):
    w = wave; j = snap(t, 1.03, .16); jn = ease((t - .95) / .2); bob = lambda x, y: Z + float(soupz(np.float64(x), np.float64(y), t)) / 100
    soupsea(t, Z, free=[(-52, 330, 62), (56, 342, 62)], x=(-240, 240), y=(150, 1500), n=(40, 26, 26, 36), seed=7)
    # ---- sharks with spoons
    def eat(F, p, col, seed):
        u = (t * .95 + p) % 1; up_ = ease(u / .35) * (1 - ease((u - .62) / .30)); full = u < .50; op = max(.75 * ease((u - .22) / .12) * (1 - ease((u - .52) / .08)), (.45 + .3 * w(t, 4, p)) * j); s = -1
        tip = A3((56, 34 * s, 6)) * (1 - up_) + A3((70, 24 * s, 62)) * up_; ell_ = A3((30, 60 * s, 4 + 14 * up_)); oth = ((14, 72, 40 + 10 * w(t, 2, p)), (20, 88, 96 + 14 * w(t, 2, p))) if seed == 2 else ((16, 66, 10 + 34 * j), (24, 74 + 8 * j, -10 + 104 * j + 9 * w(t, 2.2)))
        o = shark(F, open=op, angry=-1, lid=.15 + .35 * (op < .1) * (1 - j) + .6 * blink(t, .4 + .3 * seed), gaze=(-.2 * (1 - j), -.3 * (1 - up_)), turn=6 * w(t, .7, p), nod=6 * (1 - up_) - 10 * j - 3, fins=(oth, (tuple(ell_), tuple(tip))), st=3.0, t=t + p, col=col); noodlehat(F, o['head'], t + p, seed, 5, .9)
        g = o['tips'][1]; m = ap(o['M'], (54, 0, 76)); d = A3((26, 34, -10)) * (1 - up_) + (m - g + [4, -2, -4]) * up_; spoon(F, g - unit(d) * 14, g + d, 1.15, full)
    S1, S2 = (-.52, 3.30), (.56, 3.42); z1 = bob(-52, 330) + .02 + .05 * jn * abs(w(t, 2)); z2 = bob(56, 342) + .02 + .05 * jn * abs(w(t, 2, .2)); put('sh1', lambda F: eat(F, .15, SKN, 1), *S1, z1, -78, k=.0084); put('sh2', lambda F: eat(F, .62, '#6f7f9c', 2), *S2, z2, -102, k=.0084)
    put('rip', lambda F: (ripple(F, -52, 330, t, 44), ripple(F, 56, 342, t + .4, 44), splash(F, (-62, 285, 0), t - 1.04, 26, 3, up=110), splash(F, (62, 300, 0), t - 1.10, 26, 5, up=110), splash(F, (0, 420, 0), t - 1.07, 30, 8, 1.4, up=130)), 0, 0, Z)
    # ---- hero rides on the head of shark 2
    hopz = 16 * abs(w(t, 1.9)) * jn; put('hero', lambda F: hero8(F, .6, y=120 * t, roll=14 + 6 * w(t, 2), z=hopz, pitch=-3, wings=(18 + 34 * w(t, 3.8), 18 - 34 * w(t, 3.8)) if t > 1.02 else None, head=(6 - 34 * snap(t, .16) + 40 * snap(t, .55) - 10 * j, 2 - 6 * j, 8 * j), lid=.36 - .22 * j + .9 * blink(t, .70), open=talk(T0 + t)['open'], st=.055), S2[0] - .04, S2[1] - .05, z2 + 1.045 + .01 * jn, -88)
    # ---- Gary with the little girl on his shoulders
    fl = w(t, 1.15, .1); gx, gy, gz = -.17 + .10 * t, 4.0, 1.52 + .16 * ease(t / 1.6) + .05 * fl + .14 * j; rl = 5 * w(t, .55); la = .55 + .25 * abs(w(t, 2.6))
    def g(F):
        o = person(F, 'gary', lean=6, head=(8 * w(t, .5), -4, 4 * w(t, .8)), feet=((-10 + 8 * w(t, 1), 9, 4, 30), (-6 - 8 * w(t, 1), -9, 9, 30)), hands=((24, 15, 92), (24, -15, 92)), palm=((-.6, -.6, 0), (-.6, .6, 0)), grip=(.7, .7), smile=1, brow=.9, open=la, lid=.12 + .8 * blink(t, .9), st=.26, hat=False); extra(F, 'gary', o); wings(F, o['torso'], 2.5, -.15 + .55 * fl); return o
    put('gary', g, gx, gy, gz, -88, roll=rl)
    def gi(F): o = person(F, 'girl', hip=(0, 0, 63), lean=-3, feet=((34, 19, 14, 20), (34, -19, 14, 20)), hands=((14, 44, 128 + 14 * w(t, 2.2)), (14, -44, 128 - 14 * w(t, 2.2, .3))), palm=((1, 0, 0), (1, 0, 0)), grip=(.1, .1), head=(10 * w(t, .9, .3), -4, 8 * w(t, 1.2)), smile=1, brow=1, open=.5 + .35 * abs(w(t, 2.1, .2)), st=.28, hat=fedora)
    a = math.radians(rl); put('girl', gi, gx + math.sin(a) * 1.2 * 0, gy + .11, gz + 1.27 - .46, -88, k=.0074, roll=rl)
    # ---- cow with God's sunglasses, turns over in the air
    def cw(F): H = cow(F, np.eye(4), t, turn=14, nod=6, legs=22, lid=.4); sunglasses(F, H @ Tr(3, 0, 6) @ Ry(12) @ Sc(2.7))
    put('cow', cw, 1.10 - .10 * t, 5.4, 3.02 + .06 * w(t, .5), -118 + 8 * t, k=.0078, tilt=12 + 10 * w(t, .5), roll=14 * w(t, .4) + 14 * j)
    # ---- the others in the air, each its own way
    flyer_(t, 'gran', -.98 + .10 * t, 5.2, 2.52 + .25 * j, -70, p=.2, st=.36, f=lambda F, o: F.blob(o['hold'][0] + [0, 0, -12], (9, 12, 11), '#e0342e', 3, .04)); flyer_(t, 'cop', -.10 + .16 * t, 7.6, 5.55, -80 + 20 * t, p=.55, st=.42, open=.8); flyer_(t, 'jogger', 1.95 - .2 * t, 8.5, 1.05, -130, p=.8, st=.45); flyer_(t, 'teen', -1.12 + .1 * t, 5.6, 1.12 + .3 * jn, -70, p=.1, st=.4, hands=((8, 40, 150), (8, -40, 146)))
    put('moon1', lambda F: moon(F, (0, 0, 0), 100), -1.75, 13, 8.3, -80); put('moon2', lambda F: moon(F, (0, 0, 0), 66, col='#f4d9c0'), 1.9, 13, 9.0 + .3 * j, -100)
    # ---- peas, carrots and stars go up on 'happy'
    if t > 1.03:
        def conf(F):
            q = np.random.RandomState(9); u = t - 1.03
            for i in range(34): x, y = q.uniform(-130, 130), q.uniform(330, 520); v = q.uniform(330, 560); z = v * u - 330 * u * u; r = q.uniform(2.5, 5); p = (x + q.uniform(-60, 60) * u, y, z); (pea(F, p, r) if i % 3 == 0 else carrot(F, Tr(*p) @ Rx(400 * u + 40 * i) @ Ry(300 * u), r * 1.4) if i % 3 == 1 else star(F, Tr(*p) @ Rz(-90 + 300 * u), r * 1.7, ('#ffd24a', '#ff7ab0')[i % 2]))
        put('conf', conf, 0, 0, Z)
def cam(t): u = ease(t / 1.67); aim((.04 - .08 * u, -.30 - .18 * u, 1.40 + .03 * u), (.0, 4.0, 1.74 + .04 * u), 46, None)
if __name__ == '__main__': import world as W; W.run(42, draw, cam)
