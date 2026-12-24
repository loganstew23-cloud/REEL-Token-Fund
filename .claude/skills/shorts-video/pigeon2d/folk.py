"""PIGEON style humans, look 2 (drawn like the pigeon: soft outlines, fine facets, natural colour that fades down the shape).
  folk(C, x, y, who, pose, style='real'|'giant'|'blank', flip) -> dict(hand, head, body); units: 100 = height; pose keys as cast.human
styles: real = natural proportions, small quiet face · giant = as a bird sees us: huge legs and coat, tiny head · blank = real, no face at all"""
import math, numpy as np, shapely, shapely.geometry as sg
from lp2d import Mesh, mesh, T, R, S, chain, mix, rgb
from cast import M, FLIP
STYLE = {'real': dict(hs=1.16, tw=1.0, th=1.0, ls=1.0, lw=1.0, aw=1.0, face=1), 'giant': dict(hs=.60, tw=1.42, th=1.16, ls=1.10, lw=1.12, aw=1.2, face=1), 'blank': dict(hs=1.0, tw=1.0, th=1.0, ls=1.0, lw=1.0, aw=1.0, face=0)}
# 2026 looks, own designs, never a logo. fit = baggy cut (trousers, chunky trainers, boxy top, wide sleeves); extras are drawn by the _parts below
# print: flame | web | moto | dye (painted all over the top and sleeves; dye = tie-dye swirl of the colours in dye=[...]), legprint: flame | star | dye
# bare=1 bare feet · round='#..' round glasses with tinted lenses · band='#..' headband · beard=3 long beard · pose key red 0..1 = bloodshot eyes
WHO = dict(
 shouter=dict(skin='#c99273', top='#1d1b22', leg='#26252d', shoe='#ff6a1f', trim='#ffd23c', hair='#a3a5ad', cut='quiff', wide=1.08, beard=2, old=1, eye='#4f86a8', fit=1, hood=1, bud=1, print='flame', legprint='flame'),
 lady=dict(skin='#e3b496', top='#12b5d8', leg='#8fb4e2', shoe='#ffffff', trim='#ff3d8b', hair='#a34f28', cut='claw', wide=.9, eye='#5b8f4e', freckles=1, fit=1, crop=1, rib='#1b1a22', shades='#ff9cc6', bag='#ffcf24', print='moto', legprint='star', ink='#ffffff'),
 hugger=dict(skin='#a8714f', top='#ff2f86', leg='#25232d', shoe='#ffffff', trim='#ff2f86', hair='#2b211f', cut='crop', wide=1.0, eye='#6b4526', fit=1, hood=1, cans='#e8eaf0', chain='#ffd24a', print='web', legprint='star', ink='#ff2f86'),
 walker=dict(skin='#7d4f38', top='#ffcf24', leg='#3d6fd0', shoe='#ffffff', trim='#ffcf24', hair='#1d1719', cut='crop', wide=1.0, eye='#4a2f1c', fit=1, hood=1, bud=1, print='web', legprint='star', ink='#ffffff'),
 tall=dict(skin='#2a2532', top='#2ba58c', top2='#7d47cf', leg='#3a3440', shoe='#e8697a', hair='#2a2532', cut='bucket', hat='#8a52dc', coat=2, wide=1.15, birds=1, fit=1, tech='#ffb02e'))
HEAD = [(-2.8, 1.5), (2.4, 1.5), (3, -.8), (6, -.7), (6.9, -2.2), (6.5, -3.7), (7.1, -4.6), (6.9, -5.6), (8.7, -6.6), (7.2, -9.2), (6.8, -10.7), (6.2, -13.6), (3, -15.6), (-2.2, -15.6), (-5.4, -13), (-6, -8.8), (-4.8, -4.4), (-3.2, -2.4)]
HAIR = dict(
 quiff=[(-2.6, -9.6), (-6.2, -8.6), (-7.6, -13), (-5.4, -17.4), (-.4, -19.8), (5.4, -19.6), (8.8, -17), (7.6, -14.2), (4, -14.4), (.4, -13.2)],
 crop=[(-5.8, -9.8), (-7, -13), (-4.8, -16.8), (0, -18.6), (4.6, -18), (7.8, -15.2), (7.3, -12.2), (5.7, -13.4), (4.4, -11.8), (2.8, -13.2), (1, -12), (-.6, -13), (-2.4, -10.8), (-3.8, -11.6)],
 claw=[(-4.6, -4.4), (-7.4, -6.5), (-8, -12), (-5.6, -16.6), (-1, -18.2), (4.2, -17.4), (7.2, -14), (5, -12.8), (1.6, -12.2), (-.6, -9.8), (-1.9, -7), (-3, -5)],
 short=[(-4.6, -3.6), (-6.6, -8), (-6.4, -13), (-3, -17), (3, -17.6), (7.4, -15.4), (7, -12.6), (3.6, -13), (.6, -12), (-.2, -8.4), (-2.4, -6.8), (-2.8, -4)],
 long=[(-6, 9), (-8.6, 2), (-7.6, -8), (-6.4, -14), (-2, -17.4), (3.4, -17), (6.9, -13.8), (5, -12.2), (1.4, -11.4), (-.4, -7), (-.6, 0), (-2, 7), (-4, 5)],
 balding=[(-4.4, -3.4), (-6.8, -7), (-6.4, -11.4), (-4.4, -12.4), (-2.2, -9.4), (-1.6, -6), (-2.6, -3.6)])
def _face(C, H, k, p, i):
    """Low-poly face with real parts. mouth 0..1, brow -1 angry..1 raised, lid 0..1, gaze (x, y)."""
    sk = k['skin']; dk = lambda t: mix(sk, '#5a2436', t); lt = lambda t: mix(sk, '#fff1dc', t); D = lambda n, pts, c, m=H, puff=.35, rings=1, sd=1: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=sd), m, decal=n not in ('nos', 'ear'))
    if p['blush'] > .05: D('blu%.1f' % p['blush'], [(1.4, -6.2), (2.8, -7.4), (4.8, -7.3), (5.7, -6.2), (4.6, -5), (2.4, -4.9)], mix(sk, '#ff4a55', .3 * round(p['blush'], 1)), puff=.1)
    D('nos', [(6.6, -10.2), (7.3, -9.2), (8.9, -6.5), (8.2, -5.6), (6.6, -5.5), (5.9, -6.4), (6.5, -8)], lt(.2), puff=.8, rings=2)  # nose
    D('nwg', [(5.9, -6.7), (6.8, -7), (7.3, -6), (6.8, -5.4), (6, -5.6)], dk(.14), puff=.5); D('nst', [(7, -5.75), (7.9, -5.85), (7.7, -5.45), (7, -5.4)], dk(.65), puff=.1)
    m = p['mouth']; g = 2.5 * m; sm = round(p['smile'], 1); cx, cy = 3.4 - .7 * abs(sm), -3.55 - 1.5 * sm; sk_ = '%.1f' % sm                                                                                                  # mouth
    if m > .15:
        C.draw(mesh([(cx, cy), (6.5, -4.2), (6.7, -3.7 + g * .5), (5.9, -3.4 + g), (4.1, -3.3 + g * .8)], '#4a1822', puff=.15, rings=1), H, decal=True)
        D('tee', [(4.2, -3.75), (6.4, -4.15), (6.4, -3.45), (4.4, -3.1)], '#f6efe2', puff=.1)
        C.draw(mesh([(4.3, -3.75 + g * .8), (5.8, -3.85 + g), (5.7, -3.45 + g), (4.4, -3.4 + g * .8)], '#c4525a', puff=.1, rings=1), H, decal=True)
    D('lpu' + sk_, [(cx - .1, cy), (5.2, -4.6), (6.7, -4.7), (6.9, -4.1), (5.2, -3.95)], mix(sk, '#a8343f', .5), puff=.35)
    D('lpl' + sk_, [(cx + .1, cy + .1), (5.2, -3.9), (6.6, -4), (6.4, -3.1), (4.8, -3)], mix(sk, '#b8434c', .42), H @ T(-.25 * m, g), puff=.4)
    if k.get('shades'): D('gln', [(2.6, -10.5), (7, -10.8), (7, -8.5), (5.9, -7.3), (3.5, -7.4)], k['shades'], puff=.1)
    if k.get('round'): D('rgl', [(4.9 + 2.9 * math.cos(a * .628), -8.8 + 2.7 * math.sin(a * .628)) for a in range(10)], k['round'], puff=.1)
    E = H @ T(4.9, -9.0); op = max(0, 1 - p['lid']); gx, gy = p['gaze']                                                                 # eye
    if op > .2:
        ew = p['eye']; O = E @ S(1.16 * ew, 1.2 * op * ew); D('ewh%.1f' % p['red'], [(-1.6, .15), (-.6, -.9), (.8, -.95), (1.5, 0), (.8, .8), (-.6, .8)], mix('#f6f0e6', '#f0483f', .62 * round(p['red'], 1)), O, .25); G = O @ T(.42 * gx, .25 * gy)
        D('iri', [(.78 * math.cos(a * .785), .82 * math.sin(a * .785)) for a in range(8)], k.get('eye', '#5a7f8c'), G, .1); D('pup', [(.4 * math.cos(a * 1.047), .44 * math.sin(a * 1.047)) for a in range(6)], '#150f16', G, .06); D('gli', [(-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)], '#ffffff', G @ T(.28, -.32), .03)
        D('ldu', [(-1.75, .1), (-.7, -1.15), (.85, -1.2), (1.65, -.05), (.85, -.85), (-.6, -.8)], dk(.22), O, .1); D('lsh', [(-1.8, .1), (-.65, -.95), (.85, -1), (1.7, 0), (.85, -.75), (-.6, -.7)], '#2a181c', O, .08)
    else: D('ldc', [(-1.8, -.5), (-.5, -1.2), (.9, -1.2), (1.7, -.4), (.8, .6), (-.7, .6)], lt(.08), E, .7, 2); D('lsc', [(-1.8, -.2), (0, .55), (1.8, -.2), (1.7, .2), (0, 1), (-1.7, .2)], '#2a181c', E, .1)
    D('bro', [(-2.2, .4), (-.6, -.7), (1.2, -.75), (2.2, -.1), (1.2, .15), (-.6, .2)], mix(k['hair'], '#241618', .3), chain(H, T(4.9, -11.5 - .8 * p['brow']), R(-15 * p['brow'])), .45)
    D('ear', [(-1.8, -9.4), (-.2, -10), (.6, -8.4), (0, -6.4), (-1.1, -5.4), (-1.8, -7)], dk(.1), puff=.8, rings=2); D('eai', [(-1, -8.8), (-.2, -9), (0, -7.8), (-.7, -6.8)], dk(.4), puff=.1)
    if k.get('shades'):
        for n, q in enumerate(([(2.2, -11), (7.4, -11.3), (7.4, -10.5), (2.4, -10.2)], [(2.2, -11), (2.8, -10.8), (3.8, -7.6), (3.4, -7)], [(3.4, -7.6), (6, -7.5), (6, -6.95), (3.4, -7)], [(7.4, -11.2), (7, -8.3), (6, -6.95), (5.8, -7.5), (6.6, -8.6), (6.8, -10.8)], [(2.5, -11), (2.5, -10.1), (-.9, -8.9), (-1, -9.6)])): D('gl%d' % n, q, '#1c1a22', puff=.12)
    if k.get('round'):
        rp = lambda a, q: (4.9 + 3.0 * q * math.cos(a * .628), -8.8 + 2.8 * q * math.sin(a * .628))
        for n in range(10): D('rg%d' % n, [rp(n, .93), rp(n, 1.13), rp(n + 1, 1.13), rp(n + 1, .93)], '#d9a441', puff=.12)
        D('rga', [(2, -9.4), (2, -8.8), (-1, -8.2), (-1, -8.8)], '#d9a441', puff=.12)
    if k.get('old'):
        for n, (a, b, r) in enumerate(((3.2, -13.2, -4), (3.4, -12.5, 0), (2.1, -8.6, 24), (2.2, -7.8, -10))): D('wr%d' % n, [(-1.3 if n < 2 else -.7, 0), (0, -.18), (1.5 if n < 2 else .6, 0), (0, .16)], dk(.38), chain(H, T(a, b), R(r)), .05)
    if k.get('freckles'): [D('fr%d' % n, [(-.17, 0), (0, -.17), (.17, 0), (0, .17)], dk(.35), H @ T(a, b), .03) for n, (a, b) in enumerate(((2.6, -6.4), (3.5, -6), (4.3, -6.3), (3.1, -5.4), (4.5, -5.5)))]
_pc = {}
def _paint_on(C, key, geom, colour, clip, m, **t):
    """Print on cloth: a shapely shape cut to the garment outline and into small cells, so it follows every facet."""
    if key not in _pc:
        g = geom.intersection(sg.Polygon(clip).buffer(0).buffer(-.3)); x0, y0, x1, y1 = g.bounds; tr, n = [], 2.0
        for a in np.arange(math.floor(x0 / n) * n, x1, n):
            for b in np.arange(math.floor(y0 / n) * n, y1, n):
                q = g.intersection(sg.box(a, b, a + n, b + n))
                for w in getattr(q, 'geoms', [q]):
                    if w.geom_type == 'Polygon' and w.area > .01: tr += [[(p[0], p[1], .06) for p in list(u.exterior.coords)[:3]] for u in shapely.constrained_delaunay_triangles(w).geoms]
        tr = np.array(tr); c = tr.mean(1); _pc[key] = Mesh(tr, np.array([rgb(colour(x, y)) if callable(colour) else rgb(colour) for x, y, _ in c]))
    C.draw(_pc[key], m, decal=True, **t)
def _flame(x0, x1, y, h, n, seed=0):
    """tongues of fire standing on the line y"""
    rr = np.random.RandomState(seed); w = (x1 - x0) / n; P = [(x0 - 1, y + 9), (x0 - 1, y)]
    for j in range(n): a = x0 + j * w; k = h * (.62 + .38 * ((j * 2 + seed) % 3) / 2); P += [(a, y - k * .1), (a - w * .1, y - k * .45), (a + w * .2, y - k), (a + w * .5, y - k * .6), (a + w * .72, y - k * .22), (a + w * .9, y - k * .02)]
    return sg.Polygon(P + [(x1 + 1, y), (x1 + 1, y + 9)]).buffer(0)
def _web(x, y, R0, n=11, step=4.2, w=.36, rot=.2):
    at = lambda r, a: (x + r * math.cos(a), y + r * math.sin(a)); an = [rot + 2 * math.pi * j / n for j in range(n + 1)]; L = [sg.LineString([(x, y), at(R0, a)]) for a in an[:-1]]
    for q in range(1, int(R0 / step) + 1): r = q * step; L += [sg.LineString([at(r, a), at(r * .87, (a + b) / 2), at(r, b)]) for a, b in zip(an, an[1:])]
    return shapely.union_all([l.buffer(w) for l in L])
def _star(x, y, r, rot=0): return sg.Polygon([(x + (r if j % 2 == 0 else r * .45) * math.sin(rot + j * math.pi / 5), y - (r if j % 2 == 0 else r * .45) * math.cos(rot + j * math.pi / 5)) for j in range(10)])
def _check(x0, y0, nx, ny, q): return shapely.union_all([sg.box(x0 + a * q, y0 + b * q, x0 + a * q + q, y0 + b * q + q) for a in range(nx) for b in range(ny) if (a + b) % 2 == 0])
FIRE = ('#ff3b1d', '#ff8a1c', '#ffd83a')
def _cloth(C, k, i, part, clip, m, **t):
    """the loud print of one garment part: to, bup, bfo, bth, bsh"""
    P = lambda n, g, c: _paint_on(C, i + part + n, g, c, clip, m, **t); pr = k.get('print') if part in ('to', 'bup', 'bfo') else k.get('legprint')
    if pr == 'flame':
        x, yb, h, n = dict(to=(9.6, 5, 24, 5), bfo=(5.4, 10, 15, 3), bup=(6, 17, 7, 3), bsh=(8.4, 21, 19, 4), bth=(8, 28, 9, 3))[part]
        for q, c in enumerate(FIRE): P('f%d' % q, _flame(-x, x, yb, h * (1 - .3 * q), n, q), c)
    elif pr == 'web':
        P('w', dict(to=lambda: _web(-1.4, -11.5, 34), bup=lambda: _web(.4, 4, 22, 8, 3.8, .34), bfo=lambda: _web(0, 4, 18, 8, 3.8, .34))[part](), '#ffffff')
        if part == 'to': P('g', shapely.union_all([_star(-1.4 + r * math.cos(a), -11.5 + r * math.sin(a), .95, a) for r, a in ((8.4, .2), (8.4, 1.9), (12.6, 3.05), (8.4, 4.2), (12.6, 5.33), (12.6, 1.34))]), '#ffe27a')
    elif pr == 'moto':
        K, W, Y = '#1b1a22', '#ffffff', '#ffcf24'
        if part == 'to': P('a', sg.Polygon([(-12, -18), (0, -12), (12, -19), (12, -14), (0, -7), (-12, -13)]), W); P('b', sg.Polygon([(-12, -13), (0, -7), (12, -14), (12, -12), (0, -4.8), (-12, -11)]), K); P('c', _check(-9, -32, 4, 5, 2.6), K); P('d', sg.Polygon([(-12, -21), (0, -15), (12, -22), (12, -19), (0, -12), (-12, -18)]), Y)
        if part == 'bup': P('a', sg.box(-9, 4.6, 9, 9.4), W); P('b', _check(-6, 9.4, 6, 3, 2.1), K); P('c', sg.box(-9, 2.4, 9, 4.6), Y)
        if part == 'bfo': P('a', sg.box(-1.1, -9, 1.5, 12), W); P('b', sg.box(1.5, -9, 2.5, 12), K)
    elif pr == 'dye':
        cs = k['dye']; cx, cy = dict(to=(1, -14), bup=(0, 4), bfo=(0, 2), bth=(0, 10), bsh=(0, 10)).get(part, (0, 0))
        n = len(cs)
        for q, c in enumerate(cs):
            if part == 'to':                                                                # spiral arms, two rounds of the colours
                w = math.pi / n; G = []
                for a in (q * w, q * w + math.pi): rs = np.linspace(.01, 42, 24); G.append(sg.Polygon([(cx + r_ * math.cos(a + r_ * .085), cy + r_ * math.sin(a + r_ * .085)) for r_ in rs] + [(cx + r_ * math.cos(a + w + r_ * .085), cy + r_ * math.sin(a + w + r_ * .085)) for r_ in rs[::-1]]).buffer(0))
                g = shapely.union_all(G)
            else:                                                                             # wavy rings round sleeves and legs
                h = 3.6; xs = np.linspace(-12, 12, 13); e = lambda y0: [(x, y0 + 1.1 * math.sin(.9 * x + y0)) for x in xs]
                g = shapely.union_all([sg.Polygon(e(y0) + e(y0 + h)[::-1]).buffer(0) for y0 in np.arange(-24 + q * h, 48, n * h)])
            P('d%d' % q, g, lambda x, y, c=c: mix(c, '#ffffff', .14 if (int(x * .9 + 50) + int(y * .8 + 50)) % 3 == 0 else 0))
    elif pr == 'star': P('s', shapely.union_all([_star(*q) for q in (((.4, 9, 3.4, .2), (3, 20, 2.3, .7), (-3, 19, 1.7, 0)) if part == 'bth' else ((1, 6, 2.6, .5), (-2.6, 14.6, 2.9, .1), (3.6, 15, 1.7, .3)))]), k['ink'])
def coat(k, y): return mix(k['top'], k['top2'], min(1, max(0, (y + 26) / 40)))
def _torso(C, tq, k, i, fade, wob=0, ph=0):
    """boxy 2026 tops: hoodie, cropped varsity jacket, long technical coat; then vest, bag, chain"""
    P = lambda n, pts, c, m=tq, puff=1.0, rings=1, dec=False, sd=3: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=sd), m, decal=dec); top = fade(k['top'], -36, 14); dk = lambda c, t=.35: mix(c, '#1d1830', t); y = -7 if k.get('crop') else 5
    if k.get('crop'): P('wa', [(-6, 3), (0, 4.4), (6.2, 3), (5.8, -9), (-5.8, -9)], fade(k['leg'], -14, 40), puff=5, rings=3); P('blt', [(-6, -5.6), (6, -5.6), (6, -3.4), (-6, -3.4)], '#2a2326', puff=.3, dec=True)
    out = [(-8.2, y), (0, y + 1.2), (8.2, y), (8.8, y - 9 if y > 0 else y - 5), (8.4, -17), (8.6, -23), (6.6, -29.4), (2.4, -33), (-3.5, -33.6), (-7.6, -30.6), (-9.2, -23), (-8.8, -13)]; P('to', out,
      top, puff=6, rings=3, sd=7)
    if k.get('print'): _cloth(C, k, i, 'to', out, tq)
    if not k.get('tech'):
        rb = k.get('rib') or dk(k['top'], .18); P('hm', [(-7.6, y - 1.2), (0, y), (7.6, y - 1.2), (7.2, y + 3), (0, y + 4), (-7.2, y + 3)], rb, puff=3.4, rings=2)
        if k.get('rib'): P('hs', [(-7.3, y + .5), (0, y + 1.6), (7.3, y + .5), (7.2, y + 1.5), (0, y + 2.6), (-7.2, y + 1.5)], k['top'], puff=.1, dec=True)
    if k.get('crop'):                                                                       # varsity: snaps, pocket welt, round patch
        P('pl', [(4.9, -30.4), (5.7, -30), (7.4, -23), (6.9, -8), (6.1, -8), (6.6, -23)], dk(k['top'], .45), puff=.1, dec=True)
        for n in range(4): P('sn%d' % n, [(-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55)], '#efe4cf', tq @ T(5.4 + (.3 if n else -.2), -26 + 5 * n), .2, dec=True)
        P('tsh', [(1.6, -33), (5, -31), (6.2, -27), (3.6, -28.8)], '#f4f1ea', puff=.8)
        P('co', [(-6, -30), (-5.4, -34.4), (0, -34.6), (3.6, -32.6), (3.4, -30.4), (-1, -31)], k['ink'], puff=1.6, rings=2)
        return
    if k.get('vest'):                                                                       # open puffer vest: fat quilted rolls
        for n in range(5):
            a, b = -31.4 + 7 * n, -23.6 + 7 * n; q = [1.4, .4, .4, .2, 0][n]; P('v%d' % n, [(-8.6 - .4 * n + q, a), (0, a - .8), (3.4 + .3 * n - q, a), (4.6 + .3 * n - q * .4, (a + b) / 2), (3.7 + .3 * n, b), (0, b + .6), (-8.8 - .3 * n, b), (-10.2 - .2 * n + q, (a + b) / 2)], lambda x, y, a=a: mix(mix(k['vest'], '#ffffff', .16), dk(k['vest'], .5), min(1, max(0, (y - a) / 8))), puff=3.2, rings=2, sd=n)
        P('vz', [(3.2, -30), (4, -30), (5.3, 3), (4.5, 3)], '#d9dbe0', puff=.3)
    if k.get('hood'):
        P('ho', [(-7, -26.6), (-10.4, -31), (-9, -36.4), (-4.6, -38), (0, -35), (5, -32.6), (5.6, -29.6), (1, -28)], top, puff=3, rings=2, sd=5)
        for n, x in enumerate((3.9, 5.7)): P('dr%d' % n, [(x, -30), (x + .6, -30), (x + 1.3, -21 + n), (x + .7, -21 + n)], '#f7f3ea' if not k.get('vest') else dk(k['top'], .45), puff=.2, dec=True)
        if not k.get('vest') and not k.get('print'): P('kp', [(-3.4, -8), (5.4, -8), (7.6, 1.6), (-5, 1.6)], dk(k['top'], .16), puff=.8, dec=True)
    if k.get('chain'):
        for n in range(6): a = n / 5; P('ch%d' % n, [(-.75, 0), (0, -.6), (.75, 0), (0, .6)], k['chain'], tq @ T(-.4 + 7.4 * a, -29.6 + 6.4 * math.sin(math.pi * a * .72)), .5)
    if k.get('tech'):
        for n in range(8, -1, -1):
            a, w = -31.5 + 7.2 * n, 8.2 + .62 * n - (2.2 if n == 0 else 0); sh = wob * math.sin(ph * 1.0 + n * 1.9) * (.12 + n * .06); sw = 1 + .035 * wob * math.sin(ph * 1.7 + n * 2.6)
            P('r%d' % n, [(-w, a), (0, a - 1), (w, a), (w + .9, a + 4), (w + .3, a + 9), (0, a + 9.8), (-w - .3, a + 9), (-w - 1, a + 4)], lambda x, yy, a=a: mix(mix(coat(k, a), '#ffffff', .22), mix(coat(k, a), '#1c1440', .36), min(1, max(0, (yy - a) / 8.5))), tq @ T(sh, 0) @ S(sw, 1), 5.4, 3, sd=n)
            P('z%d' % n, [(5.6 + .3 * n, a - .4), (6.7 + .3 * n, a - .4), (7 + .3 * n, a + 8.2), (5.9 + .3 * n, a + 8.2)], k['tech'], tq @ T(sh, 0) @ S(sw, 1), .2, dec=True)
def _bag(C, tq, k, i):
    if not k.get('bag'): return
    P = lambda n, pts, c, puff, dec=False: C.draw(M(i + n, pts, c, puff=puff, rings=2, seed=3), tq, decal=dec)
    P('bs', [(4.2, -31.4), (5.4, -30.6), (-4.6, -5), (-6, -6)], k['bag'], .3, True); P('bg', [(-10.4, -7), (-1.6, -7), (-.6, -2), (-2, 3.4), (-9.8, 3.4), (-11.4, -2)], k['bag'], 3); P('bf', [(-10.6, -7.4), (-1.4, -7.4), (-1.2, -3.4), (-6, -1.4), (-10.8, -3.4)], mix(k['bag'], '#ffffff', .16), .8); P('bb', [(-6.9, -2.9), (-5.1, -2.9), (-5.1, -.9), (-6.9, -.9)], '#e6bd55', .4)
def _gear(C, H, k, i):
    """things worn on the head, over the hair"""
    P = lambda n, pts, c, puff=.6, rings=1, dec=False: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=2), H, decal=dec); ov = lambda x, y, a, b, n=10: [(x + a * math.cos(j * 2 * math.pi / n), y + b * math.sin(j * 2 * math.pi / n)) for j in range(n)]
    if k['cut'] == 'claw':
        P('tw', [(-5, -9.4), (-8.6, -9.4), (-10.8, -12), (-10.9, -15.4), (-8.8, -18), (-5.8, -18.2), (-4, -15.6), (-3.8, -12)], mix(k['hair'], '#ffffff', .06), 3, 2); P('t2', [(-7.4, -17), (-8.4, -20.4), (-6.4, -19.6), (-5, -21), (-4.6, -17)], k['hair'], 1)
        P('cl', [(-9.6, -16.2), (-7, -17.4), (-4.6, -16), (-4.6, -13), (-5.2, -10.8), (-6, -13), (-6.9, -10.4), (-7.8, -13), (-8.8, -11.2)], '#4fc3b6', .9)
        P('sd', [(1.2, -13), (2.7, -12.8), (2.2, -8), (1.1, -2.4), (.3, -1.6), (.8, -7.4)], mix(k['hair'], '#ffffff', .1), .5)
    if k.get('band'):
        P('bn1', [(-6.9, -12.4), (-2, -13.4), (3, -14.2), (7.5, -14.6), (7.7, -12.2), (3, -11.7), (-2, -10.8), (-7, -9.8)], k['band'], 1, 1); P('bn3', [(-6.6, -12), (-9.6, -9), (-12.4, -3), (-10.4, -3.2), (-9.4, -1.6), (-8, -7), (-6.4, -10)], mix(k['band'], '#2b2140', .2), .5)
        for n in range(4): P('bz%d' % n, [(-4.6 + 3 * n, -12.4 - .5 * n), (-3.6 + 3 * n, -13.4 - .5 * n), (-2.6 + 3 * n, -12.5 - .5 * n), (-3.6 + 3 * n, -11.3 - .5 * n)], '#fff3c9', .1, 1, True)
    if k.get('bud'): P('bu1', [(-.7, -8.4), (.7, -8.6), (1.1, -7.2), (.7, -4), (-.1, -4), (-.3, -6.6)], '#ffffff', .6)
    if k.get('cans'):
        P('cb', [(-2, -9), (-2.2, -18.4), (-.8, -20.2), (.8, -20.2), (1.8, -18.4), (1, -9)], mix(k['cans'], '#2a2a36', .15), .9); P('c1', ov(-.5, -7.6, 3.5, 4.2), '#2c2d36', 1.6, 2); P('c2', ov(-.6, -7.6, 2.7, 3.4), k['cans'], 1.0, 2)
def folk(C, x, y, who, pose=None, style='real', flip=False):
    k = WHO[who] if isinstance(who, str) else who; q = STYLE[style]; p = dict(lean=0, head=0, armF=8, elbF=-12, armB=-6, elbB=-10, legF=3, kneeF=0, legB=-4, kneeB=0, mouth=0, brow=0, gaze=(1, 0), lid=0, bob=0, ankF=0, ankB=0, wrF=0, wrB=0, smile=0, blush=0, red=0, eye=1.0, breath=0, wob=0, ph=0, sway=0); p.update(pose or {})
    i = 'f' + str(sorted((a, str(b)) for a, b in k.items())); fade = lambda c, y0, y1, d=.42: (lambda a, b: mix(mix(c, '#ffffff', .13), mix(c, '#2b2140', d), min(1, max(0, (b - y0) / (y1 - y0)))))
    w, ll = k.get('wide', 1) * q['tw'], q['ls']; hip = 48 * ll; coat = k.get('coat', 0)
    B = chain(T(x, y), FLIP if flip else np.eye(3), T(0, -hip + p['bob'])); U = chain(B, R(p['lean'])); sh = -30 * q['th']
    def leg(a, kn, dx, d, ank=0):
        A = chain(B, T(dx * w, 0), R(-a), S(q['lw'] * (1 + .4 * (w - 1)), ll)); Q = chain(A, T(0, 24), R(kn)); t = dict(tint=(d,) * 3)
        if k.get('fit') and not k.get('birds'):
            P = lambda n, pts, c, m, puff, rings=1, dec=False: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=3), m, decal=dec, **t)
            P('bth', [(-6.6, -3), (0, -5), (6.4, -3), (7.2, 6), (7, 16), (6.4, 27), (-5.8, 27), (-6.8, 14), (-7.2, 4)], fade(k['leg'], -4, 44), A, 5, 3)
            if k.get('legprint'): _cloth(C, k, i, 'bth', [(-6.6, -3), (0, -5), (6.4, -3), (7.2, 6), (7, 16), (6.4, 27), (-5.8, 27), (-6.8, 14), (-7.2, 4)], A, **t)
            Fo = chain(Q, T(0, 20), R(ank), T(0, -20));
            if k.get('bare'):
                P('bfa', [(-2.6, 12), (2.6, 12), (3.2, 18), (-3, 18.6)], fade(k['skin'], 4, 30, .3), Fo, 2.4, 2); P('bft', [(-4.4, 19), (-3, 16.6), (2.6, 16.4), (7, 18.8), (10.6, 20.6), (10.8, 23.6), (4, 24), (.6, 23.2), (-2, 24), (-4.6, 23)], fade(k['skin'], 14, 27, .3), Fo, 2.6, 2)
                for n in range(4): P('bt%d' % n, [(9.4 + .5 * n, 20.6 + .55 * n), (11.4 + .4 * n, 20.8 + .55 * n), (12 + .3 * n, 22 + .4 * n), (11 + .3 * n, 23.4 + .15 * n), (9 + .4 * n, 23.2)], mix(k['skin'], '#fff1dc', .06 * n), Fo, 1.3)
                P('dir', [(-4.2, 22.6), (2, 22.4), (10, 22.8), (10.4, 23.8), (4, 24), (-4.2, 23.4)], mix(k['skin'], '#4a3320', .62), Fo, .1, 1, True)
            else:
                P('up', [(-4.4, 14.6), (3.4, 14.6), (6.4, 18), (11, 19.2), (12.4, 21.6), (-5.2, 21.6)], k['shoe'], Fo, 3, 2); P('ac', [(3.6, 21), (5.6, 18), (8, 18.6), (7.6, 21)], k['trim'], Fo, .2, 1, True); P('hl', [(-5.2, 21), (-4.8, 16.4), (-2.8, 16.4), (-2.6, 21)], k['trim'], Fo, .2, 1, True)
                P('so', [(-6, 20.8), (3, 21.4), (12.8, 20.6), (13.4, 22.4), (11.8, 24), (-5.4, 24), (-6.6, 22.8)], '#fbf8f2', Fo, 3.2, 2); P('s2', [(-6.2, 23), (13, 23), (11.8, 24), (-5.4, 24)], mix(k['trim'], '#2a2430', .35), Fo, .2, 1, True)
            P('bsh', [(-5.8, -2.5), (6.4, -2.5), (6.8, 8), (7.4, 16), (8, 20.2), (1.4, 21.4), (-6.4, 21.6), (-7, 12), (-6.4, 4)], fade(k['leg'], -22, 26), Q, 4.6, 3)
            if k.get('legprint'): _cloth(C, k, i, 'bsh', [(-5.8, -2.5), (6.4, -2.5), (6.8, 8), (7.4, 16), (8, 20.2), (1.4, 21.4), (-6.4, 21.6), (-7, 12), (-6.4, 4)], Q, **t)
            for n, (yy, x) in enumerate(((15.4, 6.6), (18.2, 2.6))): P('cr%d' % n, [(x - 7.6, yy + 1.4), (x - 3, yy + .2), (x, yy - .8), (x - 3, yy + 1.1)], mix(k['leg'], '#1d1830', .45), Q, .1, 1, True)
            if k.get('cargo'): P('cg', [(-4.4, 13), (3.6, 13), (3.8, 23), (-4.2, 23)], mix(k['leg'], '#1d1830', .14), A, 1.2); P('cf', [(-4.9, 12), (4.1, 12), (4.1, 16), (-.4, 17), (-4.9, 16)], mix(k['leg'], '#ffffff', .12), A, .8)
            return
        C.draw(M(i + 'th', [(-5.2, -3), (0, -4.5), (5.4, -3), (5.6, 6), (4.4, 16), (3.6, 26), (-3.3, 26), (-4.2, 14), (-5.8, 5)], fade(k['leg'], -4, 40), puff=4.6, rings=3, seed=2), A, **t)
        if not k.get('birds'):
            C.draw(M(i + 'ft', [(-2.8, 17.2), (2.6, 17.2), (4.4, 20), (9.2, 21.6), (9.8, 24), (-3.4, 24), (-3.6, 21)], k['shoe'], puff=2.6, seed=3), Q, **t)
            C.draw(M(i + 'sh', [(-3.4, -2), (3.6, -2), (3.4, 8), (3, 20), (-2.6, 20.6), (-4, 9), (-4.2, 4)], fade(k['leg'], -20, 24), puff=3.6, rings=3, seed=4), Q, **t)
        else:
            C.draw(M(i + 'bl', [(-1, -2), (1, -2), (.8, 23), (-.8, 23)], '#e8697a', puff=.8), Q); [C.draw(M(i + 'bt%d' % n, pts, '#f07a88', puff=.8, rings=1), Q) for n, pts in enumerate(([(-1, 21.6), (1.5, 21.6), (8.5, 23), (8, 24), (-1, 24)], [(1, 22), (-4.5, 23.2), (-4.5, 24), (1, 24)]))]
    def arm(a, el, dx, d, wr=0):
        A = chain(U, T(dx * w, sh + .6), R(-a), S(q['aw'])); Q = chain(A, T(0, 14.5), R(el)); t = dict(tint=(d,) * 3)
        C.draw(M(i + 'ha', [(-1.7, 11.5), (1.7, 11.5), (2.5, 14), (3.6, 15.4), (2.9, 17), (2, 16.6), (1.8, 19.4), (-.6, 20), (-2.2, 17), (-2.3, 14)], fade(k['skin'], 8, 24, .25), puff=1.5, seed=2), chain(Q, T(0, 12), R(wr), T(0, -12)), tint=(max(d, .88),) * 3)      # far hand only a little darker, or it looks like someone else's
        if k.get('fit'):
            sl = k.get('sleeve') or k['top']; P = lambda n, pts, c, m, puff, rings=3: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=3), m, **t)
            P('cu', [(-3, 9.4), (3, 9.4), (2.7, 13), (-2.7, 13)], k['rib'] if k.get('rib') else mix(sl, '#1d1830', .18), Q, 2, 2); P('bfo', [(-4.2, -2.6), (4.2, -2.6), (5, 4), (4.4, 9.6), (2.8, 10.8), (-2.8, 10.8), (-4.4, 9), (-4.8, 3)], fade(sl, -14, 18), Q, 3.4)
            if k.get('print'): _cloth(C, k, i, 'bfo', [(-4.2, -2.6), (4.2, -2.6), (5, 4), (4.4, 9.6), (2.8, 10.8), (-2.8, 10.8), (-4.4, 9), (-4.8, 3)], Q, **t)
            P('bup', [(-3.8, -3.8), (1, -5.4), (4.8, -2.8), (5.4, 5), (4.8, 16.6), (-4.4, 16.6), (-5.2, 5)], fade(sl, -5, 32), A, 4)
            if k.get('print'): _cloth(C, k, i, 'bup', [(-3.8, -3.8), (1, -5.4), (4.8, -2.8), (5.4, 5), (4.8, 16.6), (-4.4, 16.6), (-5.2, 5)], A, **t)
            return Q
        C.draw(M(i + 'fo', [(-3, -2), (3, -2), (3.1, 4), (2.4, 12.6), (-2.3, 12.6), (-3.2, 4)], fade(k['top'], -14, 16), puff=2.8, rings=3, seed=3), Q, **t)
        C.draw(M(i + 'up', [(-3, -3.6), (1, -4.8), (3.7, -2.4), (3.9, 4), (3.1, 16), (-3, 16), (-4, 5)], fade(k['top'], -5, 30), puff=3.4, rings=3, seed=5), A, **t); return Q
    arm(p['armB'], p['elbB'], 1.5, .66, p['wrB']); leg(p['legB'], p['kneeB'], -1, .7, p['ankB']); leg(p['legF'], p['kneeF'], 1, 1, p['ankF'])
    C.draw(M(i + 'nk', [(-2.7, -37), (2.6, -36.6), (3.2, -30), (-3.4, -30)], mix(k['skin'], '#4a2a3a', .25), puff=2), chain(U, T(0, 34 * (1 - q['th']) - (1 - q['hs']) * -1)))
    tq = chain(U, S(w * (1 + .05 * p['breath']), q['th'] * (1 + .012 * p['breath'])))
    if k.get('fit'): _torso(C, tq, k, i, fade, p['wob'], p['ph'])
    if coat and not k.get('fit'): C.draw(M(i + 'sk', [(-6.4, -8), (0, -9), (6.4, -8), (8.4, 4), (9.6 + coat, 11 + 11 * coat), (3, 13 + 11 * coat), (-4, 11.6 + 11 * coat), (-9.4 - coat, 13 + 11 * coat), (-8, 3)], fade(k['top'], -34, 14 + 14 * coat, .5), puff=6, rings=3, seed=6), tq)
    if not k.get('fit'): C.draw(M(i + 'to', [(-6.2, 3), (0, 4.4), (6, 3), (6.3, -6), (5.8, -14), (7.4, -22), (6, -29), (2.4, -33), (-3.5, -33.4), (-6.8, -30), (-7.7, -22), (-6.2, -12)], fade(k['top'], -34, 14), puff=6, rings=3, seed=7), tq)
    if k.get('shirt'): C.draw(M(i + 'st', [(1.8, -32.6), (4.8, -30), (6.6, -23.5), (5.4, -15), (4, -12), (3, -22)], k['shirt'], puff=1.4), tq)
    if coat and not k.get('fit'): [C.draw(M(i + 'bu', [(.8 * math.cos(j * 1.047), .8 * math.sin(j * 1.047)) for j in range(6)], '#d9b867', puff=.4, rings=1), tq @ T(4.4, -23 + 8.5 * n)) for n in range(4)]
    H = chain(U, T(.4, -34.5 * q['th']), R(p['head']), S(q['hs']))
    C.draw(M(i + 'he', HEAD, fade(k['skin'], -15, 6, .3), puff=4.6, rings=3, seed=8, jit=.04), H)
    if k['cut'] in ('quiff', 'crop'): C.draw(M(i + 'fd', [(-3.4, -4.2), (-1.7, -4.8), (-1.5, -9.4), (1, -10.4), (1, -13.6), (-5.2, -13.4), (-5.9, -8.8), (-4.7, -4.6)], lambda a, b: mix(k['skin'], k['hair'], min(.85, max(.2, (-3 - b) / 9))), puff=.1, rings=2), H, decal=True)      # faded sides
    if k.get('tech'):
        for n, (vq, c) in enumerate((([(-3, -11), (6.6, -11.8), (8.8, -10), (8.2, -6.2), (3.2, -5.4), (-3, -8.6)], '#5f86d8'), ([(6.4, -10.8), (7.4, -10.6), (7, -7), (6, -7)], '#b9d2ff'))): C.draw(M(i + 'vs%d' % n, vq, c, puff=.9 - .7 * n, rings=1), H, decal=n > 0)      # wrap visor
    if k.get('birds'):
        E = H @ T(3.6, -8.6); C.draw(M(i + 'e1', [(1.7 * math.cos(j * .785), 1.7 * math.sin(j * .785)) for j in range(8)], '#ff8a1f', puff=.4, rings=1), E); C.draw(M(i + 'e2', [(-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)], '#120d18', puff=.1, rings=1), E @ T(.3, 0))
    elif q['face']: _face(C, H, k, p, i)
    if k.get('beard') == 3: g = 1.6 * max(0, p['mouth'] - .2); C.draw(M(i + 'b3%.1f' % p['mouth'], [(-2.4, -5), (.2, -5), (1.6, -4), (3, -5.1), (6.3, -5.4), (6.6, -4.9), (3.6, -4.2), (3.1, -2.6), (4, -1 + g), (6.4, -1 + g), (7.4, 3 + g), (6.6, 9), (3.8, 14.6), (2.6, 12.4), (.6, 13), (-1.4, 7), (-2.8, 0)], fade(mix(k['hair'], '#ffffff', .1), -6, 18, .3), puff=1.6, rings=2, seed=6, jit=.1), H)
    elif k.get('beard') == 2: g = 2.2 * (p['mouth'] - .55); C.draw(M(i + 'b2%.1f' % p['mouth'], [(-2.2, -4.4), (-.2, -4.6), (1.4, -4), (3, -5.1), (6.3, -5.5), (6.5, -4.9), (3.4, -4.3), (2.9, -2.6), (3.8, -.9 + g), (6.2, -.9 + g), (6.4, .6 + g * .5), (4, 2.1), (-1.6, 1.8), (-2.8, -1.4)], mix(k['hair'], '#4a4650', .5), puff=.35, seed=6, jit=.09), H)
    elif k.get('beard'): C.draw(M(i + 'be%.1f' % p['mouth'], [(-1.8, -7), (.4, -5), (3.4, -4.8), (6.5, -5.4), (6.4, -4.9), (3.2, -4.3), (3.4, -1.6 + 1.6 * (p['mouth'] - 1)), (6.2, -1.4 + 2 * (p['mouth'] - 1)), (6.4, .8), (3, 1.8), (-.6, -.8)], k['hair'], puff=1.4, seed=6, jit=.09), H)
    if k['cut'] in HAIR: C.draw(M(i + 'hr', HAIR[k['cut']], fade(k['hair'], -17, 10, .35), puff=3.4, rings=3, seed=6, jit=.1), H)
    if k['cut'] == 'hat': C.draw(M(i + 'ht', [(-11, -11.2), (-6.6, -13), (-6, -19.6), (-2, -21.6), (.6, -20.4), (4, -21.8), (6.6, -19), (7, -13.4), (12.4, -11), (7, -10.4), (-6, -10.4)], fade(k['hat'], -22, -6), puff=4.6, rings=3, seed=4), H)
    if k['cut'] == 'bucket': C.draw(M(i + 'bk', [(-5.8, -12), (-5.4, -19.6), (-3.8, -21.4), (4, -21.8), (6, -20), (6.8, -12.4), (0, -11)], fade(k['hat'], -23, -8), puff=4.4, rings=3, seed=4), H); C.draw(M(i + 'bi', [(-6, -13.8), (0, -12.8), (6.8, -14.2), (11.2, -9.8), (6, -10.6), (0, -10.2), (-5, -9.4), (-10, -8.4)], mix(k['hat'], '#ffffff', .1), puff=2, rings=2, seed=4), H)
    _gear(C, H, k, i); _bag(C, tq, k, i)
    if k.get('scarf') or k.get('birds'): C.draw(M(i + 'sc', [(-5.6, -31), (-4.6, -35.6), (0, -36.4), (5, -35), (5.8, -31), (2, -28.4), (-3, -28.6)], k.get('scarf') or mix(k['top'], '#ffffff', .1), puff=2.6, seed=3), chain(tq, T(0, 0)))
    return dict(hand=lambda: chain(arm(p['armF'], p['elbF'], -.8, 1, p['wrF']), T(0, 17)), head=H, body=U)

def terrier(C, x, y, t=0, flip=False):
    """Scruffy little dog, length about 26 units. Returns the collar point."""
    B = chain(T(x, y), FLIP if flip else np.eye(3)); f = lambda a, b: mix('#a8794f', '#efe0c4', min(1, max(0, (b + 17) / 11)))
    for lx, ph, d in ((-5.5, 0, .72), (6, .5, .72), (-8, .5, 1), (4.4, 0, 1)):
        L = chain(B, T(lx, -9), R(22 * math.sin(2 * math.pi * (t + ph)))); C.draw(M('tl', [(-1.9, -2), (1.9, -2), (1.2, 4), (1, 7.6), (2.2, 9), (-1.2, 9), (-1, 4)], '#d9c09a', puff=1.4), L, tint=(d,) * 3)
    C.draw(M('tt', [(-1.6, 1), (1.6, 1), (1.4, -5), (-.8, -10), (-2.2, -6)], '#96683f', puff=1.3), chain(B, T(-9.6, -14), R(-14)))
    C.draw(M('tb', [(-11, -9), (-11.6, -13.6), (-8, -16.6), (-1, -16.2), (6, -17.4), (9.6, -14.6), (9, -9.4), (5, -6.4), (1, -7.6), (-5, -8.2), (-8, -6.8)], f, puff=4.4, rings=3, seed=3, jit=.08), B)
    for n in range(4): x = -6.6 + 3.7 * n; C.draw(M('tv%d' % n, [(x - .3, -16.9), (x + 2, -17.8), (x + 4.2, -17.2), (x + 4.4, -11), (x + 3.8, -7.6), (x + .3, -7.9), (x - .5, -12)], lambda a, b: mix('#ffc53d', '#c9701c', min(1, max(0, (b + 17) / 11))), puff=2.2, rings=2, seed=n), B)      # puffer vest
    H = chain(B, T(8, -16), R(-10)); C.draw(M('th', [(-4.6, 2.4), (-5, -4), (-2, -8), (2.4, -8.2), (5, -5.4), (9.6, -4), (10.4, -1.6), (9, 1.6), (5.6, 3.4), (1, 3)], lambda a, b: '#efe0c4' if a > 5 else '#a8794f', puff=3.4, rings=3, seed=4, jit=.08), H)
    C.draw(M('te', [(-4, -6), (-4.6, -11.6), (-1.6, -11), (.4, -7), (-1, -3.6)], '#7d5433', puff=1.3), H); C.draw(M('tn', [(8.8, -4.2), (10.8, -3.8), (10.6, -2), (9, -2.2)], '#1c1520', puff=.6, rings=1), H); C.draw(M('ty', [(-.8, -.9), (.8, -.9), (.8, .9), (-.8, .9)], '#17121e', puff=.2, rings=1), H @ T(3, -4.6))
    C.draw(M('tc', [(-4.6, 1.4), (3.4, 2.4), (3.2, 4.4), (-4.6, 3.6)], '#c8323a', puff=.8, rings=1), H); return (H @ np.array([-3, 2.5, 1.0]))[:2]


def step(t, stride=11, lift=5, crouch=2.6):
    """Pose of a walk at phase t (1 = two steps). Feet stay planted: move the body 4 * stride units per phase."""
    r = dict(bob=crouch - .9 * math.cos(4 * math.pi * t))
    for n, o in (('F', 0), ('B', .5)):
        q = (t + o) % 1
        if q < .5: x, y, a = stride * (1 - 4 * q), 0, 0
        else: u = (q - .5) * 2; e = u * u * (3 - 2 * u); x, y, a = stride * (2 * e - 1), lift * math.sin(math.pi * u), 26 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u) - 14 * math.sin(math.pi * u) * u
        r.update(foot(n, x, y, r['bob'], a))
    s = math.cos(2 * math.pi * t); r.update(armF=-26 * s, armB=26 * s, elbF=-22, elbB=-22, lean=4, head=-2 * math.cos(4 * math.pi * t + .6)); return r
def foot(n, x, y=0, bob=2, ank=0):
    """Pose keys that put foot n ('F' or 'B') on the ground x units in front of the hip, y units up, toe turned down by ank degrees."""
    dy = 44 - bob - y; d = min(43.8, math.hypot(x, dy)); th = math.degrees(math.atan2(x, dy)); al = math.degrees(math.acos((24 * 24 + d * d - 400) / (48 * d))); be = math.degrees(math.acos((24 * 24 + 400 - d * d) / 960)); a = th + al; kn = 180 - be
    return {'leg' + n: a, 'knee' + n: kn, 'ank' + n: a - kn + ank}
