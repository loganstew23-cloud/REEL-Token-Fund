"""40: I said, "Am I fired?" (T0 62.67) God's giant desk from above, seen past his shoulder: hero alone in the middle with a cardboard box with his things (bread, one key, mug), looks up on 'fired' (1.07), gulps"""
from kit_r6 import *
T0 = 62.67; HP = (.03, 2.0, DTOP)
def draw(t):
    heaven(hole=(0, 420, 300)); sky(t, cows=0); desk_(0, 2.25)
    put('cow', lambda F: cow(F, np.eye(4), t, turn=20, legs=14), 1.0 - .22 * t, 5.6, .55 + .05 * wave(t, .5), 172, tilt=6 * wave(t, .3))
    # ---- the box he pushes up to God
    sh = ease((t - .10) / .30) * .10; q = .006 * wave(t, 9) * (t > .4); BP = (-.13 + q, 1.98 - sh, DTOP)
    def box_(F):
        bx(F, (0, 0, 9), (22, 27, 18), '#c99a5e', seed=1); bx(F, (0, 0, 18.1), (20, 25, .6), '#7a5530', seed=1)
        for s in (1, -1): F.add([(-11, 13.4 * s, 18), (11, 13.4 * s, 18), (12, 21 * s, 14), (-12, 21 * s, 14)], [(0, 1, 2), (0, 2, 3)], '#d9ab6c', 'clay', np.eye(4)); 
        bx(F, (13.6, 0, 14.6), (6, 25, .8), '#d9ab6c', rot=Ry(38), seed=2); bread(F, Tr(-2, -4, 24) @ Rz(70) @ Ry(-52) @ Sc(.9)); mug(F, (2, 7.5, 17), 150, '#ff4f9a', k=.95)
        M = Tr(5, 1.5, 36) @ Sc(1.35) @ Ry(8) @ Rx(12 + 8 * wave(t, 1.2)); ring(F, (0, 0, 0), 3.6, .85, GOLD, 'x', M); F.tube([(0, 0, -3.6), (0, 0, -15)], .9, GOLD, 8, M=M, lump=0, mat='horn'); [bx(F, (0, 2.0, z), (1.2, 3, 1.4), GOLD, M, seed=1) for z in (-10.5, -13.6)]
    put('box', box_, *BP, -90 + 4)
    # ---- hero
    up_ = snap(t, 1.05, .14); gl = math.sin(math.pi * clamp((t - 1.40) / .20)); sad = 1 - up_; m = talk(T0 + t)['open']; psh = math.sin(math.pi * clamp((t - .08) / .34))
    put('hero', lambda F: hero8(F, .5, y=20 * t, roll=20 - 8 * up_, pitch=8 * psh - 2 + 4 * sad - 5 * up_, z=-2 * sad, puff=.93 - .04 * gl, hx=(3 * psh, -6 * sad + 5 * up_ - 6 * gl), wings=None, head=(8 - 30 * snap(t, .22) + 26 * snap(t, .55) - 10 * snap(t, .80) + 2 * wave(t, 8) * up_, 20 * sad - 17 * up_ + 7 * gl, 5 * sad + 9 * snap(t, 1.24)), lid=.42 - .34 * up_ + .9 * blink(t, .48, 1.50), gaze=(0, .4 * up_), tuft=0, open=m if t < 1.38 else 0, st=.05), HP[0] + .13, HP[1], HP[2], -88)
    if t > 1.38: put('sweat', lambda F: drop(F, (0, 0, 0), .9, '#bfe4f6'), HP[0] + .19, HP[1] - .13, HP[2] + .30 - .10 * (t - 1.38) / .3, 0)
    # ---- God's fingers drum on the edge of the desk, his sleeve comes in from the side (his face is not in the picture)
    def hd(F):
        for s, x in ((-1, -37), (1, 35)):
            R = np.stack([A3((-.35 * s, .94, 0)), A3((-.94, -.35 * s, 0)), A3((0, 0, 1.0))], 1)
            R = np.stack([unit(R[:, 0]), np.cross((0, 0, 1), unit(R[:, 0])), A3((0, 0, 1))], 1); w = A3((x, 160, 4.0 + 1.2 * max(0, wave(t, 2, .25 * s)))); hand(F, w, R, clay.WHO[sun_(1)]['skin'], s, .06 + .20 * max(0, wave(t, 2.4, .2 * s))); d = A3((.55 * s, -.8, .25)); F.tube([w, w + d * 9], (3.8, 4.4), clay.WHO[sun_(1)]['skin'], 9, seed=2); F.tube([w + d * 7, w + d * 20, w + d * 60], (6.6, 8, 10), '#18a0b8', 12, seed=3); F.tube([w + d * 7, w + d * 10], 7.2, '#1592a8', 12, seed=3, ends=False)
    put('hands', hd, 0, 0, DTOP + .01, 0, k=.0115)
def cam(t): k = ease(t / 1.6); aim((.04 - .02 * k, .62 + .16 * k, 1.78 - .05 * k), (.05 + .02 * k, 2.03, DTOP + .13 + .02 * k), 44 + 14 * k, 1.75, 9)
if __name__ == '__main__': import world as W; W.run(40, draw, cam, fill=(1.9, -24, 14))
