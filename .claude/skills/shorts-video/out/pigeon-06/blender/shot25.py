"""25: Judge hollered, "Guilty." (T0 49.75, 1.5 s). Judge shoots up out of the chair, mouth GUILTY, hammer smash on .89, glasses and the loaf jump"""
from kit_r4 import *
T0 = 49.75; HIT = .93
def draw(t):
    m = talk(T0 + t)['open']; say = min(1, 1.6 * m) * ease((t - .80) / .08); w = max(0, t - HIT); up = ease((t - .05) / .45); hv = ease((t - .15) / .4); q = 1 - hv * (1 - ease((t - HIT + .10) / .10)) - .16 * abs(math.sin(10 * w)) * math.exp(-6 * w) * (w > 0); hit = ease((t - HIT + .10) / .12); T = .36; hop = lambda h, d=0: h * max(0, 4 * (w - d) / T * (1 - (w - d) / T)) if w > d else 0
    with slide(0, -1.25):
        put('bench', bench_, 0, BY, 0, -90); put('throne', throne, 0, BY + .55 + .10 * up, .98, -90, tilt=0); put('blk', lambda F: (F.tube([(0, 0, 0), (0, 0, 4)], (10, 9), '#8f4a26', 20, lump=0, mat='horn', ends=False), F.tube([(0, 0, .6), (0, 0, 1.6)], 10.1, GOLD, 20, lump=0, mat='horn', ends=False)), -.045, BY + .015, 1.58)
        gz = hop(5.5) + hop(1.2, T); gr = 12 * ease(w / .3) + 10 * math.sin(20 * w) * math.exp(-5 * w) * (w > 0)
        judge_loose(t, gz - .8 * ease(w / .4), gr, st=.2, hip=(3 * hit, 1 * wave(t, .8), 47 + 20 * up), lean=5 - 7 * hv * (1 - hit) + 17 * hit - 4 * ease((t - 1.15) / .3), twist=-8 * hv * (1 - hit) + 5 * hit, hands=((38, 13, 63), (24 + 8 * (1 - q), -25 - 3 * (1 - q), 76.5 + 50 * (1 - q))), palm=((0, 0, -1), (0, .35, -1)), grip=(.15, .7),
            head=(-2 + 5 * wave(t, 6) * math.exp(-6 * w) * (w > 0), 6 - 14 * hv * (1 - hit) - 9 * hit - 5 * say, 3 * hit), open=say, round=.55 * say * (t < 1.05), brow=-1.0 * max(hv, hit), lid=.30 - .30 * hv, smile=-.5 * (1 - say), elbow=(None, (-.3, -1, -.2)), f=lambda F, o: hammer(F, Tr(*o['hold'][1]) @ Rz(40 - 25 * (1 - q)) @ Ry(-70 * (1 - q)), 1.1))
        loaf_at('loaf', (.265, BY - .0, 1.58 + .045 + .01 * hop(19)), Rz(14) @ Rx(150 * ease(w / T)) @ Ry(16 * math.sin(math.pi * clamp(w / T))), .8)
        def dust(F):
            r = np.random.RandomState(6)
            for i in range(16): a = 2 * math.pi * i / 16; v = r.uniform(45, 95); z = r.uniform(30, 80) * w - 180 * w * w; z > -3 and w > 0 and F.blob((math.cos(a) * (9 + v * w), math.sin(a) * (9 + v * w), 1 + z), (r.uniform(.5, 1.1),) * 3, ('#e8b25a', '#f0b428', '#8f4a26')[i % 3], 1, .15, seed=i)
        0 < w < .5 and put('dust', dust, -.045, BY + .015, 1.62)
def cam(t): k = t / 1.5; g = ease((t - HIT + .05) / .12); r = ease((t - .05) / .45); aim((.12 - .03 * k, .08 + .05 * k + .08 * g, 1.70), (.03, 2.0, 1.98 + .10 * r), 74 + 3 * k + 4 * g, None)
if __name__ == '__main__': import world as W; W.run(25, draw, cam, fill=(1.9, -32, 26))
