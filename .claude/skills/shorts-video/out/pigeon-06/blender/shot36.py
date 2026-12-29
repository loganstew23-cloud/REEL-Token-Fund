"""36: looked at me, and told his wife... (T0 69.33) = picture of shot 01 run at u = t - LEN, so the last frame IS 01 at 0: Kevin for the hero, his wife for the bread bag, the hero with the hammer for the judge"""
from kit_r6 import *
T0 = 69.33; LEN = 2.167
def draw(t):
    u = t - LEN; m = talk(T0 + t)['open']; sill_(); court(y=S.JY); S.people(u); jblock(); loaves((.66, S.JY + .12, 1.58))
    # the judge: caught staring, slowly lifts the hammer: UP at the end
    q = .92 * (1 - ease((t - .95) / .55)) + .05 * math.sin(20 * (t - 1.5)) * math.exp(-7 * max(0, t - 1.5)) * (t > 1.5)
    judgebird(t, S.JY + .14, s=.62, q=q, head=(14 * snap(t, .45) - 14 * snap(t, 1.0), 4 - 8 * snap(t, .95), 9 * snap(t, .45) - 9 * snap(t, 1.0)), hx=(0, 2 * snap(t, .95)), lid=.36 - .12 * snap(t, 1.0) + .9 * blink(t, .70), open=m)
    # Kevin: looks back at me, then leans to his wife and tells her, ends as the hero in 01
    a = snap(t, .14) * (1 - snap(t, .70)); b = snap(t, .74) * (1 - snap(t, 1.86)); talk_ = max(m, .30 + .28 * wave(t, 5.2)) * b * (t < 1.72)
    kevin(u, KX, -80 + 12 * ease((t - .72) / .16) - 12 * ease((t - 1.80) / .2), head=(-4 + 116 * a + 56 * b, 3 + 7 * a - 2 * b - 4 * talk_, -12 * b), pitch=-3 + 3 * b, hx=(-1.5 * b, 1.5 * talk_ - 1.5 * a), lid=.36 + .16 * a - .16 * b + .9 * blink(t, .72, 1.86), open=talk_)
    # wife: listens, looks at the judge, looks back at Kevin: eyes wide
    c = snap(t, .30) * (1 - snap(t, .78)); d = snap(t, .78) * (1 - snap(t, 1.30)); e = snap(t, 1.30) * (1 - snap(t, 1.66)); g = snap(t, 1.66)
    wife(t, WX, -118, head=(20 - 135 * c - 62 * d - 135 * e - 40 * g, 2 + 6 * c + 6 * e, 10 * d), hx=(-2, 3 * e + 2 * g), lid=.24 - .24 * e - .22 * g + .9 * blink(t, .32, .80, 1.32), open=.55 * e + .30 * g)
def cam(t):
    """tight on the couple, pulls back into the first picture of 01"""
    k = (t - LEN) / 3; c = 1 - ease((t - .55) / 1.1); aim((-.02 - .05 * k + .05 * c, -.10 + .06 * k, 1.66 + .02 * c), (.015 - .03 * c, 1.2, 1.485 + .075 * c), 58 + 4 * k + 8 * c, 1.12, 9)
if __name__ == '__main__': import world as W; W.run(36, draw, cam)
