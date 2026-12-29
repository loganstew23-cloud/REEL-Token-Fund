"""15: Dude said, 'Do you swear to tell the truth?' (T0 28.50) bailiff shoves the thick book at him, his MOUTH talks from .82; hero slaps a wing on it on 'swear' (1.20), dust; pecks his own crumb off it on 'truth' (1.94)"""
from world import *; from kit_r3 import *
T0 = 28.50; H = (.26, 1.93, .94); HY = -124; B = (-.40, 2.0); BYAW = -34; BK = (-.055, 1.735, .945); SLAP = 1.22
def draw(t):
    m = talk(T0 + t)['open']; his = t > .74; hm = m if his else 0; mine = 0 if his else m; inn = ease((t - .05) / .30); j = bump(t, SLAP, .05, .22); z = BK[2] - .42 * (1 - inn) - .030 * j + .003 * wave(t, .8)
    court(y=3.7, witness=0, desk_=0); judge(t, y=3.7, st=.42, hands=((36, 17, 63), (30, -12, 78)), head=(-16, 12, -14), lid=.72 + .2 * wave(t, .4)); put('stand', stand, H[0] + .03, H[1] + .27, 0, -90)
    sitter(t, 'typist', .98, 3.35, -120, st=.45, f=lambda F, o: nails(F, o), hands=((26, 8, 80 + 3 * wave(t, 3.5)), (26, -8, 80 - 3 * wave(t, 3.5)))); put('desk', lambda F: desk(F, 80, 40), .90, 2.95, 0, -90)
    q = local((BK[0], BK[1], z), B[0], B[1], 0, BYAW)
    stander(t, 'bailiff', B[0], B[1], BYAW, st=.22, hands=((q[0] - 4, q[1] + 9, q[2] - 2.6), (q[0] - 4, q[1] - 9, q[2] - 2.6)), palm=((.1, -.1, 1), (.1, .1, 1)), grip=(.15, .15), elbow=((-.5, .8, -.8), (-.5, -.8, -.8)), hip=(0, 0, 62.5 - .5 * j), lean=9 + 3 * inn + 1.5 * hm, twist=0, head=(-4 + 2 * wave(t, .7), 1 - 5 * hm + 5 * j, 4 * wave(t, .5)), open=hm, brow=.35 * his + .5 * j, lid=.10 + .85 * blink(t, .5, 1.27), gaze=(0, -.1))
    put('book', lambda F: (lawbook(F, Rz(90)), fly(F, t - SLAP, (6, -4, 7), 12, 5, 70, 60, (.5, 1.3), None, ('#e6dcc6', '#cbbfa5', '#f6efdc'))), BK[0], BK[1], z, BYAW)
    hy = 34 * (1 - snap(t, .74)) - 32; stare = snap(t, .74) - snap(t, 1.10); pk = bump(t, 1.96, .07, .10); lo = snap(t, 1.84) - snap(t, 2.24)
    w = ease((t - 1.06) / .13); tipw = world_((1, -3, 13.0 + 26 * (1 - w)), BK[0], BK[1], z, BYAW)
    def h(F):
        kw = dict(z=.8 * j, pitch=2 + 4 * pk + 3 * lo, head=(hy + 50 * (snap(t, 1.36) - snap(t, 1.70)), 4 + 12 * stare + 34 * lo + 10 * pk, 10 * stare), hx=(2 + 5 * lo + 5 * pk, -5 * lo - 6 * pk), lid=.36 + .8 * blink(t, .74, 1.70) + .12 * snap(t, 1.36), st=.045, open=max(mine, .35 * bump(t, 1.90, .06, .08)))
        if w > .01: K = Sc(.55) @ Tr(0, 0, 40 + kw['z']) @ Ry(kw['pitch']); tip = ap(np.linalg.inv(K), local(tipw, *H, HY)); o = hero_arm(F, .55, (None, tuple(tip)), **kw)
        else: o = hero(F, .55, **kw)
        crumbs(F, o['body'])
    put('hero', h, *H, HY)
def cam(t): k = t / 2.42; aim((-.04 + .05 * k, -.10 + .10 * k, 1.36), (-.075 + .02 * k, 1.95, 1.175 + .005 * k), 74 + 4 * k, 2.02, 5)
if __name__ == '__main__': import world as W; W.run(15, draw, cam)
