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
def receiver(F, M, col=RED):
    """props8.receiver without the pinch in the middle of the grip (tube side ran along the path there)"""
    F.tube([(0, -11, -1), (0, -6, 1.4), (0, 0, 2.0), (0, 6, 1.4), (0, 11, -1)], (2.0, 1.8, 1.9, 1.8, 2.0), col, 12, M=M, lump=.01, mat='horn', side=(1, 0, 0)); [F.tube([(0, 11 * s, .6), (0, 11.4 * s, -3.4)], (3.2, 4.2), col, 20, M=M, lump=0, mat='horn', side=(1, 0, 0)) for s in (1, -1)]
def ruffle(F, B, k, t, n=90, seed=4):
    """hero's body feathers stand on end. B = out['body'], k 0..1"""
    q = np.random.RandomState(seed)
    for i in range(n):
        a, x = q.uniform(0, 2 * math.pi), q.uniform(-20, 27); r = math.sqrt(max(.05, 1 - ((x - 5) / 34) ** 2)) * 21 * (1 + .2 * k); n_ = A3((.35 * (x - 5) / 20, math.cos(a) * .9, math.sin(a))); n_ = unit(n_); p = A3((x, r * .9 * math.cos(a), 1 + r * math.sin(a))); d = unit(n_ + A3((-.5 + .7 * (1 - k), 0, .15 + .1 * math.sin(40 * t + i)))); l = q.uniform(7, 13) * k
        if k > .02: F.tube([p - d * 2, p + d * l * .55, p + d * l], (2.6, 2.7, .3), ('#8f9bb8', '#a4b0cc', '#6d7896')[i % 3], 6, .4, B, seed=i, lump=.05)
def grey(sat=.25, val=1.0):
    """props= of run: takes the colour out of the photo (sky and street), the clay people keep theirs"""
    for nt in (bpy.context.scene.world.node_tree, bpy.data.materials['ground'].node_tree):
        for l in [l for l in nt.links if l.from_node.type == 'TEX_ENVIRONMENT']:
            h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; a, b = l.from_socket, l.to_socket; nt.links.remove(l); nt.links.new(a, h.inputs['Color']); nt.links.new(h.outputs[0], b)
def bus(F, t=0, col='#e0563a', v=2.0):
    """city bus, drives to +x, 560 long, 215 wide, 265 high, wheels on z 0, middle at the origin"""
    F.tube([(-272, 0, 152), (-262, 0, 152), (0, 0, 152), (262, 0, 152), (276, 0, 150)], (92, 108, 110, 108, 90), col, 16, 1.0, seed=2, lump=.006, sq=1.0, side=(0, 0, 1), ends=False) if 0 else bx(F, (0, 0, 150), (556, 212, 210), col, seed=2); bx(F, (0, 0, 258), (530, 196, 12), '#f3ead6', seed=3); bx(F, (0, 0, 82), (562, 216, 16), '#f3ead6', seed=4)
    for s in (1, -1):
        for i in range(6): bx(F, (-222 + 82 * i, 106 * s, 182), (70, 4, 78), '#2b3a4c', seed=5 + i, mat='horn')
        for x in (-170, 175): F.tube([(x, 96 * s, 46), (x, 110 * s, 46)], 45, '#1d1e24', 18, lump=0, side=(1, 0, 0)); F.tube([(x, 108 * s, 46), (x, 114 * s, 46)], 22, '#b8bec8', 12, lump=0, side=(1, 0, 0)); [F.blob((x + 13 * math.cos(a - 100 * v * t / 45), 114 * s, 46 + 13 * math.sin(a - 100 * v * t / 45)), (4, 2.5, 4), '#5a606c', 1) for a in (0, 2.09, 4.19)]
    for y in (-70, 70): F.blob((-280, y, 104), (5, 14, 9), '#ff2a22', 2, .02, mat='horn')
    bx(F, (-279, 0, 188), (4, 160, 70), '#2b3a4c', seed=9, mat='horn'); bx(F, (279, 0, 182), (4, 184, 86), '#2b3a4c', seed=9, mat='horn')
def leaves(t, n=26, seed=2, x=(-2.6, 2.6), y=(1.2, 6), w=1.5):
    """brown leaves chased along by the wind"""
    q = np.random.RandomState(seed)
    def g(F):
        for i in range(n):
            x0, y0, z0, k, p = q.uniform(*x), q.uniform(*y), q.uniform(0, 1) ** 2.2 * 230 + 2, q.uniform(.7, 1.5), q.uniform(0, 9); L = x[1] - x[0]; xx = (x0 - x[0] + w * k * t) % L + x[0]; M = Tr(100 * xx, 100 * y0, max(1.5, z0 + 14 * math.sin(3 * t + p))) @ Rz(200 * t * k + 70 * p) @ Rx(240 * t * k + 50 * p if z0 > 12 else 8); F.tube([(-5, 0, 0), (0, 0, .9), (6, 0, 0)], (1.2, 3.8, .3), ('#a5642a', '#c98a3a', '#7a4a26', '#b8482a')[i % 4], 6, .15, M @ Sc(k * .8), side=(0, 0, 1), seed=i, lump=.16)
    put('leaves', g, 0, 0, 0)
