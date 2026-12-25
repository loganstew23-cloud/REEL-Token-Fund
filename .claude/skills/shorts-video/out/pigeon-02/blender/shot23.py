"""I looked at one bread crumb for four hours. It was beautiful, bro."""
import world as W; from kit_p5 import *
BY = 2.05; Z0 = -.060; NK = (30, -15, 104); CX, CZ = .092, .050
BX = -.40
def draw(t):
    day = ease((t - 1.15) / 1.35); sunset(day, 118 * day, lerp(46, 15, day)); br = wave(t, .42)
    cry = ease((t - 2.62) / .25); hd = 11 + .8 * br + 2.5 * cry; pulse = .5 + .5 * wave(t, .5)
    tk = t - 2.80
    def over(F):
        E = chain(F.head, T(6.5 + 1.7, -57 + 1.0)); F.draw(M('crr', [(-1.6, .4), (-1.1, -1), (.4, -1.5), (1.6, -.5), (1.2, 1), (-.4, 1.3)], '#ffd98a', puff=.05, rings=1), E, decal=True)      # the crumb in his eye
        g = ease(tk / .3) * (1 - ease((tk - 1.02) / .1)); u = ease((tk - .28) / .75) ** 1.3; p = (lerp(9.5, 15.5, u), lerp(-48.6, -41, u))
        F.draw(M('tear', [(0, -4.4), (1.9, -.6), (2.0, 1.4), (0, 2.9), (-2.0, 1.4), (-1.9, -.6)], '#c9ecff', puff=1.5, rings=2), chain(F.head, T(*p), Rot(-hd - 16 * (1 - u)), S(max(.01, 1.05 * g))))
    dove(BX, BY, Z0, neck=NK, head=hd, legs=False, jaw=False, lid=.12 + .10 * cry + .5 * pop(t, 2.42, .12, .02, .14), gaze=(.62, .36), pup=1.70, pink=.55, puff=1 + .035 * br, tail=-12, over=over)
    # the crumb on its leaf
    groundleaf(CX + .015, BY - .10, 14, .27); crumb(CX, BY - .10, CZ, .043, .16 + .22 * pulse + .35 * cry); cloud('halo', CX, BY + .06, CZ + .035, .085 + .01 * pulse, .24 + .2 * cry, (1, .74, .30), 2, glow=.9)
    for i in range(9): u = (t * .42 + i * .37) % 1; q = i * 2.4; spark(f'cs{i}', CX + .075 * math.sin(q) + .012 * math.sin(3 * t + q), BY - .12, CZ + .015 + .17 * u, (.004 + .0035 * (i % 3)) * math.sin(math.pi * u) * (.6 + .4 * wave(t, 2.0, i * .3)), power=2.5)
    # four hours go by behind him
    snail(lerp(.36, -.10, ease((t - .55) / 2.7)), BY + .62, .0, t * 2, .135); mushroom(.225, BY + .20, ease((t - 1.25) / .95), .22); mushroom(.165, BY + .26, .8 * ease((t - 1.6) / .8), .15, 'mush2')
    w = ease((t - 1.15) / .75)
    if t > 1.15: a, b = beak_like(); fx, fz = lerp(.12, a, w) + .05 * math.sin(9 * w) * (1 - w), lerp(.62, b, w); leaf(fx, BY - .08, fz + .0008 * br, 70 * (1 - w) * math.sin(7 * w) - 14, .10, '#e0a03a', key='onhead')
def beak_like(): return BX + 67 * .0042, .203
def cam(t): aim((-.10 + .03 * t, -.15, .52), (-.012 + .010 * t, BY, .150), 176 + 8 * t, 2.16, 14)
def props(): grass([(-.62, 2.75, .8), (.42, 2.9, .8), (-.2, 3.3, 1.0), (.25, 3.7, 1.1), (.7, 4.2, 1.2), (-.6, 4.0, 1.2)]); model('dandelion_01', (-.42, 2.95, 0), 0)
if __name__ == '__main__': W.run(23, draw, cam, 'woods', props=props)
