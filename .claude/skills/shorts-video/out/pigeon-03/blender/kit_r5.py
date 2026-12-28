"""Helpers of agent r5 (shots 19-22): the old man on his bench up close, bird walk, hen sit, a hand whose fingers bend one by one."""
import claybody as CB; from world import *
_hand = CB.hand
def hand5(F, w, R, col, s, grip=.4):
    """like claybody.hand; grip may also be (index, middle, ring, little, thumb)"""
    if np.isscalar(grip): return _hand(F, w, R, col, s, grip)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = w; F.blob((4.2, 0, 0), (5.4, 4.8, 2.7), col, 2, .05, M, seed=4)
    for i in range(4):
        g = grip[3 - i]; y = (-3.3 + 2.2 * i) * s; a = 0; p = A3((7.6, y, .2)); P = [p]                # i = 3 sits beside the thumb = index
        for l in (3.4, 3.0, 2.4): a += math.radians(8 + 74 * g); p = p + l * A3((math.cos(a), 0, -math.sin(a))); P.append(p)
        F.tube(P, (1.5, 1.45, 1.35, 1.1), col, 6, M=M, seed=i)
    g = grip[4]; F.tube([(2.0, 3.8 * s, -.4), (5.0, (6.4 - 2.4 * g) * s, -1.4 - 1.6 * g), (8.0, (6.6 - 4.6 * g) * s, -2.2 - 3.6 * g)], (1.8, 1.6, 1.2), col, 6, M=M, seed=9)
CB.hand = hand5
def L3(a, b, u): return tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u)
STEP = 13.0                                                                # bird units a foot reaches ahead / behind
def birdwalk(ph, step=STEP):
    """pigeon kwargs; ph = distance / birdstride(s). The head stays put in the air, then jumps ahead, twice per ph"""
    fe = []
    for i, q in enumerate((1, -1)):
        f = (ph + .5 * i) % 1; du = .6
        if f < du: fe.append((2 + step * (1 - 2 * f / du), 7 * q, 0))
        else: u = (f - du) / (1 - du); fe.append((2 + step * (-1 + 2 * ss(0, 1, u)), 7 * q, 7 * math.sin(math.pi * u)))
    h = (ph * 2) % 1; x = 5 - 12 * h / .72 if h < .72 else -7 + 12 * ss(.72, 1, h); return dict(feet=fe, hx=(x, -.10 * abs(x)), z=-1.4 + 1.2 * math.cos(4 * math.pi * ph), roll=3.5 * math.cos(2 * math.pi * ph))
def birdstride(s=.5, step=STEP): return 2 * step / .6 * s / 100            # metres per ph
def wpos(o, yaw, p, k=.01):
    """world point of a model point p (cm) of a figure put at o = (x, y, z) with yaw"""
    q = ap(Rz(yaw), p) * k; return q[0] + o[0], q[1] + o[1], q[2] + o[2]
_L = {}
def glow(name, loc, e, r=.12, col=(1, .72, .32)):
    """a small warm lamp; e = watts now. Make it first in run(props=lambda: glow(...)), then only move and dim it in draw"""
    o = bpy.data.objects.get(name)
    if o is None: l = bpy.data.lights.new(name, 'POINT'); l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.data.energy = e
def leash_heap(F, a, floor=(40, -36)):
    """the old man's blue leash from the hand a down to the grass, nobody on it"""
    x, y = floor; rope(F, a, (x, y, 2), 8, .9); F.tube([(x, y, 1.5), (x + 12, y + 4, 1.5), (x + 20, y - 6, 1.5), (x + 32, y - 2, 1.5)], .9, '#2f6fe0', 6); ring(F, (x + 37, y - 4, 1.6), 6.5, 1.3, '#e0342e', 'z')
def goodboy(t, t0=1.92):
    """mouth of the old man for his two words, t0 = start of 'good': oo ... b ... oy, then a warm smile"""
    k = (0, .05, .11, .17, .215, .26, .36, .45, .54, .62); f = lambda *v: float(np.interp(t - t0, k, v)); return dict(open=f(0, .30, .40, .22, 0, .05, .62, .48, .20, 0), round=f(0, .8, 1, .5, 0, .5, .9, .35, 0, 0), smile=f(1.7, .7, 0, .5, .9, .4, .2, 1.2, 2.1, 2.3))
def hen(F, sit, s=.5, legs=None, **k):
    """pigeon, sit 0 standing .. 1 settled like a hen on what is under his feet"""
    pigeon(F, s, z=-20.5 * sit, legs=sit < .72 if legs is None else legs, **({'puff': 1 + .10 * sit, 'feet': ((-2, 6, 0), (4, -6, 0))} | k))
SHOE = 10.0                                                                # cm, top of the shoe over the toes
