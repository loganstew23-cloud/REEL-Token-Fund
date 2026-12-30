"""Helpers for shots 30 to 36 (Gary's phone call). Pure functions of time."""
from world import *; import clay
def headM(hip=(0, 0, 63), lean=3, twist=0, head=(0, 0, 0)):
    """the head matrix person() will make: needed to put hands on things at his head"""
    T0 = Tr(*hip) @ Rz(twist) @ Ry(lean); return Tr(*ap(T0, (2.2, 0, 51.5))) @ Rz(twist + head[0]) @ Ry(head[1]) @ Rx(head[2]) @ Sc(1.95) @ Tr(2.4, 0, 11.2), T0
def frame_(x, y, z, o): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o; return M
def ear_receiver(H, s=-1, off=0):
    """receiver at the ear of side s (-1 = his right). Gives (matrix in cm, hold point, palm). off = cm away from the ear"""
    e, m = A3(ap(H, (-.2, s * 9.4, .2))), A3(ap(H, (6.2, s * 8.6, -9.0))); d = unit(H[:3, 1] * -s); d = d * 1.0; y = unit(e - m); z = -unit(d - y * (d @ y)); x = np.cross(y, z); o = (e + m) / 2 + z * (3.0 + off)
    return frame_(x, y, z, o), o + z * 1.6 - y * 1.5, -z
def gary(F, t, hip=(0, 0, 62.6), lean=3, twist=0, head=(0, 0, 0), phone_=1, hat='on', lh=None, lpalm=None, lgrip=.45, col='#23242e', cord_to=None, off=0, **kw):
    """Gary with a receiver at his right ear. hat 'on' | None. lh = his left hand"""
    H, T0 = headM(hip, lean, twist, head); hands, palm, el = [lh, None], [lpalm, None], [None, None]
    if phone_: M, hands[1], palm[1] = ear_receiver(H, -1, off); el[1] = (.1, -.9, -.9)
    o = person(F, 'gary', **(dict(hip=hip, lean=lean, twist=twist, head=head, hands=hands, palm=palm, grip=(lgrip, .62), elbow=el, hat=fedora if hat == 'on' else False) | kw)); extra(F, 'gary', o)
    if phone_: receiver(F, M, col); o['rec'] = M; b = ap(M, (0, -11.4, 1.5)); cord(F, b, b + [6, 4, -46] if cord_to is None else cord_to, 18, 1.5, col)
    return o
def graymarch(): return dict(sun=(.5, 60, -30), strength=.55, expo=.1)
def pfeather(F, M, k=1.0, col='#7584ad', dark='#4b5679'):
    """one of the hero's own grey-blue feathers: curved shaft, loose vanes, white fluff at the root. 20 long along x, flat side z"""
    M = M @ Sc(k); S = lambda u: A3((-10 + 20 * u, 0, 2.6 * math.sin(math.pi * u) - 1.0)); F.tube([S(u) for u in np.linspace(-.12, 1, 9)], (.34, .34, .32, .3, .28, .24, .2, .16, .1), '#e9e4da', 6, M=M, lump=0, mat='horn'); q = np.random.RandomState(6)
    for s in (1, -1):
        for i in range(15):
            u = .10 + .88 * i / 14; w = 3.1 * math.sin(math.pi * min(1, u * .86 + .16)) ** .7; p = S(u); e = p + [2.9 - .6 * u, s * w * q.uniform(.86, 1.1), -.35]; c = mix(col, dark, .15 + .75 * ss(.5, .95, u) + .10 * (i % 2)); F.tube([p, (p + e) / 2 + [.1, 0, .25], e], (.75, .95, .3), c, 6, .3, M, side=(0, 0, 1), seed=i, lump=.04)
        for i in range(4): p = S(.02 + .03 * i); F.tube([p, p + [.4, s * 1.4, .3], p + [-.3, s * q.uniform(2, 2.8), q.uniform(-.4, .8)]], (.5, .5, .1), '#f2f3f8', 5, .5, M, side=(0, 0, 1), lump=.1, seed=i)
def on_face(who, p, **k):
    """point p (head units) pulled onto the skin of that head"""
    return clay.snapto(clay.head_field(clay.WHO[who], **k), np.array([p], np.float32), 6)[0]
