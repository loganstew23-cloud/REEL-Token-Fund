"""12: They sit in a circle (.1-.7) and pass around (1.05-1.5) one little worm (1.85-2.3)"""
import world as W; from world import *; from kit_p3 import *
XM, XS, Y, HM, HS = -.72, .66, 4.3, 1.8, 1.7; BX = -.10
def props():
    model('tree_stump_01', (0, 6.9, 0), 20, .40)
    lawn(9000, (-1.0, 1.0), (2.3, 3.85), (.03, .09), 1, lambda x, y: abs(x - BX) < .14 and 2.7 < y < 3.0, w=.007); lawn(4000, (-1.4, 1.4), (3.7, 6.4), (.03, .08), 2, w=.008)
    grass(tufts(6, (-1.1, 1.1), (2.6, 3.6), (.7, 1.1), 3, lambda x, y: abs(x - BX) < .5) + [(1.25, 5.2, 1.4), (-1.3, 5.3, 1.4)])
    for i, (x, y) in enumerate(((-.62, 3.45), (.55, 3.5), (.8, 3.25), (-.86, 3.2))): model('dandelion_01', (x, y, 0), 80 * i, .24)
HAZE = (.62, .60, .76); SW = 1.40                                                                                      # moment the joint changes owner: both hands are on it from 1.08 to 1.5
def joint_at(t): return path(t, (.0, (-.36, .84, 60)), (.35, (-.36, .84, 60)), (1.05, (0, .755, 90)), (1.52, (.012, .765, 90)), (2.05, (.30, .87, 150)), (9, (.30, .87, 154)))      # x, z of the butt end; world angle of the tip
def draw(t):
    x, z, a = joint_at(t); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); GM, GS = 1.0 * .018, 4.6 * .018      # grips along the joint, metres
    mm = path(t, (1.46, 0), (1.95, 1)); lm = 22 * ease((t - .25) / .8) * (1 - .9 * mm); hm = (1 - mm) * np.array([x + GM * c, z + GM * s]) + mm * np.array([-.33, .56])
    ms = path(t, (.55, 0), (1.06, 1)); ls = 24 * ease((t - .45) / .6) * (1 - .8 * ease((t - 1.5) / .5)); hs = ms * np.array([x + GS * c, z + GS * s]) + (1 - ms) * np.array([.35, .62]); tip = {}
    def chk(who, H, X, h, q): e = math.hypot(X + H[0, 2] * h / 100 - q[0], -H[1, 2] * h / 100 - q[1]); e > .004 and print('REACH', round(t, 2), who, round(e, 3))
    def jm(F, H): tip['p'] = wpt(F, hold(F, H, a, 1.0, 15, thumb='#cf9674'), (XM, Y, 0), HM); chk('moss', H, XM, HM, hm)
    def js(F, H): tip['p'] = wpt(F, hold(F, H, a, 4.6 * HM / HS, 15 * HM / HS, thumb='#e0a888'), (XS, Y, 0), HS); chk('sunny', H, XS, HS, hs)
    pull = pop(t, 2.05, .15, .5, .2); mine = t < SW; nod = 3 * wave(t, .55)
    person('moss', XM, Y, HM, key='moss%d' % mine, push=6, extra=jm if mine else lambda F, H: chk('moss', H, XM, HM, hm), **{**HIGH, 'gaze': (1, .3), 'lid': max(.45, .9 * blink(t, .5)), 'mouth': .5 * pop(t, .05, .1, .3, .3)}, **sit(20, lean=lm), head=-lm * .6 + nod, **grab('moss', XM, HM, False, lm, *hm), wrF=-20, armB=12, elbB=-60)
    person('sunny', XS, Y, HS, flip=True, key='sunny%d' % mine, push=6, extra=js if not mine else lambda F, H: chk('sunny', H, XS, HS, hs), **{**HIGH, 'gaze': (1, .3), 'lid': .4 + .5 * pull, 'mouth': .1}, **sit(20, lean=ls), head=-ls * .6 - nod, **grab('sunny', XS, HS, True, ls, *hs), wrF=-20, armB=12, elbB=-60)
    person('river', -.66, 6.3, 1.8, **HIGH, **sit(20, lean=-6 + 4 * wave(t, .5, .2)), head=-6 + 8 * wave(t, .5), armF=118 + 12 * wave(t, .6), elbF=-30, wrF=20 * wave(t, 1.2), armB=20, elbB=-60)
    person('jay', .66, 6.3, 1.76, flip=True, **{**HIGH, 'gaze': (.8, .8)}, **sit(20, lean=-2 + 4 * wave(t, .5, .6)), head=8 * wave(t, .5, .4), armF=30, elbF=-60, armB=20, elbB=-60)
    bird(0, 6.9, .35, key='kv', cast=KC, over=banded, lid=.5, head=4 * wave(t, .4))
    for i in range(11): q = i * 2.4; cloud(f'hide{i}', .19 * math.cos(q) * (1 - .3 * (i % 2)) + .03 * wave(t, .3, i * .2), 6.60 + .02 * i, .69 + .13 * math.sin(q * 1.7) + .02 * wave(t, .4, i * .3), .17 + .02 * (i % 3), .62, HAZE, seed=i, glow=.1)
    p = tip['p']; coal('tip', *p, .013 + .003 * pull, 2 + 2.5 * pull); glow('halo', p[0], p[1] - .02, p[2], .045 + .03 * pull, .8 + .4 * pull); wisp('sm', t, p[0], p[1], p[2] + .012, h=.34, r=(.005, .032), sway=.035, alpha=.6)
    tn = .75 - 1.5 * snap(t, .55) + 1.5 * snap(t, 1.15); bird_on(BX, 2.95, 0, turn=tn, head=-20 - 6 * snap(t, 1.62), rot=-6, gaze=(.6, -.8), lid=max(.2, .95 * blink(t, .6, 1.95)), tail=6 * pop(t, 1.62, .08, .05, .2))
def cam(t): k = t / 2.83; aim((-.10 + .2 * k, 0, 2.0), (0, 4.3, .56), 77 + 4 * k, 4.4, 8)
W.run(12, draw, cam, 'woods', props=props)
