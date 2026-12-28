"""33: And you know what Kevin told me? (T0 66.50). The picture of shot 01 with Kevin on top; the last frame = shot 01 at t = 0: same camera, crowd, bird place and pose"""
from kit_r6 import *; import shot01
T0 = 66.5; END = 45 / 24                                                   # time of the last frame (46 frames)
P01 = None
def place01():
    """where the bird of shot 01 stands at t = 0"""
    global P01
    if P01 is None: g = {}; F = Fig(); o = statue(F, 0, st=.9, lid=1); p = wpt(on_head(o, 1.0, 12.9), *MAN); P01 = (p[0], p[1], p[2] - .012)
    return P01
def crowd(t):
    """shot01.crowd without its Kevin"""
    put('lamp', lamp_post, -.80, 5.2, 0, 0)
    for i in range(3): put('fly', lambda F: pigeon(F, .4, z=0, wings=(50 * wave(t, 4.2, i * .3),) * 2, legs=False, st=.12), 1.9 - 1.5 * t + .5 * i, 8.5 + .5 * i, 3.75 + .22 * i + .1 * t, 172)
    stroll(t, 'tourist', 1.5, 7.2, 186, .75, p=.2); stroll(t, 'teen', -1.9, 9.0, 8, 1.0, hat=beanie); stander(t, 'gran', 1.5, 5.6, 150)
def early(t): put('fly2', lambda F: pigeon(F, .4, wings=(50 * wave(t, 4.2),) * 2, legs=False, st=.12), .1 - 2.2 * t, 8.6, 4.75 + .1 * t, 176) if t < 1.3 else None      # crosses, gone long before the loop
def cam(t): shot01.look_cam(t - END)
def draw(t):
    u = t - END; crowd(u); early(t); m = talk(T0 + t)['open']; monument(); g = {}; e = snap(t, 1.58, .16); near = snap(t, .12) * (1 - e); n2 = snap(t, .60) * (1 - e); brk = math.sin(math.pi * clamp((t - 1.06) / .56)) ** .6
    def f(F): g['o'] = boss(F, wipe=1, pitch=.6 * wave(t, .6), head=(-10 + 6 * snap(t, .14) - 6 * snap(t, 1.3), -7 * (1 - snap(t, 1.5, .2)), 0), gaze=(.2, 1.4 - 1.4 * snap(t, 1.56)), lid=.20 + .20 * snap(t, 1.56) + .9 * blink(t, .5, 1.6), open=m)
    put('hero', f, *MAYOR_AT); q = ease((t - 1.2) / .5); p = A3(wpt(onhat(g['o']), *MAYOR_AT)) * (1 - q) + A3(place01()) * q
    kev(t, g['o'], at=tuple(p), z=0, pitch=-4 + 20 * near + 1.2 * wave(u, 1.1), tail=-8 * near, head=(-26 * near + 10 * n2, 4 + 34 * near + 6 * n2 * wave(t, 2.2) - 4 * brk, 16 * n2), hx=(9 * near, -10 * near), lid=.34 + .06 * near + .9 * blink(t, .32, 1.44), open=.75 * brk)
if __name__ == '__main__': import world as W; W.run(33, draw, cam)
