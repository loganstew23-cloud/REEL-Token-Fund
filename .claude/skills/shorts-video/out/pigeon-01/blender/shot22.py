"""So now, when I see a man hugging a lamp post? I check his feet."""
import world as W; from world import *; from kit_q6 import *
LX = 1.84; GX, GY = LX - .285, 5.06; CUT = 1.92; ON = 3.12                                      # ON: the trouser leg goes up
def px(t): return .60 + .20 * min(t, CUT) + (.10 * min(1, (t - CUT) / .55) if t > CUT else 0)
def walk(t):
    x = px(t); go = t < CUT + .55; ph = x / .16; st = ph if go else 0; q = (2 * ph) % 1
    return x, dict(step=st, bob=1.2 * abs(math.sin(2 * math.pi * ph)) if go else 0, head=(9 - 20 * ease(q / .22) + 20 * ease((q - .45) / .5)) if go else 0)
def draw(t):
    ro = wave(t, .42); sq = pop(t, .25, .25, .4, .3); pat = max(0, wave(t, 2.2)) * pop(t, .7, .15, 1.0); fp = pop(t, .15, .3, .7, .35)
    P = dict(lean=7 + 1.6 * ro + 1.2 * sq, head=9 + 4 * wave(t, .84, .15), lid=1, mouth=.1, smile=1, brow=.9, blush=1, breath=.8 * sq, armF=13 - 2 * ro - 5 * sq, elbF=-112 + 12 * pat, wrF=38 - 30 * pat, armB=2 - 2 * ro, elbB=-92, wrB=-28, bob=2)
    x, w = walk(t); up = ease((t - ON) / .16) + .12 * pop(t, ON + .06, .1, .02, .16)
    if t < ON:
        tw = pop(t, 2.62, .08, .03, .1) + pop(t, 2.86, .08, .03, .1)                             # the shoe wriggles first
        person('hugger', GX, GY, 1.76, push=4, **P, **foot('F', -3 + (-3 * fp), 14 * fp + 1.5 * tw, 2, 50 * fp - 13 * tw), **foot('B', -12, 0, 2))
    else:
        hop = pop(t, ON, .1, .05, .2); toes = 13 * pop(t, ON + .3, .08, .06, .1) + 13 * pop(t, ON + .58, .08, .06, .1)
        birdman('hugger', GX, GY, 1.76, up, toes, 1.1, push=4, **P, **foot('F', -4, 2 + 3.5 * up + 4 * hop, 2, 0), **foot('B', -12, 0, 2))
        v = t - ON
        if v < .3: shoe('hugger', GX - .05 + 2.4 * v, GY - .40, .10 + 3.2 * v, 1.76, 500 * v)
    # him: walks in, looks at the shoe, then at us
    lk = snap(t, 2.5, .12); on = snap(t, ON + .06, .1); us = snap(t, 3.62, .12); lo = snap(t, 3.78, .12)
    hd = w.pop('head') + lk * 46 - 8 * pop(t, 2.86, .1, .1, .1) + on * 8 - us * 62
    fowl(x, 4.80, 0, head=hd, lid=.32 - .27 * on + .32 * lo, gaze=(1 - us, .45 * lk * (1 - us)), turn=1 - .30 * us, puff=1 + .05 * pop(t, ON + .05, .08, .1, .25), tail=8 * pop(t, ON + .05, .08, .1, .2), **w)
    if t < CUT: wx = 3.05 - .5 * t; q = step(-wx / (4 * 9 * .0174), 9, 4); q['head'] = 6 + 6 * abs(wave(t, 1.0)); person('walker', wx, 9.0, 1.74, 0, flip=True, mouth=.1, smile=.7, **q)
_draw = draw
def draw(t):
    if t == 0: _draw(ON + .3); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('bm', 'shoe', 'pigeon', 'hugger'))]
    _draw(t)
def cam(t):
    if t < CUT: aim((.30 + .03 * t, -.2, 1.25), (1.40, 5, .90 - .01 * t), 106, 5.3, 4)
    else: u = t - CUT; aim((.55 + .02 * u, -.2 + .05 * u, .62), (1.41 + .008 * u, 4.95, .335), 198 + 5 * u, 5.05, 8)
if __name__ == '__main__': W.run(22, draw, cam, lamp=(LX, 5.0))
