"""Regular feet, just dirty."""
import world as W; from kit_p5 import *
primed = False; K = .305; FX, FY = 1.36, 4.45; PXB = 1.055; PY_ = 4.36; U = .42 / 100
def pose(t):
    dn = snap(t, -.30, .14); up = ease((t - .14) / .18); off = snap(t, 1.0, .12); us = snap(t, 1.40, .12)
    rot = 30 * dn - 5 * up - 13 * off; hd = 34 * dn - 8 * up - 26 * off; return rot, hd, up, off, us
def draw(t):
    rot, hd, up, off, us = pose(t); x = PXB - .0 * off; bx, by = beak_tip(hd, rot); wx, wz = x + bx * U, -by * U
    tip = ((wx - FX) / K * 100 + 1, -wz / K * 100); u = t - 1.0                                  # the hem hangs in his beak until he lets go
    if u < 0: hem = tip
    else: e = min(1, u / .14); r0, h0, *_ = pose(1.0); b0 = beak_tip(h0, r0); q = ((PXB + b0[0] * U - FX) / K * 100 + 1, b0[1] * U / K * 100); w = ease(e); hem = (lerp(q[0], HEM[0], w) - 5 * math.exp(-7 * u) * math.sin(22 * u) * (e >= 1), lerp(q[1], HEM[1], w))
    wv = lambda j, o=0: (20 * max(0, math.sin(2 * math.pi * (2.6 * t - .13 * j + o)))) * pop(t, .36, .12, .5, .2) + 12 * max(0, math.sin(2 * math.pi * (2.2 * t - .16 * j))) * pop(t, 1.3, .1, .5, .2)
    global primed
    if not primed: primed = True; G = Fig('feet'); bigfoot(G, T(42, -13)); bell(G, T(42, -13)); bigfoot(G, np.eye(3)); bell(G, np.eye(3))      # freeze the depths with the hem hanging over the foot
    F = Fig('feet'); m2 = T(42, -13); bigfoot(F, m2, lambda j: wv(j, .4), .80); bell(F, m2, .72); m = np.eye(3); bigfoot(F, m, wv); bell(F, m, 1, hem=hem); F.build('feet', (FX, FY, 0), K)
    dove(x, PY_, 0, rot=rot, head=hd, turn=1 - .30 * us, lid=.30 - .22 * pop(t, .2, .1, .75, .1) + .16 * us, gaze=(1 - .9 * us, .5 * (1 - off)), tail=4 * off, step=1e-6)
    if u > 0:                                                                                 # dust when the hem drops
        for n in range(7): a = n * .9; e = min(1, u / .75); cloud(f'du{n}', FX + .06 + .13 * (n / 3 - 1) * (.4 + e), FY - .10 - .01 * n, .035 + .09 * e * (.5 + .5 * math.sin(a * 2)), .022 + .045 * e ** .6, .55 * (1 - e) ** 1.2, (.40, .27, .16), n, glow=.05)
    a = 2 * math.pi * 1.1 * t; fly(FX + .30 + .09 * math.cos(a), FY - .14, .22 + .035 * math.sin(2 * a) + .02 * math.sin(5 * a), t, .085)
def cam(t): aim((.66 + .03 * t, -.15, .62), (1.425 + .008 * t, 4.45, .215 - .004 * t), 262 + 5 * t, 4.60, 11)
def props(): tree(2.06, 4.72, .20, 9, 2); grass([(.8, 5.3, 1.1), (1.5, 5.9, 1.2), (.3, 5.9, 1.2), (1.1, 6.6, 1.3)])
if __name__ == '__main__': W.run(20, draw, cam, 'woods', props=props)
