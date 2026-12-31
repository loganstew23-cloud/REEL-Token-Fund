"""17: "Then I got HER," (T0 24.25) Phone light on his face. He swipes, bored; then his eyes pop, crest up, on 'her' (.97) the bow tie spins, hearts shoot up, he drops the phone and falls over backwards out of the picture"""
from kit_r2 import *
T0 = 24.25; SEE, HER, FALL = .52, .97, 1.13
def draw(t):
    m = talk(T0 + t)['open']; see = snap(t, SEE, .10); r = lag(t, SEE + .08, 5, 7); u = clamp((t - FALL) / .30); fall = u * u; her = snap(t, HER, .08)
    bpy.data.lights['ph'].energy = 1.5 * (.75 + .5 * see + .2 * her * wave(t, 6)) * (1 - .7 * u)
    ph = A3((24.5, 0, 15.5 + 1.0 * see - 2.5 * her)); PM = Tr(*ph) @ Ry(-28) @ Rz(180)
    def f(F):
        i0 = len(F.P); sw = hop((t - .12) / .18) + hop((t - .36) / .14); o = hero(F, .5, open=m, pitch=1 - 5 * see - 4 * her + 1.0 * wave(t, .8), puff=1 + .07 * see + .05 * her + .03 * r, head=(5 * wave(t, .6) * (1 - see) - 4 * hop((t - .12) / .3), 15 - 13 * see - 4 * r - 6 * her - 3 * m, -5 + 5 * see + 5 * wave(t, 7) * her * (1 - u)), hx=(-2 * see + 2 * (1 - see), 4 * see + 2 * r + 2 * her), lid=(.40 * (1 - see)) + .6 * blink(t, .30), tuft=2.0 * see + .5 * r, st=.042, gaze=(0, -.5)); unwing(F, i0, 0); unwing(F, i0, 1)
        see > .02 and eyes(F, o['head'], .34 + .28 * see + .06 * her * wave(t, 6), (-.16, -.35 + .2 * her), k=1 + .26 * see + .16 * r + .10 * her, r=.357)
        spin_tie(F, o, 1500 * max(0, t - HER) ** 1.0 + 0, k=1 + .12 * her * abs(wave(t, 5)))
        if u < .10:                                                          # both wings hold the phone from the sides; one wipes over it
            for sg in (1, -1): q_ = sw if sg < 0 else 0; h = lambda x, y, z: ap(PM, (x, -sg * y, z + 2.0 * q_)); arm(F, o, sg, h(1.9, 7.6 + 1.2 * q_, -1.5), [h(1.9 + .3 * i, y, z) for i, (y, z) in enumerate(((3.4, 3.4), (2.2, .8), (2.6, -2.0), (4.2, -4.4)))], pole=(-.3, 1, -.7), l=(27, 28), nrm=(1, 0, .4), w=2.6)
        else:
            for sg in (1, -1): b = 25 + 65 * min(1, u * 1.5) + 14 * wave(t, 5, .3 * sg); w = A3((6 + 8 * u, sg * (15 + 7 * u), 22 + 14 * u)); arm(F, o, sg, w, [w + 11 * A3((.3, sg * math.cos(math.radians(b + c)), math.sin(math.radians(b + c)))) for c in (30, 8, -14, -36)], pole=(-.2, 1, -.4), l=(26, 26), nrm=(1, 0, 0), w=3.6)
        u < .10 and fone(F, PM, 1.0, '#ff9cc0', glow=0)
    put('hero', f, 0, 1.55, .30 - .30 * 0 + .02 * her * abs(wave(t, 4)) - .12 * fall, -90, tilt=-100 * fall)
    if u >= .10: v = t - FALL; put('ph2', lambda F: fone(F, Tr(0, 0, 0) @ Ry(-28 - 420 * v) @ Rz(180 + 200 * v), 1.0), .10 * v * 2, 1.55 - .235 - .25 * v, .30 + .14 + 1.75 * v - 4.9 * v * v)
    for i in range(17):                                                      # hearts, loose, burst on 'her'
        q = rnd(i + 5); t1 = (SEE + .08 + .16 * i) if i < 3 else HER - .02 + .022 * (i - 3) + .03 * q.rand(); w = (t - t1) / q.uniform(.55, .85)
        if 0 < w < 1: s_ = 1 if i % 2 else -1; put('ht%d' % i, lambda F: heart2(F, None, q.uniform(2.8, 5.8) * min(1, w * 7) * min(1, (1 - w) * 5), ('#ff3f6e', '#ff86b0', '#e3172e')[i % 3]), s_ * (.05 + .19 * q.rand() * ease(w * 2.2) + .04 * w) + .012 * wave(t, 2, q.rand()), 1.42 + .22 * q.rand(), .52 + .52 * w * q.uniform(.7, 1.2), -90 + 30 * wave(t, 1.6, q.rand()), tilt=0, roll=20 * wave(t, 1.3, q.rand()))
def cam(t): k = t / 1.5; aim((.04 - .02 * k, .62 + .05 * snap(t, SEE, .2), .76), (.0, 1.5, .672), 82, .78, 6)
def light(): lamp('ph', (0, 1.25, .53), 1.7, (1, .42, .52), .05); lamp('rim', (-.5, 2.1, 1.1), 7, (.45, .6, 1), .3, at=(0, 1.55, .7))
if __name__ == '__main__': import world as W; W.run(17, draw, cam, place='night', strength=.95, props=light)
