"""2D low-poly engine (PIGEON style).  import lp2d as L
Everything is a flat 2D shape cut into triangles. Each shape is puffed up a little (rings get a height), so every
triangle has a direction and catches the scene's lights: flat cut-out pictures with real night light on the facets.
Units = pixels of a 1080x1920 picture, y down. Mats are 3x3 numpy (T, R, S). Draw order = call order.
  m = mesh([(x,y)...], '#hex', puff=6)     cached triangle mesh; colour may be a function (x,y)->rgb
  C = Canvas(lights, ambient); C.draw(m, mat); C.glow(...); C.save(path)
Speed: about 0.5 s a frame at SS=2 on one core."""
import math, random, functools
import numpy as np, shapely
try: import skia                      # only the flat 2D Canvas needs it (Blender's python has none)
except ImportError: skia = None
from shapely.geometry import Polygon
from scipy.spatial import Delaunay

W, H = 1080, 1920

def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)], float) / 255
    return np.array(c, float)
def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t
def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)
def R(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
def S(x, y=None): return np.diag([x, x if y is None else y, 1.0])
def chain(*ms): return functools.reduce(np.matmul, ms)
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

class Mesh:
    """tri: (n,3,3) points x,y,height; col: (n,3); emit: share of own colour shown without any light"""
    def __init__(s, tri, col, emit=0.0): s.tri = np.asarray(tri, float); s.col = np.asarray(col, float); s.emit = emit

def _paint(tri, colour, jit, rr):
    c = tri.mean(1)
    col = np.array([rgb(colour(x, y)) if callable(colour) else rgb(colour) for x, y, _ in c])
    return np.clip(col * (1 + rr.uniform(-jit, jit, len(c)))[:, None], 0, 1)

def _cdt(poly):
    return [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(poly).geoms]

def mesh(pts, colour, puff=None, rings=2, jit=.05, seed=1, emit=0.0):
    """Shape -> outline + inner rings, each ring higher, joined by triangles."""
    P = Polygon(pts)
    if not P.is_valid: P = P.buffer(0)
    x0, y0, x1, y1 = P.bounds; w = min(x1 - x0, y1 - y0); rr = np.random.RandomState(seed)
    puff = w * .3 if puff is None else puff
    levels = [(P, 0.0)]
    for i in range(1, rings + 1):
        q = P.buffer(-w * .5 * i / (rings + 1), join_style='mitre').simplify(w * .04)
        if q.is_empty or q.geom_type != 'Polygon' or q.area < w * w * .01: break
        levels.append((q, puff * math.sin(math.pi / 2 * i / rings)))
    hs = {}
    def key(p): return (round(p[0], 4), round(p[1], 4))
    for q, h in levels:
        for p in q.exterior.coords: hs[key(p)] = h * (1 + rr.uniform(-.25, .25)) if h else 0.0
    out = []
    for i, (q, h) in enumerate(levels):
        if i + 1 < len(levels):
            hole = levels[i + 1][0]; q = Polygon(q.exterior.coords, [hole.exterior.coords])
        for t in _cdt(q): out.append([[p[0], p[1], hs.get(key(p), h)] for p in t])
    tri = np.array(out)
    return Mesh(tri, _paint(tri, colour, jit, rr), emit)

def sheet(x0, y0, x1, y1, nx, ny, colour, bump=8, jit=.06, seed=1, emit=0.0, wob=.32, clip=None):
    """Big jittered triangle field: sky, ground, walls."""
    rr = np.random.RandomState(seed); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; pts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            ex, ey = 0 < i < nx, 0 < j < ny
            pts.append((x0 + (i + (rr.uniform(-wob, wob) if ex else 0)) * dx, y0 + (j + (rr.uniform(-wob, wob) if ey else 0)) * dy,
                        rr.uniform(0, bump)))
    pts = np.array(pts); tri = pts[Delaunay(pts[:, :2]).simplices]
    if clip is not None:
        G = Polygon(clip); c = tri.mean(1); tri = tri[[G.contains(shapely.Point(a, b)) for a, b, _ in c]]
    return Mesh(tri, _paint(tri, colour, jit, rr), emit)

class Canvas:
    def __init__(s, lights=(), ambient=(.3, .32, .5), SS=2):
        """lights: dicts x,y,z,rgb,pow,r (r = distance where it has fallen to a half)"""
        s.lights, s.amb, s.SS = list(lights), np.array(ambient, float), SS
        s.surf = skia.Surface(W * SS, H * SS); s.c = s.surf.getCanvas(); s.c.clear(skia.ColorBLACK); s.c.scale(SS, SS)
        s.cam = np.eye(3); s.v, s.k = [], []
    def draw(s, m, mat=None, tint=None, light=1.0, emit=None, fog=None, decal=False):
        """fog=(rgb, share). mat places the mesh in the world; s.cam moves the world on the picture."""
        M = np.eye(3) if mat is None else mat; t = m.tri; xy = t[..., :2] @ M[:2, :2].T + M[:2, 2]
        sc = math.sqrt(abs(np.linalg.det(M[:2, :2]))); p = np.concatenate([xy, t[..., 2:] * sc], -1)
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        n *= np.where(n[:, 2:] < 0, -1, 1); c = p.mean(1); lit = np.tile(s.amb, (len(c), 1)) * (.75 + .25 * n[:, 2:] - .22 * n[:, 1:2])
        for l in s.lights:
            d = np.array([l['x'], l['y'], l['z']]) - c; D = np.linalg.norm(d, axis=1, keepdims=True)
            lam = np.clip(((n * d).sum(1, keepdims=True) / D + .25) / 1.25, 0, None)
            lit = lit + lam * rgb(l['rgb']) * l['pow'] / (1 + (D / l['r']) ** 2)
        e = m.emit if emit is None else emit; col = m.col if tint is None else m.col * rgb(tint)
        out = col * (e + (1 - e) * lit * light)
        if fog: out = out * (1 - fog[1]) + rgb(fog[0]) * fog[1]
        out = np.where(out > .8, .8 + .2 * np.tanh((out - .8) / .35), out)
        q = xy @ s.cam[:2, :2].T + s.cam[:2, 2]; g = q.mean(1, keepdims=True); q = g + (q - g) * (1 + .35 / (np.abs(q - g).max((1, 2), keepdims=True) + 1))
        s.v.append(q.reshape(-1, 2)); s.k.append(np.repeat(np.clip(out, 0, 1), 3, 0))
    def flush(s):
        if not s.v: return
        v = np.concatenate(s.v); k = (np.concatenate(s.k) * 255).astype(int); s.v, s.k = [], []
        cols = ((255 << 24) | (k[:, 0] << 16) | (k[:, 1] << 8) | k[:, 2]).tolist()
        for i in range(0, len(v), 60000):
            s.c.drawVertices(skia.Vertices(skia.Vertices.kTriangles_VertexMode, [skia.Point(*a) for a in v[i:i+60000].tolist()],
                                           None, cols[i:i+60000]), skia.Paint(), skia.BlendMode.kDst)
    def _pt(s, x, y): p = s.cam @ np.array([x, y, 1.0]); return skia.Point(p[0], p[1])
    def glow(s, x, y, r, colour, a=.5, sy=1.0):
        """soft added light"""
        s.flush(); k = s.cam[0, 0]; c = rgb(colour); p = s._pt(x, y)
        f = lambda q: skia.Color4f(c[0], c[1], c[2], a * q).toColor()
        sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), r * k, [f(1), f(.36), f(.1), f(0)], [0, .3, .62, 1])
        s.c.save(); s.c.translate(p.x(), p.y()); s.c.scale(1, sy)
        s.c.drawCircle(0, 0, r * k, skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kPlus)); s.c.restore()
    def poly(s, pts, colour, a=1.0, add=False, blur=0):
        s.flush(); c = rgb(colour); q = skia.Path(); q.addPoly([s._pt(*p) for p in pts], True)
        s.c.drawPath(q, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(c[0], c[1], c[2], a), BlendMode=skia.BlendMode.kPlus if add else skia.BlendMode.kSrcOver,
                                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur) if blur else None))
    def vignette(s, a=.5, colour='#05040f'):
        s.flush(); c = rgb(colour); f = lambda q: skia.Color4f(c[0], c[1], c[2], q).toColor()
        s.c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H * .52), H * .62, [f(0), f(0), f(a)], [0, .55, 1])))
    def array(s):
        s.flush(); im = s.surf.makeImageSnapshot()
        if s.SS != 1: im = im.resize(W, H, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        return im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    def save(s, path):
        from PIL import Image; Image.fromarray(s.array()).save(path, quality=95)
