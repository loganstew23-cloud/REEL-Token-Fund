"""kit of agent r2 (shots 08-13)"""
from world import *
def mix_(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def jump_up(t, who, x, y, t0, yaw=-90, st=.3, f=None, name=None, arms=None, **kw):
    """sits on the pew until t0, then jumps up to stand in front of it with both arms thrown up. arms = 0..1 instead of the timing"""
    u = ease((t - t0) / .2); a = ease((t - t0 - .05) / .2) if arms is None else arms; o_ = 1 + .10 * math.sin(math.pi * clamp((t - t0) / .3)); sh = wave(t, 3.1)
    hip, ln, hd = (26 * u, 1.0 * wave(t, 1.3) * u, 47 + (62.6 - 47) * u * o_), 10 - 14 * u + 1.5 * sh * u, (6 * wave(t, .9) * u, 12 - 24 * u + 2 * sh * u, 4 * wave(t, 1.1) * u)
    HM = Tr(*ap(Tr(*hip) @ Ry(ln), (2.2, 0, 51.5))) @ Rz(hd[0]) @ Ry(hd[1]) @ Sc(1.95) @ Tr(2.4, 0, 11.2)
    H = [mix_(tuple(ap(HM, (10.6, s * 4.2, -8.2))), (36 + 3 * wave(t, 2.6, .2 * s), (43 + 3 * wave(t, 2.1, .3 * s)) * s, 160 + 5 * wave(t, 2.9, .25 * s)), a) for s in (1, -1)]; P = [mix_((-1, -.35 * s, 0), (.75, -.4 * s, .15), a) for s in (1, -1)]
    q = dict(hip=hip, lean=ln, feet=((34, 10, 0, 0), (33, -9, 0, 0)), hands=H, palm=P, grip=(.45 - .35 * a, .45 - .35 * a), elbow=((-.1, 1, -.4), (-.1, -1, -.4)), head=hd, brow=.95, st=st) | dress(who) | kw
    def g(F): o = person(F, who, **q); extra(F, who, o); f and f(F, o)
    put(name or who, g, x, y, 0, yaw)
def vapour(F, p, t, seed=0, h=20, r=.55):
    """thin wavy thread of steam that rises and thins out"""
    u = (t * .55 + seed * .37) % 1; a = 1 - abs(2 * u - 1) ** 2; z0 = 16 * u; n = 9
    if a > .08: F.tube([A3(p) + [1.6 * math.sin(i * .9 + seed + 3 * t), 1.6 * math.sin(i * .8 + 2 * seed + 2.6 * t), z0 + h * a * i / (n - 1)] for i in range(n)], [r * a * math.sin(math.pi * (i + .6) / (n + .2)) + .02 for i in range(n)], '#ffffff', 6, lump=0)
def headM(hip, lean, twist, head):
    """the head matrix person() will use, to know where a hand must go before the person is drawn"""
    return Tr(*ap(Tr(*hip) @ Rz(twist) @ Ry(lean), (2.2, 0, 51.5))) @ Rz(twist + head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(1.95) @ Tr(2.4, 0, 11.2)
def wink(F, HM, s, w):
    """closes ONE eye of the pigeon: s = +1 his left, w 0..1. A lid shell swings down over the eyeball, with a cheek pushed up from below"""
    if w < .05: return
    V, T_ = ico(4); C = A3((.50, s * .60, .16)); lk = unit((.62, s * .80, 0)); sd = unit(np.cross((0, 0, 1), lk)); up = np.cross(lk, sd); D = V @ np.stack([lk, sd, up], 1); el = np.degrees(np.arctan2(D[:, 2], D[:, 0]))
    cut = 62 - 78 * w; q = np.where(el < cut, .30, .385); lo = -62 + 44 * w; q = np.maximum(q, np.where(el < lo, .378, 0)); q = np.where(np.abs(D[:, 0]) < -9, 0, q); e = np.minimum(np.abs(el - cut), 40) if w < .9 else np.abs(el - lo)
    F.add(C + V * q[:, None], T_, lerp(np.tile(L('#a7a9c4'), (len(V), 1)), np.array([.02, .014, .018]), ss(5, 1.5, e) * (D[:, 0] > 0)), 'skin', HM)
