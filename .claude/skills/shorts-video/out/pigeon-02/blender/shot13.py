"""13: The worm on FIRE (.25-.9)"""
import world as W; from world import *; from kit_p3 import *
BX, Y = -.197, 1.7; HX, HZ, HU = .205, .455, .50; LP = {}
def props():
    d = bpy.data.lights.new('fire', 'POINT'); d.color = (1, .36, .07); d.shadow_soft_size = .015; o = bpy.data.objects.new('fire', d); bpy.context.scene.collection.objects.link(o); LP['l'] = o
    lawn(2600, (-.45, .5), (1.95, 2.6), (.05, .15), 5, w=.005); lawn(7000, (-.9, .9), (2.6, 5.5), (.12, .34), 1, w=.006); grass(tufts(4, (-.8, .8), (2.8, 5), (1.2, 1.8), 6))
def draw(t):
    g = .12 + .88 * ease((t - .16) / .20) * (1 - .45 * ease((t - .95) / .35)) + .05 * wave(t, 9); g = max(.1, min(1, g)); b = snap(t, .30, .10); up = snap(t, 1.10)
    F = Fig('hand'); tp = pinch(F, '#e0a888', '#ff8a1c', ['#ff3d8b', '#ffcf24', '#38c6d8', '#ff3d8b'], glow=g, l=21, fan=8 * wave(t, .9), ang=-26 + 1.5 * wave(t, .7), turn=54)
    hx, hz = HX - .010 * ease(t / .5) + .004 * wave(t, .8), HZ + .005 * wave(t, .6, .2); p = wpt(F, (tp[0] + .5, tp[1] + .3), (hx, Y - .02, hz), HU); F.build('hand', (hx, Y - .02, hz), HU)
    l = LP['l']; l.location = (p[0] - .035, p[1] - .09, p[2] + .03); l.data.energy = 1.5 * g ** 2; da = 28
    coal('tip', p[0], p[1] + .004, p[2], .0135, .5 + 2.6 * g, (1, .10, .005), (1.15, .9, 1), da); coal('tip2', p[0] + .001, p[1] - .006, p[2] + .001, .0075, .6 + 3 * g, (1, .30, .02), (1.2, .9, 1), da)
    glow('halo', p[0], p[1] - .02, p[2], .05 + .07 * g + .004 * wave(t, 8), .9 * g)
    def glint(F):                                                                              # the fire in his eye
        E = chain(F.head, T(6.5, -57)); F.draw(M('egl', O(1.5, 2.2, 8), '#ffb040', puff=.1, rings=1), chain(E, T(3.4 + .2 * wave(t, 7), 2.2), S(max(.05, g))), decal=True)
    hp = bird_on(BX - .012 * b, Y, 0, turn=1, rot=4 - 7 * b - .8 * b * wave(t, 6), head=5 - 11 * b - 8 * up, gaze=(1, .1) if t < 1.10 else (.1, -1), lid=max(.36 - .31 * snap(t, .2), .95 * blink(t, .98)), puff=1 + .05 * b, tail=10 * b, over=glint)
    top = hp(3, -80); u = (t - .66) / .34                                                      # a spark hops over and settles in his head feathers
    if u > 0: v = min(1, u); q = (p[0] + (top[0] - p[0]) * v, p[1] + (top[1] - .02 - p[1]) * v, p[2] + (top[2] - p[2]) * v + .36 * v * (1 - v)); coal('spark', *q, .0065, 3.2, (1, .20, .01)); glow('sglow', *q, .036, .8)
    if u > 1: w = u - 1; wisp('tu', t, top[0], top[1] - .02, top[2], h=.02 + .16 * ease(w / .8), r=(.002, .014), sway=.018, alpha=.55, seed=1)
    wisp('sm1', t, p[0], p[1] + .01, p[2] + .012, h=.42, r=(.004, .036), sway=.045, alpha=.62, lean=.05); wisp('sm2', t, p[0] + .002, p[1] + .018, p[2] + .010, h=.36, r=(.003, .028), sway=.06, turns=2.1, alpha=.45, lean=.03, seed=2.4)
def cam(t): k = t / 1.5; aim((-.02 + .06 * k, .10 + .05 * k, .52), (.015, Y, .515), 120, 1.55, 6)
W.run(13, draw, cam, 'woods', props=props)
