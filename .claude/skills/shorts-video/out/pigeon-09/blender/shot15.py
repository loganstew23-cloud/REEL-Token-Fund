"""15: "Next one was made of wood." (T0 21.17) Little table for two in the street at night, candle, rose. He in the bow tie; on the other chair the CHOPPING BOARD with a pink bow and pearls. He leans in, on 'wood' (.97) he slides her a crumb. She does not move"""
from kit_r2 import *
T0 = 21.17; WOOD_ = .97; TZ = .60; HX, HY, YW = -.262, 1.53, -10; PX, PY = .238, 1.66
def draw(t):
    m = talk(T0 + t)['open']; push = ease((t - WOOD_ + .05) / .24); back = ease((t - 1.33) / .14); wind = ease((t - .62) / .16) * (1 - push); lean = snap(t, .14, .16)
    bpy.data.lights['cand'].energy = 1.5 * (1 + .10 * math.sin(t * 17) + .07 * math.sin(t * 29 + 1))
    put('tab', lambda F: (rtable(F, 18, 60), candle(F, (-1, 10, 60), t, 1, 11), glass(F, (10, 7.5, 60), .72), glass(F, (-10.5, 9, 60), .72)), 0, 1.60, 0, 0)
    put('ch1', bistro, HX - .005, HY, 0, YW); put('ch2', lambda F: bistro(F, high=90), PX + .02, PY + .015, 0, 180 + 40)
    put('miss', lambda F: miss_plank(F, Ry(-4), .88), PX, PY, .478, -140)
    cx = -9.0 - 1.8 * wind + 17 * push                                       # the crumb on the table (cm, table middle = 0)
    def crumb(F): F.blob((0, 0, 2.7), (3.9, 3.4, 2.9), '#e0a85a', 2, .10, seed=3); F.blob((1.0, -1.1, 3.8), (2.7, 2.5, 2.1), '#f7e3b4', 2, .12, seed=5); [F.blob((-3.5 - 5.0 * push * q.rand() - 1.0, q.uniform(-2.5, 2.5), .4), (.45, .45, .4), '#e8b86a', 1, .1, seed=i) for i in range(6) for q in [rnd(i + 3)]]
    put('crumb', crumb, cx * .01, 1.60 - .085 + .03 * push, TZ + .001, 14)
    def f(F):
        i0 = len(F.P); o = hero(F, .5, open=m, z=-2, pitch=3 + 7 * lean + 5 * push * (1 - .6 * back) + 1.2 * wave(t, .9), puff=1 + .015 * wave(t, .8), feet=((2, 7, 0), (4, -7, 0)), head=(4 - 46 * snap(t, .20) + 46 * snap(t, .56) - 50 * snap(t, 1.36, .10), 0 - 4 * push - 4 * m, 7 * lean - 10 * snap(t, .56) + 8 * snap(t, 1.36, .10)), hx=(2 * push, 0), lid=.36 - .10 * snap(t, .56) + .10 * snap(t, 1.36) + .6 * blink(t, .5, 1.3), tuft=.4, st=.05); unwing(F, i0, 1); bowtie(F, o)
        a = math.radians(-YW); w = A3(((cx - HX * 100 - 7.4 - 6 * back) , (160 - 8.5 + 3 * push - HY * 100) - 1.0, (TZ * 100 - 47) + 3.6 + 3.5 * back + 1.2 * wind)); c_, s_ = math.cos(a), math.sin(a); w = A3((w[0] * c_ - w[1] * s_, w[0] * s_ + w[1] * c_, w[2]))
        arm(F, o, -1, w, [w + A3(q) for q in ((4.6, 2.9, .4), (5.8, 1.0, -.2), (5.6, -1.0, -.9), (4.2, -2.6, -1.5))], pole=(-.5, .9, -.1), l=(28, 30), nrm=(-.35, .1, 1), w=2.7)
    put('hero', f, HX, HY, .468, YW)
    put('gar', lambda F: garland(F, t, (0, -130, 172), (0, 130, 158), 24, 12), 0, 2.7, 0, -90)
def cam(t): k = ease(t / 1.5); aim((.02 + .04 * k, .02 + .05 * k, .96), (.006, 1.6, .735 + .01 * k), 77 + 3 * k, 1.55, 5)
def light(): lamp('cand', (-.02, 1.66, .80), 1.5, (1, .52, .18), .03)
if __name__ == '__main__': import world as W; W.run(15, draw, cam, place='night', yaw=200, props=light)
