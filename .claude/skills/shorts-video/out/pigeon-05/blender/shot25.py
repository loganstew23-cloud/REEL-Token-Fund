"""25: and his attitude (.44). The robber sits squeezed under a pew, mask askew, knee in his arms, peeks over a hymn book, lip shakes"""
from kit_r4 import *
T0 = 48.42
def book(F, p, yaw=0, pitch=0, col='#8c1f2c', op=24):
    """small open hymn book, covers face +x (away from the reader), a gold edge, no words"""
    M = Tr(*p) @ Rz(yaw) @ Ry(pitch)
    for s in (1, -1): m = M @ Rz(s * op); bx(F, (0, s * 8.2, 0), (1.3, 16.4, 23), col, m, seed=3); bx(F, (-1.6, s * 7.6, 0), (2.2, 14.6, 21), '#f6efdc', m, seed=4); bx(F, (.9, s * 8.2, 0), (.5, 12.4, 19), '#f0b428', m, seed=5); bx(F, (1.0, s * 8.2, 0), (.6, 10.8, 17.4), col, m, seed=6)
    F.tube([(0, 0, -11.5), (0, 0, 11.5)], 1.5, col, 7, M=M, lump=0)
def draw(t):
    s = wave(t, 10.5); at = ease((t - .40) / .14); k = .7 * s
    def rob(F):
        i0 = len(F.P); bz = 65 - 17 * at; hug = ease((t - .60) / .22); h1, h2 = ease((t - .60) / .11), ease((t - .70) / .13)          # the left hand leaves round the edge of the book                                     # the book sinks on 'attitude': his face comes out
        o = robber(F, st=.2, hip=(-4, k * .5, 13), lean=16, twist=.6 * s, feet=((27, 9, 0, 0), (31, -11, 0, 0)), foot_yaw=(4, -14), knees=(1, 1), elbow=((-.3, 1, -.4), (-.3, -1, -.4)),
                   hands=((41 - 7 * h2, 5.5 + 17 * h1 - 12 * h2, bz - 9 + k - 12 * hug), (41, -5.5 + 2 * hug, bz - 9 + k)), palm=((-1, -.15, -.45 * hug), (-1, .15, 0)), grip=(.25 + .2 * hug, .25),
                   head=(9 + 13 * snap(t, .06) - 26 * snap(t, .24) + 10 * at, 9 - 5 * at + .5 * s, -8 + 1.2 * wave(t, 8)), open=(.10 + .16 * abs(wave(t, 5.5))) , smile=-.9, brow=1, lid=.04 + .9 * blink(t, .78), gaze=(.5 - 1.0 * snap(t, .24) + .5 * at, .45 * at))
        el, _ = CB.ik(ap(o['torso'], (-.5, 18.1, 41)), o['wrist'][0], 25, 23, (-.3, 1, -.4)); F.blob(el, (6.6, 6.6, 6.6), CB.WEAR['robber']['top'], 2, .03, seed=12)      # round elbow
        sock_foot(F, i0, 1); book(F, (43, 0, bz + k), 0, 8); tears(F, o['head'], t, .9, 3) if t > .5 else None
    put('rob', rob, .0, 2.1, 0, -90)
    put('pew', lambda F: pew(F, 330), 0, 2.36, .585 + .002 * s, -90); row(3.9, 420)
def cam(t): q = t / 1.25; aim((.16 - .06 * q, .40 + .10 * q, .60), (.0, 2.1, .52), 74, 1.45, 4)
if __name__ == '__main__': import world as W; W.run(25, draw, cam, place='church', fill=(2.0, -32, 20))
