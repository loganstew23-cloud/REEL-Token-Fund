"""python render.py -- <out dir> <pct> <spp> <what> ...   what: still <name>[,name] | anim lo hi step"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; from moves import *
from PIL import Image, ImageFilter, ImageChops
def bloom(src, dst):
    im = Image.open(src).convert('RGB'); w = im.width; hot = im.point(lambda v: max(0, int((v - 150) * 1.6))); g = Image.new('RGB', im.size)
    for r, k in ((.008, .55), (.03, .45)): g = ImageChops.add(g, hot.filter(ImageFilter.GaussianBlur(w * r)).point(lambda v, k=k: int(v * k)))
    ImageChops.screen(im, g).save(dst, quality=94); os.path.exists(src) and src != dst and os.remove(src)
COOL = [('Sal', '#ff7a2e', '#ffe2b0', '#ff3d5a', '#07070c'), ('Blu', '#1f7bff', '#d6f4ff', '#ffd23f', '#2a0614'), ('Gre', '#22c77a', '#f2ffd0', '#8b3dff', '#07070c')]
SPEC = [('#ff8a3c', '#ffe9c8', '#ff4d4d'), ('#3fa9ff', '#e6f7ff', '#1f5fd0'), ('#ffd23f', '#fff6d0', '#ff8a1f'), ('#b06bff', '#f3e4ff', '#ff4fb0'), ('#c9d6e6', '#ffffff', '#6f8fb0'), ('#35d6a0', '#e8fff2', '#128a86')]
def flops(spots): return [Flop(f'Fl{i}', (x, y, z), yaw, k, *SPEC[i % 6], seed=i + 1, every=1 if i % 4 else 2, H=.38 + .14 * ((i * 7) % 3), tall=(.2, .15, .25)[i % 3]) for i, (x, y, z, yaw, k) in enumerate(spots)]
def floor_spots(n, seed, x=(-3.6, 3.6), y=(-3.2, 2.4), keep=(), d=.95):
    r = np.random.default_rng(seed); out = []
    for _ in range(4000):
        p = (r.uniform(*x), r.uniform(*y))
        if all(math.hypot(p[0] - a[0], p[1] - a[1]) > d for a in out) and all(math.hypot(p[0] - a, p[1] - b) > c for a, b, c in keep): out.append((*p, 0, r.uniform(0, 360), r.uniform(.85, 1.15)))
        if len(out) == n: break
    return out
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, pct, spp = a[0], int(a[1]), int(a[2]); os.makedirs(out, exist_ok=True); W = World(); shot_setup(pct, spp); W.sc.render.threads_mode = 'FIXED'; W.sc.render.threads = int(os.environ.get('RTHREADS', 4))
    M = Moose(); C = [CoolFish(*c) for c in COOL]; keep = [(0, .2, 1.25), (0, -1.2, 1.0), (-1.6, -.3, .9), (1.6, -.3, .9)]; F = flops(floor_spots(24 if 'QUICK' not in os.environ else 5, 3, keep=keep + ([(0, .2, 1.6)] if 'QUICK' in os.environ else [])))
    TH = V(0, 3.62, .9)
    def go(name):
        W.sc.render.filepath = f'{out}/{name}_raw.png'; bpy.ops.render.render(write_still=True); bloom(f'{out}/{name}_raw.png', f'{out}/{name}.jpg')
    def fishes(b, mv, pos=((-1.55, -.3), (0, -1.2), (1.55, -.3))):
        for c, (x, y) in zip(C, pos): p = mv(b); p['root'] = p['root'] + V(x, y, 0); c.pose(p, b)
    for w in a[3].split(','):
        n, _, bb = w.partition('@'); b = float(bb or 0); W.beat(b); [f.pose(b) for f in F]; fishes(b, f_rock)
        if n == 'hook': p = m_sit(b); p['root'] = p['root'] + TH; M.pose(p, 0, b); W.look((0, -7.6, 1.75), (0, 3, 2.75), 36)
        elif n in ('party', 'spinp'): p = m_wave(b) if n == 'party' else m_headspin(b); p['root'] = p['root'] + V(0, .1, 0); fishes(b, f_kick, ((-1.75, .5), (0, 2.0) if n == 'x' else (1.75, .5), (0, 30))); M.pose(p, .8, b); W.look((-.5, -5.6, 1.15), (0, 0, 1.85), 32, 4)
        elif n == 'mhead': p = m_stand(b); p['root'] = V(0, .2, 0); fishes(b, f_rock, ((-2.4, 1.6), (4, 3), (2.4, 1.6))); M.pose(p, 0, b); W.look((1.0, -3.2, 2.6), (0, 0, 2.35), 50)
        elif n == 'fhead': W.look((.5, -4.6, 1.3), (0, -1.2, 1.15), 60)
        else:
            mv = globals()[n]; p = mv(b); isf = n[0] == 'f'
            if isf: fishes(b, mv); M.pose(merge(m_sit(b), root=TH), 0, b); W.look((0, -6.4, 1.5), (0, 0, 1.25), 34)
            else: fishes(b, f_rock, ((-2.4, 1.6), (4, 3), (2.4, 1.6))); p['root'] = p['root'] + (TH if n in ('m_sit', 'm_perk') else V(0, .2, 0)); M.pose(p, .4 if n == 'm_wave' else 0, b); W.look(*(((0, -1.6, 2.7), (0, 3.6, 2.45), 40) if n in ('m_sit', 'm_perk') else ((0, -5.6, 1.7), (0, 0, 1.75), 40)))
        go(w)
