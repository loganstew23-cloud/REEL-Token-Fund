"""37: He said, "Man." (T0 71.67) new bird on the sill of 01 scrambles up, clears his throat, beak opens on 'man' (.83). Runs shot 01 at u = t - LEN: the last frame IS 01 at t = 0 with the new bird; the hero on his red chair rolls out of the picture at the left"""
from kit_r6 import *; import shot01 as S
T0 = 71.67; LEN = 47 / 24                                                  # time of the last frame
def draw(t):
    u = min(0, t - LEN); S.room(u); m = talk(T0 + t)['open'] if .78 < t < 1.36 else 0
    up = 1 - (1 - ease((t - .10) / .34)) if t < .5 else 1; cough = math.sin(math.pi * clamp((t - .50) / .14)) + .8 * math.sin(math.pi * clamp((t - .66) / .13)); e = ease((t - 1.36) / .3)
    a = S.bird(0, 0); say = ease((t - .80) / .10) * (1 - e); fl = (1 - up) * (1 + .3 * wave(t, 5)); w = -58 + 62 * fl + 34 * say
    k = dict(a, z=-21 * (1 - up) + 1.5 * say, pitch=lerp1(15, -3, up) + 9 * cough - 5 * say, roll=11 * (1 - up) * wave(t, 3), head=(lerp1(-34, 6, snap(t, .30)) - 26 * snap(t, .48) * (1 - snap(t, .80)), lerp1(10, 3, up) + 17 * cough - 13 * say * (.4 + .6 * m), 13 * say * snap(t, 1.0) + 8 * (1 - up)), hx=(5 * cough, 3 * say - 3 * cough), wings=(w, w) if t < 1.62 else None,
             lid=lerp1(.36, .55, 1 - up) + .5 * clamp(cough) - .22 * say + .9 * blink(t, .44, 1.40), puff=1 + .10 * clamp(cough), open=max(m, .12 * clamp(cough), .25 * (1 - up)))
    k['feet'] = ((-2 + 16 * (1 - up), 7 + 5 * (1 - up), 0), (6 + 8 * (1 - up), -7 - 5 * (1 - up), 0)); newb(u, S.HERO, f=None, pud=17 + 4 * u, **k)
    # the hero as boss: rolls away backwards on his chair
    r = ease((t - .75) / .85)
    if r < 1:
        x, y = -.41 - .77 * r, 1.13 - .10 * r; bchair(x, y, 5)
        put('hero', lambda F: hero7(F, .5, tie=1, sw=10 * wave(t, 1.1), st=.05, pitch=3 + 4 * r, head=(-12 * snap(t, .20) + 12 * snap(t, .62) - 22 * snap(t, 1.0), 4 + 6 * snap(t, .62), 9 * snap(t, .62)), lid=.36 + .9 * blink(t, .5), open=talk(T0 + t)['open'] if t < .72 else 0), x, y, .805, 56 + 20 * r)
def cam(t):
    k = 1 - ease((t - .1) / (LEN - .2)); z = 1 - ease((t - 1.12) / (LEN - 1.12)); S.look_cam(0); l0 = (.05, .56, 1.37); a0 = (.04, 1.9, 1.165)
    if k > 0 or z > 0: aim((l0[0] - .37 * k, l0[1] + .02 * k, l0[2] - .05 * k), (a0[0] - .11 * z - .03 * k, a0[1], a0[2] + .035 * z), 54 + (22 + 5 * ease(t / 1.1)) * z, 1.31, 7)
if __name__ == '__main__': import world as W; W.run(37, draw, cam)
