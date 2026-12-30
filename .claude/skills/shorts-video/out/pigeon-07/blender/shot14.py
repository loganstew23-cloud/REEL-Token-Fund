"""14: Dude showed us a line going up, and everybody clapped (T0 24.92, 2.92 s). The board dude draws a fat green line up to the hero, who sits on top of the board; on 'clapped' (2.34) the whole room jumps up, confetti. Kevin types on at the left"""
from kit_r3 import *
T0 = 24.92; BX, BY, BW = -.20, 2.4, 106; CL = 2.32
def cam(t): d = t / 2.92; w = ease((t - 2.18) / .42); aim((.08 - .08 * d, -.35, 1.74), (-.04 + .08 * d + .05 * w, 2.4, 1.40 + .04 * w), 59 - 2 * d - 13 * w, 2.75, 8)
def kk(t): return .20 * ease((t - .12) / .34) + .22 * ease((t - .56) / .34) + .58 * ease((t - 1.0) / .48)
def draw(t):
    floor(); back('wall', 5.2, band='#ff7a5c'); side(1, 2.6); side(-1, 2.6); m = talk(T0 + t)['open']; k = kk(t); L_ = along(pts(UPL, BW), k); tip = L_[-1]
    put('bd', lambda F: (cboard(F, BW), fat(F, L_, '#1fae48', 3.4)), BX, BY, 0, -90)
    # the dude: steps along with the line, always at the right of its tip, then turns to us
    u = snap(t, 1.62, .20); a = max(0, t - CL) * (t > CL); jx = abs(math.sin(math.pi * 2.6 * a)); px = BX + tip[1] / 100 + .66 - .34 * k + .16 * u; py = BY - .27
    yaw = 186 + 40 * u; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); W_ = A3((BX * 100 + tip[1], BY * 100 - 6, tip[2])); dx, dy = W_[0] - 100 * px, W_[1] - 100 * py; tgt = A3((c * dx + s * dy, -s * dx + c * dy, W_[2])); zz = .10 * jx + max(0, tip[2] - 146) / 100 * (1 - ease((t - 1.47) / .20)); tgt[2] -= 100 * zz
    pen = A3((13, -3, 1.5)); tz = max(0, tip[2] - 128) * .10; hp = tgt + A3((-15, 0, -1)); hp = hp * (1 - u) + A3((12, -34, 160)) * u
    def g(F, o): marker(F, A3(o['hold'][1]) + A3((15, 0, 1)) * (1 - u) + A3((3, -2, 11)) * u, A3((1, 0, .1)) * (1 - u) + A3((.2, -.1, 1)) * u, k=1.5)
    stander(t, 'chart', px, py, yaw, st=.3, z=zz, f=g, hip=(0, 0, 60.5 + tz * .5 + .5 * wave(t, 2)), lean=-1 + 2 * u, twist=0, hands=((14, 27, 70) if u < .5 or jx < 0 else (12, 34, 118 + 34 * ease((t - CL) / .16)), tuple(hp)), grip=(.4, .9), head=(-4 + 26 * u, -12 * k * (1 - u) - 3, 4 * wave(t, .9) * (1 - u)), smile=.25 + .75 * u, brow=-.15, gaze=(0, .4 * (1 - u)))
    # hero on top of the board: looks at the line coming up to him, then at us. Not impressed
    dn = snap(t, .22) * (1 - snap(t, 1.72)); r = 62 * dn * (1 - .3 * snap(t, 1.05)); hop = .05 * math.sin(math.pi * clamp((t - CL - .03) / .2))
    put('hero', lambda F: hero7(F, .5, st=.05, open=m, head=(r, 34 * dn + 7, -10 * snap(t, 2.5)), pitch=8 * dn, lid=.36 - .1 * dn + .3 * snap(t, 2.5) + .9 * blink(t, .12, 1.72), hx=(3 * dn, -4 * dn), sw=5 * wave(t, .7)), BX - .22, BY + .0, 1.875 + hop, -88)
    # the room: everybody watches, then explodes
    for i, (w, x, y, yw, kd, up) in enumerate((('hr', 1.12, 3.0, -128, 'clap', 0), ('water', .74, 3.75, -118, 'jump', 0), ('bigman', 1.50, 3.7, -120, 'jump', 0), ('boss', 1.18, 4.5, -105, 'jump', .35), ('teen', .40, 3.45, -88, 'jump', .8), ('gran', -.12, 3.5, -88, 'fist', .8))):
        h = up * ease((t - CL - .02 * i) / .2); fan(t, w, x, y, yw, CL + .035 * ((i * 2) % 5), kd, .17 + .29 * i, st=.4, z0=h)
    put('dk', lambda F: desk(F, 130, 50, 80), .12, 3.5, 0, -90)
    kevindesk(t, -1.02, 2.68, -76, h=94, s=.54)
    confetti(t - CL - .02, (-1.3, 1.3), (1.1, 3.4), 2.45, 150)
if __name__ == '__main__': import world as W; W.run(14, draw, cam)
