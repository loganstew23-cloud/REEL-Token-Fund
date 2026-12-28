"""11: This lady keep losing her ball. Dog bring it back, she lose it again."""
import world as W; from world import *; from kit_r3 import *
T0 = 23.0; LX, LY, LA = .46, 3.15, 200; THROW = (.98, 3.86); CATCH = 3.42; DROP, HIT = 2.90, 3.19
MO = (10.6, 0, -4.9)                                                       # ball between the jaws (head space)
S0 = (-.41, 2.95, 28); RUN = 121; S1 = (-.47, 3.22, -52)                             # spotty waits / brings it back
R = .05
LAND = (-2.5, 8.6, .05); FROM = (-1.75, 6.2); FLY = 1.12
# ---- ball in her hand = her model space, cm
def handball(t):
    k = [(0, (30, -22, 92)), (.35, (28, -24, 100)), (.68, (-46, -20, 110)), (.78, (-47, -20, 114)), (.90, (-2, -38, 158)), (THROW[0], (34, -28, 156))]
    if t > 2: k = [(CATCH, model_pt(catchpt(), LX, LY, LA)), (3.60, (-40, -24, 100)), (3.68, (-47, -20, 114)), (3.79, (-2, -38, 158)), (THROW[1], (34, -28, 156))]
    return path(t, *k)
def rel(): return world_pt((34, -28, 156), LX, LY, LA)
_m = []
def droppt():
    if not _m: _m.append(world_pt(dog_mouth('spotty', dogpose('spotty', 'stand'), (22, 10, 0), MO), S1[0], S1[1], S1[2]))
    return _m[0]
def catchpt(): a = droppt(); return bounce(CATCH)
def bounce(t):
    a = droppt(); z0 = a[2]; g = 2 * (z0 - R) / (HIT - DROP) ** 2; b = np.array([a[0] + .09, a[1] - .05, R])
    if t < HIT: u = (t - DROP) / (HIT - DROP); q = a + (b - a) * u; q[2] = z0 - .5 * g * (t - DROP) ** 2; return q
    u = t - HIT; v = .86 * g * (HIT - DROP); return np.array([b[0] + .62 * u, b[1] + .30 * u, R + v * u - .5 * g * u * u])
def ballpos(t):
    if t < THROW[0]: return world_pt(handball(t), LX, LY, LA)
    if t < 2.1: return fly(t, rel(), LAND, THROW[0], THROW[0] + FLY)
    if t < DROP: return None                                               # spotty has it
    if t < CATCH: return bounce(t)
    if t < THROW[1]: return world_pt(handball(t), LX, LY, LA)
    return fly(t, rel(), LAND, THROW[1], THROW[1] + FLY)
def lady(t, bp):
    a, b = THROW; crouch = path(t, (2.72, 0), (3.22, 1), (CATCH, 1), (3.68, 0)); fr = path(t, (0, 0), (.35, 0), (.76, -1), (a, 1), (a + .25, 1.1), (1.75, 0), (3.40, 0), (3.68, -1), (b, 1), (b + .25, 1.1), (4.42, .6)); held = t < a or CATCH <= t < b
    lh = np.array((12, 27, 58.)) + fr * np.array((-12, 2, 6)); wv = path(t, (1.35, 0), (1.62, 1), (2.45, 1), (2.75, 0)); lh = lh + wv * (np.array((17, 26, 88 + 3 * wave(t, 2.5))) - lh); lh = lh + crouch * (np.array((25, 21, 58)) - lh)
    if held: bm = model_pt(bp, LX, LY, LA); hi = clamp((bm[2] - 95) / 40); pl = unit((.35 + .6 * hi, .25, 1 - .35 * hi) if bm[2] > 80 else (.3, .1, .95)); h = bm - 4.2 * pl; gr = .55
    else:
        k = [(a, (34, -28, 156)), (a + .16, (40, -8, 112)), (a + .45, (18, -25, 66)), (2.72, (17, -26, 64)), (3.22, model_pt(catchpt(), LX, LY, LA) + (0, 0, -6)), (CATCH, model_pt(catchpt(), LX, LY, LA))] if t < 3.6 else [(b, (34, -28, 156)), (b + .16, (40, -8, 112)), (b + .45, (18, -25, 66))]
        h = path(t, *k); pl = unit((.6, .2, -.5)) if t < 2.7 or t > 3.6 else unit((.3, .1, .95)); h = h - 4.2 * pl * (1 if t > 2.7 else 1); gr = .3
        if t < 2.7 or t > 3.6: s = a if t < 3 else b; q = ease((t - s) / .16); pl = unit((1 - q) * np.array((.6, .2, .4)) + q * np.array((.25, .3, -.95)))
    look = path(t, (0, 40), (.5, 36), (.76, 40), (a, 24), (1.5, 8), (1.9, 38), (2.4, 30), (2.8, 22), (3.42, 22), (3.7, 40), (b, 24), (4.42, 18)); pit = path(t, (0, 4), (.7, -6), (a, -8), (1.5, -4), (2.3, 6), (2.95, 18), (CATCH, 20), (3.7, -4), (4.42, -4))
    st = path(t, (.4, 0), (a, 1), (1.7, 0), (3.55, 0), (b, 1)); lift = 5 * math.sin(math.pi * clamp(st)) * (st < .98)
    put('lady', lambda F: person(F, 'lady', hip=(4 * fr + 2 * crouch, 1.2 * wave(t, .5), 62.5 - 12 * crouch), lean=3 + 7 * fr + 35 * crouch, twist=-22 * min(0, fr) * -1 + 16 * max(0, fr) + 8 * crouch, feet=((4 + 12 * st + 6 * crouch, 9, lift, 0), (-6 - 4 * crouch, -9, 0, 10 * max(0, fr) + 8 * crouch)), hands=(lh, h), palm=((0, -.6, -.6), pl), grip=(.45, gr), head=(look, pit, 3 * wave(t, .6)), smile=1, brow=.5 * path(t, (.6, 0), (a, 1), (1.9, .2), (3.6, .2), (b, 1)), lid=.05 + .95 * blink(t, .45, 1.8, 2.7, 4.25), st=.26), LX, LY, 0, LA)
def spot(t):
    aw = clamp((t - .92) / .5); mo = {}
    if t < 1.9:                                                            # watches the ball, bolts
        d = 2.6 * max(0, t - .92) ** 1.35 * 1.55; yaw = S0[2] + (RUN - S0[2]) * ease((t - .84) / .30); an = math.radians(RUN); x, y = S0[0] + d * math.cos(an), S0[1] + d * math.sin(an); ph = d * 100 / dstride('spotty', True)
        u = ease((t - .86) / .16); p = mixpose(mixpose(dogpose('spotty', 'stand'), dogpose('spotty', 'bow'), .55 * path(t, (.1, 0), (.4, 1))), dogpose('spotty', 'run', ph + .1), u); hd = (path(t, (0, 6), (.5, 14), (.95, 20), (1.2, 0)), path(t, (0, -20), (.7, -30), (1, -6)), 0); mo = dict(open=.45 + .15 * wave(t, 3), tongue=.6, lid=blink(t, .3)); wg = wave(t, 3.4)
    else:
        a, b = np.array(FROM), np.array(S1[:2]); L_ = np.linalg.norm(b - a); q = path(t, (1.9, 0), (2.5, .74), (2.84, 1)); x, y = a + (b - a) * q; d = L_ * (1 - q); ph = -d * 100 / dstride('spotty', True, .9); yaw = math.degrees(math.atan2(*(b - a)[::-1])); yaw += (S1[2] - yaw) * ease((q - .6) / .4)
        u = ease((t - 2.58) / .26); p = mixpose(dogpose('spotty', 'run', ph, .9), dogpose('spotty', 'stand'), u); w = path(t, (3.02, 0), (3.3, 1)); hd = (22 * ease((t - 2.5) / .3) + w * (-44 + 3 * wave(t, .4)), 10 * u - w * 4 - 3 * path(t, (3.9, 0), (4.1, 1)), 9 * path(t, (3.86, 0), (4.05, 1)))
        op = .78 if t < DROP else path(t, (DROP, .78), (DROP + .06, .95), (3.12, .1), (3.25, 0)); mo = dict(open=op, tongue=0, lid=.12 + .40 * path(t, (3.05, 0), (3.25, 1)) + .5 * blink(t, 2.3, 3.75), gaze=(0, .1), ear=.5 * (1 - u) * wave(ph, 1) - .1); wg = wave(t, 2) * (1 - .85 * w)
    def f(F):
        o = dog(F, 'spotty', p, head=hd, wag=wg, collar='#2f6fe0', st=.24, **mo)
        if 1.9 <= t < DROP: ball(F, ap(o['head'], MO), 5)
    put('spotty', f, x, y, 0, yaw)
def draw(t):
    bp = ballpos(t); lady(t, bp); spot(t)
    if bp is not None: dball(bp, R, spin=500 * t if (THROW[0] < t < 2.1 or t > THROW[1]) else 0)
    put('bull', lambda F: dog(F, 'bulldog', dogpose('bulldog', 'walk', t * .5 / (dstride('bulldog') / 100)), wag=wave(t, 2), open=.4, collar='#ffb52e', st=.45), 2.6 - .5 * t, 11.5, 0, 180)
    sniffers(t, .05, 9.2, 40, st=.45); man_bench(t, -1.35, 9.8, -70, st=.45)
def cam(t): k = t / 4.42; aim((-.10 + .06 * k, -.62 + .12 * k, 1.0), (.02 + .05 * ease((t - 2.9) / 1.4), 3.1, .70 + .01 * ease((t - 2.9) / 1.4)), 87 + 9 * ease((t - 2.9) / 1.4), 3.55, 5)
if __name__ == '__main__': W.run(11, draw, cam)
