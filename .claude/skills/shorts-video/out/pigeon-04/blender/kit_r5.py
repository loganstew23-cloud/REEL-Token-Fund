"""helpers of shots 24-28: one open wing, falling loaves, cheering people"""
import world as W; from world import *
from p3_r1 import ramp
def onewing(F, i, ang, fn=mayor, s=.5, **k):
    """bird with only wing i (0 left, 1 right) open at ang degrees, the other one folded. Call it first in the Fig"""
    n = len(F.P); o = fn(F, s, **k); q = {a: b for a, b in k.items() if a not in ('hat', 'drop', 'tip', 'sash_', 'st', 'painted', 'wipe')}; G = Fig(); pigeon(G, s, wings=(ang, ang), st=.2, **q); a = n + 17 + 4 * i; F.P[a:a + 4] = G.P[17 + 12 * i:29 + 12 * i]; return o
def loaf(F, t, t1, p, yaw=0, k=1.0, tip=0, seed=1, spin=1.0, top=2.2, side=0):
    """loaf (26 cm x k) that lands at p (cm) at time t1, with two small bounces. Nothing is drawn while it is more than top metres up"""
    u = t1 - t; p = A3(p); q = np.random.RandomState(seed)
    if u > 0: h = 490 * u * u + 120 * u; r = u * spin
    else: v = -u; h = 5.5 * math.sin(math.pi * v / .17) if v < .17 else 1.6 * math.sin(math.pi * (v - .17) / .10) if v < .27 else 0; r = 0
    if h > top * 100: return
    p = p + [side * max(0, u), 0, 0]; bread(F, Tr(*(p + [0, 0, h])) @ Rz(yaw + r * q.uniform(-500, 500)) @ Ry(tip + r * q.uniform(-700, 700)) @ Sc(k))
def heap(seed, layers, top, at, slope=.62, rings=((.17, 6), (.31, 9), (.46, 13)), dz=6.0, front=None):
    """[(landing time, point cm, yaw, tip, seed)]: rings of loaves round a bird at `at` (cm), layer after layer; top = f(layer) landing time, slope = how steep the hill is"""
    q = np.random.RandomState(seed); O = []
    for l in range(layers):
        for R, n in rings:
            for j in range(n):
                a = 360 * (j + .5 * (l % 2)) / n + q.uniform(-9, 9); r = 100 * R * q.uniform(.93, 1.08); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); z = at[2] + dz * l + 3.5 - slope * (r - 17) + q.uniform(-1, 1)
                O.append((top(l) + q.uniform(-.09, .09), (at[0] + r * c, at[1] + r * s, z), a + 90 + q.uniform(-24, 24), q.uniform(-9, 9), 1 + int(q.randint(9999))))
    return O
def cheer(t, who, x, y, yaw, t0, f=2.2, p=0, z0=140, reach=10, **kw):
    """stands easy, from t0 on throws both hands up to catch, bobbing"""
    u = ease((t - t0) / .22); w = [wave(t, f, p + .4 * i) for i in (0, 1)]; H = [A3((14, 27 * s, 60)) * (1 - u) + A3((reach, (38 + 2 * w[i]) * s, z0 + 5 * w[i])) * u for i, s in enumerate((1, -1))]; pl = [tuple(A3((0, -.35 * s, -1)) * (1 - u) + A3((.25, -.1 * s, .9)) * u + A3((.6, 0, 0)) * math.sin(math.pi * u)) for s in (1, -1)]
    stander(t, who, x, y, yaw, p=p, hands=H, palm=pl, grip=(.45 - .25 * u,) * 2, head=(12 * wave(t, .3, p) * (1 - u), 2 - 20 * u, 3 * wave(t, .7, p)), hip=(0, 1.2 * wave(t, .3, p), 62.6 + u * 1.2 * abs(wave(t, f * .5, p))), **kw)
def loaves(name, t, L_, x, y, z=0, k=1.0, spin=1.0, top=2.2, side=0):
    """side = cm/s: loaves in front of the bird come in from the sides, never across his face. L_ = [(landing time, point cm, yaw, tip, seed)]"""
    F = Fig(); [loaf(F, t, a, p, yw, k, ti, s, spin, top, side * (1 if p[0] > 0 else -1) * (p[1] < 12)) for a, p, yw, ti, s in L_]
    if F.P: F.build(name, (x, y, z), .01)
def cloth(F, M, k=1.0, t=0, h=34, r=16, col='#8a4fd0'):
    """sheet over something about h cm high, M = middle of its base; k 1 = standing over it .. 0 = hanging thin from its tip"""
    A, N = 26, 7; V = [(0, 0, h)]
    for i in range(1, N + 1):
        u = i / N; q = (r * (.42 + .58 * u ** .8) if i > 1 else r * .38) * (.42 + .58 * k)
        for j in range(A): a = 2 * math.pi * j / A; w = 1 + (.05 + .17 * u) * math.sin(5 * a + 1.1) * (1.4 - .4 * k) + .06 * u * math.sin(8 * a + 7 * t); V.append((q * w * math.cos(a), q * w * math.sin(a), h - h * (1.35 - .35 * k) * (u - .10 * (i == 1) * k)))
    T_ = [(0, 1 + j, 1 + (j + 1) % A) for j in range(A)] + [t_ for i in range(N - 1) for j in range(A) for a, b in [(1 + i * A + j, 1 + i * A + (j + 1) % A)] for t_ in ((a, a + A, b), (b, a + A, b + A))]; F.add(V, T_, col, 'clay', M, seed=3)
def sculpture(F, M, eye=0):
    """props.ugly_statue in M with two wonky pupils; eye > 0: its big eye falls off, eye = seconds since then"""
    n = len(F.P); ugly_statue(F, M); F.P.pop(n + 3); k = len(F.P); F.blob((9.4, 6, 27.4), (3.3,) * 3, '#efeadd', 2, .04, M); F.blob((12.0, 7.0, 28.6), (1.15, 1.3, 1.3), '#2c2a28', 1, .04, M)
    if eye > 0:
        for i in (k, k + 1): w, a, c, m, r = F.P[i]; F.P[i] = (w + A3((22 * min(eye, .6) + 1.5, 0, 26 * min(eye, .6) - 490 * eye * eye)), a, c, m, r)
        F.blob((8.2, 5.4, 26.8), (1.6,) * 3, '#8f897c', 1, .1, M)
    F.blob((11.0, -4.2, 26.2), (1.9,) * 3, '#efeadd', 2, .04, M); F.blob((12.5, -4.9, 25.4), (.75, .8, .8), '#2c2a28', 1, .04, M)
# ------------------------------------------------------------------ time lapse
def tint_world():
    """run(props=...): puts a colour in front of the photo sky, moved by daylight()"""
    N, K = bpy.context.scene.world.node_tree.nodes, bpy.context.scene.world.node_tree.links; b = N['Background']; s = b.inputs[0].links[0].from_socket; m = N.new('ShaderNodeVectorMath'); m.name = 'tint'; m.operation = 'MULTIPLY'; m.inputs[1].default_value = (1, 1, 1); K.new(s, m.inputs[0]); K.new(m.outputs[0], b.inputs[0])
def daylight(ph, mood=(1, 1, 1), e=4.6):
    """ph = days since noon (whole number = noon = the light of all the other shots). Sun runs across the sky, night is dim blue"""
    d = .5 + .5 * math.cos(2 * math.pi * ph); f = (ph + .5) % 1 - .5; dusk = math.exp(-((d - .35) / .22) ** 2); c = (np.array([.36, .44, .70]) * (1 - ss(0, .9, d)) + np.array([1, 1, 1.0]) * ss(0, .9, d)) * (1 + dusk * np.array([.16, .02, -.10])) * np.array(mood)
    bpy.context.scene.world.node_tree.nodes['tint'].inputs[1].default_value = tuple(float(v) for v in c); o = bpy.data.objects['sun']; o.data.energy = e * float(ss(.12, .8, d)); o.data.color = (1, .9 - .22 * dusk, .76 - .36 * dusk); o.rotation_euler = (math.radians(90 - (10 + 30 * d)), 0, math.radians(-48 + 150 * f))
def leaf(F, p, r, yaw, tip, col, seed=1):
    M = Tr(*p) @ Rz(yaw) @ Ry(tip); F.add([(-r, 0, 0), (-.3 * r, .55 * r, .15 * r), (.5 * r, .42 * r, .1 * r), (1.15 * r, 0, -.1 * r), (.5 * r, -.42 * r, .1 * r), (-.3 * r, -.55 * r, .15 * r), (.1 * r, 0, -.05 * r)], [(6, i, (i + 1) % 6) for i in range(6)] , col, 'clay', M, seed=seed)
def web(F, a, b, c, g, n=7, arcs=7, r=.10, col='#ffffff'):
    """cobweb in the corner a, threads run to the points between b and c; g 0..1 = how much is spun"""
    a, b, c = A3(a), A3(b), A3(c); E = []
    for i in range(n): u = i / (n - 1); e = b + (c - b) * u; e = e + (a - e) * .30 * math.sin(math.pi * u); E.append(e); k = ease((g - .05 * i) / .30); k > .02 and F.tube([a, a + (e - a) * k * .5, a + (e - a) * k], r * 1.25, col, 4, lump=0, mat='horn')
    for j in range(1, arcs + 1):
        q = j / arcs * .97; s = (g - .30 - .085 * j) / .10 * (n - 1)
        for i in range(n - 1):
            k = clamp(s - i)
            if k > .02: p0, p1 = a + (E[i] - a) * q, a + (E[i + 1] - a) * q; m = (p0 + p1) / 2 + (a - (p0 + p1) / 2) * .10; F.tube([p0, p0 + (m - p0) * k, p0 + (m - p0) * min(1, 2 * k) + (p1 - m) * max(0, 2 * k - 1)], r, col, 4, lump=0, mat='horn')
def spider(F, p, t, r=1.0):
    p = A3(p); F.blob(p, (r, r, 1.15 * r), '#26222c', 2, .04); F.blob(p - [0, 0, 1.5 * r], (.62 * r,) * 3, '#3a3440', 2, .03)
    for s in (1, -1):
        for i in range(4): a = math.radians(-50 + 34 * i); w = .25 * math.sin(t * 9 + i + s); k = p + [0, s * 1.7 * r, r * (.9 * math.sin(a) + .5 + w)]; F.tube([p + [0, s * .6 * r, 0], k, k + [0, s * 1.0 * r, -1.1 * r]], (.16 * r, .13 * r, .06 * r), '#26222c', 4, lump=0)
        F.blob(p + [.45 * r, s * .26 * r, -1.75 * r], (.24 * r,) * 3, '#ffffff', 1, 0)
