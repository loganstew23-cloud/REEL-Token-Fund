"""05: the chair, and (T0 6.17, .92 s). Tiny hero on God's giant armchair, feet dangle; on 'chair' (.23) the foot rest shoots out and tips him back"""
from kit_r1 import *
T0 = 6.1667; X, Y = 0, 2.9; GO = .25; RC = '#d8322c'
def cam(t): k = t / .9; view(1.50 - .06 * k, (-1.9 + .06 * k, 1.15, 1.16), (.0, Y - .30, .74), 2.7, 11)
def draw(t):
    heaven(hole=(0, 330, 260)); world_(t, .95, 6.2, 1.9, 62); m = talk(T0 + t)['open']
    o_ = snap(t, GO, .10) + bounce(t, GO + .08, .13, 4, 6); a = 17 * (snap(t, GO + .03, .16) + bounce(t, GO + .17, .16, 3.2, 5)); T = Tr(-10, 0, 34) @ Ry(-a) @ Tr(10, 0, -34)
    def ch(F):
        F.M = T; armchair(F, 1, RC); F.M = np.eye(4); x = 30 + 68 * o_; z = 30 + 22 * o_
        for s in (1, -1): F.tube([(26, 34 * s, 30), (20 + .5 * (x - 14), 34 * s, 22 + 10 * o_), (x, 34 * s, z - 6)], 2.4, GOLD, 9, lump=0, mat='horn')
        if o_ > .02: F.blob((x, 0, z), (22, 45, 9), RC, 3, .02); F.tube([(x + 21.5, -30, z), (x + 22.5, 0, z), (x + 21.5, 30, z)], 1.8, GOLD, 8, lump=0, mat='horn')
        F.tube([(6, -72, 52), (6, -78, 58 + 0 * o_), (6 - 16 * o_, -80, 74 - 8 * o_)], 2.6, GOLD, 9, lump=0, mat='horn'); F.blob((6 - 16 * o_, -80, 76 - 8 * o_), (4.6, 4.6, 4.6), RED, 3, 0, mat='horn')     # lever
    put('chair', ch, X, Y, 0, -90)
    th = snap(t, GO + .04, .18); fly = math.sin(math.pi * clamp((t - GO - .04) / .42)); d = 7 * wave(t, 1.9) * (1 - th); w = 40 * wave(t, 4.3) * th * math.exp(-2.2 * max(0, t - GO - .2))
    def h(F):
        F.M = T @ Tr(47 - 41 * th, 0, 63.5 + 34 * fly)
        o = hero(F, .56, z=-20 + 3 * th, pitch=-6 - 40 * th, feet=((26 + 6 * th + d, 9, -25 + 47 * th + .5 * w * .5), (26 + 5 * th - d, -9, -25 + 41 * th - .5 * w * .5)), wings=(20 + 38 * th + w, 14 + 38 * th - w) if th > .03 else None, head=(-24 + 14 * snap(t, .12) + 10 * th, 4 - 10 * th, 0), hx=(3 - 6 * th + 9 * th, 4 * th), lid=.36 - .36 * snap(t, GO), open=max(m, .55 * th * (1 - snap(t, .62, .2))), puff=1.05, st=.055)
        halo(F, o['head'], 200 * th, 14 + 12 * fly, -8 - 14 * th, 1.6 + 1.5 * fly)
    put('hero', h, X, Y, 0, -90); put('ft', lambda F: feathers(F, t, GO + .1, (0, -10, 95), 10, 200, k=1.3), X, Y - .1, 0)
if __name__ == '__main__': W.run(5, draw, cam, fill=(1.0, -32, 26))
