"""The 30 s show: 720 frames, 24 fps, frame 0 = beat 0. Shots live in q1.py .. q6.py (contract: ../CONTRACT.md).
python show.py -- anim   <lo-hi> [pct spp]            final frames -> ../renders/tmp/shot01/f_NNNN.jpg (resumable, several workers may share a range)
python show.py -- sheet  <b0> <b1> <out.jpg> [step] [pct] [spp]   contact sheet of consecutive frames (beat printed on each)
python show.py -- check  <b0> <b1>                    no render: feet sliding / under the floor, faces in frame, hits against the beat"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from render import *; from PIL import ImageDraw, ImageEnhance
import importlib
from bpy_extras.object_utils import world_to_camera_view
BEAT, FPS, N = .7066, 24, 720; HALF = .5 / FPS / BEAT; TH = V(0, 3.62, .9); AWAY = V(0, 0, -60)
bof = lambda n: n / FPS / BEAT
def hit(b, strong=None):
    """Camera punch 0..1: rises in the last .1 beat, peaks ON the beat, gone well before the next."""
    k = round(b) if b % 1 > .9 else math.floor(b); s = (1. if k % 4 == 0 else .72) if strong is None else strong; f = b - k
    return s * (math.exp(-f * 6.5) if f >= 0 else (1 + f / .1) ** 2), k, f
class Show:
    def __init__(s, n_flop=30, pct=75, spp=16):
        s.W = World(); shot_setup(pct, spp); r = s.W.sc.render; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('RTHREADS', 4)); s.M = Moose(); s.C = [CoolFish(*c) for c in COOL]; s.F = flops([(0, 0, -60, 0, 1)] * n_flop); s.L = {o: (o.location.copy(), o.rotation_euler.copy(), o.data.energy, tuple(o.data.color)) for o in bpy.data.objects if o.type == 'LIGHT'}; s.shots = []; s.lay = {}
        for q in range(1, 7):
            if os.path.exists(f'{HERE}/q{q}.py'): s.shots += importlib.import_module(f'q{q}').SHOTS
        s.shots.sort(key=lambda a: a[0])
    # ---- what a shot may call (every frame starts clean: nobody on stage, lights at rest)
    def moose(s, pose, at=(0, .2, 0), yaw=0., jaw=0., glasses=1.):
        p = dict(pose); p['root'] = p['root'] + np.asarray(at, float); p['spin'] = p['spin'] + V(yaw, 0, 0); s.M.pose(p, jaw, s.b, glasses); s.on.add('M')
    def fish(s, i, pose, at, yaw=0.):
        p = dict(pose); p['root'] = p['root'] + np.asarray(at if len(at) == 3 else (*at, 0), float); p['spin'] = p['spin'] + V(yaw, 0, 0); s.C[i].pose(p, s.b); s.on.add(i)
    def floppers(s, key, n=24, seed=3, keep=(), x=(-3.6, 3.6), y=(-3.2, 2.0), d=.95, spots=None):
        """Lays out n flopping fish; keep = [(x, y, radius)] stays free. spots = [(x, y, z, yaw, size)] by hand. Same key = same layout."""
        if key not in s.lay: s.lay[key] = spots or floor_spots(n, seed, x, y, keep, d)
        for f, (x_, y_, z_, yw, k) in zip(s.F, s.lay[key]): f.pos, f.yaw, f.k = V(x_, y_, z_), yw, k; f.h.scale = (k,) * 3; f.pose(s.b)
        s.nf = len(s.lay[key])
    def spot(s, at, energy=None):
        o = s.W.spot; o.rotation_euler = (Vector([float(q) for q in at]) - o.location).to_track_quat('-Z', 'Y').to_euler()
        if energy: o.data.energy = energy
    def frame(s, b):
        s.b = b; s.on = set(); s.nf = 0; s.punch = 1.
        for o, (l, r, e, c) in s.L.items(): o.location, o.rotation_euler, o.data.energy, o.data.color = l, r, e, c
        for f in s.F: f.pos = AWAY; f.pose(b)          # shots may pose only some of them
        s.W.beat(b); sh = [q for q in s.shots if q[0] <= b + HALF][-1]; s.shot = sh; loc, at, lens, *roll = sh[2](s, b, b - sh[0])
        if 'M' not in s.on: s.M.pose(P(root=AWAY), 0, b)
        for i in range(3):
            if i not in s.on: s.C[i].pose(P(root=AWAY), b)
        h, k, f = hit(b); h *= s.punch; sd = 1 if k % 2 else -1; loc, at = np.asarray(loc, float), np.asarray(at, float); dst = np.linalg.norm(at - loc); fw = nrm(at - loc); rt = nrm(np.cross(fw, V(0, 0, 1))); up = np.cross(rt, fw)
        dec = h if f >= 0 else 0; ph = max(f, 0) * BEAT * math.tau; shx, shz = sd * .011 * dec * math.sin(ph * 7.3), -.016 * dec * math.cos(ph * 6.1); at = at + (rt * shx + up * shz) * dst
        s.W.look(loc, at, lens * (1 + .075 * h), (roll[0] if roll else 0) + sd * 2.2 * h); s.h = h
    def render(s, dst):
        raw = f'{dst}.{os.getpid()}.png'; s.W.sc.render.filepath = raw; bpy.ops.render.render(write_still=True); tmp = f'{dst}.{os.getpid()}.jpg'; bloom(raw, tmp); im = Image.open(tmp).convert('RGB'); h, w = max(0, s.h), im.width
        if h > .05:
            d = int(round(w * .0045 * h)); r, g, bl = im.split(); r = ImageChops.offset(r, d, 0); bl = ImageChops.offset(bl, -d, 0); q = Image.merge('RGB', (r, g, bl)); q.paste(im.crop((0, 0, d, im.height)), (0, 0)); q.paste(im.crop((w - d, 0, w, im.height)), (w - d, 0)); im = ImageEnhance.Brightness(q).enhance(1 + .13 * h)
        im.save(tmp, quality=95, subsampling=0); os.replace(tmp, dst)
def frames(b0, b1): return [n for n in range(N) if b0 - HALF <= bof(n) < b1 - HALF]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    if a[0] == 'anim':
        lo, hi = map(int, a[1].split('-')); S = Show(pct=int(a[2]) if len(a) > 2 else 75, spp=int(a[3]) if len(a) > 3 else 16); D = os.path.normpath(f'{HERE}/../renders/tmp/shot01'); os.makedirs(D, exist_ok=True)
        for n in range(lo, hi + 1):
            p = f'{D}/f_{n:04d}.jpg'; lk = p + '.lock'
            if os.path.exists(p): continue
            try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            try: S.frame(bof(n)); S.render(p); print('done', n, flush=True)
            finally: os.remove(lk)
    if a[0] == 'sheet':
        b0, b1, out = float(a[1]), float(a[2]), os.path.abspath(a[3]); st, pct, spp = [int(q) for q in (a[4:] + ['2', '20', '4'][len(a) - 4:])]; S = Show(pct=pct, spp=spp); os.makedirs(os.path.dirname(out), exist_ok=True); T = []
        for n in (frames(b0, b1) or [round(b0 * BEAT * FPS)])[::st]:
            S.frame(bof(n)); p = f'{out}.{n}.jpg'; S.render(p); im = Image.open(p).copy(); os.remove(p); ImageDraw.Draw(im).text((4, 4), f'{n} b{bof(n):.2f}', fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0)); T.append(im)
        c = min(8, len(T)); w, h = T[0].size; sh = Image.new('RGB', (c * w, -(-len(T) // c) * h)); [sh.paste(t, (i % c * w, i // c * h)) for i, t in enumerate(T)]; sh.save(out, quality=88); print('sheet', out, len(T))
    if a[0] == 'check':
        b0, b1 = float(a[1]), float(a[2]); S = Show(pct=5, spp=1); prev = {}; ch = {}; sc = S.W.sc
        for n in frames(b0, b1):
            b = bof(n); S.frame(b); bpy.context.view_layer.update(); who = [('moose', S.M)] * ('M' in S.on) + [(f'fish{i}', S.C[i]) for i in range(3) if i in S.on]
            for nm, c in who:
                q = world_to_camera_view(sc, S.W.cam, c.hd.matrix_world.translation); f_ = '' if .1 < q.x < .9 and .08 < q.y < .92 and q.z > 0 else f' HEAD OUT ({q.x:.2f},{q.y:.2f})'
                for i in (0, 1):
                    p = np.array(c.F[i].matrix_world.translation); k = (nm, i, S.shot[0]); o = prev.get(k); g = S.__dict__.get('ground', 0.)
                    if p[2] < g - .03: f_ += f' foot{i} UNDER {p[2]:.2f}'
                    if o is not None and p[2] < g + .03 and o[2] < g + .03 and (d := np.linalg.norm(p[:2] - o[:2])) > .035: f_ += f' foot{i} slides {d:.3f}'
                    prev[k] = p
                if f_: print(f'{n} b{b:.2f} {nm}:{f_}')
                ch.setdefault((nm, S.shot[0]), []).append((b, c.ch.copy(), c.hd.matrix_world.translation.copy()))
        for (nm, s0), v in ch.items():
            bs = np.array([q[0] for q in v]); P_ = np.array([np.concatenate([q[1], q[2]]) for q in v]); sp = np.linalg.norm(np.diff(P_, axis=0), axis=1); print(f'{nm} shot@{s0}: biggest body moves (units per frame, at beat):', ' '.join(f'{sp[i]:.2f}@{bs[i]:.2f}' for i in np.argsort(-sp)[:6]))
