"""31: "I said, you KICKED me, Gary" (T0 47.0). Hero screams into the receiver he clutches in one foot; every feather stands up, he blows up to twice his size on 'kicked' (.68), the halo spins like a saw"""
from kit_r5 import *
T0 = 47.0; HERO = (0, 2.2, DTOP)
def draw(t):
    heaven(hole=(0, 420, 260)); desk_(); m = talk(T0 + t)['open']
    b = snap(t, .64, .10); rage = .25 * snap(t, .02, .12) + .75 * b; pop = b * math.exp(-7 * max(0, t - .74)) * math.cos(26 * (t - .74)); z = .5 * (1 + .85 * rage + .16 * pop); sh = rage * wave(t, 11)
    spin = 90 * t + 1500 * max(0, t - .64) ** 1.15
    hd = (4 - 8 * snap(t, .42) + 10 * snap(t, .68) - 8 * snap(t, 1.14) + 2 * sh, 2 - 9 * m * rage, 3 * sh)
    def h(F):
        f = (25, -4 + .5 * sh, 17)
        o = pigeon(F, z, pitch=6 - 3 * sh, roll=2 * sh, feet=((0, 3, 0), f), wings=(28 + 26 * rage + 14 * wave(t, 7), 28 + 26 * rage + 14 * wave(t, 7, .13)), head=hd, hx=(5 * m - 2, 0), tail=24 * rage, puff=1 + .20 * rage + .05 * pop, lid=.30 - .16 * rage, open=max(m, .12), tuft=-1.6 * rage, st=.05)
        halo(F, o['head'], spin % 360, 15, -9, 1.75 + .3 * rage)
        for s in (1, -1): F.tube([ap(o['head'], p) for p in ((.12, 1.02 * s, .66 + .12 * rage), (.42, .97 * s, .60), (.74, .74 * s, .50 - .07 * rage), (.92, .52 * s, .42 - .10 * rage))], tuple(np.array((.4, 1.5, 1.6, .6)) * (z / .5) * (.6 + .5 * rage)), '#4b5a86', 7, lump=.05)      # angry brows
        ruffle(F, o['body'], rage, t); q = np.random.RandomState(8)
        for i in range(26):                                                # feathers stand up round the neck too
            a, u = q.uniform(0, 2 * math.pi), q.uniform(.1, 1); r = .72 + .15 * u; p = A3((-.28 + r * math.cos(a), r * math.sin(a), -.55 - .8 * u)); d = unit((math.cos(a), math.sin(a), .55)); F.tube([p - d * .1, p + d * .22 * rage, p + d * (.30 + .30 * q.uniform()) * rage + [0, 0, .05]], (.10, .09, .01), mix('#22a07f', '#8a4fd0', .5 * (i % 3 == 0)), 5, .4, o['head'], seed=i, lump=.05)
        a = A3(f) * z + [2, 0, 1]; H = o['head']; e = A3(ap(H, (2.75, .05, -.62))); y = unit(a - e); zz = A3((1, 0, 0)); zz = unit(zz - y * (zz @ y)); k = 1.5 * (z / .5) ** .75; M = frame_(np.cross(y, zz), y, zz, e + y * 11.2 * k + zz * 3.6 * k) @ Sc(k); receiver(F, M, '#23242e'); c = ap(M, (0, 11.4, 1.5)); cord(F, c, (3, 31, 13), 17, 1.4, '#23242e')      # mouth cup in front of the beak, grip in his foot
    put('hero', h, *HERO, -122)
    j = .8 * abs(wave(t, 9)) * rage; put('ph', lambda F: phone(F, (0, 0, 0), '#23242e', off=1, jump=j), .27, 1.98, DTOP, -80)
    for i in range(16):                                                    # loose feathers blown off him on 'kicked'
        q = np.random.RandomState(i + 3); a, v, s0 = q.uniform(-.3, 3.4), q.uniform(.5, 1.1), q.uniform(0, .5); u = t - .68 - .15 * s0
        if u > 0: put('fe%d' % i, lambda F: pfeather(F, Rz(300 * u * (s0 - .2)) @ Ry(200 * u * v) @ Rx(90 * i), .30 + .25 * s0), v * math.cos(a) * (1 - math.exp(-2.6 * u)) * .75, 2.35 + .2 * s0, DTOP + .42 + v * math.sin(a) * (1 - math.exp(-2.6 * u)) * .65 - .16 * u * u)
    for i, (x, z_, r) in enumerate(((-1.9, 3.7, 46), (-1.0, 4.1, 30))): put('moon%d' % i, lambda F: moon(F, (0, 0, 0), r), x, 9, z_, -80)
def cam(t): b = snap(t, .61, .10); aim((.12 - .04 * t, .60, DTOP + .26), (-.085 - .05 * b, 2.2, DTOP + .33 + .23 * b), 86 - 31 * b, 1.35, 7)
if __name__ == '__main__': import world as W; W.run(31, draw, cam, place='cloud')
