"""Helpers for shots 17, 24, 25, 26: winter Unc, guru Kevin (red eyes, headband, flower chain, two spread wings), his shopping bag, the moth in it."""
import world as W; from world import *
import cast as CA, relief as Q
from kit_q6 import PFig, fowl
from kit_q2 import bird3, grip
def bell(t, a, b, r=.1): return ease((t - a) / r) * (1 - ease((t - b) / r))
def oval(rx, ry, n=8): return [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
# ---- Unc in winter (drawn on his head matrix)
SN = lambda a, b: mix('#ffffff', '#c6d6ee', min(1, max(0, (b + 21) / 7)))
def frost(F, H, hop=0, lost=0, wob=0):
    """snow heap on the hair (hop = lifted, units), frost on brow and beard, icicles; lost > 0: the longest one is gone"""
    F.draw(M('p6sn', [(-6.2, -17.6), (-6.6, -19.6), (-4.4, -22.6), (-1.6, -23.4), (.6, -25.8), (3.4, -25.4), (5.2, -22.6), (7.4, -21.4), (8.6, -18.6), (5.2, -18.9), (2.6, -17.8), (-.6, -18.9), (-3.4, -17.2)], SN, puff=4.2, rings=3, seed=5, jit=.08), H @ T(0, -hop) @ T(0, -18) @ Rot(wob) @ T(0, 18))
    F.draw(M('p6fb', [(-2, -.3), (-.6, -1.2), (1.2, -1.2), (2, -.5), (1, -.2), (-.6, -.2)], '#eef5ff', puff=.4, rings=1), H @ T(4.9, -12.1), decal=True)
    for j, (x, y, l, w) in enumerate(((-1.2, .2, 2.8, .5), (.5, .9, 4.4, .6), (2.3, 1.2, 6.6, .8), (4.0, .8, 4.0, .6), (5.4, -.2, 2.6, .5))):
        if j == 2 and lost: l = 1.6
        F.draw(M('p6ic%.1f' % l, [(-w, -.6), (w, -.6), (w * .55, l * .45), (.08, l), (-w * .6, l * .4)], lambda a, b, l=l: mix('#ffffff', '#8fcdf5', min(1, max(0, b / l))), puff=.9, rings=2), H @ T(x, y))
# ---- Kevin
class KFig(PFig):
    red = 0
    def draw(s, m, mat=None, tint=None, **k):
        if s.red and m is CA._c.get('pring'): tint = (1, 1 - .62 * s.red, 1 - .55 * s.red)
        super().draw(m, mat, tint, **k)
FLO = ('#ff4f9a', '#ffd23c', '#ffffff', '#ff7a1c', '#b06cf5')
def flower(F, m, c, k=1.0):
    for j in range(5): F.draw(M('p6pe' + c, [(-1.5, 0), (-2.0, -3.2), (0, -4.8), (2.0, -3.2), (1.5, 0)], c, puff=.9, rings=1), chain(m, S(k), Rot(72 * j)))
    F.draw(M('p6fc' + c, oval(1.5, 1.5, 7), '#ffb21c' if c != '#ffd23c' else '#c9502a', puff=1.1, rings=1), chain(m, S(k)))
def lei(F, U, sw=0, k=1.0):
    """flower chain on the chest; U = body matrix"""
    for j in range(9): a = math.radians(188 - 196 * j / 8); flower(F, chain(U, T(26 + sw * math.sin(a), -46 + 0), Rot(-10), T(23 * math.cos(a), 24 * math.sin(a)), Rot(37 * j)), FLO[j % 5], k)
def kev(x, y, z, s=.42, key='kevin', red=0, turn=1, far=None, lid=.32, flip=False, tilt=0, yaw=0, chainon=True, hatband=True, sw=0, over=None, **p):
    """kit_q6.fowl for Kevin with red eye rings, headband and flower chain. far / flap = the two wings"""
    F = KFig(key, KC, turn, None, far, **p); F.red = red; CA.pigeon(F, 0, 0, 1, lid=max(.04, min(1, lid)), **p); F.head = F.fix @ F.HH; F.plain = 1; F.cast = np.ones(3)
    if chainon: lei(F, F.U, sw)
    (banded if hatband else hatted)(F)
    if over: over(F)
    if flip: F.t = [a * np.array([-1, 1, 1]) for a in F.t]
    F.build(key, (x, y, z), s, yaw, tilt=tilt); return F
def sack(F, m, k=1.5, gape=0):
    """limp pink shopping bag, handles at m (same colours as kit_q3.bag)"""
    A = m @ S(k); c = lambda a, b: mix('#ff6ab0', '#e0217c', min(1, max(0, (b - 6) / 9)))
    F.draw(M('p6bi', [(-4.8, 7.4), (0, 6.4), (4.8, 7.4), (4.6, 9.4), (-4.6, 9.4)], '#8f0f4a', puff=.5, rings=1), A)
    F.draw(M('p6bh', [(-4.4, 8), (-1, -.6), (1, -.6), (4.4, 8), (3.3, 8), (.4, 1), (-.4, 1), (-3.3, 8)], '#ff8cc4', puff=.6, rings=1), A)
    F.draw(M('p6ba', [(-4.8, 8), (-2.4, 8.9), (0, 8.4), (2.4, 8.9), (4.8, 8), (5.6, 13), (5.0, 18.4), (2, 17.6), (-.6, 18.6), (-4.4, 17.8), (-5.5, 13)], c, puff=2.2, rings=3, seed=3, jit=.1), A)
    for j, q in enumerate(([(-3.4, 10), (-2.8, 10.2), (-1.2, 15.6), (-1.8, 15.4)], [(2.9, 10), (3.4, 10.2), (1.6, 14.8), (1.2, 14.4)])): F.draw(M('p6bw%d' % j, q, '#b3155f', puff=.1, rings=1), A, decal=True)
def moth(x, y, z, t, s=.3, key='moth', r=0):
    F = W.Fig(key); f = .45 + .55 * abs(wave(t, 9))
    for sg in (-1, 1): F.draw(M('p6mw', [(0, -2), (6, -9), (11, -8), (10, -1), (6, 2), (8, 6), (3, 7), (0, 3)], lambda a, b: mix('#fff3d2', '#d9a860', min(1, a / 11)), puff=.6, rings=2), chain(Rot(r), S(sg * f, 1)))
    F.draw(M('p6mb', oval(1.6, 5, 8), '#6d5238', puff=1.4, rings=1), Rot(r)); F.build(key, (x, y, z), s)
W.WHO['uncw'] = dict(W.WHO['shouter'], hair='#74767f')                                          # same man: under the grey sky his own grey burns out to white and swallows the snow heap
def shout(name, t, x, y, z, at_, size=.12, alpha=.9):
    """a hard cold bark of breath: a fat white cloud that shoots right, swells and rises; gone after 1 s"""
    u = (t - at_) / 1.0
    if not 0 < u < 1: return
    for j in range(5): w = max(0, u - j * .045); cloud(f'{name}{j}', x + size * (3.4 * (1 - math.exp(-3.4 * w)) - .1 * j), y - .02 * (j % 2), z + size * (1.5 * u * u + .4 * math.sin(j * 2.3) * w ** .5), size * (.2 + 1.0 * w ** .55) * (1 - .1 * j), alpha * min(1, w / .05) * (1 - u) ** 1.1, (1, 1, 1), j, 1, .5)
