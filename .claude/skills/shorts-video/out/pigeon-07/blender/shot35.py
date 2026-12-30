"""35: Then this new bird showed up soaking wet. (T0 67.25, 2.42 s) quiet corner office: Kevin turns on the red chair, hero dozes on the desk. .58 the window bangs open, a dark red pigeon tumbles in, belly flop on the desk (.98), on 'soaking' (1.61) he slides over the whole desk to our nose, a wet trail behind him"""
from kit_r6 import *
T0 = 67.25; BANG = .58; LAND = 1.0; W0 = (.66, 3.45, 1.45); D0 = (.42, 2.50, TOP); D1 = (.10, 1.78, TOP); SL = 1.50
def path(t):
    """place of the new bird's feet, u = flight 0..1, s = slide 0..1"""
    u = clamp((t - BANG) / (LAND - BANG)); s = 1 - (1 - clamp((t - SL) / .62)) ** 2.2; hop = .05 * math.sin(math.pi * clamp((t - LAND) / .20))
    p = A3(W0) * (1 - u) + A3(D0) * u + [0, 0, .30 * math.sin(math.pi * u) * (u < 1)]; e = ease((t - LAND) / .4); q = A3(D0) + (A3((.34, 2.38, TOP)) - A3(D0)) * e
    return (p if t < LAND else q * (1 - s) + A3(D1) * s + [0, 0, hop]), u, s
def draw(t):
    office(t, chair=(.02, 3.10), spin=18 + (30 * t if t < BANG else 30 * BANG + 46 * ease((t - BANG) / .3)), wy=3.6, open_=2 if t >= BANG else None, pencil=0, lamp=0); m = talk(T0 + t)['open']
    a = snap(t, BANG + .06); b = snap(t, SL + .10); hit = math.exp(-7 * max(0, t - BANG)) * (t > BANG)
    put('hero', lambda F: hero7(F, .54, tie=1 + .8 * hit, sw=4 * wave(t, 1) + 16 * hit * wave(t, 3), st=.05, z=5 * hit * abs(wave(t, 5)), pitch=-1 - 5 * hit, wings=(20 * hit - 40, 20 * hit - 40) if .02 < hit and t > BANG else None, head=(62 * a - 34 * b + 5 * wave(t, .4), 3 - 5 * m, -7 * b), hx=(-2 * a, 1.5 * m), lid=lerp1(.42, .10, a) + .22 * snap(t, 1.24) + .9 * blink(t, .26, 1.24), open=m), -.32, 2.12, TOP, -72)
    ks = 18 + (30 * t if t < BANG else 30 * BANG + 46 * ease((t - BANG) / .3)); kevin(t, .02, 3.08, seat(22) + .01, -108 + ks * .6, s=.54, st=.06, head=(8 * wave(t, .5) + 20 * a - 26 * b, 4 - 4 * a, 0), lid=.55 - .3 * a + .9 * blink(t, .7), pitch=-3 * a, f=lambda F, o: (lambda b_: (mug(F, tuple(ap(b_, (32, -18, -4))), 10, '#ffffff', 1, 1.0), [F.tube([ap(b_, p) for p in ((8, -19, 6 - 5 * i), (24, -26, 1 - 5 * i), (37, -22, 3 - 4 * i))], (2.8, 2.4, 1), '#454e68', 7, .5, seed=i) for i in range(2)]))(o['body']))
    if t >= BANG:
        p, u, s = path(t); dn = ease((t - LAND) / .10); fl = 1 - dn; spin = 26 * wave(t, 6) * fl; ln = ease((t - LAND) / .3); flap = (30 + 50 * wave(t, 7), 30 + 50 * wave(t, 7, .3)); up = ease((t - 2.10) / .16)
        w = (lerp1(flap[0], 5 + 5 * wave(t, 3) - 4 * s, dn), lerp1(flap[1], 5 + 5 * wave(t, 3, .4) - 4 * s, dn))
        newb(t, tuple(p), -115 + 25 * ease((t - LAND) / .3) + 14 * math.sin(3 * math.pi * s) * (1 - s), s=.52, st=.05, pud=0, drip=22, burst=clamp((t - LAND) / .5), z=lerp1(0, -26, dn), pitch=lerp1(28 * wave(t, 2.6), -6 - 4 * s, dn), roll=spin, wings=w, feet=((-34, 9, 5 * fl), (-30, -9, 5 * fl)) if t >= LAND else ((-14, 9, 6), (-10, -9, 12)),
             head=(16 * wave(t, 6) * fl + 20 * snap(t, 1.2) * (1 - snap(t, 1.42)), lerp1(-10, 14, ln) - 14 * snap(t, 1.2) + 4 * up, 10 * wave(t, 5) * fl + 9 * up), hx=(6 * dn, -8 * dn), lid=lerp1(-.1, .5, dn) - .42 * snap(t, SL) + .42 * up + .9 * blink(t, 1.24, 2.14), open=lerp1(.7, .12, dn) + .5 * (snap(t, SL) - up))
        if t > LAND:                                                        # water: puddle where he landed, a trail along the slide, splash at the front
            q0 = A3((.34, 2.38, TOP)); q = np.random.RandomState(9)
            def trail(F):
                for i in range(9):
                    v = i / 8
                    if i == 0 or v < s: c = (q0 + (A3(D1) - q0) * v); r = 17 + q.uniform(-4, 4) if i == 0 else 10 + q.uniform(-3, 4); F.blob((100 * c[0] + q.uniform(-2, 2), 100 * c[1], .15 + .02 * i), (r * min(1, (t - LAND) / .12), r * 1.1 * min(1, (t - LAND) / .12), .5), '#a9cfe6', 2, .12, mat='wet', seed=i + 1)
                    else: q.uniform(), q.uniform()
                x = ease((t - 1.9) / .3); x > 0 and F.blob((12, 176, .2), (26 * x, 13 * x, .5), '#a9cfe6', 2, .12, mat='wet', seed=22)
            put('trail', trail, 0, 0, TOP)
            for nm, tt, c, n in (('s1', LAND, (.42, 2.5), 34), ('s2', 1.60, None, 30)):
                g = t - tt
                if 0 < g < .5:
                    pp = path(t)[0] if c is None else c; r_ = np.random.RandomState(n)
                    def sp(F):
                        for i in range(n):
                            an, vv, vz, rr = r_.uniform(0, 6.28), r_.uniform(50, 170), r_.uniform(60, 240), r_.uniform(.6, 1.7); zz = 3 + vz * g - 490 * g * g
                            if zz > 0: F.blob((vv * g * math.cos(an) + 14 * math.cos(an), vv * g * math.sin(an) + 14 * math.sin(an), zz), (rr, rr, rr * 1.2), '#bfe4ff', 1, .02, mat='wet')
                    put(nm, sp, pp[0], pp[1], TOP)
    if t > BANG:                                                            # papers off the desk in the wind
        r_ = np.random.RandomState(12)
        for i in range(7): g = t - BANG - r_.uniform(0, .12); x, y, vx, vz, z0 = r_.uniform(-.1, .7), r_.uniform(1.9, 2.5), r_.uniform(-1.1, -.2), r_.uniform(.9, 1.9), 0; g = max(0, g); h = vz * g - 1.0 * g * g; h > -.6 and put('pp%d' % i, lambda F: bx(F, (0, 0, 0), (16, 12, .3), '#ffffff', seed=i + 1), x + vx * g, y - .35 * g, TOP + .02 + max(h, -.6), 50 * i + 200 * g, tilt=70 * math.sin(6 * g + i), roll=60 * math.sin(5 * g + 2 * i))
    else:
        r_ = np.random.RandomState(12); put('pps', lambda F: [bx(F, (30 + r_.uniform(-5, 5), 215 + r_.uniform(-5, 5), .5 + .4 * i), (16, 12, .35), '#ffffff', seed=i + 1) for i in range(7)], 0, 0, TOP)
def cam(t):
    k = ease(t / 2.4); z = ease((t - 1.45) / .6); aim((.02 + .06 * k, -.05 + .22 * z, 1.72 - .12 * z), (.06 - .02 * z, 2.4 - .35 * z, 1.08 - .11 * z), 55 + 2 * k + 15 * z, 2.2 - .45 * z, 7)
if __name__ == '__main__': import world as W; W.run(35, draw, cam)
