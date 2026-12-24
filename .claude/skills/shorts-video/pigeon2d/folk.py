"""PIGEON style humans, look 2 (drawn like the pigeon: soft outlines, fine facets, natural colour that fades down the shape).
  folk(C, x, y, who, pose, style='real'|'giant'|'blank', flip) -> dict(hand, head, body); units: 100 = height; pose keys as cast.human
styles: real = natural proportions, small quiet face · giant = as a bird sees us: huge legs and coat, tiny head · blank = real, no face at all"""
import math, numpy as np
from lp2d import mesh, T, R, S, chain, mix, rgb
from cast import M, FLIP
STYLE = {'real': dict(hs=1.16, tw=1.0, th=1.0, ls=1.0, lw=1.0, aw=1.0, face=1), 'giant': dict(hs=.60, tw=1.42, th=1.16, ls=1.10, lw=1.12, aw=1.2, face=1), 'blank': dict(hs=1.0, tw=1.0, th=1.0, ls=1.0, lw=1.0, aw=1.0, face=0)}
WHO = dict(
 shouter=dict(skin='#c99273', top='#3d5a80', shirt='#e8e2d4', leg='#4a4a52', shoe='#6b4a34', hair='#b9b4ac', cut='balding', wide=1.2, beard=1, old=1, eye='#4f86a8'),
 lady=dict(skin='#e3b496', top='#b8573f', leg='#2f3540', shoe='#2a2326', hair='#8c4a2a', cut='long', coat=1, wide=.92, scarf='#e2c06a', eye='#5b8f4e', freckles=1),
 hugger=dict(skin='#a8714f', top='#6f8f5a', shirt='#efe6d2', leg='#5d5046', shoe='#d9d2c4', hair='#2b211f', cut='short', wide=1.0, eye='#6b4526'),
 tall=dict(skin='#2a2532', top='#5b5046', leg='#3a3440', shoe='#e8697a', hair='#2a2532', cut='hat', hat='#4d3f4a', coat=2, wide=1.25, birds=1))
HEAD = [(-2.8, 1.5), (2.4, 1.5), (3, -.8), (6, -.7), (6.9, -2.2), (6.5, -3.7), (7.1, -4.6), (6.9, -5.6), (8.7, -6.6), (7.2, -9.2), (6.8, -10.7), (6.2, -13.6), (3, -15.6), (-2.2, -15.6), (-5.4, -13), (-6, -8.8), (-4.8, -4.4), (-3.2, -2.4)]
HAIR = dict(
 short=[(-4.6, -3.6), (-6.6, -8), (-6.4, -13), (-3, -17), (3, -17.6), (7.4, -15.4), (7, -12.6), (3.6, -13), (.6, -12), (-.2, -8.4), (-2.4, -6.8), (-2.8, -4)],
 long=[(-6, 9), (-8.6, 2), (-7.6, -8), (-6.4, -14), (-2, -17.4), (3.4, -17), (6.9, -13.8), (5, -12.2), (1.4, -11.4), (-.4, -7), (-.6, 0), (-2, 7), (-4, 5)],
 balding=[(-4.4, -3.4), (-6.8, -7), (-6.4, -11.4), (-4.4, -12.4), (-2.2, -9.4), (-1.6, -6), (-2.6, -3.6)])
def _face(C, H, k, p, i):
    """Low-poly face with real parts. mouth 0..1, brow -1 angry..1 raised, lid 0..1, gaze (x, y)."""
    sk = k['skin']; dk = lambda t: mix(sk, '#5a2436', t); lt = lambda t: mix(sk, '#fff1dc', t); D = lambda n, pts, c, m=H, puff=.35, rings=1, sd=1: C.draw(M(i + n, pts, c, puff=puff, rings=rings, seed=sd), m, decal=n not in ('nos', 'ear'))
    D('nos', [(6.6, -10.2), (7.3, -9.2), (8.9, -6.5), (8.2, -5.6), (6.6, -5.5), (5.9, -6.4), (6.5, -8)], lt(.2), puff=.8, rings=2)  # nose
    D('nwg', [(5.9, -6.7), (6.8, -7), (7.3, -6), (6.8, -5.4), (6, -5.6)], dk(.14), puff=.5); D('nst', [(7, -5.75), (7.9, -5.85), (7.7, -5.45), (7, -5.4)], dk(.65), puff=.1)
    m = p['mouth']; g = 2.5 * m                                                                                                  # mouth
    if m > .15:
        C.draw(mesh([(3.4, -3.5), (6.5, -4.2), (6.7, -3.7 + g * .5), (5.9, -3.4 + g), (4.1, -3.3 + g * .8)], '#4a1822', puff=.15, rings=1), H, decal=True)
        D('tee', [(4.2, -3.75), (6.4, -4.15), (6.4, -3.45), (4.4, -3.1)], '#f6efe2', puff=.1)
        C.draw(mesh([(4.3, -3.75 + g * .8), (5.8, -3.85 + g), (5.7, -3.45 + g), (4.4, -3.4 + g * .8)], '#c4525a', puff=.1, rings=1), H, decal=True)
    D('lpu', [(3.3, -3.6), (5.2, -4.6), (6.7, -4.7), (6.9, -4.1), (5.2, -3.95)], mix(sk, '#a8343f', .5), puff=.35)
    D('lpl', [(3.5, -3.6), (5.2, -3.9), (6.6, -4), (6.4, -3.1), (4.8, -3)], mix(sk, '#b8434c', .42), H @ T(-.25 * m, g), puff=.4)
    E = H @ T(4.9, -9.0); op = max(0, 1 - p['lid']); gx, gy = p['gaze']                                                                 # eye
    if op > .2:
        O = E @ S(1.16, 1.2 * op); D('ewh', [(-1.6, .15), (-.6, -.9), (.8, -.95), (1.5, 0), (.8, .8), (-.6, .8)], '#f6f0e6', O, .25); G = O @ T(.42 * gx, .25 * gy)
        D('iri', [(.78 * math.cos(a * .785), .82 * math.sin(a * .785)) for a in range(8)], k.get('eye', '#5a7f8c'), G, .1); D('pup', [(.4 * math.cos(a * 1.047), .44 * math.sin(a * 1.047)) for a in range(6)], '#150f16', G, .06); D('gli', [(-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)], '#ffffff', G @ T(.28, -.32), .03)
        D('ldu', [(-1.75, .1), (-.7, -1.15), (.85, -1.2), (1.65, -.05), (.85, -.85), (-.6, -.8)], dk(.22), O, .1); D('lsh', [(-1.8, .1), (-.65, -.95), (.85, -1), (1.7, 0), (.85, -.75), (-.6, -.7)], '#2a181c', O, .08)
    else: D('ldc', [(-1.8, -.5), (-.5, -1.2), (.9, -1.2), (1.7, -.4), (.8, .6), (-.7, .6)], lt(.08), E, .7, 2); D('lsc', [(-1.8, -.2), (0, .55), (1.8, -.2), (1.7, .2), (0, 1), (-1.7, .2)], '#2a181c', E, .1)
    D('bro', [(-2.2, .4), (-.6, -.7), (1.2, -.75), (2.2, -.1), (1.2, .15), (-.6, .2)], mix(k['hair'], '#241618', .3), chain(H, T(4.9, -11.5 - .8 * p['brow']), R(-15 * p['brow'])), .45)
    D('ear', [(-1.8, -9.4), (-.2, -10), (.6, -8.4), (0, -6.4), (-1.1, -5.4), (-1.8, -7)], dk(.1), puff=.8, rings=2); D('eai', [(-1, -8.8), (-.2, -9), (0, -7.8), (-.7, -6.8)], dk(.4), puff=.1)
    if k.get('old'):
        for n, (a, b, r) in enumerate(((3.2, -13.2, -4), (3.4, -12.5, 0), (2.1, -8.6, 24), (2.2, -7.8, -10))): D('wr%d' % n, [(-1.3 if n < 2 else -.7, 0), (0, -.18), (1.5 if n < 2 else .6, 0), (0, .16)], dk(.38), chain(H, T(a, b), R(r)), .05)
    if k.get('freckles'): [D('fr%d' % n, [(-.17, 0), (0, -.17), (.17, 0), (0, .17)], dk(.35), H @ T(a, b), .03) for n, (a, b) in enumerate(((2.6, -6.4), (3.5, -6), (4.3, -6.3), (3.1, -5.4), (4.5, -5.5)))]
def folk(C, x, y, who, pose=None, style='real', flip=False):
    k = WHO[who] if isinstance(who, str) else who; q = STYLE[style]; p = dict(lean=0, head=0, armF=8, elbF=-12, armB=-6, elbB=-10, legF=3, kneeF=0, legB=-4, kneeB=0, mouth=0, brow=0, gaze=(1, 0), lid=0, bob=0); p.update(pose or {})
    i = 'f' + str(sorted((a, str(b)) for a, b in k.items())); fade = lambda c, y0, y1, d=.42: (lambda a, b: mix(mix(c, '#ffffff', .13), mix(c, '#2b2140', d), min(1, max(0, (b - y0) / (y1 - y0)))))
    w, ll = k.get('wide', 1) * q['tw'], q['ls']; hip = 48 * ll; coat = k.get('coat', 0)
    B = chain(T(x, y), FLIP if flip else np.eye(3), T(0, -hip + p['bob'])); U = chain(B, R(p['lean'])); sh = -30 * q['th']
    def leg(a, kn, dx, d):
        A = chain(B, T(dx * w, 0), R(-a), S(q['lw'] * (1 + .4 * (w - 1)), ll)); Q = chain(A, T(0, 24), R(kn)); t = dict(tint=(d,) * 3)
        C.draw(M(i + 'th', [(-5.2, -3), (0, -4.5), (5.4, -3), (5.6, 6), (4.4, 16), (3.6, 26), (-3.3, 26), (-4.2, 14), (-5.8, 5)], fade(k['leg'], -4, 40), puff=4.6, rings=3, seed=2), A, **t)
        if not k.get('birds'):
            C.draw(M(i + 'ft', [(-2.8, 17.2), (2.6, 17.2), (4.4, 20), (9.2, 21.6), (9.8, 24), (-3.4, 24), (-3.6, 21)], k['shoe'], puff=2.6, seed=3), Q, **t)
            C.draw(M(i + 'sh', [(-3.4, -2), (3.6, -2), (3.4, 8), (3, 20), (-2.6, 20.6), (-4, 9), (-4.2, 4)], fade(k['leg'], -20, 24), puff=3.6, rings=3, seed=4), Q, **t)
        else:
            C.draw(M(i + 'bl', [(-1, -2), (1, -2), (.8, 23), (-.8, 23)], '#e8697a', puff=.8), Q); [C.draw(M(i + 'bt%d' % n, pts, '#f07a88', puff=.8, rings=1), Q) for n, pts in enumerate(([(-1, 21.6), (1.5, 21.6), (8.5, 23), (8, 24), (-1, 24)], [(1, 22), (-4.5, 23.2), (-4.5, 24), (1, 24)]))]
    def arm(a, el, dx, d):
        A = chain(U, T(dx * w, sh + .6), R(-a), S(q['aw'])); Q = chain(A, T(0, 14.5), R(el)); t = dict(tint=(d,) * 3)
        C.draw(M(i + 'ha', [(-1.7, 11.5), (1.7, 11.5), (2.5, 14), (3.6, 15.4), (2.9, 17), (2, 16.6), (1.8, 19.4), (-.6, 20), (-2.2, 17), (-2.3, 14)], fade(k['skin'], 8, 24, .25), puff=1.5, seed=2), Q, **t)
        C.draw(M(i + 'fo', [(-3, -2), (3, -2), (3.1, 4), (2.4, 12.6), (-2.3, 12.6), (-3.2, 4)], fade(k['top'], -14, 16), puff=2.8, rings=3, seed=3), Q, **t)
        C.draw(M(i + 'up', [(-3, -3.6), (1, -4.8), (3.7, -2.4), (3.9, 4), (3.1, 16), (-3, 16), (-4, 5)], fade(k['top'], -5, 30), puff=3.4, rings=3, seed=5), A, **t); return Q
    arm(p['armB'], p['elbB'], 1.5, .66); leg(p['legB'], p['kneeB'], -1, .7); leg(p['legF'], p['kneeF'], 1, 1)
    C.draw(M(i + 'nk', [(-2.7, -37), (2.6, -36.6), (3.2, -30), (-3.4, -30)], mix(k['skin'], '#4a2a3a', .25), puff=2), chain(U, T(0, 34 * (1 - q['th']) - (1 - q['hs']) * -1)))
    tq = chain(U, S(w, q['th']))
    if coat: C.draw(M(i + 'sk', [(-6.4, -8), (0, -9), (6.4, -8), (8.4, 4), (9.6 + coat, 11 + 11 * coat), (3, 13 + 11 * coat), (-4, 11.6 + 11 * coat), (-9.4 - coat, 13 + 11 * coat), (-8, 3)], fade(k['top'], -34, 14 + 14 * coat, .5), puff=6, rings=3, seed=6), tq)
    C.draw(M(i + 'to', [(-6.2, 3), (0, 4.4), (6, 3), (6.3, -6), (5.8, -14), (7.4, -22), (6, -29), (2.4, -33), (-3.5, -33.4), (-6.8, -30), (-7.7, -22), (-6.2, -12)], fade(k['top'], -34, 14), puff=6, rings=3, seed=7), tq)
    if k.get('shirt'): C.draw(M(i + 'st', [(1.8, -32.6), (4.8, -30), (6.6, -23.5), (5.4, -15), (4, -12), (3, -22)], k['shirt'], puff=1.4), tq)
    if coat: [C.draw(M(i + 'bu', [(.8 * math.cos(j * 1.047), .8 * math.sin(j * 1.047)) for j in range(6)], '#d9b867', puff=.4, rings=1), tq @ T(4.4, -23 + 8.5 * n)) for n in range(4)]
    H = chain(U, T(.4, -34.5 * q['th']), R(p['head']), S(q['hs']))
    C.draw(M(i + 'he', HEAD, fade(k['skin'], -15, 6, .3), puff=4.6, rings=3, seed=8, jit=.04), H)
    if k.get('birds'):
        E = H @ T(3.6, -8.6); C.draw(M(i + 'e1', [(1.7 * math.cos(j * .785), 1.7 * math.sin(j * .785)) for j in range(8)], '#ff8a1f', puff=.4, rings=1), E); C.draw(M(i + 'e2', [(-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)], '#120d18', puff=.1, rings=1), E @ T(.3, 0))
    elif q['face']: _face(C, H, k, p, i)
    if k.get('beard'): C.draw(M(i + 'be%.1f' % p['mouth'], [(-1.8, -7), (.4, -5), (3.4, -4.8), (6.5, -5.4), (6.4, -4.9), (3.2, -4.3), (3.4, -1.6 + 1.6 * (p['mouth'] - 1)), (6.2, -1.4 + 2 * (p['mouth'] - 1)), (6.4, .8), (3, 1.8), (-.6, -.8)], k['hair'], puff=1.4, seed=6, jit=.09), H)
    if k['cut'] in HAIR: C.draw(M(i + 'hr', HAIR[k['cut']], fade(k['hair'], -17, 10, .35), puff=3.4, rings=3, seed=6, jit=.1), H)
    if k['cut'] == 'hat': C.draw(M(i + 'ht', [(-11, -11.2), (-6.6, -13), (-6, -19.6), (-2, -21.6), (.6, -20.4), (4, -21.8), (6.6, -19), (7, -13.4), (12.4, -11), (7, -10.4), (-6, -10.4)], fade(k['hat'], -22, -6), puff=4.6, rings=3, seed=4), H)
    if k.get('scarf') or k.get('birds'): C.draw(M(i + 'sc', [(-5.6, -31), (-4.6, -35.6), (0, -36.4), (5, -35), (5.8, -31), (2, -28.4), (-3, -28.6)], k.get('scarf') or mix(k['top'], '#ffffff', .1), puff=2.6, seed=3), chain(tq, T(0, 0)))
    return dict(hand=lambda: chain(arm(p['armF'], p['elbF'], -.8, 1), T(0, 17)), head=H, body=U)

def terrier(C, x, y, t=0, flip=False):
    """Scruffy little dog, length about 26 units. Returns the collar point."""
    B = chain(T(x, y), FLIP if flip else np.eye(3)); f = lambda a, b: mix('#a8794f', '#efe0c4', min(1, max(0, (b + 17) / 11)))
    for lx, ph, d in ((-5.5, 0, .72), (6, .5, .72), (-8, .5, 1), (4.4, 0, 1)):
        L = chain(B, T(lx, -9), R(22 * math.sin(2 * math.pi * (t + ph)))); C.draw(M('tl', [(-1.9, -2), (1.9, -2), (1.2, 4), (1, 7.6), (2.2, 9), (-1.2, 9), (-1, 4)], '#d9c09a', puff=1.4), L, tint=(d,) * 3)
    C.draw(M('tt', [(-1.6, 1), (1.6, 1), (1.4, -5), (-.8, -10), (-2.2, -6)], '#96683f', puff=1.3), chain(B, T(-9.6, -14), R(-14)))
    C.draw(M('tb', [(-11, -9), (-11.6, -13.6), (-8, -16.6), (-1, -16.2), (6, -17.4), (9.6, -14.6), (9, -9.4), (5, -6.4), (1, -7.6), (-5, -8.2), (-8, -6.8)], f, puff=4.4, rings=3, seed=3, jit=.08), B)
    H = chain(B, T(8, -16), R(-10)); C.draw(M('th', [(-4.6, 2.4), (-5, -4), (-2, -8), (2.4, -8.2), (5, -5.4), (9.6, -4), (10.4, -1.6), (9, 1.6), (5.6, 3.4), (1, 3)], lambda a, b: '#efe0c4' if a > 5 else '#a8794f', puff=3.4, rings=3, seed=4, jit=.08), H)
    C.draw(M('te', [(-4, -6), (-4.6, -11.6), (-1.6, -11), (.4, -7), (-1, -3.6)], '#7d5433', puff=1.3), H); C.draw(M('tn', [(8.8, -4.2), (10.8, -3.8), (10.6, -2), (9, -2.2)], '#1c1520', puff=.6, rings=1), H); C.draw(M('ty', [(-.8, -.9), (.8, -.9), (.8, .9), (-.8, .9)], '#17121e', puff=.2, rings=1), H @ T(3, -4.6))
    C.draw(M('tc', [(-4.6, 1.4), (3.4, 2.4), (3.2, 4.4), (-4.6, 3.6)], '#c8323a', puff=.8, rings=1), H); return (H @ np.array([-3, 2.5, 1.0]))[:2]
